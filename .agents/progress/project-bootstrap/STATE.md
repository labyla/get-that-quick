Verified: 2026-12-13T23:03:40Z, commit ab1d83ab72e1da97499f9a5bfcc2f8efa4a99c1b
Branch: refs/heads/codex/rework

- Goal: Create an independent project with one command copied from the README.
- Result: The working-tree implementation passed the README flow against a temporary Git repository. The generated project had fresh memory and an independent Git repository. Verified memory startup, collisions, and cleanup. [H-001](HISTORY.md#h-001)
- User update: Confirmed the real template URL, fresh memory, and single-command setup.
- Next: Use the README command to create an independent project from the default branch.
