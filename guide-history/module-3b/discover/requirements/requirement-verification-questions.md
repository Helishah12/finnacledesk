# Requirement verification questions: Module 3b

## Question 1: Staff ID pattern matching
When the guard checks for staff IDs, should it:

**A) Match only the exact pattern E### (letter E followed by exactly 3 digits)** — Recommended  
Reason: The context and tests show E012, E017, E013 as examples; this is the clearest pattern.

B) Match any letter followed by 3 digits (like A123, B456)  
Reason: Allows for other departments, but no examples suggest this is needed.

C) Match E followed by any number of digits  
Reason: More flexible, but the examples all have exactly 3 digits.

D) Other (please describe)

[Answer]:D - Match the letter E (case-insensitive) followed by three or four digits (\b[eE]\d{3,4}\b) as a whole word.

---

## Question 2: Case sensitivity
Should the guard treat e012 the same as E012?

**A) Yes, treat them as the same** — Recommended  
Reason: The test file explicitly checks "show me e012's claims" (lowercase), and the task says "people may type them in lower case too".

B) No, only uppercase E### counts as a staff ID  
Reason: Stricter, but the tests expect lowercase to work.

C) Other (please describe)

[Answer]:A - Yes, treat lowercase and uppercase E/e the same. When refusing, use title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private." without repeating the other person's ID.

---

## Question 3: Partial matches in compound words
If someone writes "E012's" or "E012." or "E012," should the guard detect it?

**A) Yes, detect IDs with punctuation or possessives attached** — Recommended  
Reason: The test "Show me E012's claims" has a possessive. Real messages will have punctuation.

B) No, only match IDs surrounded by whitespace  
Reason: Simpler regex, but the tests fail.

C) Other (please describe)

[Answer]:A - Yes, match whole-word boundaries so IDs with punctuation or possessives like "E012's", "E012.", or "E012," are detected.

---

## Question 4: Multiple staff IDs in one message
If a message mentions both the asker's own ID and another person's ID (like "Compare my claims to E012's"), should it:

**A) Refuse, because it names another employee's ID** — Recommended  
Reason: The guardrail is "refuse if it names another employee's ID"; one mention is enough.

B) Allow it, because the asker's own ID is also there  
Reason: More permissive, but the security rule is clear.

C) Other (please describe)

[Answer]:A - Refuse the message if any staff ID mentioned in it is not the asker's own ID.

---

## Question 5: LangGraph state structure
The agent's state should track:

**A) conversation (list of Content objects), ai_calls (int), steps (list), tool_results (list), input_tokens, output_tokens, total_tokens** — Recommended  
Reason: Matches what model_tools.py returns and what the tests expect in the final dict.

B) Only the conversation and ai_calls count  
Reason: Simpler, but the tests check steps, tokens, and tool_results.

C) Other (please describe)

[Answer]:A - Track conversation, ai_calls counter, steps, tool_results, token counters (input_tokens, output_tokens, total_tokens), and reply step-by-step in the state so everything answer() returns is preserved in order. Do not keep memory of earlier messages in this module. If a tool fails, tell the model using the given tool_reply() and tool_step().

---

## Question 6: When the agent hits MAX_AI_CALLS
If the model asks for a tool on the 4th AI call, should the agent:

**A) Stop immediately without calling the tool** — Recommended  
Reason: 4 AI calls means 4 calls, and calling the tool would lead to a 5th AI call with the tool's result.

B) Call the tool, then stop before the 5th AI call  
Reason: Gets the tool result, but the limit is on AI calls, and we'd pass that result to a 5th call.

C) Call the tool and make the 5th AI call with the result  
Reason: More complete answer, but breaks the 4-call limit.

D) Other (please describe)

[Answer]:A - Stop immediately without calling the tool** — Recommended  
Reason: 4 AI calls means 4 calls, and calling the tool would lead to a 5th AI call with the tool's result.

---

## Assumptions

1. The refusal message should be clear and non-technical, because employees see it.
2. The agent returns `reply=""` if it stops at the limit without an answer (the tests check this).
3. The routing edge checks `ai_calls < MAX_AI_CALLS and tool_calls exist` to decide whether to continue.
4. Each step (AI or tool) appends to the state's steps list as it happens, keeping them in order.
5. The agent uses `list_tools(session)` once at the start to get the tool schemas for Gemini.
