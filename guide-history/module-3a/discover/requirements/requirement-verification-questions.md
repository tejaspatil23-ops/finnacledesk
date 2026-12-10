# Requirement Verification Questions - Module 3a

## Question 1: CSV parsing approach
When reading `data/expense_claims.csv`, should the tool use Python's csv module or pandas?

A. Use csv.DictReader (simpler, no extra dependency)  
B. Use pandas (more features, already in project dependencies)  
C. Use pandas but only if it's already installed  
D. Other (please describe)

**Recommended:** A - csv.DictReader is simpler for this small file and avoids adding complexity.

[Answer]: A - Use csv.DictReader

---

## Question 2: Error handling for missing CSV file
What should happen if `data/expense_claims.csv` doesn't exist?

A. Raise an error that says the file is missing  
B. Return an empty list (no claims)  
C. Log a warning and return empty list  
D. Other (please describe)

**Recommended:** A - The file should always exist, so a missing file is a configuration error worth reporting.

[Answer]: A — Raise an error if the CSV file is missing.

---

## Question 3: Date field format in output
The CSV has dates like "2026-12-07". Should the output convert them or pass them through?

A. Pass through as strings in YYYY-MM-DD format (matches the requirement)  
B. Convert to ISO 8601 with time (2026-12-07T00:00:00Z)  
C. Convert to Unix timestamp  
D. Other (please describe)

**Recommended:** A - The requirement specifies YYYY-MM-DD, and the CSV already has this format.

[Answer]: A — Keep dates as strings in YYYY-MM-DD format.

---

## Question 4: Amount field format
The CSV has amounts like "4200". How should they appear in the JSON output?

A. As numbers (4200)  
B. As strings ("4200")  
C. As formatted currency strings ("₹4,200")  
D. Other (please describe)

**Recommended:** A - JSON numbers are easier for the model to work with and match standard practice.

[Answer]: A — Return amounts as numbers (e.g., 4200), without the ₹ symbol.

---

## Question 5: Sorting mechanism
Claims must come "newest first". What field determines this?

A. Sort by expense_date (when the expense occurred)  
B. Sort by submitted_on (when the claim was filed)  
C. Sort by claim_id (EXP-0033 is newer than EXP-0027)  
D. Other (please describe)

**Recommended:** B - submitted_on represents when the claim entered the system, which is the natural ordering.

[Answer]: A — Sort by expense_date, newest first.

---

## Question 6: Empty result behavior
What should the tool return when an employee has no claims (like E999 who doesn't exist)?

A. Empty list []  
B. JSON object with message: {"claims": [], "message": "No claims found"}  
C. Raise an error  
D. Other (please describe)

**Recommended:** A - Empty list is simplest and matches how search results work (no results = empty list) 

[Answer]: A — Return an empty list [] 

---

## Assumptions

1. **CSV format is stable:** The expense_claims.csv has a header row and all required fields (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on).

2. **No data validation needed:** The CSV data is trusted (no malformed dates, negative amounts, or missing required fields).

3. **All fields are included:** Every field from the CSV is returned in the JSON output, as the tests check for all eight fields.

4. **Single CSV file:** All claims are in one file, not split across multiple files or databases.

5. **No pagination needed:** The tool returns all claims for an employee (the test data shows employees have only 1-2 claims).

6. **Case-sensitive employee IDs:** Employee IDs like "E017" and "e017" are different (though the data only uses uppercase).
