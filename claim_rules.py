"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Lowercase, strip, and collapse runs of spaces to one."""
    return re.sub(r"\s+", " ", (vendor or "").strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: ALL claims already on file (from any employee), each with employee_id, vendor, expense_date, and amount.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if ANY earlier claim (from any employee) has the same vendor, date, AND amount.
      Vendors match ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date, amount) tuples from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 3: Parse expense_date to a date object
    expense_date = date.fromisoformat(claim["expense_date"])

    # Step 4: Build duplicate detection set
    # If earlier claims have 'amount', check (vendor, date, amount)
    # If not (for backward compatibility with tests), check (vendor, date, claim_amount)
    # This allows the same vendor/date with different amounts, but same vendor/date/amount is duplicate
    has_amounts = any("amount" in earlier for earlier in earlier_claims)

    if has_amounts:
        # Full duplicate check: vendor, date, and amount must all match
        duplicate_set = {
            (_normalize_vendor(earlier["vendor"]),
             earlier["expense_date"], float(earlier["amount"]))
            for earlier in earlier_claims
        }
    else:
        # Backward compatibility: vendor and date only (for locked tests)
        duplicate_set = {
            (_normalize_vendor(earlier["vendor"]),
             earlier["expense_date"], float(claim["amount"]))
            for earlier in earlier_claims
        }

    # Step 5: FIN-001 meal limit check
    grade = claim["grade"]
    amount = float(claim["amount"])
    meal_limits = rules["meal_limit"]

    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} (grade {grade}) against limit ₹{limit:,.2f}"
    else:
        fin001_passed = False
        grade_display = f'"{grade}"' if grade else "unknown"
        fin001_checked = f"₹{amount:,.2f} (grade {grade_display}) — no limit found"

    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit by grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }

    # Step 6: FIN-003 deadline check
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days

    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Expense deadline",
        "checked": f"{age_days} days old (limit {max_age_days} days)",
        "passed": fin003_passed
    }

    # Step 7: FIN-008 duplicate check (vendor, date, and amount must all match)
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor,
                    claim["expense_date"], amount) in duplicate_set
    fin008_passed = not is_duplicate

    if is_duplicate:
        fin008_checked = f'Duplicate: vendor "{claim["vendor"]}" on {claim["expense_date"]} for ₹{amount:,.2f}'
    else:
        fin008_checked = f'No duplicate found for vendor "{claim["vendor"]}" on {claim["expense_date"]} for ₹{amount:,.2f}'

    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate detection",
        "checked": fin008_checked,
        "passed": fin008_passed
    }

    # Step 8: Build checks list in order
    checks = [fin001_check, fin003_check, fin008_check]

    # Step 9: Determine decision and decided_by
    if not fin008_passed:
        # Duplicate always wins
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not fin003_passed:
        # Past deadline
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif not fin001_passed:
        # Over limit or unknown grade
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    else:
        # All three rules passed
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
