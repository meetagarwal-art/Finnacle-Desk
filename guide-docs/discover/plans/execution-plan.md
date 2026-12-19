# Module 3b: Execution plan

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text (pattern: E followed by exactly 3 digits, case-insensitive)
- Normalize the asker's ID to uppercase for comparison
- If any found ID (normalized to uppercase) is different from the asker's ID, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define the state dict structure with keys: `conversation`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`, `reply`
- Define the model step (a node function): call `call_model()`, append the returned content to `conversation`, update token counts, increment `ai_calls`, add an AI step to `steps`, update `reply` if the model gave text
- Define the tool step (a node function): for each tool call, call `call_tool()` (catching exceptions), collect results, append `tool_reply()` to `conversation`, add tool steps to `steps`, record `tool_results`
- Define the routing edge: after the model step, return "tool" if there are tool calls and `ai_calls < MAX_AI_CALLS`, else return `END`; after the tool step, return "model"
- Build the graph: add the two nodes, add edges (START -> model, model -> routing edge, tool -> model), compile
- Initialize the state with the user's message in `conversation`
- Invoke the graph and return the final state

## Tests to run

1. `uv run pytest tests/test_module3b.py -v` — all tests pass, including the guard, the agent, and two messages through the chat route
2. `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` — refused, steps show no AI call and no tool call
5. `uv run check.py` — passes every line

## What we will not do

- Conversation memory across messages (not part of this module)
- Questions back to the user (not part of this module)
- A YAML allow-list of approved questions (in the full build only)
- Changes to the given files (`mcp_runtime.py`, `model_tools.py`, `handler.py`, `tests/test_module3b.py`)
- Extra abstractions or helper functions beyond what the two functions need
