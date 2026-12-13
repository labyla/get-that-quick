"""Read and validate the bounded project memory used by the shell entry points."""

import os
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PROGRESS = ".agents/progress"
INDEX = f"{PROGRESS}/INDEX.md"
INVARIANTS = f"{PROGRESS}/INVARIANTS.md"
PROJECT_PATHS = (
    ".",
    f":(exclude){INDEX}",
    f":(exclude){PROGRESS}/TASKS.md",
    f":(exclude,glob){PROGRESS}/*/STATE.md",
    f":(exclude,glob){PROGRESS}/*/HISTORY.md",
)
INSTRUCTIONS = ("AGENTS.md", ".agents/AGENTS.md", ".agents/USER_INSTRUCTIONS.md")
STARTUP_FILES = (*INSTRUCTIONS, INDEX, INVARIANTS)
STARTUP_LIMITS = ((INSTRUCTIONS, 1200), ((INDEX,), 1200), ((INVARIANTS,), 1200))
STATE_LIMIT = 2400
STATUS_LIMIT = 800
LOG_LIMIT = 500
BRANCH_LIMIT = 160
CURRENT_TASK = re.compile(r"\[([a-z0-9]+(?:-[a-z0-9]+)*)\]\(\1/STATE\.md\) \[[^\[\]]+\]")
VERIFICATION = re.compile(
    r"Verified: \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z, commit ([0-9a-f]{40}|[0-9a-f]{64})"
)


def read_document(path):
    return (ROOT / path).read_text(encoding="utf-8")


def exceeds_limit(paths, size, limit):
    if size <= limit:
        return False
    print(f"{' + '.join(paths)}: {size} characters (limit {limit})", file=sys.stderr)
    return True


def load_startup_documents():
    documents = {path: read_document(path) for path in STARTUP_FILES}
    oversized = False
    for paths, limit in STARTUP_LIMITS:
        oversized |= exceeds_limit(paths, sum(len(documents[path]) for path in paths), limit)
    return documents, oversized


def current_snapshot(index):
    entries = [
        line.removeprefix("Current: ")
        for line in index.splitlines()
        if line.startswith("Current: ")
    ]
    if entries == ["none"]:
        return None
    if len(entries) == 1:
        match = CURRENT_TASK.fullmatch(entries[0])
        if match:
            return f"{PROGRESS}/{match[1]}/STATE.md"
    raise ValueError(f"{INDEX}: expected one Current entry with a task link or none")


def git(*args, check=True):
    return subprocess.run(
        ("git", "--no-optional-locks", "--no-pager", "-c", "color.ui=never",
         "-c", "status.showUntrackedFiles=normal", *args),
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "LC_ALL": "C"},
        check=check,
    )


def show_git(command, output, limit, empty_message):
    print(f"## {command}")
    if len(output) > limit:
        print(output[:limit].rstrip())
        print("[Git output truncated. Inspect task paths if needed.]")
    else:
        print(output.rstrip() or empty_message)
    print()


def freshness(state, branch, head, status):
    first_line, _, details = state.partition("\n")
    match = VERIFICATION.fullmatch(first_line)
    if not match or not head:
        return "Snapshot unverified. Verify the task and record the current commit."
    if details.partition("\n")[0] != f"Branch: {branch}":
        return "Snapshot unverified. Check the recorded branch against the current branch."
    verified_commit = match[1]
    if verified_commit != head:
        ancestor = git("merge-base", "--is-ancestor", verified_commit, head, check=False)
        if ancestor.returncode != 0:
            return "Snapshot unverified. The recorded commit is outside the current history."
        changes = git("diff", "--quiet", "--no-ext-diff", verified_commit, head, "--",
                      *PROJECT_PATHS, check=False)
        if changes.returncode != 0:
            return "Snapshot unverified. Recheck project changes since the recorded commit."
    if status and git("status", "--short", "--", *PROJECT_PATHS).stdout:
        return "Snapshot unverified. Scope staged and unstaged changes before editing task files."
    if verified_commit != head:
        return "Snapshot verified. Only progress records changed since the checkpoint."
    return "Snapshot verified against the current commit and project worktree."


def resume():
    documents, oversized = load_startup_documents()
    if oversized:
        return 1
    output_paths = STARTUP_FILES[1:]
    snapshot = current_snapshot(documents[INDEX])
    if snapshot:
        documents[snapshot] = read_document(snapshot)
        if exceeds_limit((snapshot,), len(documents[snapshot]), STATE_LIMIT):
            return 1
        output_paths += (snapshot,)

    if not (ROOT / ".git").exists():
        raise ValueError("Project root must be a Git checkout")
    status = git("status", "--short").stdout
    branch = git("symbolic-ref", "--quiet", "HEAD", check=False).stdout.strip() or "detached"
    head = git("rev-parse", "--verify", "--quiet", "HEAD", check=False).stdout.strip()
    log = git("log", "-3", "--oneline").stdout if head else ""
    show_git("git status --short", status, STATUS_LIMIT, "Working tree clean.")
    show_git("git log -3 --oneline", log, LOG_LIMIT, "No commits yet.")
    display_branch = branch if len(branch) <= BRANCH_LIMIT else f"{branch[:BRANCH_LIMIT]} [truncated]"
    print(f"Branch: {display_branch}")
    if head:
        print(f"HEAD: {head}")
    print()

    for path in output_paths:
        print(f"## {path}\n{documents[path].rstrip()}\n")
    print(freshness(documents[snapshot], branch, head, status) if snapshot else "No current task.")
    return 0


def check_memory():
    _, oversized = load_startup_documents()
    for path in sorted((ROOT / PROGRESS).glob("*/STATE.md")):
        relative = path.relative_to(ROOT).as_posix()
        oversized |= exceeds_limit((relative,), len(read_document(relative)), STATE_LIMIT)
    return int(oversized)


if __name__ == "__main__":
    try:
        command = {"resume": resume, "check": check_memory}[sys.argv[1]]
        sys.exit(command())
    except subprocess.CalledProcessError as error:
        detail = error.stderr.strip() or f"exit status {error.returncode}"
        print(f"Git command failed: {detail}", file=sys.stderr)
    except (OSError, ValueError) as error:
        print(f"Memory: {error}", file=sys.stderr)
    sys.exit(2)
