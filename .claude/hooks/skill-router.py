#!/usr/bin/env python3
"""UserPromptSubmit hook: ép nạp skill theo prefix prompt, gợi ý reference theo từ khóa.

Đọc prompt (JSON trên stdin), so với hooks/skill-routing.json, rồi chèn chỉ dẫn vào ngữ cảnh.
Hook không gọi được skill thay Claude; nó chỉ đưa chỉ dẫn vào đầu lượt.

1. Prefix (`be:`, `fe:`, `review`, `db:`, `task:break`, `commit`, `tạo pr`...): quét MỌI vị trí hợp lệ
   trong prompt (đầu prompt, đầu dòng, đầu mục gạch đầu dòng/đánh số, sau dấu phẩy/chấm phẩy,
   sau "task", "và", "rồi"...), nên một prompt có thể nạp nhiều skill. Mỗi prefix "sở hữu" đoạn
   văn bản từ prefix đó tới prefix kế tiếp.
2. Reference: với skill được nạp (be/fe), từ khóa và từ đồng nghĩa trong đoạn văn bản của skill đó
   (mục "references" trong skill-routing.json) cho ra gợi ý mở file `references/`/`examples/` tương ứng.
   Chỉ là gợi ý: Claude vẫn tự quyết theo bảng "Load more" trong SKILL.md.
3. Không prefix: prompt vẫn chạy bình thường. Nếu nội dung nhắc tới tầng backend/frontend, hook chỉ
   thêm gợi ý có điều kiện (mục "inference"); nếu chỉ có từ khóa rõ nghĩa mà chưa rõ tầng (vd.
   "validate"), hook gợi ý các skill ứng viên ("fallbacks"). Mục "addons" gợi ý thêm testing/security theo từ khóa.
   Khi prompt đủ rõ (mục "selected", vd. "validate cả FE và BE") hook nêu rõ be + fe và reference validation
   đã chọn; đây là kết quả phân tích, không phải prefix. Không khớp gì thì không nạp skill, prompt chạy bình thường.

Với `db:` hook chọn skill engine từ prompt, hoặc từ docs/outputs/context/tech.md.
Hook không bao giờ chặn prompt: mọi lỗi đều thoát 0 và bỏ qua.
"""

from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys

HOOK_DIR = Path(__file__).resolve().parent
CLAUDE_DIR = HOOK_DIR.parent
SKILLS_DIR = CLAUDE_DIR / "skills"
PROJECT_ROOT = CLAUDE_DIR.parent
CONFIG = HOOK_DIR / "skill-routing.json"
TECH_FILES = ("docs/outputs/context/tech.md", "docs/context/tech.md")
ENGINES = {"postgresql": r"postgres(?:ql)?", "mongodb": r"mongo(?:db)?", "redis": r"redis"}
OTHER_SKILLS_NOTE = ("- Load other skills (security, testing...) only under the conditions in "
                     ".claude/rules/skill-routing.md; no extra skills.")
FLAGS = re.I | re.M
LEADING_NOISE = re.compile(r"^[\s,;|•>*-]*(?:\d+[.)]\s*)?")


class Rx:
    """Biên dịch pattern từ JSON: thay {tên} bằng mục 'vocab', tùy chọn bọc biên từ, có cache."""

    def __init__(self, vocab: dict):
        self.vocab = vocab
        self.cache = {}

    def __call__(self, pattern: str, bounded: bool = False) -> "re.Pattern":
        key = (pattern, bounded)
        if key not in self.cache:
            for name, value in self.vocab.items():
                pattern = pattern.replace("{" + name + "}", f"(?:{value})")
            if bounded:
                pattern = rf"(?<![\w-])(?:{pattern})(?![\w-])"
            self.cache[key] = re.compile(pattern, FLAGS)
        return self.cache[key]


@dataclass
class Hit:
    trigger: dict
    start: int
    end: int
    text: str


