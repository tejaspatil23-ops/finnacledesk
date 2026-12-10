# Code Generation Plan - Module 3a

## Steps

### Step 1: Add the csv import
- [x] Add `import csv` to the imports section at the top of `finnacle_mcp_server/server.py`
- [x] Add `from pathlib import Path` to support file path handling

### Step 2: Create the empty Pydantic input model
- [x] Define class `GetMyExpenseClaimsInput(BaseModel)` with no fields
- [x] Place it after the `SearchHandbookInput` class and before the tool functions
- [x] Add a docstring: "The checked input of get_my_expense_claims. No fields: the model cannot specify an employee."

### Step 3: Write the tool function signature and docstring
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model that describes:
  - What the tool does (retrieves the authenticated employee's expense claims)
  - That it takes NO input parameters
  - What it returns: JSON list of claim objects, newest first by expense_date
  - All nine fields: claim_id (string), employee_id (string), expense_date (YYYY-MM-DD string), vendor (string), category (string), amount (number in rupees), status (string), decided_by (string or empty), submitted_on (YYYY-MM-DD string)

### Step 4: Implement asker identification and validation
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Check if asker_id is None
- [x] If None, raise `ValueError("No asker identified. The request metadata must include asker_id.")`

### Step 5: Implement CSV file reading with error handling
- [x] Define the CSV file path: `csv_path = Path("data/expense_claims.csv")`
- [x] Open the file with error handling using a try-except block
- [x] In the except block for FileNotFoundError, raise a clear error: `FileNotFoundError(f"Expense claims data file not found at {csv_path}")`
- [x] Use `csv.DictReader(file)` to read the CSV

### Step 6: Filter and process claims
- [x] Create an empty list to collect matching claims: `claims = []`
- [x] Loop through each row in the DictReader
- [x] Check if `row["employee_id"] == asker_id`
- [x] If match, create a claim dictionary with all nine fields from the CSV
- [x] Convert `row["amount"]` from string to int: `int(row["amount"])`
- [x] Keep all other fields as strings (including decided_by which may be empty)
- [x] Append the claim dictionary to the claims list

### Step 7: Sort claims by expense_date descending
- [x] Sort the claims list: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`
- [x] This puts the newest expense_date first (descending order)

### Step 8: Return JSON result
- [x] Return the claims as JSON: `return json.dumps(claims, ensure_ascii=False)`
- [x] The ensure_ascii=False allows proper UTF-8 encoding for international characters

## Verification After Implementation

After writing the code, I will:
1. Run `uv run pytest tests/test_module3a.py` and quote the full output
2. Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033
3. Run `uv run tools_check.py --as E012` and verify it shows EXP-0031, EXP-0027 in that order
4. Run `uv run check.py` and quote the results
5. Check all success criteria are met before marking as complete
