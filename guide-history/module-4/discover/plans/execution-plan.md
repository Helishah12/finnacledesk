# Execution plan: Module 4 - Claim Decision Logic

## Files to Change

### 1. `claim_rules.py`
Replace the `NotImplementedError` stub in `decide_claim()` with the implementation of three financial rules: FIN-001 meal limit check, FIN-003 deadline check, and FIN-008 duplicate detection. This is the only file that changes in Module 4.

**Changes:**
- Build a normalized duplicate set from `earlier_claims` at the start
- Implement FIN-001: check claim amount against grade's meal limit
- Implement FIN-003: calculate claim age and check against 30-day deadline
- Implement FIN-008: check if (normalized vendor, date) exists in duplicate set
- Apply decision logic: duplicates refused by FIN-008, late claims refused by FIN-003, over-limit or unknown grade to manager review, all passing approved by AUTO-001
- Return dictionary with decision, decided_by, and checks array

**Lines of code:** Approximately 60-80 lines including checks formatting.

## Tests to Run

### 1. Unit tests for `decide_claim()`
Run `uv run pytest tests/test_module4.py` to verify all 12 locked tests pass:
- Approval when all three rules pass
- Exactly at limit passes, one rupee over goes to manager
- Limit depends on grade
- Unknown grade goes to manager
- 30 days old passes, 31 days old refused
- Duplicate detection with vendor normalization
- Duplicate wins over deadline when both fail
- Each check records what was compared

### 2. All existing tests
Run `uv run pytest` to ensure no regression in earlier modules.

### 3. Integration test through the receipt flow
Run `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` to verify the full flow from receipt reading through claim decision shows "Approved automatically (AUTO-001)".

### 4. Code quality
Run `uv run check.py` to verify the code passes all style and format checks.

## What We Will NOT Do

- **Not changing test files:** `tests/test_module4.py` is locked and must not be modified. Any additional tests go in a new file.
- **Not changing given files:** `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, and `handler.py` are given and work correctly.
- **Not adding external dependencies:** The function uses only Python's standard library (`datetime.date` for date arithmetic and `datetime.date.fromisoformat()` for parsing).
- **Not adding configuration:** The rules come through the `rules` parameter; no config files or environment variables are read.
- **Not adding logging or side effects:** The function is pure and returns its result without printing, logging, or modifying global state.

## Work Breakdown

This module has one unit of work: implementing `decide_claim()` in `claim_rules.py`. The implementation is straightforward because the requirements, tests, and docstring provide a complete specification.

**Estimated complexity:** Medium. The logic is not complex (three sequential checks and a decision tree), but attention to detail matters for vendor normalization, date arithmetic, and formatting the checks with rupee symbols.
