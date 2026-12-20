# Module 5: Execution Plan

## Files to Change

### `links.py` (modify)
Fill in the four empty functions:

1. **`sign(payload, key)`**
   - Import `hmac` and `hashlib` modules at the top of the file
   - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
   - Return the digest as lowercase hex with `.hexdigest()`

2. **`make_token(claim_id, decision, expires_at, key)`**
   - Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` on that payload
   - Return the payload with the signature appended: `f"{payload}.{signature}"`

3. **`check_token(token, key, now)`**
   - Split the token on dots; check for exactly 4 parts
   - Validate each part's format using regex or string methods:
     - claim_id matches `EXP-\d+` 
     - decision is "approve" or "reject"
     - expires_at is 1-12 digits
     - signature is exactly 64 hex characters (all in `0123456789abcdef`)
   - If format validation fails, return `("invalid", "", "")`
   - Recompute the signature by calling `sign()` on the first three parts
   - Compare signatures using `hmac.compare_digest()`
   - If signatures don't match, return `("invalid", "", "")`
   - Check expiry: if `now >= int(expires_at)`, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`**
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Use parameters: `(new_status, claim_id)`
   - Get the row count from the cursor
   - Return `True` if row count is 1, `False` if row count is 0
   - Don't call `commit()`

## Tests to Write

No new tests needed. The module uses `tests/test_module5.py` (locked) and earlier modules' tests.

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** - all 9 tests in the module must pass
2. **`uv run pytest`** - all tests from earlier modules must still pass
3. **`uv run approvals.py list`** - should show at least one waiting claim with links
4. **`uv run approvals.py decide "<approve link>"`** - should record the decision
5. **`uv run check.py`** - all formatting and import checks must pass

## What We Will Not Do

- Change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given files)
- Add any web routes or UI changes
- Modify how the secret key is stored or loaded (handled by `approvals.py`)
- Add logging or error messages beyond what's required
- Create any new database tables or columns
- Add validation beyond what the tests require

## Order of Work

1. Add imports (`hmac`, `hashlib`) to `links.py`
2. Implement `sign()` - simplest function, foundation for the others
3. Implement `make_token()` - uses `sign()`, second simplest
4. Implement `check_token()` - most complex, validates everything
5. Implement `record_decision()` - database operation, independent of the others
6. Run all tests and verify success criteria
