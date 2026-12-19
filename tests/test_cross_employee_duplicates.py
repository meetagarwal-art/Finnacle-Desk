"""Test cross-employee duplicate detection (security fix for Module 4).

This test verifies that FIN-008 catches duplicates system-wide, not just per employee.
Updated: Duplicates now require matching vendor, date, AND amount.
"""

from datetime import date

from claim_rules import decide_claim

RULES = {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
TODAY = date(2026, 12, 9)


def test_duplicate_from_different_employee_same_amount_is_refused():
    """Two different employees claiming the same receipt (vendor, date, amount) should be refused."""
    # Employee E012 claims Cafe Aroma on 2026-12-07 for ₹1200
    all_claims = [
        {
            "claim_id": "EXP-0001",
            "employee_id": "E012",
            "vendor": "Cafe Aroma",
            "expense_date": "2026-12-07",
            "amount": 1200,
            "status": "approved",
        }
    ]

    # Now employee E015 tries to claim the same receipt (same vendor, date, amount)
    employee_e015_claim = {
        "employee_id": "E015",
        "grade": "2",
        "vendor": "CAFE AROMA",  # Different case
        "expense_date": "2026-12-07",
        "amount": 1200,  # Same amount
    }

    result = decide_claim(employee_e015_claim, RULES, all_claims, TODAY)

    # Should be refused as duplicate
    assert result["decision"] == "refused"
    assert result["decided_by"] == "FIN-008"

    # Check that the duplicate check failed
    duplicate_check = next(
        c for c in result["checks"] if c["rule_id"] == "FIN-008")
    assert not duplicate_check["passed"]
    assert "Duplicate" in duplicate_check["checked"]


def test_same_vendor_date_different_amount_not_duplicate():
    """Same vendor and date but different amount = NOT a duplicate (different bills)."""
    # Employee E012 claims Cafe Aroma on 2026-12-07 for ₹1200
    all_claims = [
        {
            "claim_id": "EXP-0001",
            "employee_id": "E012",
            "vendor": "Cafe Aroma",
            "expense_date": "2026-12-07",
            "amount": 1200,
            "status": "approved",
        }
    ]

    # Employee E015 claims same vendor and date but DIFFERENT amount
    employee_e015_claim = {
        "employee_id": "E015",
        "grade": "2",
        "vendor": "Cafe Aroma",
        "expense_date": "2026-12-07",
        "amount": 1840,  # Different amount = different bill
    }

    result = decide_claim(employee_e015_claim, RULES, all_claims, TODAY)

    # Should be approved (all rules pass, NOT a duplicate)
    assert result["decision"] == "approved"
    assert result["decided_by"] == "AUTO-001"

    # Check that the duplicate check passed
    duplicate_check = next(
        c for c in result["checks"] if c["rule_id"] == "FIN-008")
    assert duplicate_check["passed"]


def test_same_vendor_different_date_different_employees_not_duplicate():
    """Same vendor, different dates, different employees = not a duplicate."""
    all_claims = [
        {
            "claim_id": "EXP-0001",
            "employee_id": "E012",
            "vendor": "Cafe Aroma",
            "expense_date": "2026-12-01",
            "amount": 1200,
            "status": "approved",
        }
    ]

    # E015 claims the same vendor but different date
    employee_e015_claim = {
        "employee_id": "E015",
        "grade": "2",
        "vendor": "Cafe Aroma",
        "expense_date": "2026-12-07",
        "amount": 1500,
    }

    result = decide_claim(employee_e015_claim, RULES, all_claims, TODAY)

    # Should be approved (all rules pass)
    assert result["decision"] == "approved"
    assert result["decided_by"] == "AUTO-001"
