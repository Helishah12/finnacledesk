g# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text: str) -> list[dict]`

This function parses the cleaned handbook text and splits it into individual rule passages. The function will:
- Use `re.finditer()` with the given `RULE_ID_PATTERN` to find all rule headings
- Extract the rule_id (group 1) and title (group 2) from each match
- Slice the text between consecutive headings to get each rule's content
- Strip whitespace from the rule text
- Build the full_content as `"{rule_id} {title}\n\n{text}"`
- Return a list of dicts, one per rule, in the order they appear in the handbook

**Lines affected:** Approximately 20-30 lines to replace the `NotImplementedError`

### 2. `handbook_search.py`
**Functions to implement:** `search(question: str) -> List[dict]` and `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**search()** will:
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the ChromaDB collection
- Use `collection.query()` with the question embedding, requesting TOP_K results
- Extract the passages from the query result
- Calculate score as `max(0.0, min(1.0, 1 - distance))` for each passage
- Return passages sorted best-first with all metadata plus the score field

**found_rule_ids()** will:
- Use `re.findall()` with the `RULE_ID` pattern to extract all rule IDs from the reply
- Build a set of rule IDs that appear in the passages list
- Filter the extracted IDs to keep only those in the found set
- Remove duplicates while preserving first-occurrence order
- Return the filtered list

**Lines affected:** Approximately 40-50 lines total to replace both `NotImplementedError` statements

## Tests to Run

The module's tests are already written in `tests/test_module2.py` (locked, don't change). They cover:
1. Splitting the handbook into 12 rules
2. Each rule has correct id, title, text boundaries
3. Search returns closest passages in score order
4. Scores are between 0 and 1
5. Only real rule IDs appear in citations
6. Made-up rule IDs like FIN-099 are filtered out

Additional validation:
- `uv run build_index.py` must complete and show "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099
- `uv run check.py` must pass all checks

## What Will Not Be Done

- **No changes to the given helpers**: `open_collection()`, `embed_question()`, the download, embedding, or storing logic remain as-is
- **No changes to handler.py**: It already calls the search functions correctly
- **No changes to the UI or main.py**: The chat interface already works
- **No changes to the locked test file**: `tests/test_module2.py` stays exactly as written
- **No new features**: Only the three required functions; suggestions for improvements come at Finish

## Unit of Work

This is one deliverable: three functions that enable RAG (Retrieval-Augmented Generation) over the handbook. The functions work together: split creates passages, search finds relevant ones, found_rule_ids filters citations.
