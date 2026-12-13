#!/usr/bin/env bash
set -euo pipefail

usage() {
  printf '%s\n' 'Usage: bash install.sh [--ref <ref>] <project-dir>' \
    '  --ref <ref>  Template branch, tag, or full commit hash (default: main)' \
    '  --help       Show this help'
}

main() {
  local destination= ref= tool
  while (( $# )); do
    case "$1" in
      --help) usage; return 0 ;;
      --ref)
        if [[ -n $ref || -z ${2:-} || $2 == -* ]]; then
          usage >&2
          return 2
        fi
        ref=$2
        shift 2 ;;
      -*|'') usage >&2; return 2 ;;
      *)
        if [[ -n $destination ]]; then
          usage >&2
          return 2
        fi
        destination=$1
        shift ;;
    esac
  done
  if [[ -z $destination ]]; then
    usage >&2
    return 2
  fi
  if [[ -e $destination || -L $destination ]]; then
    printf 'Destination already exists: %s\n' "$destination" >&2
    return 1
  fi
  for tool in git mktemp rm; do
    if ! command -v "$tool" >/dev/null; then
      printf 'Missing required command: %s\n' "$tool" >&2
      return 1
    fi
  done

  ref=${ref:-main}
  if ! git check-ref-format "refs/heads/$ref"; then
    printf 'Invalid template ref: %s\n' "$ref" >&2
    return 2
  fi

  template=$(mktemp -d)
  trap 'rm -rf -- "$template"' EXIT
  git -C "$template" init --quiet
  git -C "$template" fetch --quiet --depth 1 --no-tags \
    https://github.com/labyla/get-that-quick.git "$ref" </dev/null
  git -C "$template" checkout --quiet --detach FETCH_HEAD </dev/null

  # Bash reads this script from stdin when piped. Reserve the terminal for consent.
  if { true </dev/tty; } 2>/dev/null; then
    bash "$template/init.sh" "$destination" </dev/tty
  else
    bash "$template/init.sh" "$destination" </dev/null
  fi
  printf 'Next: cd -- %q\nOpen this folder in your coding agent and describe your first task.\n' "$destination"
}

main "$@"
