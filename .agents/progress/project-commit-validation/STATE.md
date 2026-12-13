Verified: 2026-12-13T23:03:40Z, commit ab1d83ab72e1da97499f9a5bfcc2f8efa4a99c1b
Branch: refs/heads/codex/rework

- Goal: Require a fresh validator to approve the exact staged tree of each agent commit.
- Result: The working-tree skill ships through `init.sh`. Fixture checks covered startup, raw snapshots, first and subsequent commits, and blocked commits when the tree changed or a commit hook was enabled. [H-001](HISTORY.md#h-001) [H-002](HISTORY.md#h-002)
- Blocker: Resolved. The user authorized the combined template changes for release.
- User update: Confirmed that the skill should allow an automatic local commit after approval.
- Next: Validate each future staged candidate independently.
