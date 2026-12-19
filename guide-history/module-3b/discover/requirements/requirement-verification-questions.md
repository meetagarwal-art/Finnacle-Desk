# Module 3b: Requirement verification questions

Answer each question by writing your choice (A, B, C, D, or Other) on the `[Answer]:` line.

---

## Question 1: Staff ID pattern matching

The guard must refuse messages that name another employee's staff ID. Staff IDs look like E012 or e012 (case-insensitive). Should the guard match:

A. Only the exact pattern E followed by exactly 3 digits (E012, e012), so "employee E12" or "E0123" are not matched  
B. E followed by any number of digits (E12, E012, E0123 all match)  
C. Any word starting with E and containing digits  
D. Use a strict regex that only matches E + exactly 3 digits, case-insensitive

**Recommended: D** — The tests show E012 and e012, and real staff IDs follow this pattern. A strict match prevents false positives.

[Answer]:D

---

## Question 2: What if the message contains multiple staff IDs?

If a message says "Compare E012's claims with E017's claims" and the asker is E017, should the guard:

A. Refuse if any staff ID other than the asker's appears  
B. Refuse only if all staff IDs are different from the asker's  
C. Allow it if the asker's ID is mentioned anywhere  
D. Count how many different IDs appear and refuse if more than one

**Recommended: A** — The simplest rule: refuse if any other employee's ID appears. This matches the guardrail "a question about another employee's claims is refused."

[Answer]:A

---

## Question 3: LangGraph state structure

The agent needs to track the conversation, the steps, token counts, and tool results. Should the state be:

A. A dict with keys: `conversation` (list of Content), `steps` (list of step dicts), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` (list), `reply` (str)  
B. A TypedDict or dataclass with the same fields  
C. A minimal dict with only `conversation` and `steps`, calculating the rest at the end  
D. A Pydantic model with validation

**Recommended: A** — A plain dict matches the given code style and is simple. The agent returns a dict already, so the state can hold the same shape.

[Answer]:A

---

## Question 4: When does the agent stop?

The agent must stop after at most 4 AI calls. Should it stop:

A. After exactly 4 AI calls, even if the model gave an answer on call 3  
B. After 4 AI calls OR when the model gives a text answer (no more tool calls)  
C. After 4 AI calls OR when the model gives a text answer OR when a tool call fails  
D. After 4 AI calls only; tool failures are added to the conversation and the model tries again

**Recommended: B** — The agent stops when it has an answer or hits the limit. This matches the task description and test expectations.

[Answer]:B

---

## Question 5: What if a tool call fails?

If `call_tool()` raises an exception (for example, the MCP server is down), should the agent:

A. Stop immediately and return an empty reply with the steps so far  
B. Add the error to the conversation with `tool_reply()`, let the model see it, and continue  
C. Catch the error, add an error step, and stop  
D. Let the exception bubble up to `handler.py`, which catches it and returns a generic error

**Recommended: B** — The given `tool_reply()` already handles errors: it wraps them in `{"error": str(result)}`. The model can then apologize or suggest contacting Finance.

[Answer]:B

---

## Question 6: Should the agent validate the tool name before calling it?

The model might ask for a tool that doesn't exist (a hallucination). Should the agent:

A. Call `call_tool()` anyway; it will raise an error that gets added to the conversation  
B. Check the tool name against `list_tools()` first, and add an error step if it's unknown  
C. Filter out unknown tools and only call the valid ones  
D. Trust the model; validation is not needed

**Recommended: A** — The simplest approach. If the tool doesn't exist, `call_tool()` will raise an error, and the agent handles it like any other tool failure (Question 5).

[Answer]:A

---

## Assumptions

1. The guard runs on the raw message text before any preprocessing, so it must be case-insensitive.
2. The agent state is fresh for each message; conversation memory across messages is not part of this module.
3. The agent uses the given helpers (`list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`) without modifying them.
4. The agent starts the conversation with the user's message as a `types.Content` with role "user".
5. After each AI call, the model's returned `content` is appended to the conversation unchanged, as the docstring says.
6. The routing edge is a function that returns the next node's name ("model", "tool", or END).
