# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims and nothing else. The tool enforces data isolation: each employee sees only their claims, with no way for the AI model to access another employee's data.

## Functional Requirements

### FR1: Tool returns only the asker's claims
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker, newest first (sorted by `expense_date` descending). Each claim is returned as a JSON object with all eight CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` - E017 gets only EXP-0033.

### FR2: Claims are sorted newest first
Claims are sorted by the `expense_date` field in descending order (most recent expense first).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` - E012's claims appear as [EXP-0031, EXP-0027].

### FR3: Each claim includes all required fields
Every claim in the output includes all eight fields from the CSV. Dates appear as YYYY-MM-DD strings. Amounts are JSON numbers representing rupees.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` - checks all eight fields are present and expense_date is "2026-12-07".

### FR4: Tool accepts no inputs
The tool's input schema has no properties. The AI model cannot pass any arguments, including employee ID.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` - checks inputSchema has no properties.

### FR5: Unknown employees get empty results
When an employee ID in the asker metadata doesn't match any claims, return an empty list (not an error).

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` - E999 gets [].

## Guardrails (What Must Never Happen)

### GR1: The model cannot choose which employee's claims to retrieve
**Risk:** If the tool accepted an employee_id parameter, the AI model could ask for any employee's claims, breaking data isolation.

**Enforcement:** The tool uses a Pydantic model with no fields to validate its (empty) input. The input schema reported to the model has no properties. The model cannot construct a tool call with an employee_id argument.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` - schema validation.

### GR2: The asker identity comes from the system, never from the model
**Risk:** If the asker came from a tool argument, the model could impersonate employees.

**Enforcement:** The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The desk sets this metadata through `mcp_runtime.py`'s `call_tool()` function. The model never sees or controls this value.

**Test:** Code review of the tool implementation confirms it reads from meta, not from arguments.

### GR3: Calls without an asker are rejected
**Risk:** If a call with no asker succeeded, the system couldn't enforce data isolation.

**Enforcement:** When `asker_id` is None, the tool raises an error immediately, before reading any data. The error message states that the asker is missing.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` - checks isError is True and message mentions "asker".

## How Requirements Are Tested

1. **Unit tests:** `uv run pytest tests/test_module3a.py` runs seven test functions covering all requirements and guardrails.

2. **Manual tool checks:** `uv run tools_check.py --as E017` and `--as E012` call the tool through the real MCP server and print the results, verifying filtering and sorting in the actual runtime environment.

3. **System check:** `uv run check.py` validates the overall system integrity.
