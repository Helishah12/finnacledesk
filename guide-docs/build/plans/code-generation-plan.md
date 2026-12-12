# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Set up retry mechanism
- [x] Import `RetryError` from `tenacity` (add to existing imports at top of file)
- [x] Define inner function `_make_gemini_call()` inside `call_gemini()` that will be decorated with `@retry`
- [x] Add `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] Add `before_sleep` parameter to log retries at WARNING level

**Explanation:** Tenacity's `@retry` decorator automatically handles the retry logic. By putting it on an inner function, we can track the total duration (including waits) in the outer function. The exponential wait starts at 1 second and grows up to 4 seconds max.

### Step 2: Implement the API call in inner function
- [x] Inside `_make_gemini_call()`, create the Gemini client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with three parameters:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

**Explanation:** This is the core API call as specified in the requirements. We pass the message as `contents` and the system instruction via the config object. The response contains both the text and token counts we need.

### Step 3: Track duration and call the retry function
- [x] In outer `call_gemini()` function, capture start time: `start_time = time.time()`
- [x] Wrap the call to `_make_gemini_call()` in a try-except block
- [x] In the try block: call `response = _make_gemini_call()` and extract data
- [x] Calculate duration after success: `duration = time.time() - start_time`

**Explanation:** By tracking time in the outer function, we capture the full duration including all retries and waits between them. This shows the real latency employees experience.

### Step 4: Extract reply and token counts from response
- [x] Get reply text: `reply = response.text if response.text else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Build the usage_metadata dict with the three counts

**Explanation:** The response object has a `text` attribute for the reply (may be None, so we convert to empty string). The `usage_metadata` object contains the three token counts we need. These are the real counts Gemini charges for.

### Step 5: Handle final failure after all retries
- [x] In except block, catch `RetryError` (raised when all 3 attempts fail)
- [x] Log the failure at ERROR level
- [x] Calculate duration even on failure: `duration = time.time() - start_time`
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Explanation:** If all 3 retry attempts fail, tenacity raises `RetryError`. We catch this, log it for operators, and convert it to our custom `GeminiAPIError` that the handler knows how to present to users.

### Step 6: Return the result dict
- [x] Return dict with three keys:
  - `"reply": reply`
  - `"usage_metadata": {"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`
  - `"duration": duration`

**Explanation:** This matches the format the handler expects and the tests verify. The handler uses these values to build the response steps and usage summary.

### Step 7: Run tests and verify
- [x] Run `uv run pytest tests/test_module1.py` and verify all tests pass
- [x] Run `uv run check.py` and verify all checks pass
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify reply with real token counts
- [ ] Start server and test through browser UI at http://127.0.0.1:8000/

**Explanation:** These tests verify the function works correctly in isolation (unit tests), integrated with the handler and server (check.py and ask.py), and in the full user flow (browser).

## Code Structure Preview

```python
@traceable(...)
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """...(existing docstring)..."""
    
    # Step 1: Define retry-decorated inner function
    @retry(stop=stop_after_attempt(3), 
           wait=wait_exponential(multiplier=1, min=1, max=4),
           before_sleep=...)
    def _make_gemini_call():
        # Step 2: Make the API call
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(...)
        return response
    
    # Step 3: Track duration
    start_time = time.time()
    
    try:
        response = _make_gemini_call()
        
        # Step 4: Extract reply and tokens
        reply = ...
        tokens = {...}
        
        duration = time.time() - start_time
        
        # Step 6: Return result
        return {"reply": reply, "usage_metadata": tokens, "duration": duration}
        
    except RetryError:
        # Step 5: Handle failure
        duration = time.time() - start_time
        raise GeminiAPIError("Gemini API unavailable after 3 attempts")
```

## Verification Checklist

After implementation, verify:
- [ ] Only the body of `call_gemini()` changed (no changes to imports, MODEL_NAME, GeminiAPIError class, @traceable decorator)
- [ ] Uses `genai.Client(...).models.generate_content()` with correct parameters
- [ ] Retry mechanism uses `stop_after_attempt(3)` and `wait_exponential`
- [ ] Token counts read from response, not calculated
- [ ] All tests pass: pytest, check.py, ask.py, browser test
