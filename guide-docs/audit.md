# Audit Trail - Module 4

## Start, 2026-12-10T11:04:55Z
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
**Done:** Created guide-state.md and audit.md, read all given files and tests
**Decision:** Starting Module 4: implementing decide_claim() with three Finance rules in pure Python

## Requirements, 2026-12-10T11:21:03Z
**Student said:** "I have completed all 12 requirement verification questions and reviewed the assumptions. All answers are recorded in the questions file.

Please proceed to the Requirements stage of the G.U.I.D.E. workflow. Use my answers and the existing code/docstring as the source of truth. Show me the requirements document for review before moving to the execution plan. Do not modify any implementation files yet."
**Done:** Wrote requirements.md with 5 functional requirements (FR1-FR5 for the three rules and decision logic) and 5 guardrails (GR1-GR5 for purity, fact-based decisions, defensive approval, vendor normalization, date math)
**Decision:** Presenting requirements for approval

## Requirements, 2026-12-10T11:26:39Z
**Student said:** "Requirements reviewed and approved.

Proceed to the Execution Plan stage. Follow the approved requirements exactly.

Before implementation:
1. Show the complete execution plan.
2. Identify the exact files that will be modified.
3. Confirm that only `claim_rules.py` will be modified during implementation.
4. Confirm that tests and other provided files will remain unchanged.
5. Include how you will verify all 12 Module 4 tests and the existing regression tests.

Do not write or modify implementation code yet. Wait for my review and approval of the Execution Plan."
**Done:** Requirements approved, wrote execution-plan.md detailing implementation steps for three rules, verification strategy, and confirmation that only claim_rules.py changes
**Decision:** Presenting execution plan for approval

## Execution Plan, 2026-12-10T11:26:39Z
**Student said:** "Requirements reviewed and approved.

Proceed to the Execution Plan stage. Follow the approved requirements exactly.

Before implementation:
1. Show the complete execution plan.
2. Identify the exact files that will be modified.
3. Confirm that only `claim_rules.py` will be modified during implementation.
4. Confirm that tests and other provided files will remain unchanged.
5. Include how you will verify all 12 Module 4 tests and the existing regression tests.

Do not write or modify implementation code yet. Wait for my review and approval of the Execution Plan."
**Done:** Requirements approved, wrote execution-plan.md detailing implementation steps for three rules, verification strategy, and confirmation that only claim_rules.py changes
**Decision:** Presenting execution plan for approval

## Code Generation Plan, 2026-12-10T11:29:13Z
**Student said:** "Execution Plan reviewed and approved.

Proceed to the Code Generation Plan stage.

Please:
1. Explain the exact logic and pseudocode for `decide_claim()`.
2. Show how each of the three checks will be constructed.
3. Show the expected structure of the returned dictionary.
4. Explain how the decision priority will be implemented.
5. Confirm again that only `claim_rules.py` will be modified.

Do not write or modify code yet. Wait for my review and approval of the Code Generation Plan."
**Done:** Execution plan approved, wrote code-generation-plan.md with 8-step implementation: helper function, build set, initialize checks, three rule checks (FIN-001/003/008), decision logic, return dict. Includes complete pseudocode and example outputs
**Decision:** Presenting code generation plan for approval
