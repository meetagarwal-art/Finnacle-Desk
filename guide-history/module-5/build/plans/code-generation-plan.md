# Module 5: Code Generation Plan

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Create HMAC object: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexdigest: `.hexdigest()`
- [x] Verify the function returns lowercase hex (Python's hexdigest() is lowercase by default)

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build payload string: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Generate signature: `signature = sign(payload, key)`
- [x] Return complete token: `return f"{payload}.{signature}"`

## Step 4: Implement check_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Split token into parts: `parts = token.split(".")`
- [x] Check for exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Unpack parts: `claim_id, decision, expires_at_str, provided_sig = parts`
- [x] Validate claim_id format (EXP- followed by digits) using regex or string methods
- [x] Validate decision is "approve" or "reject"
- [x] Validate expires_at_str is 1-12 digits
- [x] Validate provided_sig is exactly 64 characters and all hex (0-9a-f)
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Recompute signature: `expected_sig = sign(f"{claim_id}.{decision}.{expires_at_str}", key)`
- [x] Compare using `hmac.compare_digest(provided_sig, expected_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Convert expires_at to int and check expiry: `if now >= int(expires_at_str):`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 5: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Execute UPDATE with WHERE guard: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get row count: `row_count = cursor.rowcount`
- [x] Return `True` if `row_count == 1`, else `False`
- [x] Verify no commit() call is present

## Step 6: Run Module 5 tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] If any test fails, debug and fix before proceeding

## Step 7: Run all tests
- [x] Run `uv run pytest` to verify earlier modules still pass
- [x] If any test fails, investigate and fix

## Step 8: Test with approvals.py commands
- [x] Run `uv run approvals.py list` to see waiting claims
- [x] If no claims are waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"

## Step 9: Run check.py
- [x] Run `uv run check.py` and verify all checks pass
- [x] If any check fails, fix the issue

## Step 10: Document test results
- [x] Collect all test outputs for the stop message
- [x] Prepare checklist verification with actual output quotes
