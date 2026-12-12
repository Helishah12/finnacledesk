# Requirements Verification Questions - Module 1

## Question 1: Error Handling Scope
When a Gemini API call fails, should we retry on **all exceptions** or only specific error types (like network errors, rate limits, overload)?

**A.** Retry on all exceptions (simplest approach, matches test behavior)  
**B.** Only retry on specific "retryable" errors like 503, 429, timeout  
**C.** Only retry on network-level errors, not API errors  
**D.** Other (please describe)

**Recommended:** A - The test file uses a generic `RuntimeError`, suggesting we should retry all failures.

**Rationale:** Since we can't predict all Gemini error types and the tests expect retry on any failure, catching all exceptions makes the desk more resilient.

[Answer]:A - The test file uses a generic `RuntimeError`, suggesting we should retry all failures.

---

## Question 2: Return Value on Empty Response
If Gemini returns a response but with no text (empty string), should we:

**A.** Return the empty string as-is in the reply field  
**B.** Treat it as an error and retry  
**C.** Return a default message like "No response generated"  
**D.** Other (please describe)

**Recommended:** A - Return empty string as-is; `handler.py` can handle it appropriately.

**Rationale:** The docstring says `reply: the answer's text ("" if there is none)`, explicitly allowing empty strings.

[Answer]: A - Return empty string as-is; `handler.py` can handle it appropriately.

---

## Question 3: Duration Calculation
Should the `duration` field include:

**A.** Only the final successful call's time  
**B.** Total time including all retry attempts and waits  
**C.** Only the actual API call time, excluding retry waits  
**D.** Other (please describe)

**Recommended:** B - Total time including retries, so users see true latency.

**Rationale:** The desk needs to show real user-facing response time. If a call takes 3 seconds to succeed after 2 retries, that's what the employee experienced.

[Answer]:B - Total time including retries, so users see true latency.

---

## Question 4: Logging Level for Retries
When a retry happens, should we:

**A.** Log at INFO level (visible in normal operation)  
**B.** Log at WARNING level (indicates something went wrong)  
**C.** Log at DEBUG level (only visible with verbose logging)  
**D.** Don't log individual retries, only final success/failure

**Recommended:** B - WARNING level, since retries indicate the API had issues.

**Rationale:** Helps operators notice when Gemini is having problems, without cluttering logs during normal operation.

[Answer]:B - WARNING level, since retries indicate the API had issues.

---

## Question 5: Final Error Message
When all 3 attempts fail, the `GeminiAPIError` message should be:

**A.** A generic message like "Gemini API unavailable after 3 attempts"  
**B.** Include the last exception's message for debugging  
**C.** A very short message like "API unavailable"  
**D.** Other (please describe)

**Recommended:** A - Generic but informative, matches the test expectation.

**Rationale:** The error goes through `handler.py` which shows a friendly message to users. The GeminiAPIError message is for logging, so it should be clear but not expose internal details.

[Answer]:A - Generic but informative, matches the test expectation.

---

## Assumptions

1. **No conversation history in Module 1:** The `handler.py` comment says "Module 1: current message only, history unused", so we only send the current message text, not build a conversation thread.

2. **System instruction is always provided:** The `handler.py` always passes `SYSTEM_INSTRUCTION`, so we don't need to handle `None` or empty system_instruction.

3. **Text-only for now:** Module 1 handles text only (handler rejects images), so `call_gemini()` doesn't need to handle image content yet.

4. **API key is in environment:** The `.env` file has `GEMINI_API_KEY`, and we read it with `os.getenv()`. We assume it exists when `call_gemini()` is called.

5. **Tenacity decorator approach:** We'll use tenacity's `@retry` decorator on the actual API call logic, which is the standard pattern for retry behavior.

6. **Token count fields exist:** We assume Gemini's response always has `usage_metadata` with the three token count fields, as the tests show.
