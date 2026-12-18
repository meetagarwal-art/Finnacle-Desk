# Module 1: Requirements Verification Questions

## Question 1: Empty reply handling
If Gemini returns a response object but the text field is empty or missing, what should `call_gemini()` return?

**Options:**
- A. Return `{"reply": "", "usage_metadata": {...}, "duration": ...}` with an empty string
- B. Raise `GeminiAPIError` because we didn't get a usable answer
- C. Retry the call, treating it like a failure
- D. Other (please describe)

**Recommended:** A  
**Why:** The docstring says `reply: the answer's text ("" if there is none)`, which explicitly handles empty replies as valid.

**[Answer]:** A

---

## Question 2: Duration measurement
Should the `duration` field include the time spent waiting between retry attempts?

**Options:**
- A. Yes, measure total time from first attempt to final success/failure
- B. No, measure only the actual API call time, excluding waits
- C. Measure only the successful call's time
- D. Other (please describe)

**Recommended:** A  
**Why:** A service desk needs to know the real user-facing latency, which includes all retries and waits.

**[Answer]:** A

---

## Question 3: Retry scope
Which exceptions should trigger a retry?

**Options:**
- A. All exceptions (network errors, API errors, timeouts, everything)
- B. Only specific Gemini API errors (like 503 overload, 429 rate limit)
- C. Only the exceptions that the test file raises (RuntimeError in the fake client)
- D. Other (please describe)

**Recommended:** A  
**Why:** The module prompt says "when Gemini is busy" but doesn't list specific errors. Network issues and timeouts are transient too, so retrying all exceptions makes the desk most reliable.

**[Answer]:** A

---

## Question 4: GeminiAPIError message
After 3 failed attempts, what message should `GeminiAPIError` contain?

**Options:**
- A. A generic message like "Gemini API unavailable after 3 attempts"
- B. The last exception's message from the final attempt
- C. A concatenated log of all 3 attempts
- D. Other (please describe)

**Recommended:** A  
**Why:** The module prompt says "raise GeminiAPIError with a short message." `handler.py` will turn it into a friendly reply anyway, so a simple, consistent message is best.

**[Answer]:** A

---

## Question 5: Logging during retries
Should `call_gemini()` log retry attempts (like "Attempt 1 failed, retrying...")?

**Options:**
- A. Yes, log each retry at INFO level so the student can see what's happening
- B. Yes, but at DEBUG level only
- C. No, tenacity handles retry logging itself
- D. Other (please describe)

**Recommended:** C  
**Why:** The existing code already has logging setup, and tenacity can log retries. Keep `call_gemini()` focused on its core job. The tests don't check for logs.

**[Answer]:** C

---

## Question 6: API client initialization
Should the `genai.Client` be created once and reused, or created fresh for each call?

**Options:**
- A. Create a new client for each `call_gemini()` call
- B. Create one client at module level and reuse it
- C. Create a client once inside the function using a cache/singleton pattern
- D. Other (please describe)

**Recommended:** A  
**Why:** The module prompt shows the call pattern with `genai.Client(...)` inside the function. Creating it fresh each time keeps the function simple and stateless, which matches the test structure.

**[Answer]:** A

---

## Assumptions

1. **Token count fields exist:** The response's `usage_metadata` will always have `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields when the call succeeds.

2. **Text extraction:** The response object will have a `.text` attribute that contains the reply string.

3. **Tenacity decorator placement:** The `@retry` decorator from tenacity goes directly above the function definition, below the `@traceable` decorator.

4. **Testing environment:** The tests use a fake client, so my implementation doesn't need to handle test-specific logic - it just needs to work with the real Gemini API structure.

5. **No conversation history yet:** Module 1 only sends the current message; conversation history handling comes in a later module.
