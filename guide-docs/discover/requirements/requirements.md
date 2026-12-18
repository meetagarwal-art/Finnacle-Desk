# Module 1: Requirements - The Gemini Call

## Goal

Implement the `call_gemini()` function body in `gemini_client.py` so that FinnacleDesk can send employee questions to Google's Gemini API and show the replies with accurate token counts for cost tracking.

## Functional Requirements

### FR-1: Send question to Gemini and return the reply
The function receives `message_text` (the employee's question) and `system_instruction` (telling Gemini it's FinnacleDesk). It creates a Gemini client with the API key from the environment, calls `generate_content()` with the model name, message, and system instruction, and returns the response text.

**Test:** `test_it_returns_the_answer()` sends "What is my meal limit?" and checks the returned `reply` field contains Gemini's answer.

### FR-2: Return real token counts from Gemini's response
The function reads three counts from the response's `usage_metadata`: `prompt_token_count` (input), `candidates_token_count` (output), and `total_token_count`. It returns these as `input_tokens`, `output_tokens`, and `total_tokens` in the `usage_metadata` dict. Never estimate or invent these numbers - LangSmith uses them to calculate cost.

**Test:** `test_it_returns_the_real_token_counts()` verifies the returned `usage_metadata` matches the response's actual counts (12, 5, 17 from the fake).

### FR-3: Return the total duration including retries
The function measures the wall-clock time from when it starts until it finishes (success or final failure), including all retry waits. It returns this in seconds as the `duration` field.

**Test:** `test_it_reports_how_long_the_call_took()` checks that `duration` is a number >= 0.

### FR-4: Retry transient failures up to 3 attempts
If the Gemini call raises any exception, the function waits a bit and tries again. It allows at most 3 attempts total, waiting longer each time (exponential backoff: 1s, 2s, 4s max). If a retry succeeds, return normally. If all 3 attempts fail, raise `GeminiAPIError` with a short message.

**Tests:** 
- `test_a_failure_is_retried()` verifies that one failure is followed by a successful retry.
- `test_it_gives_up_after_three_attempts()` verifies that after 3 failures, the function raises `GeminiAPIError` and stops.

### FR-5: Send the message text and system instruction correctly
The function passes `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)` to `generate_content()`.

**Test:** `test_it_sends_the_question_and_the_instruction()` inspects the call arguments to verify the model name, message text, and system instruction were passed correctly.

### FR-6: Handle empty replies
If Gemini returns a response with empty or missing text, return `reply: ""` with the token counts and duration. This is a valid response, not an error.

**Test:** Implicit in `test_it_returns_the_answer()` - the docstring specifies `("" if there is none)`.

## Guardrails

### GR-1: Never expose the API key
The key is read from `os.getenv("GEMINI_API_KEY")` only. The function never prints it to logs, never writes it to a file, never includes it in error messages, and never returns it in the response dict.

**Enforcement:** The key stays in `.env`. The Finish stage runs a grep check on staged files to verify no key was committed.

### GR-2: Preserve LangSmith tracing
The existing `@traceable` decorator above the function must stay exactly as written. It tells LangSmith this is an AI call and reads the token counts from the returned `usage_metadata` dict to calculate cost. The function must not remove or modify this decorator.

**Enforcement:** Code generation plan explicitly states to keep the `@traceable` line unchanged.

### GR-3: Don't modify locked files
The function body is the only code to write. The imports, `MODEL_NAME`, `GeminiAPIError`, the `@traceable` line, and all other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) must remain unchanged.

**Enforcement:** The execution plan lists only `gemini_client.py` as changing. The checklist verifies the locked test file passes without modification.

## Non-Functional Requirements

### NFR-1: Reliability through retry
Transient failures (network issues, API overload, rate limits) are common. The retry mechanism makes the service desk resilient: employees get an answer if any of the 3 attempts succeeds.

**Test:** Integration - `uv run check.py` calls the real API and verifies it returns a reply.

### NFR-2: Accurate cost tracking
Every Gemini call costs money based on token counts. LangSmith needs the real counts from each call to show daily/weekly costs. Estimated or invented counts would break the finance tracking.

**Test:** Integration - `uv run ask.py "What is FinnacleDesk?" --as E012` prints usage with token counts > 0.

### NFR-3: Total latency visibility
The service desk owner needs to know how long employees wait for answers, including retry delays. The duration field shows the real user-facing latency.

**Test:** `test_it_reports_how_long_the_call_took()` and integration testing through `ask.py`.
