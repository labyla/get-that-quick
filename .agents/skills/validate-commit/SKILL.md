---
name: validate-commit
description: Validate the staged version with a fresh agent before creating any local Git commit.
---

# Validate a commit

## Check the review limit

Read `Review failures: <count>` from the task's `STATE.md` before dispatching a validator. Start at zero for a new task. Count each `FAIL` and each `PASS` invalidated by a different branch, base, or staged tree once. Record the count and reason immediately in `STATE.md` using the [task workflow](../../progress/WORKFLOW.md), and carry the count across chats. Once the count reaches three, save the blocker and ask the user how to proceed. Get approval for each additional round.

## Prepare the candidate

Run the task's checks and stage only its changes. Preserve unrelated staged work and user edits. If the commit cannot be isolated from unrelated changes, leave it blocked and report why.

From the project root, prepare a snapshot of the staged tree. Use the empty Git tree as the base for a first commit.

```bash
set -e
export GIT_NO_REPLACE_OBJECTS=1
ref=$(git symbolic-ref --quiet HEAD)
base=$(git rev-parse --verify --quiet HEAD || git mktree </dev/null)
tree=$(git write-tree)
if [ "$(git rev-parse "$base^{tree}")" = "$tree" ]; then
  printf 'No staged changes to validate.\n' >&2
  exit 1
fi
review=$(mktemp -d)
trap 'rm -rf -- "$review"' ERR
mkdir "$review/worktree"
python3 .agents/skills/validate-commit/snapshot.py "$tree" "$review/worktree" > "$review/gitlinks.txt"
git_dir=$(git rev-parse --absolute-git-dir)
git -C "$review/worktree" --git-dir="$git_dir" --work-tree="$review/worktree" \
  diff --no-ext-diff --no-textconv --ignore-submodules=none "$base" "$tree" > "$review/changes.diff"
printf 'Ref: %s\nBase: %s\nTree: %s\nReview directory: %s\n' "$ref" "$base" "$tree" "$review"
```

## Get an independent verdict

Dispatch a validator subagent with a fresh context. Give it the task, acceptance criteria, target ref, base ID, tree ID, diff, and snapshot location. Have it review every changed path, run relevant checks against the snapshot, and leave the candidate files and original checkout untouched. Use `gitlinks.txt` to inspect changed submodules at their recorded commits. If checks need Git metadata or populated submodules, use an isolated checkout with the same tree and required submodule revisions.

Require `PASS <tree>` with the checks run and their outcomes, or `FAIL <tree>` with actionable findings and file locations when applicable. If a required check or verdict is missing, or the validator is unavailable, immediately save `Review pending` in `STATE.md` with the reason and the next step for resuming. Keep the commit blocked. Remove the temporary review directory after the review.

## Commit the approved tree

On `FAIL`, record the failed round. While below the limit, fix the findings and prepare a new candidate. On `PASS`, confirm the verdict names the candidate tree. Verify the ref, base, and staged tree again. If they differ, record the invalidated approval as a failed round and prepare a new candidate only when another round is allowed. Check for the same changes if the ref update fails after approval.

Create the commit directly from the approved tree and update the approved branch only if its parent is still current. The following path is for an ordinary commit on a named branch. Projects with enabled commit hooks or a Git operation in progress need a workflow that preserves their Git behavior and binds the approved tree. Leave the commit blocked if that workflow is unavailable.

Set `approved_ref`, `approved_base`, and `approved_tree` from the reviewed candidate, and set `message` to the commit message. Run from the project root.

```bash
set -e
export GIT_NO_REPLACE_OBJECTS=1
for hook in pre-commit prepare-commit-msg commit-msg post-commit; do
  if [ -x "$(git rev-parse --git-path "hooks/$hook")" ]; then
    printf 'Commit blocked by an active %s hook; use the project commit workflow.\n' "$hook" >&2
    exit 1
  fi
done
for state in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply sequencer; do
  if [ -e "$(git rev-parse --git-path "$state")" ]; then
    printf 'Commit blocked by an in-progress Git operation: %s\n' "$state" >&2
    exit 1
  fi
done

ref=$(git symbolic-ref --quiet HEAD)
parent=$(git rev-parse --verify --quiet HEAD || :)
base=${parent:-$(git mktree </dev/null)}
tree=$(git write-tree)
if [ "$ref" != "$approved_ref" ] || [ "$base" != "$approved_base" ] || [ "$tree" != "$approved_tree" ]; then
  printf 'The staged candidate changed; repeat validation.\n' >&2
  exit 1
fi

options=()
if [ -n "$parent" ]; then options+=(-p "$parent"); fi
sign=$(git config --type=bool --get commit.gpgSign) || [ "$?" -eq 1 ]
if [ "$sign" = true ]; then options+=(-S); fi
commit=$(git commit-tree "$approved_tree" "${options[@]}" -m "$message")
git update-ref --no-deref -m "commit: $message" "$approved_ref" "$commit" "$parent"
printf 'Commit: %s\n' "$commit"
```

If the session ends before a commit is ready, record progress through the project memory workflow and validate when the candidate is ready.
