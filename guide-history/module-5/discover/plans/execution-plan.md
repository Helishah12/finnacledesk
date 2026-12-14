# Execution Plan: Module 5

## Files to Change

### links.py
Fill in four empty functions:

1. **sign(payload: str, key: bytes) -> str**
   - Import `hmac` and `hashlib` at the top of the file
   - Encode the payload as UTF-8
   - Create HMAC-SHA256 digest using the key
   - Return the digest as 64 lowercase hexadecimal characters

2. **make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str**
   - Build the unsigned part: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` on this payload
   - Return the full token: `f"{payload}.{signature}"`

3. **check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]**
   - Split the token on dots; expect exactly 4 parts
   - Validate claim_id matches `EXP-\d+` using regex
   - Validate decision is "approve" or "reject"
   - Validate expires_at is all digits
   - Validate signature is exactly 64 hex characters
   - If any validation fails, return `("invalid", "", "")`
   - Recompute the signature of the first three parts
   - Compare using `hmac.compare_digest()` (constant time)
   - If signatures don't match, return `("invalid", "", "")`
   - Check if `now >= expires_at`; if so, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool**
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Check the cursor's `rowcount` property
   - Return `True` if rowcount is 1 (first click), `False` if 0 (already decided)
   - Do not commit

## Tests to Run

After implementing:
1. `uv run pytest tests/test_module5.py` - must pass all locked tests
2. `uv run pytest` - must pass all tests from earlier modules
3. `uv run approvals.py list` - must show Sneha's RC-10 with Approve/Reject links
4. `uv run approvals.py decide "<approve link>"` - must print "Decision recorded: approved"
5. Same command again - must print "Decision already recorded"
6. `uv run check.py` - must pass every line

## What We Will Not Do

- Not changing any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Not creating additional test files (the locked tests are sufficient)
- Not adding logging or printing inside the four functions
- Not validating timestamp ranges beyond checking expiry >= now
- Not committing inside `record_decision()` (the caller manages transactions)