def warn(message: str) -> None:
    print(f"skill-router: {message}", file=sys.stderr)


def skill_exists(name: str) -> bool:
    return (SKILLS_DIR / name / "SKILL.md").is_file()


def engines_in(text: str) -> list:
    return [name for name, pat in ENGINES.items() if re.search(rf"\b{pat}\b", text, re.I)]


def tech_engines() -> list:
    for rel in TECH_FILES:
        path = PROJECT_ROOT / rel
        if path.is_file():
            return engines_in(path.read_text(encoding="utf-8", errors="replace"))
    return []


def scan_triggers(config: dict, rx: Rx, prompt: str) -> list:
    """Mọi lần khớp của mọi trigger, theo thứ tự xuất hiện trong prompt."""
    hits = []
    for trigger in config["triggers"]:
        for found in rx(trigger["pattern"]).finditer(prompt):
            text = " ".join(LEADING_NOISE.sub("", found.group(0)).split())
            hits.append(Hit(trigger, found.start(), found.end(), text))
    hits.sort(key=lambda h: h.start)
    return hits


def build_message(trigger: dict, prompt: str, matched: str) -> list:
    skills = list(trigger.get("skills", []))
    for extra in trigger.get("extra", []):
        if re.search(extra["when"], prompt, re.I):
            skills += [s for s in extra["skills"] if s not in skills]

    lines = []
    if trigger.get("engine"):
        from_prompt = engines_in(prompt)
        from_tech = tech_engines()
        if from_prompt:
            chosen, why = from_prompt, "named in the prompt"
        elif len(from_tech) == 1:
            chosen, why = from_tech, "from the project's tech.md"
        elif from_tech:
            lines.append(f"- tech.md lists several databases: {', '.join(from_tech)}. Load only the engine skills the "
                         "request actually touches (redis only for cache/short-lived data); skip unrelated engines.")
            chosen, why = [], ""
        else:
            lines.append("- Database type unknown (not in the prompt, tech.md empty). "
                         "ASK the user for the database type before designing; do not guess.")
            chosen, why = [], ""
        if chosen:
            lines.append(f"- Database engine skill ({why}): {', '.join(chosen)}.")
            skills += [s for s in chosen if s not in skills]

    available = [s for s in skills if skill_exists(s)]
    missing = [s for s in skills if s not in available]
    for note in trigger.get("notes", []):
        lines.append(f"- {note}")
    if missing:
        lines.append(f"- Skills missing from .claude/skills: {', '.join(missing)} (skip them, tell the user).")

    head = (f'[skill-router] Prompt prefix "{matched}". '
            f'MUST load with the Skill tool: {", ".join(available) or "(none)"}, '
            "before reading code or answering.")
    return [head] + lines


def segment_texts(hits: list, prompt: str) -> dict:
    """skill -> phần văn bản của các prefix có "segment": true (từ prefix tới prefix kế tiếp)."""
    owners = [h for h in hits if h.trigger.get("segment")]
    texts = {}
    for i, hit in enumerate(owners):
        stop = max(hit.end, owners[i + 1].start) if i + 1 < len(owners) else len(prompt)
        for skill in hit.trigger.get("skills", []):
            texts[skill] = texts.get(skill, "") + "\n" + prompt[hit.end:stop]
    return {skill: text for skill, text in texts.items() if skill_exists(skill)}


