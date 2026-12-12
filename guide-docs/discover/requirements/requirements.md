# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of Gemini's general knowledge. The desk searches the handbook for rules relevant to the question, gives those passages to Gemini as context, and shows as sources only the rules that the search actually found.

## Functional Requirements

### FR1: Parse the handbook into individual rules
The function `split_into_rules()` must split the handbook text into 12 separate rule passages. Each rule starts with a heading that matches the pattern `### **RULEID Title**` (for example, `### **FIN-001 Meals**`). Each passage contains:
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `title`: the rule's short name (e.g., "Meals")
- `text`: the rule's content from the end of its heading to the start of the next heading, with leading and trailing whitespace stripped
- `full_content`: the complete text to embed, formatted as `"{rule_id} {title}\n\n{text}"`

Text before the first rule heading (such as the handbook introduction) is skipped.

**Test:** `split_into_rules()` returns exactly 12 rules when given the saved handbook. The rule FIN-001 has title "Meals", its text contains "2,500", and its text does not contain "FIN-003".

### FR2: Find the closest handbook passages by meaning
The function `search()` must find the TOP_K (5) handbook passages closest to the question by semantic similarity. It embeds the question using `embed_question()`, queries the ChromaDB collection using `open_collection()`, and returns passages sorted best-match first. Each passage includes the rule's metadata (rule_id, title, text, source) plus a `score` field: 1 minus the cosine distance from ChromaDB, clamped to the range [0, 1].

**Test:** A fake index with four rules and a fake embedder that points at FIN-003 returns FIN-003 as the first passage, with a score above 0.99. All returned passages have scores in descending order, all between 0 and 1.

### FR3: Show only rule IDs the search actually found
The function `found_rule_ids()` must extract rule IDs from Gemini's reply and filter them to only those the search found. Rule IDs match the pattern `[A-Z]+-\d{3}` (uppercase letters, hyphen, three digits). An ID that Gemini makes up (like FIN-099) but that wasn't in the search results is never returned. IDs appear in the order the reply first mentions them, with duplicates removed.

**Test:** When the reply says "Per FIN-099 and FIN-001, meals are covered (FIN-001)" and the passages contain only FIN-001 and FIN-003, the function returns `["FIN-001"]`. When a live question asks "What is my meal limit?", the desk cites FIN-001 and no made-up IDs.

## Guardrails

**G1: No hallucinated sources**  
A rule ID that the search didn't find must never appear in the citations list. `found_rule_ids()` enforces this by checking every ID in the reply against the passages list and dropping any that don't match. This is plain Python string matching, not an AI call.

**G2: No rule text leakage between rules**  
Each rule's text must end before the next rule's heading starts, so rules don't swallow each other's content. `split_into_rules()` enforces this by finding all heading positions and slicing the text between consecutive headings.

**G3: Score accuracy**  
Search scores represent how well a passage matches the question, from 0 (no match) to 1 (perfect match). The score is calculated as `1 - distance` where distance is ChromaDB's cosine distance, clamped to [0, 1] to handle any edge cases.

## How Requirements Are Tested

- **Unit tests** (`tests/test_module2.py`): Test each function with fake data (no API key needed). All tests must pass.
- **Index building** (`uv run build_index.py`): Must end with "Rules indexed: 12", confirming the handbook splits correctly.
- **Live desk test** (`uv run ask.py`): The meal limit question must cite FIN-001. A question about the made-up rule FIN-099 must show no citation for it.
- **Code quality** (`uv run check.py`): All linting and formatting checks must pass.
