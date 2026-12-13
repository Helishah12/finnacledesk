# Code Generation Plan: Module 3a

## Steps

### 1. Import statements
- [x] Add `import csv` at the top of `finnacle_mcp_server/server.py` (after the existing imports).
- [x] Add `from pathlib import Path` if not already present.

**Why:** We need `csv.DictReader` to read the CSV file, and `Path` to construct the file path relative to the server module.

### 2. Define the empty input model
- [x] Add a Pydantic model `GetMyExpenseClaimsInput` with no fields (just `pass` in the body).
- [x] Place it after the existing `SearchHandbookInput` model, before the tool function.

**Why:** The test `test_the_tool_takes_no_inputs()` checks that `inputSchema` has no properties. An empty Pydantic model enforces this, preventing the AI model from passing any arguments.

### 3. Define the tool function signature and docstring
- [x] Add `@mcp.tool()` decorator.
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`.
- [x] Write a docstring that describes:
  - What the tool returns (JSON list of the employee's own expense claims).
  - That it takes no input.
  - Each field in the returned claims: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (integer in rupees), status, submitted_on (YYYY-MM-DD).
  - That claims are sorted newest first by expense_date.

**Why:** The docstring is what the AI model sees, so it must clearly describe the tool's behavior and output format. The `Context` parameter gives us access to `request_context.meta`.

### 4. Read and validate the asker_id
- [x] Read `asker_id` using `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`.
- [x] Check if `asker_id is None` and raise `ValueError("No asker_id in request")` if true.

**Why:** The test `test_a_call_with_no_asker_is_refused()` expects `result.isError` to be True when meta has no asker, and the error message must contain "asker". Using `getattr()` is required because meta is an object, not a dict.

### 5. Log the call
- [x] Add `logger.info("get_my_expense_claims called by %s", asker_id)`.

**Why:** Matches the existing pattern in `search_handbook` and helps with debugging. Logs go to stderr, not stdout.

### 6. Build the CSV file path
- [x] Construct `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`.

**Why:** `Path(__file__)` is `finnacle_mcp_server/server.py`, so `.parent.parent` goes up to the project root, then we navigate to `data/expense_claims.csv`. This works regardless of the current working directory.

### 7. Read and filter the CSV
- [x] Open the CSV file with `csv_path.open("r", encoding="utf-8")`.
- [x] Use `csv.DictReader(file)` to read rows as dictionaries.
- [x] Filter rows where `row["employee_id"] == asker_id`.
- [x] For each matching row, convert `row["amount"]` from string to `int(row["amount"])`.
- [x] Store filtered claims in a list.

**Why:** DictReader gives us each row as a dict with column names as keys. The test `test_an_employee_sees_only_their_own_claims()` verifies we return only the asker's claims. Converting amount to int satisfies the requirement that amounts are numbers, not strings.

### 8. Sort the claims by expense_date descending
- [x] Sort the claims list using `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`.

**Why:** The test `test_claims_come_newest_first()` checks that E012's claims are ["EXP-0031", "EXP-0027"], and EXP-0031 has a later expense_date (2026-12-02) than EXP-0027 (2026-11-20). Sorting by expense_date descending achieves this.

### 9. Return the claims as JSON
- [x] Return `json.dumps(claims, ensure_ascii=False)`.

**Why:** The tool must return a string (FastMCP sends this to the client). The test `test_each_claim_has_the_described_fields()` expects JSON that can be parsed into a list of dicts. `ensure_ascii=False` preserves Unicode characters in vendor names.

### 10. Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass.
- [x] Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033.
- [x] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027.
- [x] Run `uv run check.py` and verify every check passes.

**Why:** These are the success criteria. All must pass before the module is done.