def reference_hints(config: dict, rx: Rx, skill_texts: dict) -> list:
    """Gợi ý (không ép) mở reference theo từ khóa trong phần văn bản của từng skill."""
    refs = config.get("references", {})
    lines = []
    for skill, text in skill_texts.items():
        files = {}
        for order, item in enumerate(refs.get("items", [])):
            if item.get("skill") != skill:
                continue
            try:
                keywords = {" ".join(m.group(0).lower().split())
                            for m in rx(item["pattern"], bounded=True).finditer(text)}
            except (re.error, KeyError) as exc:
                warn(f"bỏ qua reference {item.get('id', '?')} ({exc})")
                continue
            if not keywords:
                continue
            for rel in item.get("files", []):
                if not (SKILLS_DIR / skill / rel).is_file():
                    continue
                entry = files.setdefault(rel, {"keywords": set(), "notes": [], "order": order})
                entry["keywords"] |= keywords
                note = item.get("note")
                if note and note not in entry["notes"]:
                    entry["notes"].append(note)
        # Không giới hạn số file: liệt kê mọi file khớp, file khớp nhiều từ khóa khác nhau nhất đứng đầu.
        ranked = sorted(files.items(), key=lambda kv: (-len(kv[1]["keywords"]), kv[1]["order"]))
        if not ranked:
            continue
        lines.append(f"- Reference hints for skill `{skill}` (prompt keywords; open only files this work "
                     'actually changes, the "Load more" table in SKILL.md rules):')
        notes = []
        for rel, entry in ranked:
            matched = ", ".join(sorted(entry["keywords"])[:5])
            lines.append(f"  • .claude/skills/{skill}/{rel} (matched: {matched})")
            notes += [n for n in entry["notes"] if n not in notes]
        lines.extend(f"    ↳ {note}" for note in notes)  # mỗi ghi chú một lần cho mỗi skill
    return lines


def addon_hints(config: dict, rx: Rx, prompt: str) -> list:
    """Conditional hints for add-on skills (testing, security) when there is no prefix."""
    lines = []
    for addon in config.get("inference", {}).get("addons", []):
        if rx(addon["pattern"]).search(prompt):
            names = [s for s in addon["skills"] if skill_exists(s)]
            if names:
                lines.append(f"- May also need {', '.join(names)}: {addon.get('note', '')}")
    return lines

def selected_hints(config: dict, rx: Rx, prompt: str) -> tuple:
    """Kết quả phân tích prompt không prefix (inference.selected): prompt nêu rõ cả hai tầng kèm từ khóa validate.

    Trả về (skills, lines). Cả hai rỗng khi không khớp. Đây KHÔNG phải prefix: không dùng "MUST", chỉ nêu rõ
    skill/reference đã chọn; Claude vẫn được nạp thêm skill/reference khác nếu việc cần.
    """
    skills, lines = [], []
    for item in config.get("inference", {}).get("selected", []):
        found = rx(item["pattern"]).search(prompt)
        if not found:
            continue
        names = [s for s in item.get("skills", []) if skill_exists(s)]
        missing = [s for s in item.get("skills", []) if s not in names]
        skills += [s for s in names if s not in skills]
        matched = " ".join(found.group(0).split())
        lines.append(f'[skill-router] No prefix; analysis of the prompt selected both layers ("{matched}"). '
                     f'If this work edits or reviews code, load with the Skill tool: {", ".join(names) or "(none)"} '
                     "before reading or editing code. Not needed for questions or explanations.")
        opened = [f".claude/skills/{rel}" for rel in item.get("open", []) if (SKILLS_DIR / rel).is_file()]
        if opened:
            lines.append(f"- Open after loading the skills: {', '.join(opened)}.")
        lines.extend(f"- {note}" for note in item.get("notes", []))
        if missing:
            lines.append(f"- Skills missing from .claude/skills: {', '.join(missing)} (skip them, tell the user).")
    return skills, lines


