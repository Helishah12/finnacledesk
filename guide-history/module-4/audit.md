# Audit trail: Module 4

## Start, 2026-12-13T15:24:13Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read claim_rules.py (the empty decide_claim function and its docstring), claim_decision.py (gathers inputs and calls decide_claim), test_module4.py (12 locked tests), claims_store.py (the database), employees.csv (10 employees with grades 1-3), rule_card.csv (meal limits by grade, 30-day deadline, auto-approval limit), and expense_claims.csv (6 existing claims). Module 4 checklist reviewed.
**Decision:** Starting Module 4 at the Requirements stage.

## Requirements, 2026-12-13T15:34:32Z
**Student said:** "I have answered all the questions now proceed"
**Done:** Wrote requirements.md with 6 functional requirements and 2 guardrails, about 650 words.
**Decision:** Waiting for approval of the requirements.

## Execution plan, 2026-12-13T15:36:05Z
**Student said:** "okay proceed"
**Done:** Requirements approved.
**Decision:** Writing the execution plan.

## Execution plan, 2026-12-13T15:36:05Z
**Done:** Wrote execution-plan.md: change only claim_rules.py, run 4 test suites, and avoid changing given files or adding dependencies.
**Decision:** Waiting for approval of the execution plan.

## Code generation plan, 2026-12-13T15:38:21Z
**Student said:** "Okay go ahead"
**Done:** Execution plan approved.
**Decision:** Writing the code generation plan.

## Code generation plan, 2026-12-13T15:40:16Z
**Done:** Wrote code-generation-plan.md with 12 steps: 2 helper functions, 3 rule implementations, decision logic, and 4 test runs.
**Decision:** Waiting for approval of the code generation plan.

## Code and test run, 2026-12-13T15:42:35Z
**Student said:** "okay go ahead"
**Done:** Code generation plan approved.
**Decision:** Writing the code.

## Code and test run, 2026-12-13T15:47:18Z
**Done:** Implemented decide_claim() with two helper functions (_normalize_vendor, _format_rupees) and three rule checks (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate). All tests pass.
**Decision:** Stopping for review. Student should run the done checks on the module page.
