# Code Generation Plan: Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Use `re.finditer(RULE_ID_PATTERN, text)` to find all rule headings with their positions
- [x] Convert matches to a list to access them by index
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate the text slice: from match.end() to the start of the next heading (or end of text for the last rule)
- [x] Strip whitespace from the extracted text
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the complete list of rules

## Step 2: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Call `collection.query(query_embeddings=[embedding], n_results=TOP_K, include=["metadatas", "distances"])`
- [x] Extract the results from the query response (handle the nested list structure)
- [x] For each result, build a passage dict with metadata fields (rule_id, title, text, source)
- [x] Calculate score as `max(0.0, min(1.0, 1 - distance))` and add to passage dict
- [x] Return the list of passage dicts (already in best-first order from ChromaDB)

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Use `re.findall(RULE_ID, reply)` to extract all rule IDs mentioned in the reply
- [x] Build a set of rule IDs from the passages list: `{p["rule_id"] for p in passages}`
- [x] Filter the extracted IDs to keep only those in the found set
- [x] Remove duplicates while preserving order: use a set to track seen IDs, build result list
- [x] Return the filtered, deduplicated list

## Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py -v` and verify all tests pass
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Run `uv run check.py` and verify all checks pass

## Step 5: Run live desk tests
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099
- [x] Document the results in a test report with quoted output
