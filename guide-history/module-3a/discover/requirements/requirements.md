# Requirements: Module 3a — Private Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON, sorted newest first by expense date. The tool protects privacy: an employee sees only their own claims, never another employee's data.

## Functional Requirements

### FR1: Tool declaration and inputs
The tool is declared as `@mcp.tool()` in `finnacle_mcp_server/server.py`. It accepts zero input parameters. A Pydantic model with no fields enforces that the AI model cannot specify an employee_id in the tool's arguments.

**Test:** `test_the_tool_takes_no_inputs()` checks that `inputSchema` has no properties.

### FR2: Reading the asker's identity
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If `asker_id` is None or missing, the tool raises a ValueError with a message containing the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused()` calls the tool without meta and checks that `result.isError` is True and the error message mentions "asker".

### FR3: Loading expense claims
The tool reads `data/expense_claims.csv` using `Path(__file__).parent.parent / "data" / "expense_claims.csv"`. It filters rows where `employee_id` matches the asker_id, then sorts by `expense_date` in descending order (newest first).

**Test:** `test_claims_come_newest_first()` checks that E012's claims are returned as ["EXP-0031", "EXP-0027"], where EXP-0031 has expense_date 2026-12-02 and EXP-0027 has 2026-11-20.

### FR4: Returning only the asker's claims
The tool returns a JSON list of claim objects, one per matching row. Each object has these fields: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD string), `vendor`, `category`, `amount` (integer in rupees), `status`, `submitted_on` (YYYY-MM-DD string).

**Test:** `test_an_employee_sees_only_their_own_claims()` checks that E017 gets only ["EXP-0033"].  
**Test:** `test_each_claim_has_the_described_fields()` verifies all eight fields are present and `expense_date` has the correct format.

### FR5: Unknown employee behavior
If the asker_id has no claims in the CSV, the tool returns an empty list `[]`, not an error.

**Test:** `test_an_unknown_employee_gets_no_claims()` checks that E999 gets `[]`.

### FR6: Tool description for the AI model
The tool's docstring describes what it returns, the format of each field, and that it takes no input. This tells the AI model when to use the tool and what data to expect.

**Test:** Manual inspection of the docstring and `test_the_tool_exists()` confirming the tool is listed.

### FR7: Logging
The tool logs to stderr using `logger.info("get_my_expense_claims called by %s", asker_id)`, matching the pattern in `search_handbook`.

**Test:** Manual inspection of logs during test runs.

## Guardrails

**G1: No employee can see another's claims.**  
The tool reads `asker_id` from the system context (`ctx.request_context.meta`), never from user input or the AI model's arguments. The Pydantic input model has no fields, so the model cannot pass an employee_id. The CSV filter uses only the asker_id from meta.

**Enforcement:** The input schema is an empty Pydantic model. The filter in the code is `row["employee_id"] == asker_id` where `asker_id` comes only from `getattr(ctx.request_context.meta, "asker_id", None)`.

**G2: Calls without an asker are refused.**  
If `asker_id` is None, the tool raises an exception before reading any data. This prevents anonymous queries.

**Enforcement:** The first check in the tool is `if asker_id is None: raise ValueError("...")`.

**G3: No secrets leak to stdout.**  
The tool logs only to stderr (using `logger.info`), never to stdout. The MCP server uses stdout for protocol messages, so a print statement would break the connection.

**Enforcement:** Code review confirms no `print()` calls, only `logger.info()`.

## How Requirements Are Tested

- **Unit tests:** `uv run pytest tests/test_module3a.py` runs seven tests covering tool existence, privacy (only own claims), sorting, field format, no inputs, missing asker error, and unknown employee behavior.
  
- **Integration tests:** `uv run tools_check.py --as E017` and `--as E012` call the tool through the full MCP runtime stack and verify the returned claim IDs.

- **Code quality:** `uv run check.py` confirms the desk's endpoints and Gemini integration still work after adding the tool.
