# Code Generation Plan - Module 4

## Overview

We will implement the body of `decide_claim()` in `claim_rules.py` by replacing the `raise NotImplementedError` line with approximately 60-70 lines of pure Python code. The function signature, docstring, and imports remain unchanged.

**File to modify:** `claim_rules.py` (ONLY this file)

**Function to implement:** `decide_claim(claim, rules, earlier_claims, today)`

**Strategy:** Build data structures once, run all three checks, apply decision logic, return result.

---

## Step 1: Helper Function for Vendor Normalization (Inside decide_claim)

**Purpose:** Normalize vendor strings to ignore case and extra spaces for duplicate detection.

**Location:** Define as a nested function inside `decide_claim()`, NOT at module level.

**Pseudocode:**
```
Inside decide_claim():
    function normalize_vendor(vendor: string) -> string:
        # Split on whitespace (handles spaces, tabs, newlines)
        # Join with single space (collapses multiple spaces)
        # Convert to lowercase (handles case differences)
        return " ".join(vendor.split()).lower()
```

**Example transformations:**
- `"Cafe Aroma"` → `"cafe aroma"`
- `"CAFE AROMA"` → `"cafe aroma"`
- `"Cafe  Aroma "` (two spaces, trailing space) → `"cafe aroma"`
- `"  CAFE   AROMA  "` (leading/trailing/multiple spaces) → `"cafe aroma"`

**Python code (nested inside decide_claim):**
```python
def normalize_vendor(vendor: str) -> str:
    """Normalize vendor for comparison: lowercase and collapse spaces."""
    return " ".join(vendor.split()).lower()
```

**Why nested:** Keeps the implementation focused on decide_claim(). The helper is only needed within this function, so it's defined locally rather than polluting the module namespace.

---

## Step 2: Build Duplicate Detection Set

**Purpose:** Create a set of (normalized_vendor, expense_date) tuples from earlier_claims for O(1) duplicate lookup.

**Pseudocode:**
```
earlier_set = empty set

for each earlier_claim in earlier_claims:
    vendor = earlier_claim["vendor"]
    date = earlier_claim["expense_date"]
    normalized = normalize_vendor(vendor)
    add (normalized, date) to earlier_set
```

**Python code (using set comprehension):**
```python
earlier_set = {
    (normalize_vendor(c["vendor"]), c["expense_date"]) 
    for c in earlier_claims
}
```

**Example:**
- Input: `earlier_claims = [{"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}]`
- Result: `earlier_set = {("cafe aroma", "2026-12-07")}`

**Why set:** O(1) membership testing. Checking `(vendor, date) in earlier_set` is instant, even with thousands of earlier claims.

---

## Step 3: Initialize Checks List

**Purpose:** Collect the results of all three checks for the return value.

**Pseudocode:**
```
checks = empty list
```

**Python code:**
```python
checks = []
```

**Structure:** Each check appended to this list will be a dict with four keys:
- `rule_id`: string (e.g., "FIN-001")
- `name`: string describing the rule (e.g., "Meal limit for grade")
- `checked`: string showing what was compared (e.g., "₹2600 against limit of ₹2500 for grade 3")
- `passed`: boolean (True if check passed, False if failed)

---

## Step 4: FIN-001 Meal Limit Check

**Purpose:** Verify the claim amount is at or under the meal limit for the employee's grade.

**Inputs:**
- `claim["amount"]` - float or int, e.g., 2600
- `claim["grade"]` - string, e.g., "3" or "" if unknown
- `rules["meal_limit"]` - dict, e.g., `{"1": 1500.0, "2": 2000.0, "3": 2500.0}`

**Logic:**
```
grade = claim["grade"]
meal_limits = rules["meal_limit"]

# Look up limit for this grade (returns None if not found)
limit = meal_limits.get(grade)

if limit is not None:
    # We have a known limit
    passed = (claim["amount"] <= limit)
    checked_message = f"₹{amount} against limit of ₹{limit} for grade {grade}"
else:
    # Unknown grade - no limit found
    passed = False
    checked_message = f"grade '{grade}' has no known meal limit"

append to checks:
    {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_message,
        "passed": passed
    }

# Store passed result for later decision logic
fin001_passed = passed
```

**Python code:**
```python
# FIN-001: Meal limit check
grade = claim["grade"]
meal_limits = rules["meal_limit"]
limit = meal_limits.get(grade)  # None if grade not in dict

if limit is not None:
    fin001_passed = claim["amount"] <= limit
    checked_msg = f"₹{claim['amount']:.2f} against limit of ₹{limit:.2f} for grade {grade}"
else:
    fin001_passed = False
    checked_msg = f"grade '{grade}' has no known meal limit"

checks.append({
    "rule_id": "FIN-001",
    "name": "Meal limit for grade",
    "checked": checked_msg,
    "passed": fin001_passed
})
```

