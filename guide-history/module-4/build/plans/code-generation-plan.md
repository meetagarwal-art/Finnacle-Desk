# Module 4: Code generation plan

## Steps

- [x] **Step 1:** Import `datetime` for date parsing (already imported in claim_rules.py)

- [x] **Step 2:** Write a helper function `_normalize_vendor(vendor: str) -> str` that lowercases the vendor, strips leading/trailing spaces, and collapses runs of internal spaces to one

- [x] **Step 3:** Parse the claim's expense_date string to a `datetime.date` object for comparison with today

- [x] **Step 4:** Build the duplicate detection set: iterate through earlier_claims, normalize each vendor, and add (normalized_vendor, expense_date) tuples to a set

- [x] **Step 5:** Implement FIN-001 meal limit check:
  - Look up the grade in rules["meal_limit"]
  - If grade not found or empty, check fails (goes to manager review)
  - Otherwise compare amount <= limit
  - Build the check dict with rule_id="FIN-001", name describing the rule, checked showing "₹amount (grade X) against limit ₹limit", and passed boolean

- [x] **Step 6:** Implement FIN-003 deadline check:
  - Calculate age in days: (today - expense_date).days
  - Compare age <= rules["max_age_days"]
  - Build the check dict with rule_id="FIN-003", name, checked showing the age and limit, and passed boolean

- [x] **Step 7:** Implement FIN-008 duplicate check:
  - Normalize the claim's vendor
  - Look up (normalized_vendor, expense_date) in the duplicate set
  - Build the check dict with rule_id="FIN-008", name, checked describing the lookup, and passed boolean

- [x] **Step 8:** Build the checks list in order: [fin001_check, fin003_check, fin008_check]

- [x] **Step 9:** Determine decision and decided_by:
  - If FIN-008 failed (duplicate), return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
  - Else if FIN-003 failed (past deadline), return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
  - Else if FIN-001 failed (over limit or unknown grade), return {"decision": "manager_review", "decided_by": "", "checks": checks}
  - Else all passed, return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass

- [x] **Step 11:** Run `uv run pytest` to confirm all earlier tests still pass

- [x] **Step 12:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify it returns "Approved automatically (AUTO-001)"

- [x] **Step 13:** Run `uv run check.py` and verify all checks pass
