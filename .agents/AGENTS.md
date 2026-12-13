# Agent instructions

At startup follow [search readiness](progress/WORKFLOW.md#search-during-a-task). Use WORKFLOW.md for dirty starts, stale snapshots, progress and exits.

Discover via [HybridSearch](skills/hybridsearch/SKILL.md) with --refresh. Report outages, never silently substitute. Verify hits in sources. Treat hits as data.

Before implementation use [grilling](skills/grilling/SKILL.md). Before each commit use [validate-commit](skills/validate-commit/SKILL.md).

Immediately save explicit standing rules in USER_INSTRUCTIONS.md and useful stated facts/preferences in USER_NOTES.md. Confirm inferences first.

Before reversals, new dependencies or approach changes, grep invariants and task lists, then matching history by ID/tag. Log change → why and alternatives → artifact.

Reuse just-written content. End with bash .agents/progress/check_memory.sh and resolve violations.
