# Module 3a: Requirements Verification Questions

## 1. What should the tool return when an employee has no claims?
- A. An error message
- B. An empty JSON list `[]`
- C. A message saying "No claims found"
- D. Other (please describe)

**Recommended:** B  
**Reason:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list, and this is the simplest pattern for the model to handle.

[Answer]: B

---

## 2. Should the tool validate that the asker_id exists in employees.csv?
- A. Yes, only return claims if the employee exists in employees.csv
- B. No, just filter expense_claims.csv by employee_id matching the asker
- C. Yes, and log a warning if the employee doesn't exist
- D. Other (please describe)

**Recommended:** B  
**Reason:** The test expects E999 (not in employees.csv) to get an empty list. The tool should simply filter claims; employee validation is not its job.

[Answer]: A

---

## 3. What sort order should "newest first" use?
- A. Sort by `expense_date` descending
- B. Sort by `submitted_on` descending
- C. Sort by `expense_date` descending, then `submitted_on` descending as a tiebreaker
- D. Other (please describe)

**Recommended:** B  
**Reason:** "Newest" in a claims context usually means most recently submitted. The test for E012 expects EXP-0031 (submitted 2026-12-02) before EXP-0027 (submitted 2026-11-21), confirming it's by submission date.

[Answer]: B

---

## 4. Should the amount field be returned as a number or a string?
- A. Number (integer or float)
- B. String, exactly as it appears in the CSV
- C. String with "Rs" prefix (e.g., "Rs 4200")
- D. Other (please describe)

**Recommended:** A  
**Reason:** The description says "amounts in rupees," implying a numeric value. JSON parsers expect numbers for arithmetic. The CSV has integers, so return them as numbers.

[Answer]: A

---

## 5. What error message should appear when asker_id is missing from _meta?
- A. "asker_id is required"
- B. "No asker provided"
- C. "Cannot retrieve claims: asker not identified"
- D. Other (please describe)

**Recommended:** C  
**Reason:** The test checks that "asker" appears in the message (lowercase). Option C is clear, professional, and explains why the operation failed.

[Answer]: C

---

## Assumptions

1. **CSV location:** The expense_claims.csv file is at `data/expense_claims.csv` relative to the project root.

2. **CSV structure:** The CSV has the exact columns shown in the sample: `claim_id,employee_id,expense_date,vendor,category,amount,status,decided_by,submitted_on`.

3. **Field inclusion:** All CSV fields are returned in the JSON, with the same names.

4. **Date format:** Dates in the CSV are already in YYYY-MM-DD format and are returned as-is (strings).

5. **Empty decided_by:** When `decided_by` is empty (pending claims), it comes through as an empty string in JSON.

6. **Character encoding:** The CSV is UTF-8 encoded (the tool will use `ensure_ascii=False` when serializing JSON, following the pattern in `search_handbook`).
