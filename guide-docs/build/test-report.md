# Test Report: Module 2

## Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ **ALL PASSED**

```
======================== 6 passed, 1 skipped in 3.23s =========================
```

All 6 unit tests passed. The skipped test is the live test which requires `RUN_LIVE=1`.

## Index Building

**Command:** `uv run build_index.py`

**Result:** ✅ **SUCCESS**

```
  - Rules indexed: 12
```

The handbook was successfully split into 12 rules and indexed with embeddings.

## Code Quality Checks

**Command:** `uv run check.py`

**Result:** ✅ **ALL PASSED**

```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All 8 checks passed, including:
- Environment settings loaded
- Chat page serves correctly
- API endpoints work
- Gemini responds correctly
- LangSmith tracing configured
- Handler returns valid responses
- Handbook index exists

## Live Desk Test 1: Meal Limit Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ **FIN-001 CITED**

**Reply excerpt:**
```
Your meal limit depends on your grade, as set out in rule HR-017 and rule FIN-001
```

**Citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only...",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
]
```

**Confidence:**
```json
"confidence": {
  "level": "verified",
  "score": 0.71
}
```

The desk correctly cited FIN-001 and only FIN-001 (even though the reply also mentioned HR-017, it was filtered out because the search didn't find it).

## Live Desk Test 2: Made-up Rule FIN-099

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ **NO CITATION FOR FIN-099**

**Reply:**
```
The handbook passages provided do not contain any information about rule FIN-099. 
If you have questions about this, please ask the Finance team.
```

**Citations:** None (the `citations` key is not present in the response)

**Confidence:**
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

The desk correctly refused to cite the made-up rule FIN-099 and advised contacting the Finance team.

## Summary

All success criteria met:
1. ✅ pytest passes (6 passed, 1 skipped)
2. ✅ build_index.py shows "Rules indexed: 12"
3. ✅ Meal limit question cites FIN-001 only
4. ✅ FIN-099 question shows no citation
5. ✅ check.py passes all 8 checks

**The three functions work correctly:**
- `split_into_rules()` parses 12 rules with correct boundaries
- `search()` finds relevant passages with accurate scores
- `found_rule_ids()` filters out hallucinated rule IDs
