# Module 5: Audit Trail

## Start, 2026-12-20T04:59:42Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Created `guide-docs/` structure and read the given files
**Decision:** Starting Requirements stage

## Requirements, 2026-12-20T05:10:44Z
**Student said:** "done"
**Done:** Proceeding with recommended options for all questions
**Decision:** Writing requirements document

## Requirements approval, 2026-12-20T05:15:34Z
**Student said:** "approve"
**Done:** Requirements document approved with all checklist items passing
**Decision:** Moving to Execution Plan stage

## Execution Plan approval, 2026-12-20T05:21:46Z
**Student said:** "approve"
**Done:** Execution plan approved - will modify only links.py with four functions
**Decision:** Moving to Code Generation Plan stage

## Code Generation Plan approval, 2026-12-20T05:22:38Z
**Student said:** "approve"
**Done:** Code generation plan approved with 10 steps, all safety requirements verified
**Decision:** Starting implementation

## Code and Test Run completion, 2026-12-20T05:39:22Z
**Student said:** "finish"
**Done:** All four functions implemented and tested successfully. Module 5 tests: 9 passed. All tests: 59 passed. Approvals work correctly.
**Decision:** Writing Finish entry and preparing for commit

## Finish, 2026-12-20T05:39:35Z

### What was built
Implemented four security functions in `links.py`:

1. **`sign(payload, key)`** - Creates HMAC-SHA256 signature using Python's hmac module, returns 64-character lowercase hex string
2. **`make_token(claim_id, decision, expires_at, key)`** - Assembles complete token with signature: `claim_id.decision.expires_at.signature`
3. **`check_token(token, key, now)`** - Validates token structure, checks signature using `hmac.compare_digest()` for constant-time comparison, verifies expiry
4. **`record_decision(conn, claim_id, new_status)`** - Records manager decision using one atomic guarded UPDATE with WHERE clause checking `status = 'manager_review'`

### How it works
Approval links carry an HMAC-SHA256 signature that proves they came from the system holding the secret key. Changing any character breaks the signature. The `check_token()` function validates format, recomputes the signature, and compares using `hmac.compare_digest()` to prevent timing attacks (where an attacker measures comparison time to guess the signature byte-by-byte).

The "first click wins" guarantee comes from the guarded UPDATE: `WHERE claim_id = ? AND status = 'manager_review'`. Only one click will find that status because the first changes it. The row count (1 or 0) tells which click won. This is atomic - no race condition even if two clicks arrive simultaneously.

### Security enforcements
- **No timing attacks:** Signatures compared with `hmac.compare_digest()`, never `==`
- **No transaction conflicts:** `record_decision()` doesn't commit; caller manages transaction boundaries
- **No race conditions:** One UPDATE with guard in WHERE clause, not read-then-write

### Test results
- Module 5: 9/9 tests passed
- All modules: 59/59 tests passed
- Approval workflow tested: EXP-0037 approved successfully, second click correctly refused
- Code quality: 9/9 checks passed

### What could be added (not built)
Consider adding a command to revoke approval links before expiry if a claim needs to be withdrawn.

## Commit, 2026-12-20T05:41:17Z
**Student said:** "take on you own"
**Done:** Committed with message "Module 5: Implement signed approval links with first-click-wins"
**Decision:** Module 5 complete
