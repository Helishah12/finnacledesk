# Requirements Verification Questions: Module 3a

## Q1: Error response format
When a call has no asker_id in _meta, should the tool raise a Python exception (which MCP wraps into isError=True), or should it return a successful response with an empty list or error object?

A. Raise a Python exception (the test checks result.isError, so this matches)  
B. Return an empty list []  
C. Return a JSON error object like {"error": "No asker"}  
D. Other (please describe)

**Recommended:** A — The test expects `result.isError` to be True, which happens when the tool raises an exception.

[Answer]:A — The test expects `result.isError` to be True, which happens when the tool raises an exception.

---

## Q2: Unknown employee behavior
If the asker_id exists but has no claims in the CSV (like E999 in the test), should we:

A. Return an empty list [] (the test expects this)  
B. Raise an error saying "Employee not found"  
C. Check if the employee exists in employees.csv first, then return [] if they have no claims  
D. Other (please describe)

**Recommended:** A — The test `test_an_unknown_employee_gets_no_claims()` expects an empty list, not an error.

[Answer]:A — The test `test_an_unknown_employee_gets_no_claims()` expects an empty list, not an error.

---

## Q3: Date sorting
When sorting claims newest first, should we sort by expense_date or by submitted_on?

A. Sort by expense_date (when the expense happened)  
B. Sort by submitted_on (when the claim was filed)  
C. Sort by claim_id (EXP-0031 comes after EXP-0027)  
D. Other (please describe)

**Recommended:** A — The test checks that E012's claims come as ["EXP-0031", "EXP-0027"], and EXP-0031 has expense_date 2026-12-02 while EXP-0027 has 2026-11-20, so sorting by expense_date descending gives that order.

[Answer]:A — The test checks that E012's claims come as ["EXP-0031", "EXP-0027"], and EXP-0031 has expense_date 2026-12-02 while EXP-0027 has 2026-11-20, so sorting by expense_date descending gives that order.

---

## Q4: CSV file location
The data files are at `data/expense_claims.csv` and `data/employees.csv`. Should the tool:

A. Read from `../data/expense_claims.csv` relative to the server.py file  
B. Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"`  
C. Use an absolute path from an environment variable  
D. Other (please describe)

**Recommended:** B — This makes the path work regardless of where the MCP server is started from, following Python best practices.

[Answer]:B — This makes the path work regardless of where the MCP server is started from, following Python best practices.

---

## Q5: Logging verbosity
When the tool is called, what should be logged to stderr?

A. Just the asker_id, like search_handbook does: `logger.info("get_my_expense_claims called by %s", asker_id)`  
B. The asker_id and how many claims were found  
C. Nothing (no logging)  
D. Other (please describe)

**Recommended:** A — Matches the existing pattern in `search_handbook`, keeping consistency.

[Answer]:A — Matches the existing pattern in `search_handbook`, keeping consistency.

---

## Q6: Amount field format
The CSV has amounts like "650" and "4200". Should the tool return them as:

A. Numbers (integers): `{"amount": 4200}`  
B. Strings: `{"amount": "4200"}`  
C. Formatted strings with rupee symbol: `{"amount": "₹4200"}`  
D. Other (please describe)

**Recommended:** A — Numbers are easier for the AI model to compare and calculate with. The description will say "amounts in rupees" so the model knows the unit.

[Answer]:A — Numbers are easier for the AI model to compare and calculate with. The description will say "amounts in rupees" so the model knows the unit.

---

## Assumptions

1. **CSV format is stable:** The CSV files have headers and use comma separators, with no quoted fields containing commas.

2. **All dates are valid:** The CSV dates are already in YYYY-MM-DD format and don't need validation or conversion.

3. **Tool runs in the same process context as the rest of the server:** So it can use `Path(__file__)` to find the data directory.

4. **No concurrent writes to the CSV:** Since this is a learning module with static test data, the tool can read the CSV on each call without worrying about file locking or stale data.

5. **Empty Pydantic model is sufficient:** A Pydantic model with no fields (just `pass`) will satisfy the test that checks `inputSchema` has no properties.
