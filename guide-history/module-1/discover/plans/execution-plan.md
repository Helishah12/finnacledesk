# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Current state:** Function raises `NotImplementedError("Module 1: fill in call_gemini()")`.

**Changes needed:**
- Create an inner function decorated with `@retry` from tenacity for the actual API call
- Inside the retry function: create Gemini client, call `generate_content()`, extract response
- In the outer function: track start time, call the retry function, calculate duration
- Handle the final exception if all retries fail: raise `GeminiAPIError`
- Return dict with `reply`, `usage_metadata`, and `duration`

**Lines affected:** Approximately lines 32-37 (the function body only, keeping the signature and docstring).

**Why this file:** This is the only application code file we need to modify per the requirements.

### 2. No other application files change
The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) remain unchanged per the requirements.

## Tests to Write

**No new test files needed.** The existing `tests/test_module1.py` is locked and comprehensive:
- 7 unit tests covering all requirements
- Uses fake Gemini client (no API key needed)
- One live test (skipped by default) for real API verification

If desired, additional tests could go in `tests/test_module1_extra.py`, but the existing tests are sufficient.

## Tests to Run

### During development:
1. `uv run pytest tests/test_module1.py` - Should pass all 7 tests (live test skipped)
2. `uv run check.py` - All 7 checks should pass
3. `uv run ask.py "What is FinnacleDesk?" --as E012` - Should print reply with real token counts

### Manual verification:
4. Start server with `uv run uvicorn main:app --host 127.0.0.1 --port 8000`
5. Open chat page at http://127.0.0.1:8000/ and send a message
6. Verify reply appears with token counts in the UI

## What We Will NOT Do

**Not adding these features** (they're out of scope for Module 1):
- ❌ Conversation history / multi-turn chat (Module 1 is single message only)
- ❌ Image handling (handler already rejects images)
- ❌ Streaming responses (Module 1 returns complete response only)
- ❌ Custom retry strategies per error type (we retry all exceptions)
- ❌ Token usage warnings or limits (just report the counts)
- ❌ Response validation or sanitization (return Gemini's text as-is)
- ❌ Alternative AI providers (Gemini only)
- ❌ Caching or rate limiting (each call goes straight to Gemini)

## Implementation Approach

**Single unit of work:** This is one small function, so we'll implement it completely in one pass.

**Key implementation decisions:**
1. **Retry decorator placement:** Use `@retry` on an inner function that does the actual API call, so we can track total duration in the outer function
2. **Error handling:** Catch all exceptions during retry, then catch the final tenacity exception and convert to `GeminiAPIError`
3. **Logging:** Log at WARNING when retries happen (tenacity can do this via `before_sleep`)
4. **Token extraction:** Use `getattr()` or direct access to safely read `usage_metadata` fields

**Testing strategy:**
- Run unit tests first (fast, no API key needed)
- Run integration tests with real API
- Verify in browser UI
- Run all checks before marking done
