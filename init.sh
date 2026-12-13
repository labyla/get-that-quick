#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 || -z ${1:-} ]]; then
  printf 'Usage: bash init.sh <project-dir>\n' >&2
  exit 2
fi

source_dir=$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
destination=$1

fail() {
  printf 'Setup failed: %s\n' "$1" >&2
  exit 1
}

[[ ! -e $destination && ! -L $destination ]] || fail "Destination already exists: $destination"
for tool in git python3 docker; do
  command -v "$tool" >/dev/null || fail "Missing dependency: $tool"
done
python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' || fail "Python 3.9 or later is required."
command -v sha256sum >/dev/null || command -v shasum >/dev/null || fail "Install sha256sum or shasum."
docker info >/dev/null || fail "Start Docker and check engine access."

compatible() {
  local version
  version=$("$1" --version </dev/null) || return 1
  python3 - "$version" <<'PYTHON'
import re
import sys

match = re.search(r"(?:^|\s)v?(\d+)\.(\d+)\.(\d+)$", sys.argv[1].strip())
sys.exit(not match or tuple(map(int, match.groups())) < (0, 1, 4))
PYTHON
}

local_cli="$HOME/.local/bin/hybridsearch"
if command -v hybridsearch >/dev/null && compatible hybridsearch; then
  printf 'Using installed HybridSearch.\n'
elif [[ -x $local_cli ]] && compatible "$local_cli"; then
  printf 'Use the compatible installation: export PATH="$HOME/.local/bin:$PATH"\n'
else
  printf 'HybridSearch 0.1.4+ is required. Install or update via the official Docker installer? [y/N] ' >&2
  read -r answer || fail "Installation requires confirmation on stdin."
  case "$answer" in
    y|Y|yes|YES|Yes) ;;
    *) fail "HybridSearch installation declined." ;;
  esac
  command -v curl >/dev/null || fail "curl is required for installation."
  installer=$(mktemp)
  trap 'rm -f -- "$installer"' EXIT
  curl -fsSL https://raw.githubusercontent.com/labyla/hybrid-search/5b24f6adc8c38166700f566513567d547b73a69f/install.sh \
    -o "$installer" || fail "Could not download the official installer."
  bash "$installer" --version 0.1.4 || fail "HybridSearch installation failed."
  compatible "$local_cli" || fail "The installed HybridSearch failed its version check."
  rm -f -- "$installer"
  trap - EXIT
  printf 'Use the installed command: export PATH="$HOME/.local/bin:$PATH"\n'
fi

mkdir -- "$destination"
trap 'rm -rf -- "$destination"' EXIT

mkdir -p -- "$destination/.agents/progress" \
  "$destination/.agents/skills/hybridsearch" \
  "$destination/.agents/skills/grilling" "$destination/.agents/skills/validate-commit"
files=(
  .hybridsearch.toml
  .agents/skills/hybridsearch/SKILL.md
  .agents/skills/hybridsearch/LICENSE
  .agents/skills/hybridsearch/ORIGIN.md
  AGENTS.md
  .agents/AGENTS.md
  .agents/skills/grilling/SKILL.md
  .agents/skills/validate-commit/SKILL.md
  .agents/skills/validate-commit/snapshot.py
  .agents/progress/WORKFLOW.md
  .agents/progress/check_memory.sh
  .agents/progress/memory.py
  .agents/progress/resume.sh
)
for file in "${files[@]}"; do
  cp -- "$source_dir/$file" "$destination/$file"
done

printf '# User instructions\n' > "$destination/.agents/USER_INSTRUCTIONS.md"
printf '# User notes\n' > "$destination/.agents/USER_NOTES.md"
printf '# Progress index\n\nCurrent: none\n\n## Next\n' > "$destination/.agents/progress/INDEX.md"
printf '# Project invariants\n' > "$destination/.agents/progress/INVARIANTS.md"
printf '# Closed and deferred tasks\n' > "$destination/.agents/progress/TASKS.md"

git -C "$destination" init --quiet
trap - EXIT
printf 'Created project: %s\n' "$destination"
