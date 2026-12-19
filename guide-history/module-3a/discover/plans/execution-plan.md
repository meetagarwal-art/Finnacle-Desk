# Module 3a: Execution Plan

## Files to Change

### 1. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This includes:
- An empty Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces no inputs)
- A helper function to load and validate the employee from `data/employees.csv`
- A helper function to load claims from `data/expense_claims.csv`, filter by employee, and sort
- The `@mcp.tool()` decorated function with the full description for the AI model

**Why this file:** This is the MCP server where all tools are defined. The module prompt specifies adding the tool here, and the pattern is established by the existing `search_handbook` tool.

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already has all 7 tests:
1. `test_the_tool_exists` - verifies the tool is registered
2. `test_an_employee_sees_only_their_own_claims` - verifies E017 gets only EXP-0033
3. `test_claims_come_newest_first` - verifies E012's claims are sorted by submission date
4. `test_each_claim_has_the_described_fields` - verifies all 8 fields are present
5. `test_the_tool_takes_no_inputs` - verifies the input schema has no properties
6. `test_a_call_with_no_asker_is_refused` - verifies missing asker_id fails with appropriate error
7. `test_an_unknown_employee_gets_no_claims` - verifies E999 gets an empty list

These tests will verify all the requirements and guardrails.

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. `uv run tools_check.py --as E017` - must list EXP-0033 only
3. `uv run tools_check.py --as E012` - must list EXP-0031 and EXP-0027 in that order
4. `uv run check.py` - all lines must pass

## What Will Not Be Done

- No changes to `mcp_runtime.py` (already passes asker_id correctly)
- No changes to `handler.py` (this module is just the tool; part 3b will connect it to the agent)
- No changes to the locked test file `tests/test_module3a.py`
- No changes to the data files (`data/expense_claims.csv` and `data/employees.csv`)
- No new dependencies (CSV reading uses Python's built-in `csv` module)
- No authentication or authorization logic beyond checking employee existence (that's outside this module's scope)

## Order of Work

1. Add the empty Pydantic input model
2. Write the employee validation helper (loads employees.csv, checks if asker exists)
3. Write the claims loading helper (loads expense_claims.csv, filters, sorts by submitted_on descending)
4. Write the main tool function with the @mcp.tool() decorator and full docstring
5. Run all four test commands to verify
