# Module 5: Requirements

## Goal
Implement four functions in `links.py` that create and validate cryptographically signed approval links, and record manager decisions with "first click wins" enforcement. This ensures that approval links cannot be forged or altered, and that duplicate clicks never change a recorded decision.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string using the secret key.

**What it does:** Takes a string payload (like "EXP-0035.approve.1795755245") and a 32-byte secret key, and produces a 64-character lowercase hexadecimal string representing the HMAC-SHA256 hash.

**Why:** This cryptographic signature proves the token was created by the system that holds the secret key. Changing even one character in the payload produces a completely different signature.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies that the same inputs always produce the same 64-character hex output, different inputs or keys produce different outputs, and all characters are hexadecimal (0-9, a-f).

### FR2: Token Assembly
`make_token(claim_id, decision, expires_at, key)` assembles a complete token in the format: `claim_id.decision.expires_at.signature`

**What it does:** Joins the claim ID, decision, and expiry timestamp with dots, signs that string, and appends the signature as the fourth part.

**Why:** This creates the complete token that gets embedded in approval links. The signature covers the first three parts, so changing any of them breaks the signature.

**Test:** `test_a_good_link_works` verifies the token has four dot-separated parts starting with the correct claim ID and decision.

### FR3: Token Validation
`check_token(token, key, now)` validates a token's structure, signature, and expiry time.

**What it does:** 
- Checks the token has exactly four dot-separated parts
- Validates claim_id matches pattern EXP-{digits}
- Validates decision is "approve" or "reject"
- Validates expires_at is 1-12 digits
- Validates signature is exactly 64 hex characters
- Recomputes the signature from the first three parts and compares using `hmac.compare_digest`
- Checks if the token has expired (now >= expires_at)

**Why:** Each validation step prevents a different attack. Format checks catch malformed tokens quickly. Signature comparison with `hmac.compare_digest` prevents timing attacks (where an attacker measures how long comparison takes to guess the signature byte by byte). Expiry checks ensure old links can't be used forever.

**Test:** 
- `test_a_changed_letter_is_refused` verifies changing any part makes the token invalid
- `test_a_link_signed_with_another_key_is_refused` verifies wrong-key signatures are rejected
- `test_a_badly_formed_token_is_refused` verifies malformed tokens are rejected
- `test_an_expired_link_is_refused` verifies tokens at or after expiry are rejected

### FR4: First-Click-Wins Decision Recording
`record_decision(conn, claim_id, new_status)` records a manager decision only if the claim is still waiting, using one atomic database operation.

**What it does:** Executes a single UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. Returns True if exactly one row was updated (this click was first), False if zero rows were updated (someone already decided).

**Why:** The WHERE clause with `status = 'manager_review'` is the guard: it only matches if the claim is still waiting. If two clicks arrive simultaneously, only one UPDATE will find `status = 'manager_review'` because the other will execute after the first has changed it. The row count tells us which click won. This is safer than reading the status first (read-then-write), where both clicks could read "manager_review" before either writes.

**Test:**
- `test_the_first_click_records_the_decision` verifies the first click changes the status and returns True
- `test_a_second_click_changes_nothing` verifies a second click (even with a different decision) returns False and leaves the status unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed` verifies claims in other statuses are never changed

## Guardrails

### GR1: Constant-Time Signature Comparison
**What must never happen:** Using `==` to compare signatures.

**Why it matters:** Python's `==` operator returns False as soon as it finds a mismatching character. An attacker could send thousands of tokens with different signatures and measure how long each comparison takes. If a comparison takes slightly longer, it means more characters matched before the mismatch, revealing information about the real signature. Eventually, the attacker could reconstruct the entire signature one character at a time.

**How code enforces it:** Use `hmac.compare_digest()`, which always takes the same amount of time regardless of where the difference is. This prevents timing attacks.

**Test:** Code review confirms `hmac.compare_digest` is used, never `==`.

### GR2: Transaction Boundaries
**What must never happen:** `record_decision()` calling `conn.commit()`.

**Why it matters:** `approvals.py` calls `record_decision()` inside a transaction that also updates the `approval_requests` table. If `record_decision()` committed, it would make the claims change permanent before the approval_requests update succeeds, leaving inconsistent data if that second update fails. The caller needs to control when the entire unit of work commits or rolls back together.

**How code enforces it:** `record_decision()` only executes the UPDATE; it doesn't call commit(). The caller manages BEGIN/COMMIT/ROLLBACK.

**Test:** Code review confirms no commit() call, and `test_the_first_click_records_the_decision` works correctly with the test's in-memory database (which would fail if the function tried to commit a transaction the test didn't start).

### GR3: Atomic First-Click-Wins
**What must never happen:** Reading the status in one statement and writing in another.

**Why it matters:** If two clicks arrive at the same moment and the code reads status first, both could read "manager_review" before either writes. Then both would proceed to write, and the second would overwrite the first, allowing two different decisions. Or if the code locks the row during the read, both clicks would wait in line, defeating the purpose of "first click wins" because even the second click would eventually execute.

**How code enforces it:** One UPDATE statement with the guard in the WHERE clause. SQLite handles the atomicity: only one UPDATE will find `status = 'manager_review'`.

**Test:** `test_a_second_click_changes_nothing` verifies the second click returns False and doesn't change the status.
