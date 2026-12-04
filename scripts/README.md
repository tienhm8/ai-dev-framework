# Scripts

The framework's automation tools. Run from the root `ai-dev-framework/` directory.

**Requirements:** Python 3.10+, `openpyxl` and `pillow` (for `sync-srs.py`):

```bash
pip install openpyxl pillow
```

| Script | What it does |
|---|---|
| `init-project.py` | Create a new project in `projects/<slug>/` |
| `sync-srs.py` | Convert an SRS `.xlsx` into Markdown + extract images |
| `sync-framework.py` | Push skills/rules/hooks (and commands, if present) plus `settings.json` from the framework to a project |

## Typical workflow

```bash
# 1. Create the project
python3 scripts/init-project.py --name "Tài chính - Kế toán" --slug fin-acc

# 2. Clone the code repos for the role(s) you take part in into projects/fin-acc/ (see the init-project.py section)

# 3. Put the SRS (.xlsx) and prototype.html into projects/fin-acc/docs/inputs/

# 4. Parse the SRS
python3 scripts/sync-srs.py projects/fin-acc

# 5. Later, when the framework has a new skill/rule
python3 scripts/sync-framework.py projects/fin-acc --apply
```

## init-project.py

Creates `projects/<slug>/` containing: `CLAUDE.md`, `project.yaml` (generated from `templates/`), the `docs/` tree
(`inputs`, `outputs/{raws,tasks,context}`, `plans`), the `docs/outputs/context/*.md` files, and
`.claude/` (synced from the framework).

The script **does not create, clone, or link code repos**. Each project takes part in BE only, FE only, or both,
and each repo keeps its real name (it is not forced into `<slug>-be` / `<slug>-fe`). After creating the project, clone
the repos into `projects/<slug>/` yourself.

```bash
python3 scripts/init-project.py --name "<display name>" --slug <slug>
```

| Argument | Required | Description |
|---|---|---|
| `--name` | Yes | Display name of the project |
| `--slug` | Yes | Folder name; letters, digits, `-`, `_` only |

Example:

```bash
python3 scripts/init-project.py --name "Tài chính - Kế toán" --slug fin-acc

# Then clone the repo for your role, keeping the repo name as is
cd projects/fin-acc
git clone git@github.com:company/<fe-repo-name>.git      # an FE-only dev does not need to clone BE
```

Then open the project's `project.yaml` and `CLAUDE.md`, replace `<be-repo-name>` / `<fe-repo-name>` with the folder name
of the repo you just cloned, and delete the line for the role you do not take part in (`project.yaml` ships with `be_repo` / `fe_repo` as comments).

Notes:
- Fails if `projects/<slug>` already exists.
- If it fails midway, the script reports the error, exits with code `1`, and deletes the project it just created (only what that run produced).
- Existing files are not overwritten.

## sync-srs.py

Reads exactly **one** `.xlsx` file in `docs/inputs/` (plus at most one `.html` prototype, which is only read and reported).
Each sheet produces one `.md` file in `docs/outputs/raws/`.

```bash
python3 scripts/sync-srs.py projects/<slug>
```

Output file naming:

| Sheet | File |
|---|---|
| `3.6 Học phí niên chế` (screen code + name) | `scr_3.6_hoc_phi_nien_che_raw.md` |
| Contains the word "danh mục", "nguồn dữ liệu", or "dữ liệu" | `ref_<name>_raw.md` |
| Any other sheet | `00_<name>_raw.md` |

Content format:
- Each cell is written as `- [Column name] value`; a cell with the blue background `#1155CC` is a header.
- Images in a screen sheet are saved at `raws/assets/<screen code>/dong<N>_<k>.<ext>` and referenced right at the row that contains the image.
- Images in a non-screen sheet, or with absolute coordinates, are skipped and a warning is printed.

Notes:
- A `raws/*.md` file with the same name is **overwritten**; do not edit it by hand. Files for sheets/images removed from the SRS are **not** deleted.
- Fails if there is no `.xlsx`/`.html` or more than one, or if two sheets produce the same file name.
- The workbook is processed entirely in memory before writing, so a faulty file leaves no partial output.
- Pillow is needed if the SRS has images; otherwise the script reports an error.

## sync-framework.py

Copies `hooks/`, `rules/`, `skills/` (and `commands/` if present) plus `settings.json` from the framework's `.claude/` into `<project>/.claude/` (a real copy, no symlinks).
`settings.json` registers the hook that loads skills by prompt; if the project already has its own `settings.json`, the sync reports a conflict and leaves it unchanged, and you must merge the `hooks` block in yourself.

```bash
python3 scripts/sync-framework.py projects/<slug>            # dry run, writes nothing
python3 scripts/sync-framework.py projects/<slug> --apply    # write changes
python3 scripts/sync-framework.py projects/<slug> --apply --overwrite
```

| Argument | Description |
|---|---|
| `--apply` | Write changes; by default it is a dry run |
| `--overwrite` | Overwrite files that were edited by hand in the project |

How it works:
- The SHA-256 hash of each synced file is stored in `<project>/.claude/.framework-sync.json`.
- A project file that is **unmodified** (its hash matches the record) is updated to the framework version.
- A project file that was **edited by hand** (its hash differs from both the record and the framework) is reported as `CONFLICTS` and left unchanged.
- Exit code `2` when there is a conflict, `0` otherwise.

Conflict resolution: review the hand edits, move what you want to keep into the project's `CLAUDE.md`,
then rerun with `--overwrite`.
