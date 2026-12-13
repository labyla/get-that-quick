# Project invariants

- Export scaffold files by allowlist and seed fresh memory so new projects start with independent Git metadata and no source-project records. [H-001](project-bootstrap/HISTORY.md#h-001)
- Use HybridSearch for discovery and refresh so each worktree owns its index. Read mandatory context directly and isolate validators from developer indexes. [H-001](project-search/HISTORY.md#h-001)
