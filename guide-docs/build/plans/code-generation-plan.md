# Module 3a: Code Generation Plan

## File: `finnacle_mcp_server/server.py`

### Step 1: Add the import for csv module
- [x] Add `import csv` at the top with the other imports
- [x] Add `from pathlib import Path` if not already present

### Step 2: Define the empty Pydantic input model
- [x] Create class `GetMyExpenseClaimsInput(BaseModel)` with no fields
- [x] Place it after the existing `SearchHandbookInput` model
- [x] Add a docstring: "Empty input model: get_my_expense_claims takes no arguments."

### Step 3: Write the employee validation helper
- [x] Create function `def _employee_exists(employee_id: str) -> bool:`
- [x] Load `data/employees.csv` relative to the project root
- [x] Read the CSV and check if `employee_id` appears in the `employee_id` column
- [x] Return `True` if found, `False` if not
- [x] Handle file not found gracefully (log error to stderr, return False)

### Step 4: Write the claims loading and filtering helper
- [x] Create function `def _load_claims_for(employee_id: str) -> list[dict]:`
- [x] Load `data/expense_claims.csv` relative to the project root
- [x] Read the CSV into a list of dictionaries using `csv.DictReader`
- [x] Filter to keep only rows where `row["employee_id"] == employee_id`
- [x] Convert the `amount` field from string to int for each claim
- [x] Sort the filtered claims by `submitted_on` descending (newest first)
- [x] Return the sorted list
- [x] Handle file not found gracefully (log error to stderr, return empty list)

### Step 5: Write the main tool function
- [x] Create function with signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Add the `@mcp.tool()` decorator above it
- [x] Write the docstring with the full description for the AI model:
  - What it returns: JSON list of expense claims
  - Each field: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees, as a number), status, decided_by, submitted_on (YYYY-MM-DD)
  - That it takes no input
  - That it returns only the claims of the employee who is asking
- [x] Inside the function:
  - Read asker_id with `getattr(ctx.request_context.meta, "asker_id", None)`
  - If asker_id is None, raise `ValueError("Cannot retrieve claims: asker not identified")`
  - Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
  - Call `_employee_exists(asker_id)` to validate
  - If the employee doesn't exist, return `json.dumps([])`
  - Call `_load_claims_for(asker_id)` to get the claims
  - Return `json.dumps(claims, ensure_ascii=False)`

### Step 6: Verify the implementation
- [x] Run `uv run pytest tests/test_module3a.py` and confirm all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 then EXP-0027
- [x] Run `uv run check.py` and confirm every line passes
