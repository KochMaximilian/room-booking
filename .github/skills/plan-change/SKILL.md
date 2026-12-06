---
name: plan-change
description: Plan a change before any code is written. Use only when a person asks you to plan an issue or a change, for example "plan this issue", "make a plan first" or "plan before you build".
---

# Plan a change

Plan first, build later. Do not write or change code while planning.

1. **Read the task.** Read the issue or task, including every acceptance criterion.
2. **Read the rules.** Read `docs/standards.md` and `docs/API.md`.
3. **Ask first.** If anything decides how the change works and is not answered by the issue or the rules, ask the person. Ask all questions at once, short and numbered. Wait for the answers.
4. **Write the plan.** Use these headings:
   - **Decisions:** each question and the answer the person gave
   - **Changes:** each file you will change, and why
   - **Tests:** the tests you will add, one line each
   - **Out of scope:** what this change will not do
5. **Save the plan** as `docs/plans/issue-<number>-<short-name>.md`, for example `docs/plans/issue-2-end-after-start.md`.
6. **Stop.** Show the plan in a few lines and wait until the person says to implement it.
