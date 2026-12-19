"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """

    # Get the tools list from the MCP server
    tools = await list_tools(session)

    # Define the model step: call the AI model
    async def model_step(state: dict) -> dict:
        result = await call_model(state["conversation"], state["tools"])

        # Append the model's content to the conversation
        state["conversation"].append(result["content"])

        # Update counters
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]

        # Add the AI step to the steps list
        state["steps"].append(ai_step(state["ai_calls"], result))

        # Store the reply if the model gave text
        if result["text"]:
            state["reply"] = result["text"]

        # Store tool calls for the routing edge
        state["tool_calls"] = result["tool_calls"]

        return state

    # Define the tool step: call the requested tools
    async def tool_step_func(state: dict) -> dict:
        calls_and_results = []

        for tool_call in state["tool_calls"]:
            start = time.time()
            try:
                result = await call_tool(state["session"], tool_call.name, tool_call.args, state["asker_id"])
                calls_and_results.append((tool_call, result))
                seconds = round(time.time() - start, 2)

                # Add to steps
                state["steps"].append(
                    tool_step(tool_call.name, result, seconds))

                # Record successful tool results
                state["tool_results"].append(
                    {"name": tool_call.name, "data": result})
            except Exception as e:
                calls_and_results.append((tool_call, e))
                seconds = round(time.time() - start, 2)

                # Add error step
                state["steps"].append(tool_step(tool_call.name, e, seconds))

        # Append tool reply to conversation
        state["conversation"].append(tool_reply(calls_and_results))

        return state

    # Define the routing edge: decide where to go next
    def routing_edge(state: dict) -> str:
        # Stop if we've hit the AI call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END

        # Stop if the model didn't ask for tools
        if not state.get("tool_calls"):
            return END

        # Otherwise go to the tool step
        return "tool"

    # Build the graph
    graph = StateGraph(dict)
    graph.add_node("model", model_step)
    graph.add_node("tool", tool_step_func)

    graph.set_entry_point("model")
    graph.add_conditional_edges("model", routing_edge, {
                                "tool": "tool", END: END})
    graph.add_edge("tool", "model")

    app = graph.compile()

    # Initialize state
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
        "session": session,
        "asker_id": asker_id,
        "tool_calls": [],
    }

    # Invoke the graph
    final_state = await app.ainvoke(initial_state)

    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
