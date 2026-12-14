# Requirements: Module 5 - Signed Links and First Click Wins

## Goal

The manager decides claims by opening an Approve or Reject link and pressing Confirm. Each link carries a cryptographic signature that prevents forgery, and only the first decision is recorded even if the manager clicks multiple times.

## Functional Requirements

### FR1: Generate a signed token
`sign()` creates an HMAC-SHA256 signature of the payload using the secret key, returned as 64 lowercase hexadecimal characters. `make_token()` builds a token in the form `claim_id.decision.expiry.signature`, where the signature signs the first three parts joined by dots.

**Test:** The locked test `test_the_signature_is_hmac_sha256_in_hex()` checks that `sign("EXP-0035.approve.1800172800", KEY)` produces the expected signature, different keys produce different signatures, and the output is 64 hex characters.

### FR2: Validate token form and signature
`check_token()` validates a token by checking its form first (claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters), then verifying the signature using `hmac.compare_digest()`, then checking expiry. Return `("ok", claim_id, decision)` for valid tokens, `("invalid", "", "")` for malformed or forged tokens, or `("expired", claim_id, decision)` when now >= expiry.

**Test:** The locked tests `test_a_good_link_works()`, `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, `test_a_badly_formed_token_is_refused()`, and `test_an_expired_link_is_refused()` verify all validation paths.

### FR3: Record the first decision only
`record_decision()` uses a single UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'` to change the status to the new status ("approved" or "rejected") and set `decided_by` to "manager". The row count tells whether this was the first click: 1 means success, 0 means another decision was already recorded. The function returns True for first click, False otherwise, and does not commit.

**Test:** The locked tests `test_the_first_click_records_the_decision()`, `test_a_second_click_changes_nothing()`, and `test_a_claim_that_is_not_waiting_is_never_changed()` verify the guarded UPDATE behavior and row count logic.

## Guardrails

### G1: Signatures prevent forgery
Every token includes an HMAC-SHA256 signature made with the secret key. Changing any character in the claim ID, decision, expiry, or signature itself makes the token invalid. The key stays in `data/approval.key` and is never printed, logged, or committed.

**Enforcement:** `check_token()` recomputes the signature and compares it with `hmac.compare_digest()`, which takes constant time regardless of how many characters match, preventing timing attacks that could reveal parts of a valid signature.

### G2: Race-safe "first click wins"
When two clicks arrive at the same moment (one Approve, one Reject, or the same button twice), only the first one changes the database. No click can read a "waiting" status and then write after another click has already decided.

**Enforcement:** `record_decision()` uses one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. SQLite locks the row during the UPDATE, so the second concurrent click sees zero rows matching and returns False. No separate SELECT-then-UPDATE is used.

### G3: Only valid, unexpired tokens work
A token at or after its expiry timestamp is refused with "expired". A token with the wrong form (bad claim ID pattern, wrong decision word, non-numeric expiry, wrong signature length) or a signature that doesn't match is refused with "invalid".

**Enforcement:** `check_token()` validates form first (cheapest check), then signature (using the cryptographic comparison), then expiry (comparing `now >= expiry`). Invalid wins over expired: a malformed token returns "invalid" even if it claims to be expired.

## Testing

- **Unit tests:** `uv run pytest tests/test_module5.py` runs the locked tests for all four functions.
- **Integration test:** `uv run approvals.py list` shows waiting claims with their links, and `uv run approvals.py decide "<link>"` records a decision and prints the outcome.
- **Quality check:** `uv run check.py` validates code style and correctness.
- **Earlier tests:** `uv run pytest` confirms all earlier modules still work.
