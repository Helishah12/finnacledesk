# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send a question to Google's Gemini AI, handle temporary failures with automatic retries, and return the answer with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Call Gemini API
**What:** Send the message text and system instruction to Gemini using the Google GenAI SDK.
**How:** Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client, then call `client.models.generate_content()` with:
- `model=MODEL_NAME` (gemini-3.5-flash-lite)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** Test file verifies the correct model name, message text, and system instruction are sent to Gemini.

### FR2: Return Reply and Token Counts
**What:** Extract the reply text and three token counts from Gemini's response.
**How:** Read from the response object:
- Reply text from `response.text` (empty string if none)
- Token counts from `response.usage_metadata`: `prompt_token_count` → `input_tokens`, `candidates_token_count` → `output_tokens`, `total_token_count` → `total_tokens`

**Test:** Test file checks that all three token counts match the values Gemini returned (12, 5, 17 in fake responses). These counts drive LangSmith's cost calculation, so they must be real, never estimated.

### FR3: Retry on Failure
**What:** If the API call fails, wait and try again, up to 3 attempts total.
**How:** Use tenacity's retry decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. This creates exponential backoff: first retry waits ~1 second, second retry waits ~2 seconds. Retry on **all exceptions** since we can't predict all Gemini error types.

**Test:** Test file sends one failure then success - expects 2 calls total. Another test sends 5 failures - expects exactly 3 calls, then `GeminiAPIError` is raised.

### FR4: Track Duration
**What:** Measure how long the call takes, including all retries and waits.
**How:** Record `time.time()` before starting, then calculate `duration = time.time() - start_time` after success or final failure. This shows the real latency employees experience.

**Test:** Test file checks that `duration` is a number ≥ 0.

### FR5: Raise Error After All Retries Fail
**What:** If all 3 attempts fail, raise `GeminiAPIError` with a clear message.
**How:** Let tenacity exhaust its retries, catch the final exception, and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`. The handler converts this into a friendly user message.

**Test:** Test file expects `GeminiAPIError` after 3 failed attempts.

## Guardrails

### G1: Never Expose the API Key
**What must never happen:** The Gemini API key must never be printed to console, written to logs, or saved to any file.
**How code enforces it:** Read the key with `os.getenv("GEMINI_API_KEY")` only where needed. The `@traceable` decorator and all logging use the response data, not the key. Never print or log the client object or config that contains the key.
**Test:** Manual check at Finish stage: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing in staged files.

### G2: Never Invent Token Counts
**What must never happen:** Token counts must never be estimated, calculated, or made up.
**How code enforces it:** Always read from `response.usage_metadata`. No fallback values, no token counting libraries. If Gemini doesn't provide counts, the call fails (this shouldn't happen in practice).
**Test:** Test file checks that returned token counts exactly match the fake Gemini's values (12, 5, 17), proving we read them directly.

### G3: Preserve Given Code
**What must never happen:** The imports, `MODEL_NAME`, `GeminiAPIError` class, `@traceable` decorator, and library versions in `pyproject.toml` must not change. Only the function body is modified.
**How code enforces it:** Only edit inside the `call_gemini()` function. The locked test file and check.py verify everything else still works.
**Test:** Checklist confirms only `gemini_client.py` changed, and the `@traceable` line remains.

## Testing Strategy

### Unit Tests
- `tests/test_module1.py` (locked, don't modify):
  - Uses a fake Gemini client, no real API key needed
  - 7 tests covering: reply, token counts, parameters sent, duration, retry on failure, give up after 3 attempts
  - One "live" test (skipped by default) calls real Gemini when `RUN_LIVE=1`

### Integration Tests
- `uv run ask.py "What is FinnacleDesk?" --as E012`: Full flow from CLI through handler to Gemini and back, prints real token counts
- `uv run check.py`: 7 checks including Gemini API test, chat endpoint, and LangSmith tracing

### Manual Verification
- Check chat page at http://127.0.0.1:8000/ to see reply and usage tokens display correctly
