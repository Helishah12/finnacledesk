# Code generation plan: Module 3b — Guard and Agent

## Step 1: Implement the guard in `guard.py`
- [x] Import `re` for regex matching
- [x] Define a regex pattern `\b[eE]\d{3,4}\b` to match staff IDs (E or e, followed by 3 or 4 digits, whole word boundaries)
- [x] In `refusal_for()`, use `re.findall()` to extract all staff IDs from the text
- [x] Normalize all found IDs to uppercase for comparison
- [x] Normalize the asker's ID to uppercase
- [x] Check if any found ID is different from the asker's ID
- [x] If yes, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- [x] Otherwise, return `None`

## Step 2: Set up the agent structure in `agent.py`
- [x] Import `TypedDict` from `typing` for the state type
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `types` from `google.genai` for Content and Part
- [x] Import `ClientSession` from `mcp` (already there)
- [x] Import the helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Define `MAX_AI_CALLS = 4` (already there)
- [x] Define a `State` TypedDict with fields: `conversation` (list), `ai_calls` (int), `steps` (list), `tool_results` (list), `reply` (str), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `session` (ClientSession), `asker_id` (str), `tools` (list)

## Step 3: Implement the model step
- [x] Define an async function `model_step(state: State) -> State`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Increment `state["ai_calls"]` by 1
- [x] Create an AI step dict with `ai_step(state["ai_calls"], result)` and append it to `state["steps"]`
- [x] Add the token counts from the result to `state["input_tokens"]`, `state["output_tokens"]`, and `state["total_tokens"]`
- [x] Append the model's Content object (`result["content"]`) to `state["conversation"]`
- [x] If `result["text"]` is not empty, store it in `state["reply"]`
- [x] Store `result["tool_calls"]` in a new state field `last_tool_calls` (we need this in the routing edge)
- [x] Return the updated state

## Step 4: Implement the tool step
- [x] Define an async function `tool_step(state: State) -> State`
- [x] Get `last_tool_calls` from the state (the tools the model asked for)
- [x] For each tool call in `last_tool_calls`:
  - [x] Call `await call_tool(state["session"], call.name, call.args, state["asker_id"])` and time it
  - [x] If the call succeeds, store `{"name": call.name, "data": result}` in `state["tool_results"]`
  - [x] If the call fails (exception), catch it and store the exception
  - [x] Create a tool step dict with `tool_step(call.name, result_or_exception, seconds)` and append to `state["steps"]`
  - [x] Collect `(call, result_or_exception)` tuples for `tool_reply()`
- [x] After all tools, call `tool_reply(calls_and_results)` to create the tool response Content
- [x] Append this Content to `state["conversation"]`
- [x] Return the updated state

## Step 5: Implement the routing edges
- [x] Define a function `route_after_model(state: State) -> str`
- [x] Check if `state.get("last_tool_calls")` exists and is not empty
- [x] Check if `state["ai_calls"] < MAX_AI_CALLS`
- [x] If both are true, return `"tool_step"` to continue the loop
- [x] Otherwise, return `END` to stop
- [x] Define a function `route_after_tool(state: State) -> str` that always returns `"model_step"`

## Step 6: Build and run the graph
- [x] In `answer()`, get the tool schemas: `tools = await list_tools(session)`
- [x] Create the initial state with the user's message: `conversation = [types.Content(role="user", parts=[types.Part(text=text)])]`
- [x] Initialize the state dict with all fields: `conversation`, `ai_calls=0`, `steps=[]`, `tool_results=[]`, `reply=""`, token counts all 0, `session`, `asker_id`, `tools`, `last_tool_calls=[]`
- [x] Create a `StateGraph(State)` and add the two nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Set the entry point: `graph.set_entry_point("model_step")`
- [x] Add the conditional edge after model: `graph.add_conditional_edges("model_step", route_after_model)`
- [x] Add the edge after tool: `graph.add_edge("tool_step", "model_step")`
- [x] Compile the graph: `app = graph.compile()`
- [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with `reply`, `steps`, `ai_calls`, token counts, and `tool_results` from the final state

## Step 7: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py` and check all 7 tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify EXP-0033 is mentioned
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool call
- [x] Run `uv run check.py` and check all lines pass
