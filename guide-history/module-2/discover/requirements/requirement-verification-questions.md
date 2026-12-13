# Requirement Verification Questions: Module 2

## Question 1: Handling malformed headings in split_into_rules()
If the handbook has text before the first rule heading (like the introduction section), what should happen to it?

**Options:**
- A) Skip it entirely and only return rules that match the RULE_ID_PATTERN
- B) Include it as a rule with a special ID like "INTRO-000"
- C) Raise an error if any text exists before the first rule
- D) Other (please describe)

**Recommended:** A — The pattern only matches actual rule headings, and the introduction isn't a rule.

[Answer]: A — The pattern only matches actual rule headings, and the introduction isn't a rule.

---

## Question 2: Score clamping in search()
When calculating score = 1 - distance, ChromaDB can return negative distances in rare cases. Should we:

**Options:**
- A) Clamp to 0.0 as the minimum (so scores stay in [0, 1])
- B) Trust ChromaDB and allow negative scores if they occur
- C) Raise an error if distance is negative
- D) Other (please describe)

**Recommended:** A — The requirement says "kept between 0 and 1", so clamp to that range.

[Answer]:A — The requirement says "kept between 0 and 1", so clamp to that range.

---

## Question 3: Rule ID matching in found_rule_ids()
Should the regex be case-sensitive when finding rule IDs in the reply?

**Options:**
- A) Yes, only match uppercase IDs like "FIN-001" (as RULE_ID pattern defines)
- B) No, also match lowercase like "fin-001"
- C) Match both but normalize to uppercase in the result
- D) Other (please describe)

**Recommended:** A — The handbook uses uppercase only, and Gemini will cite them as written.

[Answer]:A — The handbook uses uppercase only, and Gemini will cite them as written.

---

## Question 4: Duplicate rule IDs in found_rule_ids()
If the reply mentions "FIN-001" twice, should found_rule_ids() return it once or twice?

**Options:**
- A) Once — deduplicate and return each ID only the first time it appears
- B) Twice — return every occurrence in order
- C) Once, but track frequency for the caller
- D) Other (please describe)

**Recommended:** A — The requirement says "in the order the reply first names them", which implies deduplication.

[Answer]:A — The requirement says "in the order the reply first names them", which implies deduplication.

---

## Question 5: Empty search results
If ChromaDB returns fewer than TOP_K results (or zero results), should search():

**Options:**
- A) Return whatever ChromaDB found (could be an empty list)
- B) Raise an error if no results are found
- C) Return a default passage like "No rules found"
- D) Other (please describe)

**Recommended:** A — Return what's found; the handler decides what to do with an empty list.

[Answer]:A — Return what's found; the handler decides what to do with an empty list.

---

## Question 6: Whitespace in rule text
When extracting a rule's text (from heading end to next heading start), should we:

**Options:**
- A) Strip leading and trailing whitespace only
- B) Strip all extra blank lines but keep single line breaks
- C) Keep all whitespace exactly as it appears
- D) Other (please describe)

**Recommended:** A — The docstring says "with spaces trimmed", which means strip but preserve internal structure.

[Answer]:A — The docstring says "with spaces trimmed", which means strip but preserve internal structure.

---

## Assumptions

1. **The handbook format is stable**: All rules follow the pattern `### **RULEID Title**` with the ID and title in bold markers.

2. **ChromaDB is already configured**: The collection uses cosine distance (as build_index.py sets `"hnsw:space": "cosine"`).

3. **One passage per rule**: Each rule becomes exactly one passage in the index, so there's a 1:1 mapping between rule IDs and passages.

4. **Gemini cites rules by ID**: When the reply references a rule, it uses the exact format "FIN-001" (uppercase letters, hyphen, three digits).

5. **TOP_K is sufficient**: Returning 5 passages is enough context for Gemini to answer most questions.
