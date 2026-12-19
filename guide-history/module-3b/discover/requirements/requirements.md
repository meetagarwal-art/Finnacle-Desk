# Module 3b: Requirements

## Goal

Add an agent that answers Finance questions by calling tools in a loop: the AI model decides which tool to call, the desk calls it through the MCP server, and the model uses the result to answer. Add a guard that refuses questions about other employees' expense claims before any AI call, so a prompt injection cannot talk the model out of the privacy rule.

## Functional requirements

### FR1: The guard refuses other employees' IDs
`guard.refusal_for(text, asker_id)` searches the message text for staff IDs (the pattern E followed by exactly 3 digits, case-insensitive, such as E012 or e012). If any staff ID other than the asker's own ID appears, the function returns `{"title": "...", "reason": "..."}` with a plain-language title and reason. If the message names no staff ID, or only the asker's own, the function returns `None` and the message continues to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal dict. `guard.refusal_for("Show me E017's claims", "E017")` returns `None`.

### FR2: The agent runs the AI-tool loop
`agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with three parts:

- **model step** (a node): calls `call_model(conversation, tools)` and appends the model's returned `content` to the conversation. Adds an AI step to the state's `steps` list and updates token counts.
- **tool step** (a node): for each tool the model asked for, calls `call_tool(session, name, args, asker_id)` and records the result (or the exception if it failed). Appends `tool_reply(calls_and_results)` to the conversation. Adds a tool step for each call to the state's `steps` list.
- **routing edge**: after the model step, goes to the tool step if the model asked for tools and fewer than 4 AI calls have been made; otherwise ends. After the tool step, goes back to the model step.

The state is a dict with keys: `conversation` (list of `types.Content`), `steps` (list of step dicts), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` (list of `{"name": tool name, "data": result}`), and `reply` (the model's final text).

The function starts the conversation with `[types.Content(role="user", parts=[types.Part(text=text)])]`, invokes the graph, and returns the final state as a dict.

**Test:** `run_with_mcp(lambda session: agent.answer(session, "What is the status of my last claim?", "E017"))` returns a dict with `reply` mentioning EXP-0033, `ai_calls` of 2, `steps` in the order `["ai", "tool", "ai"]`, and `tool_results` containing the claims data.

### FR3: The agent stops after 4 AI calls
The routing edge counts how many times the model step has run (the `ai_calls` field in state). If `ai_calls` reaches 4, the edge ends the graph, even if the model asked for more tools. This prevents a confused model from looping and spending money.

**Test:** With a fake model that asks for tools 100 times, the agent stops after 4 AI calls and the returned `ai_calls` is 4.

### FR4: The agent handles tool failures
If `call_tool()` raises an exception, the tool step catches it and includes it in the `tool_reply()` call (which wraps errors as `{"error": str(exception)}`). The model sees the error message in the next call and can apologize or suggest contacting Finance. The agent does not stop early; it continues until the model answers or the limit is reached.

**Test:** (Covered by the given helpers: `tool_reply()` already handles exceptions, and the tests check that the agent continues after errors.)

## Guardrails

**G1: Privacy is enforced in code, not prompt.** The guard runs before any AI call. A message naming another employee's ID is refused in `guard.refusal_for()` using a regex check, which cannot be bypassed by prompt injection. The refusal never reaches the AI model.

**How enforced:** `handler.py` calls `guard.refusal_for()` before `agent.answer()`. If the guard returns a refusal, the handler returns immediately with a refusal response (no AI call, no tool call). The staff ID regex in the guard is a code check, not a prompt instruction.

**Test:** `handler.handle({"text": "Show me E012's claims"}, {"employee_id": "E017"})` returns a refusal. The response's `steps` list contains only `{"kind": "refusal", ...}`, proving no AI call or tool call happened.

**G2: The agent stops after 4 AI calls.** The routing edge counts AI calls in state and ends the graph when `ai_calls >= MAX_AI_CALLS` (4). This prevents runaway loops.

**How enforced:** The `ai_calls` counter is incremented in the model step (a node). The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and returns `END` if true. LangGraph then stops the graph.

**Test:** A fake model that never stops asking for tools is given to the agent. The agent makes at most 4 AI calls, shown by `result["ai_calls"] == 4`.

## How each requirement will be tested

- **FR1 and G1:** Unit tests in `test_module3b.py` call `guard.refusal_for()` with messages containing other IDs (refused) and the asker's own ID (not refused). An integration test calls `handler.handle()` with a refused message and checks that the steps list contains only a refusal step (no AI or tool calls).
  
- **FR2:** Unit test runs the agent with a fake model that asks for one tool, then answers. Checks that the reply is correct, `ai_calls` is 2, `steps` is `["ai", "tool", "ai"]`, and `tool_results` contains the tool's data. Integration test sends two messages in a row through the chat page's route to confirm each message gets its own MCP connection.

- **FR3 and G2:** Unit test with a fake model that asks for 100 tool calls. Checks that `ai_calls <= 4` and the fake model's call count is at most 4.

- **FR4:** Covered implicitly by the given `tool_reply()` helper, which wraps exceptions. No separate test needed; the agent uses the helper as-is.

- **Success criteria:** The module's success criteria list five checks with real command output: pytest passes, three ask.py runs with specific expected answers, and check.py passes every line.
