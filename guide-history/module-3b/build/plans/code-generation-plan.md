# Module 3b: Code generation plan

## Step 1: Implement guard.refusal_for()
- [x] Import `re` for regex
- [x] Define the staff ID pattern: `r'\bE\d{3}\b'` with `re.IGNORECASE`
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Normalize all found IDs and the asker_id to uppercase
- [x] Check if any found ID differs from the asker's ID
- [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [x] If no, return `None`

## Step 2: Import dependencies in agent.py
- [x] Import LangGraph: `from langgraph.graph import StateGraph, END`
- [x] Import types from google.genai: already imported
- [x] Import the helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Keep the existing imports: `ClientSession`, `model_tools`, `MAX_AI_CALLS`

## Step 3: Define the model_step function
- [x] Create an async function `model_step(state)` that takes the state dict
- [x] Get the current conversation and tools list from state
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Append the returned `content` to the conversation
- [x] Increment `ai_calls`
- [x] Add `input_tokens`, `output_tokens`, `total_tokens` to the running totals
- [x] Append `ai_step(state["ai_calls"], result)` to the steps list
- [x] If the result has text, store it in `state["reply"]`
- [x] Store the `tool_calls` in state for the routing edge to check
- [x] Return the updated state

## Step 4: Define the tool_step function
- [x] Create an async function `tool_step(state)` that takes the state dict
- [x] Get the tool calls from state (stored by model_step)
- [x] For each tool call, call `await call_tool(session, call.name, call.args, asker_id)` inside a try/except
- [x] Collect pairs of (tool_call, result_or_exception) in a list
- [x] For each call, append `tool_step(call.name, result, seconds)` to the steps list (seconds can be tracked with time.time())
- [x] For each successful call, append `{"name": call.name, "data": result}` to `tool_results`
- [x] Append `tool_reply(calls_and_results)` to the conversation
- [x] Return the updated state

## Step 5: Define the routing_edge function
- [x] Create a function `routing_edge(state)` (not async, edges are sync in LangGraph)
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: if yes, return `END`
- [x] Check if `state.get("tool_calls")` is empty: if yes, return `END`
- [x] Otherwise return `"tool"`

## Step 6: Build and invoke the graph
- [x] In the `answer()` function, store the session and asker_id in a closure or use functools.partial
- [x] Call `await list_tools(session)` to get the tools list
- [x] Initialize the state dict with:
  - `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - `tools`: the tools list
  - `steps`: `[]`
  - `ai_calls`: `0`
  - `input_tokens`, `output_tokens`, `total_tokens`: `0`
  - `tool_results`: `[]`
  - `reply`: `""`
  - `session`: the session object (for tool_step to access)
  - `asker_id`: the asker_id (for tool_step to access)
  - `tool_calls`: `[]` (will be set by model_step)
- [x] Create `graph = StateGraph(dict)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tool", tool_step)`
- [x] Set the entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", routing_edge, {"tool": "tool", END: END})`
- [x] Add edge from tool back to model: `graph.add_edge("tool", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with the required keys: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Step 7: Test with pytest
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Check that all tests pass

## Step 8: Test with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify EXP-0033 is mentioned
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool calls

## Step 9: Run check.py
- [x] Run `uv run check.py` and verify all lines pass
