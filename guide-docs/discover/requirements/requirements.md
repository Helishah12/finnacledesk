# Requirements: Module 3b — Guard and Agent

## Goal
Add a guard that refuses questions about other employees' expense claims before any AI call, and an agent that loops between the AI model and tools to answer the employee's question, stopping after at most 4 AI calls.

## Functional requirements

### FR1: The guard detects and refuses other employees' IDs
The guard function `refusal_for(text, asker_id)` searches the message text for staff IDs in the pattern E### or E#### (the letter E, case-insensitive, followed by 3 or 4 digits, as a whole word). If the message names any staff ID other than the asker's own, the function returns `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`. Otherwise it returns `None` and the message continues to the agent.

**How tested:** The test `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" and "show me e012's claims" (lowercase) for E017, expecting a refusal dict. The test `test_the_guard_lets_through_no_id_or_the_askers_own` checks "Show me E017's claims" for E017 (the asker's own ID) and expects `None`.

### FR2: A refused message makes no AI call and no tool call
When the guard refuses a message, `handler.handle()` returns a refusal step immediately. The AI model never sees the message, and no tool runs.

**How tested:** The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017, then checks that the fake model's call count is 0 and the steps list is `["refusal"]`.

### FR3: The agent loops between model and tools
The agent function `answer(session, text, asker_id)` builds a LangGraph StateGraph with two nodes (a model step and a tool step) and a routing edge. The model step calls the AI with the conversation so far and the available tools; if the AI asks for tools, the routing edge sends the work to the tool step, which calls each tool and appends the results to the conversation; the edge then routes back to the model step. If the AI returns text without asking for tools, or if the AI call count reaches `MAX_AI_CALLS` (4), the routing edge ends the graph.

**How tested:** The test `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for `get_my_expense_claims` once, then answers in text. It checks that `ai_calls == 2` (one call that asked for the tool, one that answered), and that the tool result contains claim EXP-0033.

### FR4: The agent stops after 4 AI calls
If the model keeps asking for tools, the agent stops after the 4th AI call without calling any more tools. The reply is empty (`""`) in this case, because the model never gave a text answer.

**How tested:** The test `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times. It checks that `model.calls <= 4` and `result["ai_calls"] <= 4`.

### FR5: The steps are in the order they happened
Each AI call adds an "ai" step, and each tool call adds a "tool" or "search" step, in the order the agent did them. The state's `steps` list keeps them all.

**How tested:** The test `test_the_steps_are_in_the_order_they_happened` checks that the steps list is `["ai", "tool", "ai"]` for one tool call.

### FR6: Token counts are summed
The agent sums `input_tokens`, `output_tokens` and `total_tokens` from every AI call and returns the totals.

**How tested:** The test `test_the_tokens_are_added_up` expects `(200, 40, 240)` for two AI calls, each with the fake usage of 100 input, 20 output, 120 total.

## Guardrails (what must never happen, and how code enforces it)

### G1: A question about another employee's claims never reaches the AI model
The guard runs in `handler.handle()` before `agent.answer()`. If the guard returns a refusal dict, the handler returns immediately with a refusal step and never calls the agent. This is enforced in `handler.py` (already written) and tested in `test_a_refused_message_makes_no_ai_call_and_no_tool_call`.

### G2: The agent never makes more than 4 AI calls for one message
The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` before routing to the model step again. After the 4th call, the edge always goes to END, even if the model asked for tools. This is enforced by the routing logic in `agent.answer()` and tested in `test_the_agent_stops_after_four_ai_calls`.

## What will not be tested in this module
- Conversation memory across messages (the state starts fresh each time)
- Asking the employee a question back (the agent always tries to answer from tools)
- An allow-list of staff IDs the asker is permitted to ask about (this module refuses all other IDs)

## Summary
The guard is a regex check that refuses messages naming other employees' IDs, and the agent is a LangGraph loop that calls the AI model and tools until the model answers or the 4-call limit is reached. Both guardrails are enforced in code, not in the prompt.
