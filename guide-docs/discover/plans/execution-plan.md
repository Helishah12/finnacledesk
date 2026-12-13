# Execution plan: Module 3b — Guard and Agent

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex pattern `\b[eE]\d{3,4}\b` to find all staff IDs in the message text (whole word boundaries, so "E012's" and "e012." match)
- Extract all matched IDs and normalize them to uppercase for comparison
- If any matched ID differs from the asker's ID (also normalized to uppercase), return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define a state TypedDict with: `conversation` (list of Content), `ai_calls` (int), `steps` (list), `tool_results` (list), `reply` (str), `input_tokens`, `output_tokens`, `total_tokens` (all int)
- Get the tool schemas once with `await list_tools(session)`
- Build a LangGraph StateGraph with:
  - **model_step**: calls `call_model()` with the conversation and tools, increments `ai_calls`, appends the AI step, adds the model's Content to the conversation, and stores `reply` if the model gave text
  - **tool_step**: for each tool call from the last AI response, calls `call_tool()` with the session and asker_id, appends a tool step, stores the tool result, then appends a `tool_reply()` message to the conversation
  - **route_after_model**: an edge that checks if the last AI response has tool calls and `ai_calls < MAX_AI_CALLS`; if both true, go to "tool_step", otherwise go to END
  - **route_after_tool**: an edge that always goes back to "model_step"
- Compile the graph with entry point "model_step"
- Invoke the graph with the initial state (conversation starts with the user's message)
- Return a dict with `reply`, `steps`, `ai_calls`, token counts, and `tool_results`

## Tests to run

All tests are in the locked file `tests/test_module3b.py`. After the code is written:
1. `uv run pytest tests/test_module3b.py` — all 7 tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001 from the handbook
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` — refused, steps show no AI call and no tool call
5. `uv run check.py` — all checks pass

## What we will not do

- **Conversation memory**: The agent does not keep history from earlier messages; each message starts with a fresh conversation containing only the current user message.
- **Questions back to the user**: The agent always tries to answer from the tools; if it cannot, it says so, but it does not ask the user for clarification.
- **Allow-list**: The guard refuses all staff IDs other than the asker's own. An allow-list (for example, managers can ask about their team) is in the full build only.

## Effort estimate

Two functions, about 60 lines total:
- `guard.py`: ~10 lines (regex, extract, compare, return)
- `agent.py`: ~50 lines (state definition, two steps, two edges, graph setup, invoke, return dict)