**Test cases covered:**
- Amount == limit: `2500 <= 2500` → True (passes)
- Amount > limit: `2501 <= 2500` → False (fails)
- Unknown grade: `limit = None` → False (fails, goes to manager review)
- Different grades: Grade "1" uses 1500 limit, grade "2" uses 2000, grade "3" uses 2500

---

## Step 5: FIN-003 Deadline Check

**Purpose:** Verify the expense is at most 30 calendar days old.

**Inputs:**
- `claim["expense_date"]` - string in YYYY-MM-DD format, e.g., "2026-11-09"
- `today` - date object, e.g., `date(2026, 12, 9)`
- `rules["max_age_days"]` - int, 30

**Logic:**
```
# Parse expense_date string to date object
expense_date = date.fromisoformat(claim["expense_date"])

# Calculate age in calendar days
age_days = (today - expense_date).days

# Get the maximum allowed age
max_age = rules["max_age_days"]

# Check passes if age <= max_age
passed = (age_days <= max_age)

checked_message = f"expense from {claim['expense_date']} is {age_days} days old, limit is {max_age} days"

append to checks:
    {
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": checked_message,
        "passed": passed
    }

# Store passed result for later decision logic
fin003_passed = passed
```

**Python code:**
```python
# FIN-003: Deadline check
expense_date = date.fromisoformat(claim["expense_date"])
age_days = (today - expense_date).days
max_age = rules["max_age_days"]
fin003_passed = age_days <= max_age

checks.append({
    "rule_id": "FIN-003",
    "name": "Expense within deadline",
    "checked": f"expense from {claim['expense_date']} is {age_days} days old, limit is {max_age} days",
    "passed": fin003_passed
})
```

**Date math explained:**
- `date.fromisoformat("2026-11-09")` → `date(2026, 11, 9)`
- `date(2026, 12, 9) - date(2026, 11, 9)` → `timedelta(days=30)`
- `timedelta(days=30).days` → `30`

**Test cases covered:**
- Exactly 30 days old: `30 <= 30` → True (passes)
- 31 days old: `31 <= 30` → False (fails, refused by FIN-003)

---

## Step 6: FIN-008 Duplicate Check

**Purpose:** Verify no earlier claim exists with the same vendor and date.

**Inputs:**
- `claim["vendor"]` - string, e.g., "Cafe  Aroma " (may have extra spaces/caps)
- `claim["expense_date"]` - string, e.g., "2026-12-07"
- `earlier_set` - set of (normalized_vendor, expense_date) tuples built in Step 2

**Logic:**
```
# Normalize the current claim's vendor
normalized_vendor = normalize_vendor(claim["vendor"])

# Build the tuple to check
tuple_to_check = (normalized_vendor, claim["expense_date"])

# Check if this tuple exists in earlier claims set
is_duplicate = (tuple_to_check in earlier_set)

# Check passes if it's NOT a duplicate
passed = not is_duplicate

checked_message = f"vendor '{claim['vendor']}' on {claim['expense_date']} against earlier claims"

append to checks:
    {
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": checked_message,
        "passed": passed
    }

# Store passed result for later decision logic
fin008_passed = passed
```

**Python code:**
```python
# FIN-008: Duplicate check
normalized_vendor = normalize_vendor(claim["vendor"])
is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
fin008_passed = not is_duplicate

checks.append({
    "rule_id": "FIN-008",
    "name": "No duplicate claim",
    "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']} against earlier claims",
    "passed": fin008_passed
})
```

**Example:**
- Current claim: `{"vendor": "Cafe  Aroma ", "expense_date": "2026-12-07"}`
- Normalized: `"cafe aroma"`
- Check: `("cafe aroma", "2026-12-07") in earlier_set`
- If earlier_set contains `("cafe aroma", "2026-12-07")` from "CAFE AROMA" → is_duplicate = True → passed = False

**Test cases covered:**
- Different case/spaces: "CAFE AROMA" vs "Cafe  Aroma " → both normalize to "cafe aroma" → duplicate detected
- Same vendor, different date: Not in set → passes (not a duplicate)

---

## Step 7: Apply Decision Logic

**Purpose:** Determine decision and decided_by based on which checks passed/failed, following priority rules.

**Priority:**
1. **Duplicate (FIN-008)** - If duplicate found, refuse with FIN-008 (highest priority)
2. **Deadline (FIN-003)** - Else if past deadline, refuse with FIN-003
3. **All pass** - Else if all three checks pass, approve with AUTO-001
4. **Manager review** - Else (e.g., over meal limit, unknown grade), manager_review with ""