def build_inference_message(config: dict, rx: Rx, prompt: str) -> list:
    """Prompt không prefix: gợi ý (không ép) nạp skill theo tầng, hoặc theo từ khóa rõ nghĩa.

    Mục "selected" nêu rõ skill/reference đã chọn khi prompt đủ rõ (xem selected_hints). Không khớp gì thì
    trả về rỗng: không nạp skill, prompt chạy bình thường.
    """
    inference = config.get("inference", {})
    layers = [layer for layer in inference.get("layers", []) if rx(layer["pattern"]).search(prompt)]
    selected_skills, selected_lines = selected_hints(config, rx, prompt)
    skills = list(selected_skills)
    for layer in layers:
        skills += [s for s in layer["skills"] if s not in skills and skill_exists(s)]

    if selected_lines:
        lines = selected_lines
    elif skills:
        lines = [
            f'[skill-router] No prefix; the prompt suggests layer: {", ".join(l["id"] for l in layers)}.',
            f'- If this work edits or reviews code in that layer, load with the Skill tool: {", ".join(skills)} '
            "before reading or editing code. Not needed for questions or explanations.",
            "- Keyword hint only: decide which layer actually changes; skip skills for layers you do not touch.",
        ]
    else:
        fallbacks = [fb for fb in inference.get("fallbacks", []) if rx(fb["pattern"], bounded=False).search(prompt)]
        for fb in fallbacks:
            skills += [s for s in fb["skills"] if s not in skills and skill_exists(s)]
        if not skills:
            addons = addon_hints(config, rx, prompt)
            return ["[skill-router] No prefix and no layer recognized."] + addons if addons else []
        lines = [
            f'[skill-router] No prefix; keywords suggest "{", ".join(fb["id"] for fb in fallbacks)}" work '
            f'but no layer. Candidate skills: {", ".join(skills)}.',
            "- If this work edits or reviews code, decide which layer actually changes and load only that layer's skill "
            "with the Skill tool before reading or editing code. Not needed for questions or explanations.",
        ] + [f"- {fb['note']}" for fb in fallbacks if fb.get("note")]
    if any(layer.get("engine") for layer in layers):
        from_prompt, from_tech = engines_in(prompt), tech_engines()
        chosen = from_prompt or (from_tech if len(from_tech) == 1 else [])
        if chosen:
            lines.append(f"- Database engine skill, only if the database really changes: {', '.join(chosen)}.")
        else:
            lines.append("- Database type unknown (not in the prompt; tech.md empty or lists several): ask the user; do not guess.")
    lines += addon_hints(config, rx, prompt)
    try:
        lines += reference_hints(config, rx, {s: prompt for s in skills})
    except Exception as exc:  # gợi ý reference hỏng không được làm mất gợi ý skill
        warn(f"bỏ qua gợi ý reference ({exc})")
    return lines


def main() -> int:
    try:
        prompt = str(json.load(sys.stdin).get("prompt", ""))
        config = json.loads(CONFIG.read_text(encoding="utf-8"))
        rx = Rx(config.get("vocab", {}))
        hits = scan_triggers(config, rx, prompt)
        if hits:  # mọi prefix khớp đều áp dụng, theo thứ tự xuất hiện (vd. "fe: ..., be: ..." hoặc "review pr rồi tạo pr")
            groups = {}
            for hit in hits:
                group = groups.setdefault(hit.trigger["id"], {"trigger": hit.trigger, "texts": []})
                if hit.text not in group["texts"]:
                    group["texts"].append(hit.text)
            lines, seen = [], set()
            for group in groups.values():
                for line in build_message(group["trigger"], prompt, ", ".join(group["texts"])):
                    if line not in seen:
                        seen.add(line)
                        lines.append(line)
            try:
                lines += reference_hints(config, rx, segment_texts(hits, prompt))
            except Exception as exc:  # gợi ý reference hỏng không được làm mất lệnh nạp skill
                warn(f"bỏ qua gợi ý reference ({exc})")
            lines.append(OTHER_SKILLS_NOTE)
        else:  # không prefix: prompt vẫn chạy bình thường, chỉ thêm gợi ý nếu nhận ra tầng
            lines = build_inference_message(config, rx, prompt)
            if lines:
                lines.append(OTHER_SKILLS_NOTE)
        if lines:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": "\n".join(lines),
            }}, ensure_ascii=False))
    except Exception as exc:  # hook không được làm hỏng prompt của người dùng
        warn(f"bỏ qua ({exc})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
