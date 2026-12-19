# Module 4: Requirements

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or sent to a manager, using three business rules checked in pure Python code with no AI involvement.

## Functional Requirements

### FR1: FIN-001 Meal limit by grade
The function checks the claim amount against the meal limit for the employee's grade from the rule card. A claim at or under the limit passes; one rupee over fails. If the grade is empty or not found in the rule card's meal_limit dictionary, the check fails (we can't approve what we can't verify).

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: FIN-003 Deadline (30 days)
The function compares the expense date to today's date. An expense at most `max_age_days` old passes (30 days passes, 31 days fails). Dates must be compared as `datetime.date` objects, never as strings, to handle month boundaries correctly.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: FIN-008 Duplicate detection
The function checks if an earlier claim from the same employee has the same vendor and expense date. Vendors are normalized: lowercase, leading and trailing spaces trimmed, runs of internal spaces collapsed to one. The function builds a set of (normalized_vendor, date) pairs once from `earlier_claims`, so each duplicate check is a single O(1) lookup regardless of how many earlier claims exist.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Decision logic and priority
The three rules run in order: FIN-001, FIN-003, FIN-008. The function returns:
- `{"decision": "refused", "decided_by": "FIN-008"}` if the claim is a duplicate
- `{"decision": "refused", "decided_by": "FIN-003"}` if past the deadline (and not a duplicate)
- `{"decision": "approved", "decided_by": "AUTO-001"}` only if all three rules pass
- `{"decision": "manager_review", "decided_by": ""}` for anything not clearly fine: over the meal limit, unknown grade, or any other ambiguous case

If both FIN-003 and FIN-008 fail, FIN-008 wins (duplicates are always refused with FIN-008).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`

### FR5: Check trail
Every decision includes a "checks" list with one entry per rule, in order: FIN-001, FIN-003, FIN-008. Each check records:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: human-readable rule name
- `checked`: a string describing what was compared (e.g., "₹2600 (grade 3) against limit ₹2500")
- `passed`: boolean

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

### G1: Pure function (no side effects)
`decide_claim()` must be pure: no AI call, no file read, no database query, no system clock. Everything it needs arrives as arguments. This makes the function easy to test, easy to reason about, and impossible to fool with prompt injection or manipulated external state.

**Enforcement:** The function signature requires all inputs as parameters. The tests run without any keys, files, or database connection.

### G2: Conservative approval
Approval requires certainty. Anything not clearly passing all three rules goes to `manager_review`, never to `approved`. An unknown grade, a missing limit, or any ambiguity defaults to human review. This prevents the system from accidentally approving claims it doesn't fully understand.

**Enforcement:** The decision logic explicitly checks for the grade in the meal_limit dict; if absent, the function sets decision to "manager_review". Only when all three checks pass does the function return "approved".

### G3: Duplicate refusal is final
When FIN-008 fails (duplicate found), the claim is refused with decided_by "FIN-008", even if other rules also fail. Duplicates are never sent to review; they are always refused immediately. This prevents an employee from resubmitting the same claim multiple times.

**Enforcement:** The decision logic checks for duplicates last but gives FIN-008 priority in the returned decided_by when multiple rules fail.

## How Each Requirement Will Be Tested

- **Unit tests:** `tests/test_module4.py` has 11 locked tests covering all three rules, edge cases (exactly at limit, 30 vs 31 days, duplicate detection with vendor normalization), decision priority, and the check trail structure.
- **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` should return "Approved automatically (AUTO-001)", confirming the function integrates correctly with the existing flow.
- **Regression:** `uv run pytest` must pass all tests from earlier modules, ensuring this change doesn't break existing functionality.
- **Code quality:** `uv run check.py` ensures the code follows the project's standards.
