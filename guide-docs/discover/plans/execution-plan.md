# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool.

**Why this file:** This is the MCP server where all tools live. The module prompt says "Add one tool to `finnacle_mcp_server/server.py`".

**What stays the same:** The existing imports, the `mcp` instance, the `asker_id_from()` helper function, and the `search_handbook` tool. These already work and must not change.

**What's added:**
- An empty Pydantic model class (like `GetMyExpenseClaimsInput`) to validate that the tool receives no input parameters
- The `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Has a comprehensive docstring describing what it returns (all eight fields with their formats)
  - Accepts a `ctx: Context` parameter to access request metadata
  - Reads the asker with `getattr(ctx.request_context.meta, "asker_id", None)`
  - Raises an error if asker_id is None
  - Opens and reads the CSV file at path `data/expense_claims.csv` using Python's `csv.DictReader`
  - Raises a clear error if the CSV file is missing (FileNotFoundError)
  - Filters rows where `employee_id` matches the asker
  - Converts the `amount` field from string to int for JSON output
  - Sorts by `expense_date` in descending order (newest first)
  - Returns the result as JSON using `json.dumps()`
  - Logs to stderr using the existing logger

## Tests to Run

### 1. `uv run pytest tests/test_module3a.py`
Seven locked tests that verify:
- The tool exists in the MCP server
- E017 sees only EXP-0033
- E012 sees EXP-0031 and EXP-0027 in that order (newest first)
- Each claim has all eight required fields
- The tool's input schema has no properties
- Calls without asker metadata are rejected
- Unknown employees (E999) get an empty list

### 2. `uv run tools_check.py --as E017`
Manual check that prints the claims for E017. Should show only EXP-0033.

### 3. `uv run tools_check.py --as E012`
Manual check that prints the claims for E012. Should show EXP-0031 and EXP-0027, in that order.

### 4. `uv run check.py`
System-wide validation that checks the entire project integrity.

## What Will Not Be Done

1. **No changes to `mcp_runtime.py`:** The module prompt says "You don't need to change it." It already passes `asker_id` in the metadata correctly.

2. **No changes to `tests/test_module3a.py`:** The module prompt says "They are locked: don't change them."

3. **No changes to the CSV data files:** `data/expense_claims.csv` and `data/employees.csv` are given data.

4. **No changes to `handler.py` or the chat page:** The module prompt says "Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool."

5. **No database or caching:** The tool reads the CSV file fresh on every call. For a production system with many claims, we'd use a database, but that's outside this module's scope.

6. **No claim validation or business logic:** The tool returns claims as-is from the CSV. It doesn't validate amounts, check status transitions, or enforce approval rules. That's the job of other systems.

## Order of Work

1. Write the empty Pydantic input model
2. Write the `get_my_expense_claims` function with its complete docstring
3. Implement the asker check and error handling
4. Implement CSV reading, filtering, and sorting
5. Run all four test commands and verify success
