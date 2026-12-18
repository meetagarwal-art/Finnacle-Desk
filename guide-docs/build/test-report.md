# Module 1: Test Report

## Unit Tests (Fake Gemini)

**Command:** `uv run pytest tests/test_module1.py -v`

**Result:** ✅ All tests passed

```
============================= test session starts ==============================
platform darwin -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /Users/harshagarwal/Workspaces/FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 7 items                                                              
tests/test_module1.py ......s                                            [100%]
========================= 6 passed, 1 skipped in 4.16s =========================
```

**Summary:** 6 tests passed, 1 test skipped (live test that requires RUN_LIVE=1).

**Tests verified:**
- Returns the answer text from Gemini
- Returns real token counts (input, output, total) from usage_metadata
- Sends correct model name, message, and system instruction
- Reports call duration as a number >= 0
- Retries after one failure (2 attempts total)
- Gives up after 3 failures and raises GeminiAPIError

## Integration Test: CLI (Real Gemini)

**Command:** `uv run python ask.py "What is FinnacleDesk?" --as E012`

**Result:** ✅ Success

**Output excerpt:**
```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant...",
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 42,
    "total_tokens": 86,
    "seconds": 1.53
  }
}
```

**Verification:**
- Reply field contains Gemini's answer ✅
- Input tokens: 44 (> 0) ✅
- Output tokens: 42 (> 0) ✅
- Total tokens: 86 (> 0) ✅
- Duration: 1.53 seconds ✅

## Integration Test: System Checks

**Command:** `uv run python check.py`

**Result:** ✅ 7/7 checks passed

```
============================================================
FinnacleDesk Module 1 - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
============================================================
Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Integration Test: POST /api/chat Route

**Method:** TestClient POST to `/api/chat`

**Result:** ✅ Success

**Output:**
```
Status: 200
Has reply: True
Has steps: True
Has usage: True
Input tokens: 44
Output tokens: 60
Total tokens: 104
```

**Verification:**
- HTTP 200 response ✅
- Response has `reply` field ✅
- Response has `steps` field ✅
- Response has `usage` field ✅
- Token counts are real numbers > 0 ✅

## Summary

All tests pass successfully:
- **Unit tests:** 6 passed, 1 skipped (expected)
- **CLI integration:** Works with real Gemini API, returns token counts
- **System checks:** All 7 checks pass
- **Route test:** POST /api/chat returns complete response with usage data

The `call_gemini()` function is fully implemented and working correctly.
