# Module 4 audit trail

## Start, 2026-12-19T09:44:14Z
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
**Done:** Read the project, claim_rules.py, claim_decision.py, tests/test_module4.py, claims_store.py, the rule card and earlier modules
**Decision:** Starting Module 4 from the beginning; created guide-state.md and this audit trail
a
## Requirements questions, 2026-12-19T09:51:31Z
**Student said:** "ok done"
**Done:** Questions answered: all answers B, A, B, C, C, B matching recommendations; assumptions accepted
**Decision:** Proceeding to write requirements.md

## Requirements, 2026-12-19T09:53:35Z
**Student said:** "approve"
**Done:** requirements.md written (5 functional requirements, 3 guardrails, test mappings); checklist verified all PASS
**Decision:** Requirements approved; proceeding to execution plan

## Execution plan, 2026-12-19T09:55:38Z
**Student said:** "approve"
**Done:** execution-plan.md written (one file to change: claim_rules.py; four test categories; what will not be done)
**Decision:** Execution plan approved; proceeding to code generation plan

## Code generation plan, 2026-12-19T09:57:30Z
**Student said:** "approve"
**Done:** code-generation-plan.md written (13 steps: helper, date parsing, duplicate set, three checks, decision logic, four verification steps)
**Decision:** Code generation plan approved; proceeding to implement decide_claim()

## Code and test run, 2026-12-19T09:59:36Z
**Student said:** (no message - implementation phase)
**Done:** Implemented decide_claim() with all nine code steps ticked; ran all four test categories
**Decision:** All tests pass; ready for student's done checks

## Finish, 2026-12-19T10:00:59Z
**Student said:** "finish"
**Done:** Student completed their done checks
**Decision:** Proceeding with Finish stage: audit entry, guide-state update, key check, file staging

## Commit, 2026-12-19T10:02:21Z
**Student said:** "take on your own"
**Done:** Committed with message "Module 4: Implement decide_claim() with three business rules"; working tree clean
**Decision:** Module 4 complete
