Verified: 2026-12-13T23:03:40Z, commit ab1d83ab72e1da97499f9a5bfcc2f8efa4a99c1b
Branch: refs/heads/codex/rework

- Goal: Integrate mandatory HybridSearch in the template and generated projects.
- Result: Docker 0.1.4 fixtures verified isolation, filtered discovery, refresh on edits and deletion, and batch queries. [H-001](HISTORY.md#h-001)
- Review failures: 1 (the batch input exclusion changed the reviewed candidate).
- User update: The user accepted the integration after the isolated review passed for tree `dd301ab388392a29e3191bd50fae3dbd68dbaf93`.
- Next: Use the bundled skill for discovery with automatic refresh.
