# Code Generation Plan: Module 5

## Step 1: Add imports
- [x] Add `import hmac` at the top of links.py
- [x] Add `import hashlib` at the top of links.py
- [x] Add `import re` at the top of links.py for pattern matching

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string to UTF-8 bytes: `payload.encode("utf-8")`
- [x] Create HMAC digest: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the hexadecimal digest: `.hexdigest()` returns lowercase hex
- [x] Return the 64-character hex string

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`

## Step 4: Implement check_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Handle empty/whitespace tokens: return `("invalid", "", "")` if token is empty after strip
- [x] Split token on dots: `parts = token.split(".")`
- [x] Check exactly 4 parts: if not, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expires_str, signature = parts`
- [x] Validate claim_id matches `^EXP-\d+$` using `re.match()`
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expires_str is all digits using `.isdigit()`
- [x] Validate signature is exactly 64 characters and all hex: check length and `all(c in "0123456789abcdef" for c in signature)`
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Convert expires_str to int: `expires_at = int(expires_str)`
- [x] Rebuild payload from first three parts: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected_sig)`
- [x] If not equal, return `("invalid", "", "")`
- [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 5: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Execute UPDATE with WHERE clause: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Check the rowcount: `changed = cursor.rowcount`
- [x] Return `changed == 1` (True if one row changed, False if zero)

## Step 6: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all earlier tests still pass
- [x] Run `uv run check.py` and verify all checks pass
- [x] Run `uv run approvals.py list` and verify it shows a waiting claim with links
- [x] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"