**Logic (using if-elif-else chain):**
```
if not fin008_passed:
    # Duplicate found - refuse immediately
    decision = "refused"
    decided_by = "FIN-008"
elif not fin003_passed:
    # Past deadline - refuse
    decision = "refused"
    decided_by = "FIN-003"
elif fin001_passed and fin003_passed and fin008_passed:
    # All three checks passed - approve automatically
    decision = "approved"
    decided_by = "AUTO-001"
else:
    # Something not clearly fine (e.g., over meal limit, unknown grade)
    # Send to manager review
    decision = "manager_review"
    decided_by = ""
```

**Python code:**
```python
# Decision logic with priority
if not fin008_passed:
    decision = "refused"
    decided_by = "FIN-008"
elif not fin003_passed:
    decision = "refused"
    decided_by = "FIN-003"
elif fin001_passed and fin003_passed and fin008_passed:
    decision = "approved"
    decided_by = "AUTO-001"
else:
    decision = "manager_review"
    decided_by = ""
```

**Decision flow chart:**
```
Start
  ↓
Is FIN-008 failed? (duplicate)
  Yes → decision="refused", decided_by="FIN-008" → Return
  No ↓
Is FIN-003 failed? (deadline)
  Yes → decision="refused", decided_by="FIN-003" → Return
  No ↓
Are all 3 checks passed?
  Yes → decision="approved", decided_by="AUTO-001" → Return
  No ↓
Otherwise (FIN-001 failed or unknown grade)
  → decision="manager_review", decided_by="" → Return
```

**Why this order:** 
- Duplicate is the strongest signal of potential fraud, so it takes precedence
- Deadline is a hard policy rule, so it's second
- Approval requires everything to be clearly fine (all three pass)
- Anything else (unclear cases like unknown grade, over limit) goes to human review

**Test cases covered:**
- Duplicate + late: Returns FIN-008 (duplicate wins)
- Just late: Returns FIN-003
- All pass: Returns AUTO-001
- Over limit: Returns manager_review with ""
- Unknown grade: Returns manager_review with ""

---

## Step 8: Return Result Dictionary

**Purpose:** Return the decision result in the format specified by the docstring contract.

**Structure:**
```
{
    "decision": string,      # One of: "approved", "refused", "manager_review"
    "decided_by": string,    # One of: "AUTO-001", "FIN-003", "FIN-008", ""
    "checks": list of dicts  # Three check dicts (FIN-001, FIN-003, FIN-008)
}
```

**Python code:**
```python
return {
    "decision": decision,
    "decided_by": decided_by,
    "checks": checks
}
```

**Example return values:**

**Case 1: All pass (approved)**
```python
{
    "decision": "approved",
    "decided_by": "AUTO-001",
    "checks": [
        {
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": "₹1200.00 against limit of ₹2500.00 for grade 3",
            "passed": True
        },
        {
            "rule_id": "FIN-003",
            "name": "Expense within deadline",
            "checked": "expense from 2026-12-07 is 2 days old, limit is 30 days",
            "passed": True
        },
        {
            "rule_id": "FIN-008",
            "name": "No duplicate claim",
            "checked": "vendor 'Cafe Aroma' on 2026-12-07 against earlier claims",
            "passed": True
        }
    ]
}
```

**Case 2: Over meal limit (manager review)**
```python
{
    "decision": "manager_review",
    "decided_by": "",
    "checks": [
        {
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": "₹2501.00 against limit of ₹2500.00 for grade 3",
            "passed": False
        },
        {
            "rule_id": "FIN-003",
            "name": "Expense within deadline",
            "checked": "expense from 2026-12-07 is 2 days old, limit is 30 days",
            "passed": True
        },
        {
            "rule_id": "FIN-008",
            "name": "No duplicate claim",
            "checked": "vendor 'Cafe Aroma' on 2026-12-07 against earlier claims",
            "passed": True
        }
    ]
}
```

**Case 3: Duplicate (refused)**
```python
{
    "decision": "refused",
    "decided_by": "FIN-008",
    "checks": [
        {
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": "₹1200.00 against limit of ₹2500.00 for grade 3",
            "passed": True
        },
        {
            "rule_id": "FIN-003",
            "name": "Expense within deadline",
            "checked": "expense from 2026-12-07 is 2 days old, limit is 30 days",
            "passed": True
        },
        {
            "rule_id": "FIN-008",
            "name": "No duplicate claim",
            "checked": "vendor 'Cafe Aroma' on 2026-12-07 against earlier claims",
            "passed": False
        }
    ]
}
```

