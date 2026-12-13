# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Add an empty Pydantic model `GetMyExpenseClaimsInput` with no fields (just `pass`).
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes a `ctx: Context` parameter (FastMCP injects this).
  - Reads `asker_id` from `ctx.request_context.meta` using `getattr()`.
  - Raises `ValueError` if `asker_id` is None.
  - Logs the call to stderr with `logger.info()`.
  - Reads `data/expense_claims.csv` using `csv.DictReader`.
  - Filters rows where `employee_id == asker_id`.
  - Converts `amount` from string to integer.
  - Sorts by `expense_date` descending (newest first).
  - Returns the list as JSON string.

**Why this file:** This is where all MCP tools are defined. The existing `search_handbook` tool is the pattern to follow.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3a.py`
   - Verifies the tool exists, returns only the asker's claims, sorts correctly, has the right fields, takes no inputs, refuses calls without asker, and handles unknown employees.

2. **Integration tests:** 
   - `uv run tools_check.py --as E017` — should list only EXP-0033.
   - `uv run tools_check.py --as E012` — should list EXP-0031 and EXP-0027.

3. **Code quality:** `uv run check.py`
   - Confirms the desk's endpoints and Gemini integration still work.

## What We Will Not Do

- **No changes to `mcp_runtime.py`:** It already passes `asker_id` in the request's `_meta`.
- **No changes to `tests/test_module3a.py`:** The tests are locked.
- **No changes to data files:** `expense_claims.csv` and `employees.csv` are given.
- **No changes to `handler.py`:** Part 3b (later) will add the agent that decides when to call this tool.
- **No CSV writing:** The tool is read-only.
- **No authentication logic:** The desk's routes already identify the asker; the tool just reads that identity from meta.
- **No validation of employee_id format:** We trust that the desk passes valid employee IDs.

## Work Breakdown

This is one unit of work:
1. Add the empty input model.
2. Add the tool function with all logic (read asker, check for None, read CSV, filter, sort, return JSON).
3. Run the three test commands and verify all pass.

Estimated lines of code: ~40 lines (the existing `search_handbook` is ~15 lines; this tool needs CSV reading and sorting logic).
