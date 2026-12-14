# Requirements Verification Questions - Module 5

## Question 1: Token validation order
When checking a token, what order should we validate the components?

A. Check signature first, then form, then expiry (fastest rejection of forged tokens)
B. Check form first, then expiry, then signature (fastest rejection of malformed input)
C. Check form first, then signature, then expiry (signature validation happens on well-formed tokens only)
D. Check expiry first, then form, then signature (reject expired tokens before expensive crypto)
Other (please describe):

**Recommended: B** - Validating the form first (using a simple regex or split check) is cheapest and rejects garbage input before we do any crypto work. Then we check the signature on well-formed input, and finally check expiry.

[Answer]:C - Check the form first, then the signature, and finally the expiry (invalid wins over expired). Sign the first three parts joined by dots ("claim_id.decision.expiry"), and always compare signatures using hmac.compare_digest—never ==. For expiry, a link is NOT valid at the exact moment it expires: at or after the expiry timestamp (now >= expiry), return "expired".

## Question 2: Empty or whitespace-only tokens
How should `check_token()` handle empty strings or whitespace-only input?

A. Return ("invalid", "", "")
B. Raise a ValueError
C. Return ("expired", "", "") 
D. Strip whitespace first, then validate
Other (please describe):

**Recommended: A** - Empty or whitespace is malformed input, so it should return "invalid". The docstring says invalid is for "wrong form", and empty is definitely wrong form.

[Answer]:A - Return ("invalid", "", "") for empty or whitespace-only tokens. Also, for the database update in record_decision(), execute one single UPDATE with WHERE claim_id = ? AND status = 'manager_review' (no separate SELECT/read first), use rowcount to check whether a row was changed, and do not commit inside record_decision() (approvals.py handles the commit).

## Question 3: Claim ID pattern strictness
The docstring says claim IDs "look like EXP-0035". Should we validate that the claim_id in a token matches this exact pattern?

A. Yes, only accept claim IDs matching `EXP-\d+` exactly
B. No, accept any non-empty claim_id (the database will reject invalid ones anyway)
C. Accept EXP-\d+ but also allow other patterns that might be added later
D. Check that it contains at least one letter and one number
Other (please describe):

**Recommended: A** - The docstring explicitly says "claim IDs look like EXP-0035" in the invalid check description, and the test file uses this pattern. Being strict here matches the security goal: a forged token shouldn't work even if someone guesses the form.

[Answer]:A - Yes, only accept claim IDs matching EXP- followed by digits (EXP-\d+).

## Question 4: Expiry timestamp range
Should we validate that the expiry timestamp is within a reasonable range (not negative, not absurdly far in the future)?

A. Yes, reject timestamps before 2000-01-01 or after 2100-01-01
B. Yes, reject negative timestamps only
C. No, accept any integer expiry (the database stores it and checks it)
D. Yes, reject timestamps that are more than 10 years from now
Other (please describe):

**Recommended: C** - The contract says the expiry is "digits" and we compare it to `now`. The database already stores the expiry and `approvals.py` checks that it matches. Adding range validation here would be an extra layer that isn't in the contract.

[Answer]:C - Accept any non-negative digit expiry timestamp and compare it directly against now (at or after expiry is expired). Also, do not add extra test files—the locked tests are enough—and keep the secret key strictly inside data/approval.key (never print, log, or commit it).

## Assumptions

1. **The key is always 32 bytes**: The test file uses `KEY = b"k" * 32`, and `approvals.py` creates a 32-byte key with `secrets.token_bytes(32)`. We'll assume the key is always exactly 32 bytes, though HMAC-SHA256 works with any key length.

2. **Decision is always "approve" or "reject"**: The docstring says these are the only two values, and `approvals.py` only creates these two. We'll validate this strictly.

3. **Token components are separated by exactly three dots**: The form is `claim_id.decision.expiry.signature`, so there must be exactly 3 dots (4 parts).

4. **The signature is always lowercase hex**: The test checks `all(c in "0123456789abcdef" for c in sign("a", KEY))`, and `sign()` docstring says "lower-case hexadecimal". We'll produce lowercase and validate lowercase.

5. **record_decision() sets decided_by to 'manager'**: The docstring says this, and the test checks it. This is hardcoded, not a parameter.

6. **Whitespace in tokens should be stripped**: While the docstring doesn't mention it, `approvals.py` has `token_from_link()` that strips whitespace, suggesting tokens might arrive with whitespace.