**Case 4: Past deadline (refused)**
```python
{
    "decision": "refused",
    "decided_by": "FIN-003",
    "checks": [
        {
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": "₹1200.00 against limit of ₹2500.00 for grade 3",
            "passed": True
        },
        {
            "rule_id": "FIN-003",
            "name": "Expense within deadline",
            "checked": "expense from 2026-11-08 is 31 days old, limit is 30 days",
            "passed": False
        },
        {
            "rule_id": "FIN-008",
            "name": "No duplicate claim",
            "checked": "vendor 'Cafe Aroma' on 2026-11-08 against earlier claims",
            "passed": True
        }
    ]
}
```

---

## Complete Function Structure

**Final structure of `decide_claim()` with all steps:**

```python
def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.
    
    [Existing docstring stays unchanged]
    """
    # Helper function for vendor normalization
    def normalize_vendor(vendor: str) -> str:
        return " ".join(vendor.split()).lower()
    
    # Step 2: Build duplicate detection set
    earlier_set = {
        (normalize_vendor(c["vendor"]), c["expense_date"]) 
        for c in earlier_claims
    }
    
    # Step 3: Initialize checks list
    checks = []
    
    # Step 4: FIN-001 Meal Limit Check
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade)
    
    if limit is not None:
        fin001_passed = claim["amount"] <= limit
        checked_msg = f"₹{claim['amount']:.2f} against limit of ₹{limit:.2f} for grade {grade}"
    else:
        fin001_passed = False
        checked_msg = f"grade '{grade}' has no known meal limit"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_msg,
        "passed": fin001_passed
    })
    
    # Step 5: FIN-003 Deadline Check
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": f"expense from {claim['expense_date']} is {age_days} days old, limit is {max_age} days",
        "passed": fin003_passed
    })
    
    # Step 6: FIN-008 Duplicate Check
    normalized_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    fin008_passed = not is_duplicate
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']} against earlier claims",
        "passed": fin008_passed
    })
    
    # Step 7: Apply decision logic with priority
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        decision = "manager_review"
        decided_by = ""
    
    # Step 8: Return result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
```

**Line count:** Approximately 65 lines of implementation code (excluding docstring)

---

## Verification Checklist

After implementation, the code will be verified against these criteria:

### Code Structure
- [ ] Helper function `normalize_vendor()` is defined
- [ ] Duplicate detection set is built once at the start
- [ ] Checks list is initialized
- [ ] All three checks (FIN-001, FIN-003, FIN-008) are implemented
- [ ] Each check appends a dict with rule_id, name, checked, passed
- [ ] Decision logic uses if-elif-else with correct priority
- [ ] Return dict has decision, decided_by, checks

### Implementation Details
- [ ] Vendor normalization uses `" ".join(vendor.split()).lower()`
- [ ] Date parsing uses `date.fromisoformat()`
- [ ] Age calculation uses `(today - expense_date).days`
- [ ] Meal limit uses `.get(grade)` to handle unknown grades
- [ ] FIN-001 passes if `amount <= limit`
- [ ] FIN-003 passes if `age_days <= max_age`
- [ ] FIN-008 passes if `(vendor, date) not in earlier_set`

### Decision Priority
- [ ] Duplicate (FIN-008) checked first
- [ ] Deadline (FIN-003) checked second
- [ ] Approval requires all three checks to pass
- [ ] Manager review is the else case with decided_by=""

### Test Coverage
- [ ] All 12 unit tests pass
- [ ] Boundary conditions tested (exactly at limit, exactly 30 days)
- [ ] Unknown grade goes to manager review
- [ ] Vendor normalization works with case/space differences
- [ ] Duplicate beats deadline in priority

---

## File Modification Confirmation

**ONLY ONE FILE WILL BE MODIFIED:**

✅ **`claim_rules.py`**
- Replace line: `raise NotImplementedError("Module 4: fill in decide_claim()")`
- With: Implementation code shown above (~65 lines)
- Existing imports remain: `from datetime import date`
- Function signature remains unchanged
- Docstring remains unchanged

**NO OTHER FILES WILL BE MODIFIED:**
- ❌ No changes to `claim_decision.py`
- ❌ No changes to any test files
- ❌ No changes to data files
- ❌ No changes to any other .py files
- ❌ No new files created

**ZERO EXTERNAL DEPENDENCIES ADDED:**
- Uses only `datetime.date` (already imported)
- No new imports needed
- No AI calls, no file I/O, no database operations
- Pure Python standard library code only

---

## Summary

This code generation plan specifies:

1. **Exact logic:** 8 steps from helper function to return statement
2. **Three checks:** FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate)
3. **Return structure:** Dict with decision, decided_by, and list of three check dicts
4. **Decision priority:** if-elif-else chain: duplicate > deadline > all-pass > manager review
5. **File modification:** ONLY `claim_rules.py`, approximately 65 lines of implementation

The plan is ready for your review and approval.
