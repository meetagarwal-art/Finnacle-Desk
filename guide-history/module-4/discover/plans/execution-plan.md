# Module 4: Execution plan

## Files to change

### claim_rules.py (modify)
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation:
1. Build a set of (normalized_vendor, expense_date) pairs from earlier_claims for O(1) duplicate lookup
2. Run the three checks in order: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate)
3. Determine the decision and decided_by based on which checks passed
4. Return the result dict with decision, decided_by, and checks list

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module4.py` — the 11 locked tests covering all three rules
2. **Full regression:** `uv run pytest` — ensure earlier modules' tests still pass
3. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — should give "Approved automatically (AUTO-001)"
4. **Code quality:** `uv run check.py` — lint and style checks

## What will NOT be done

- No changes to `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, or `handler.py` (all given and working)
- No changes to `tests/test_module4.py` (locked)
- No new features beyond the three rules (FIN-001, FIN-003, FIN-008)
- No additional business logic or guardrails (AUTO-001 guardrails are already in claim_decision.py)
- No database schema changes
- No new API endpoints or UI changes

## Unit of work

This is one complete unit: implement `decide_claim()` with the three business rules, then verify with tests and the integration check.
