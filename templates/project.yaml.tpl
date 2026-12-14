# Project identity and code repos (paths relative to the project folder)
project:
  id: "{{PROJECT_SLUG}}"
  name: "{{PROJECT_NAME}}"

# Clone each repo into the project folder under its real name, then uncomment and fix the path.
# Declare only the roles the project takes part in (be, fe, or both).
# be_repo: "./<be-repo-name>"
# fe_repo: "./<fe-repo-name>"

# Bug lists (only when the project has more than one). IDs often repeat across files
# (each starts at BUG-001), so give each file a short code (2-5 uppercase letters);
# the bug is then named <CODE>-BUG-<NNN>, e.g. "fix: KNTT BUG-001". Codes and files differ
# per project; the lines below are only an example.
# bug_sources:
#   KNTT: "docs/inputs/<bug list file 1>.csv"
#   TCHV: "docs/inputs/<bug list file 2>.csv"
