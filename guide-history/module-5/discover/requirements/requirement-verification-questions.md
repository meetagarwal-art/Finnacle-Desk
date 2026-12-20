# Module 5: Requirements Verification Questions

## Question 1: Token expiry boundary
When checking if a token has expired, should a token whose expiry time exactly equals the current time be considered expired or still valid?

**Options:**
- A. Expired (at or after means >= comparison)
- B. Still valid (only after means > comparison)
- C. Either is acceptable as long as it's consistent
- D. Other (please describe)

**Recommended:** A
**Why:** The test `test_an_expired_link_is_refused` checks both `NOW - 1` (clearly expired) and `NOW` (boundary case), expecting both to return "expired". The docstring says "now is at or after the expiry", which means `>=`.

[Answer]:A

---

## Question 2: Invalid token parts validation
For the claim_id part of the token, should we validate that it matches the exact pattern EXP-{digits}, or just check that the token has four dot-separated parts?

**Options:**
- A. Validate the exact pattern EXP-{digits} with a regex
- B. Just check for four parts separated by dots
- C. Check the pattern exists in `check_token` docstring ("claim IDs look like EXP-0035")
- D. Other (please describe)

**Recommended:** C
**Why:** The docstring for `check_token` explicitly states "wrong form: claim IDs look like EXP-0035", so we should validate the pattern. This prevents tokens with malformed claim IDs from passing validation.

[Answer]:C

---

## Question 3: Decision validation
Should we validate that the decision part is exactly "approve" or "reject", or accept any string?

**Options:**
- A. Validate exactly "approve" or "reject" (case-sensitive)
- B. Accept any string
- C. Accept approve/reject case-insensitively
- D. Other (please describe)

**Recommended:** A
**Why:** The docstring says "the decision is approve or reject" in the validation section, and the token pattern in the tests only uses these two exact lowercase strings.

[Answer]:A

---

## Question 4: Signature validation format
For the signature part, should we validate it's exactly 64 hexadecimal characters before comparing, or just compare whatever is provided?

**Options:**
- A. Validate 64 hex characters first, then compare with hmac.compare_digest
- B. Just compare with hmac.compare_digest without validating format
- C. Validate length only (64 characters)
- D. Other (please describe)

**Recommended:** A
**Why:** The docstring states "the signature is 64 hex characters" as part of form validation. The test `test_the_signature_is_hmac_sha256_in_hex` confirms all characters should be in "0123456789abcdef". Validating the format prevents timing attacks through malformed input.

[Answer]:A

---

## Question 5: Expiry timestamp validation
For the expiry part, should we validate it's a reasonable timestamp (e.g., 10 digits for dates around 2001-2286), or accept any number of digits?

**Options:**
- A. Accept 1-12 digits as the test pattern shows
- B. Accept any positive integer
- C. Validate a specific range (e.g., 10 digits)
- D. Other (please describe)

**Recommended:** A
**Why:** The TOKEN_PATTERN in `approvals.py` uses `\d{1,12}`, accepting 1 to 12 digits. This is reasonable (1-12 digits covers 1970 to year 5138), and we should match what the system expects.

[Answer]:C

---

## Question 6: Database transaction in record_decision
Since `record_decision()` doesn't commit and `approvals.py` manages the transaction, should we assume the connection is already in a transaction, or is that the caller's responsibility?

**Options:**
- A. Assume caller has started a transaction (we just execute UPDATE)
- B. Start a savepoint for safety
- C. Check if a transaction is active
- D. Other (please describe)

**Recommended:** A
**Why:** The docstring clearly states "Don't commit: approvals.py runs this inside its own transaction." Looking at `approvals.py`'s `decide()` function, it explicitly runs `BEGIN IMMEDIATE` before calling `record_decision()`, then commits or rolls back. We should trust that contract.

[Answer]:A


---

## Assumptions

1. **Encoding:** The payload for HMAC signing should be UTF-8 encoded (Python's standard for string-to-bytes conversion).

2. **Return values:** For `check_token()`, when returning "invalid", both claim_id and decision should be empty strings as specified.

3. **Case sensitivity:** All string comparisons (decision, claim_id pattern) are case-sensitive since Python is case-sensitive and no case conversion is mentioned.

4. **Thread safety:** Since SQLite connections aren't thread-safe by default and the system uses one transaction per decision, we don't need additional locking beyond the guarded UPDATE.

5. **Error handling:** If the database UPDATE fails for reasons other than the WHERE clause (e.g., constraint violation), we let the exception propagate to the caller since `approvals.py` has a try/except that rolls back.
