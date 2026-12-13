---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea. Use before implementing any idea, when the user asks to stress-test their thinking, or when they use a grilling trigger phrase.
---

Interview the user relentlessly until you reach a shared understanding. Map the decisions as a **design tree**. Each decision branches into the decisions that depend on it.

Work in rounds. The **frontier** contains every unresolved decision whose prerequisites are settled.

1. Identify the whole frontier. When a question depends on a fact you can verify from files or tools, dispatch a subagent with a fresh context window to establish that fact. Ask the user to make decisions.
2. Ask the whole frontier in one round. Number each question, give your recommended answer, and word the question so that “yes” accepts it. Save questions that depend on open decisions for a later round.
3. Wait for the user's answers. Update the design tree and repeat with the new frontier.
4. When every branch is resolved and the frontier is empty, ask the user to confirm the shared understanding. Start implementation only after they confirm.

If planning stops or changes before confirmation, use the [task workflow](../../progress/WORKFLOW.md) to record the outcome.

- Canceled by the user: close the task as `CANCELED`.
- Deferred by the user: record `DEFERRED`, the open questions, and the next step for resuming.
- Awaiting answers or confirmation when work pauses: keep the task `WAITING_FOR_USER` and record what needs an answer.
- Direction changes: revise the affected branches of the design tree, ask the new questions, and request final confirmation for the revised plan.

Use this format for each round.

```markdown
❓ **Q1** - **<question title>**: <question>

➡️ <recommended answer>

---

❓ **Q2** - **<question title>**: <question>

➡️ <recommended answer>
```
