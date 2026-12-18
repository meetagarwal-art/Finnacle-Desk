# Module 1: Execution Plan

## Files to Change

### 1. `gemini_client.py` (modify)
**What changes:** Fill in the body of the `call_gemini()` function (currently raises `NotImplementedError`).

**Why:** This is the one piece the module asks for. Everything else already works.

**What stays the same:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above `call_gemini()`
- The function signature: `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- The docstring

**What I'll add:**
- Time measurement (start time before first attempt, end time after success or final failure)
- A `@retry` decorator from tenacity with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- An inner function or try/except that creates the Gemini client, calls `generate_content()`, and extracts the reply text and token counts
- Error handling: catch all exceptions during retries, let tenacity manage them, and after 3 failures raise `GeminiAPIError`
- Return dict with `reply`, `usage_metadata`, and `duration`

## Tests to Run

### Unit tests (fake Gemini)
**Command:** `uv run pytest tests/test_module1.py`

**What they check:**
- Returns the answer text
- Returns real token counts (not estimated)
- Sends the correct model name, message, and system instruction
- Reports call duration
- Retries after one failure
- Gives up after 3 failures and raises `GeminiAPIError`

**Expected result:** 6 tests pass, 1 test skipped (the live test needs `RUN_LIVE=1`).

### Integration tests
**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**What it checks:** The real Gemini API returns a reply with token counts > 0 through the full stack (CLI → handler → gemini_client → Gemini API).

**Expected result:** JSON output with a `reply` field (Gemini's answer) and a `usage` field showing `input_tokens`, `output_tokens`, `total_tokens` all > 0.

**Command:** `uv run check.py`

**What it checks:** All 7 checks pass:
1. Environment settings exist in `.env`
2. GET / returns the chat page
3. GET /api/employees returns staff list
4. POST /api/chat returns reply, steps, usage
5. Gemini API answers a test question
6. LangSmith tracing is configured
7. handler.handle() returns a reply

**Expected result:** "7/7 checks passed" with every line showing PASS.

### Route test (through FastAPI)
**Command:** Use TestClient to POST to `/api/chat` with a test message.

**What it checks:** The web UI's route works end-to-end, calling handler.handle() which calls call_gemini().

**Expected result:** Response JSON has `reply`, `steps`, and `usage` fields with real token counts.

## What I Will NOT Do

- **Don't modify other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` folders, and especially the locked test file `tests/test_module1.py` all stay unchanged.

- **Don't add logging inside the function:** The module already has logging configured. Tenacity can handle retry logging if needed. Keep `call_gemini()` focused on its job.

- **Don't create a module-level client:** The requirements say to create a fresh `genai.Client()` for each call. This keeps the function stateless and simple.

- **Don't add extra error types:** Only `GeminiAPIError` is raised when all retries fail. Let all other exceptions propagate during retries for tenacity to handle.

- **Don't add features beyond the requirements:** No conversation history, no image handling, no streaming, no tool use. Those come in later modules.

## Order of Work

1. Write the `call_gemini()` function body in `gemini_client.py`
2. Run `uv run pytest tests/test_module1.py` and fix any failures
3. Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify it prints a reply with token counts
4. Run `uv run check.py` and verify all 7 checks pass
5. Test the POST /api/chat route using TestClient
6. Review all tests pass before stopping

This is one unit of work: implementing one function body, about 15-20 lines of code.
