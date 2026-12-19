# Module 3a: Requirements

## Goal

Add the `get_my_expense_claims` tool to the MCP server so an employee can retrieve their own expense claims through the AI desk. This is the first tool that handles private employee data, so security is critical: an employee must only see their own claims, never anyone else's.

## Functional Requirements

### FR1: Return the asker's claims only
The tool returns all expense claims for the employee identified by `asker_id` in the request's `_meta`. Claims are sorted by `submitted_on` date, newest first. If the employee has no claims, return an empty JSON list `[]`.

**Test:** `uv run tools_check.py --as E017` returns only claim EXP-0033. `uv run tools_check.py --as E012` returns EXP-0031 and EXP-0027 in that order.

### FR2: Validate the employee exists
Before returning claims, check that `asker_id` exists in `data/employees.csv`. If the employee is not found, return an empty list (not an error). This validates that the asker is a real employee, which is important for a finance system handling sensitive data.

**Test:** `uv run tools_check.py --as E999` returns `[]` because E999 is not in employees.csv.

### FR3: Accept no inputs
The tool must have no input parameters, so the AI model has no way to specify an employee ID. The model writes a tool's arguments, so giving it an `employee_id` parameter would let it request anyone's claims. Use an empty Pydantic model to enforce this.

**Test:** The locked test `test_the_tool_takes_no_inputs` checks that the tool's input schema has no properties.

### FR4: Require the asker ID
If `asker_id` is missing from the request's `_meta`, the tool must fail with an error message containing the word "asker" (lowercase). This catches cases where the desk doesn't pass the context properly.

**Test:** The locked test `test_a_call_with_no_asker_is_refused` calls the tool without meta and checks that it fails with "asker" in the error message.

### FR5: Return complete claim data
Each claim in the JSON list includes all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates remain as YYYY-MM-DD strings. The `amount` field is a number (integer). Empty fields (like `decided_by` for pending claims) are empty strings.

**Test:** The locked test `test_each_claim_has_the_described_fields` checks that all 8 fields are present and that `expense_date` is formatted correctly.

## Guardrails

**G1: Private data isolation**
The tool reads `asker_id` from `ctx.request_context.meta.asker_id` using `getattr()`, never from an input parameter. The `_meta` object is set by the desk's runtime (`mcp_runtime.py`), not by the AI model, so the model cannot forge an identity or request another employee's data.

**How it's enforced:** The tool signature has no `employee_id` or similar parameter. The empty Pydantic input model blocks any attempt to pass arguments. The tool reads the asker internally with `getattr(ctx.request_context.meta, "asker_id", None)`.

**G2: No data leakage through logging**
The MCP server communicates with the desk over standard output using a JSON protocol. Any output to stdout corrupts that protocol and breaks the connection. All logging must go to standard error only.

**How it's enforced:** Use `logging.getLogger(__name__).info()` for logs, which writes to stderr. Never use `print()` without `file=sys.stderr`.

**G3: Employee validation**
Before returning any claims, the tool validates that `asker_id` exists in `data/employees.csv`. If the asker is not a known employee, the tool returns an empty list. This prevents data exposure through fake or malformed employee IDs.

**How it's enforced:** Load `data/employees.csv` and check if the asker's ID is in the `employee_id` column. If not found, return `[]` immediately without reading the claims file.

## Summary

This module adds one tool, `get_my_expense_claims`, that lets an employee see their expense claims. The tool enforces security by reading who is asking from the system (the `_meta` object), not from the AI model. It validates that the asker is a real employee, filters claims to show only theirs, and returns them sorted newest first. The tool has no input parameters, preventing the model from requesting another employee's data.
