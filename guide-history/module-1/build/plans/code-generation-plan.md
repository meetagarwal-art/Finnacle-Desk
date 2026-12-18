# Module 1: Code Generation Plan

## Implementation Steps

### Step 1: Add the retry decorator
- [x] Import `retry` from tenacity at the top (already imported, verify it's there)
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator above the function definition, below the existing `@traceable` decorator
- [x] This handles all the retry logic: catches any exception, waits with exponential backoff (1s, 2s, 4s max), allows up to 3 attempts total

### Step 2: Set up time measurement
- [x] At the start of the function body, capture the start time with `time.time()`
- [x] This will be used at the end to calculate the total duration including all retries

### Step 3: Create the Gemini client and call the API
- [x] Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] This matches the exact pattern from the module prompt

### Step 4: Extract the reply text
- [x] Get the text from the response: `reply_text = response.text if hasattr(response, 'text') else ""`
- [x] Handle the case where text might be missing (return empty string as per FR-6)

### Step 5: Extract token counts from usage_metadata
- [x] Access `response.usage_metadata`
- [x] Read `prompt_token_count` and map it to `input_tokens`
- [x] Read `candidates_token_count` and map it to `output_tokens`
- [x] Read `total_token_count` and map it to `total_tokens`
- [x] Build the `usage_metadata` dict with these three fields

### Step 6: Calculate duration and return the result
- [x] Capture the end time with `time.time()`
- [x] Calculate duration: `end_time - start_time`
- [x] Return the dict with three fields: `reply`, `usage_metadata`, `duration`

### Step 7: Handle retry exhaustion
- [x] After tenacity exhausts all 3 attempts, it will raise `tenacity.RetryError`
- [x] Wrap the entire function body in a try/except to catch `tenacity.RetryError`
- [x] In the except block, raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
- [x] This gives the handler a clean error to turn into a friendly message

## Code Structure

The function will look like this:

```
@traceable(...)  # existing, don't change
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # existing docstring, don't change
    
    start_time = time.time()
    
    try:
        # Create client and call API
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        config = types.GenerateContentConfig(system_instruction=system_instruction)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=config
        )
        
        # Extract reply
        reply_text = response.text if hasattr(response, 'text') else ""
        
        # Extract token counts
        usage = response.usage_metadata
        usage_metadata = {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        }
        
        # Calculate duration and return
        duration = time.time() - start_time
        
        return {
            "reply": reply_text,
            "usage_metadata": usage_metadata,
            "duration": duration
        }
        
    except tenacity.RetryError:
        raise GeminiAPIError("Gemini API unavailable after 3 attempts")
```

## Verification Checklist

Before marking this stage done:
- [x] All 7 steps above are checked off
- [x] The `@traceable` decorator line remains unchanged
- [x] The function signature remains unchanged
- [x] The docstring remains unchanged
- [x] `uv run pytest tests/test_module1.py` passes (6 passed, 1 skipped)
- [x] `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with usage showing token counts > 0
- [x] `uv run check.py` shows all 7 checks PASS
- [x] POST /api/chat route test returns reply, steps, and usage
