# Module 4: Requirements verification questions

## Question 1: Grade handling
When an employee's grade is empty or not found in the rule card's meal limits, what should happen?

A. Approve the claim (treat as unlimited)  
B. Send to manager review  
C. Refuse the claim with FIN-001  
D. Use a default limit of ₹1500  
**Recommendation: B** — The rules say "anything not clearly fine goes to manager_review", and an unknown grade means we don't know the limit.

[Answer]:B

---

## Question 2: Duplicate check timing
When a duplicate is found (FIN-008 fails) and the claim is also past the deadline (FIN-003 fails), which decided_by should be returned?

A. FIN-008 (duplicate always wins)  
B. FIN-003 (deadline failure takes priority)  
C. Both as a list  
D. The first one that failed in the order checked  
**Recommendation: A** — The test `test_a_duplicate_wins_over_the_deadline()` explicitly checks that FIN-008 is returned when both fail, and the docstring says duplicates are "refused" with FIN-008.

[Answer]:A

---

## Question 3: Expense date format
The claim's expense_date arrives as a string in YYYY-MM-DD format. Should we:

A. Compare dates as strings (since YYYY-MM-DD sorts correctly)  
B. Parse to datetime.date objects before comparing  
C. Convert both to timestamps  
D. Count the number of days as an integer  
**Recommendation: B** — The rules explicitly say "Compare dates as dates (datetime.date), never as text", and the today argument is already a date object.

[Answer]:B

---

## Question 4: Vendor normalization details
"Cafe  Aroma" should match "CAFE AROMA". The normalization should:

A. Only lowercase  
B. Only trim leading/trailing spaces  
C. Lowercase, trim leading/trailing spaces, and collapse multiple spaces to one  
D. Remove all spaces entirely  
**Recommendation: C** — The docstring says "ignoring capitals and extra spaces", and claims_store.py has a normalise_vendor function that does exactly this: lowercase, strip, and collapse internal spaces to one.

[Answer]:C

---

## Question 5: Check order and "checked" field content
Each check should record what was compared. For the meal limit check (FIN-001), the "checked" field should contain:

A. Just the amount: "2500"  
B. Amount and limit: "2500 against limit 2500"  
C. Amount, limit, and grade: "2500 (grade 3) against limit 2500"  
D. Just the boolean result: "True"  
**Recommendation: C** — The test `test_each_check_says_what_was_compared` verifies that check["checked"] is a string describing the comparison. Including the grade makes debugging clearer when a claim goes to review because the grade isn't found.

[Answer]:C

---

## Question 6: When all checks pass
When all three rules pass (meal limit OK, within 30 days, not a duplicate), the return should be:

A. {"decision": "approved", "decided_by": "FIN-001"}  
B. {"decision": "approved", "decided_by": "AUTO-001"}  
C. {"decision": "approved", "decided_by": ""}  
D. {"decision": "manager_review", "decided_by": ""}  
**Recommendation: B** — The test `test_a_claim_that_passes_all_three_rules_is_approved` expects decided_by to be "AUTO-001", which represents the automatic approval process that runs when all three business rules pass.

[Answer]:B

---

## Assumptions
1. The rules dict will always contain "meal_limit" (a dict mapping grade strings to floats) and "max_age_days" (an integer).
2. The claim dict will always contain the five required keys: employee_id, grade, vendor, expense_date, amount.
3. earlier_claims is a list where each dict has at least "vendor" and "expense_date" keys.
4. The today argument is always a datetime.date object.
5. Grade is a string (like "1", "2", "3") or empty string "" when unknown.
6. Amount is a number (int or float).
7. Expense_date is a string in YYYY-MM-DD format.
8. The three checks should appear in the checks list in the order: FIN-001, FIN-003, FIN-008.
