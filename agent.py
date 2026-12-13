"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state, tracking the conversation and counts as the graph runs."""
    conversation: list[types.Content]
    ai_calls: int
    steps: list[dict]
    tool_results: list[dict]
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    session: ClientSession
    asker_id: str
    tools: list[dict]
    last_tool_calls: list


async def model_step(state: State) -> State:
    """Call the AI model with the conversation and tools, update the state."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Increment AI call count
    state["ai_calls"] += 1
    
    # Add AI step to the steps list
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Add token counts
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Append the model's Content to the conversation
    state["conversation"].append(result["content"])
    
    # If the model gave text, store it as the reply
    if result["text"]:
        state["reply"] = result["text"]
    
    # Store tool calls for the routing edge
    state["last_tool_calls"] = result["tool_calls"]
    
    return state


async def tool_step(state: State) -> State:
    """Call each tool the model asked for, update the state."""
    calls_and_results = []
    
    for call in state["last_tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            # Store successful tool result
            state["tool_results"].append({"name": call.name, "data": result})
            calls_and_results.append((call, result))
        except Exception as e:
            # Store the exception for tool_reply
            calls_and_results.append((call, e))
            result = e
        
        seconds = round(time.time() - start, 2)
        # Add tool step to the steps list
        state["steps"].append(make_tool_step(call.name, result, seconds))
    
    # Create the tool reply Content and append to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def route_after_model(state: State) -> str:
    """Route after the model step: to tool step if tools requested and under limit, else END."""
    has_tool_calls = state.get("last_tool_calls") and len(state["last_tool_calls"]) > 0
    under_limit = state["ai_calls"] < MAX_AI_CALLS
    
    if has_tool_calls and under_limit:
        return "tool_step"
    return END


def route_after_tool(state: State) -> str:
    """Route after the tool step: always back to the model."""
    return "model_step"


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
    # Get the tool schemas
    tools = await list_tools(session)
    
    # Create initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
        "last_tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", route_after_model)
    graph.add_edge("tool_step", "model_step")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
