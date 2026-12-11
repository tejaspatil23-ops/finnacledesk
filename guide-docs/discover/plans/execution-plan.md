# Execution Plan - Module 4

## Files to Change

### 1. `claim_rules.py` (ONLY file to be modified)
**What changes:** Replace the `raise NotImplementedError` line in the `decide_claim()` function with the implementation of the three Finance rules.

**Why this file:** The module prompt says "Fill in `decide_claim()` in `claim_rules.py`" and "Change only `claim_rules.py`". This is the contract: the function signature and docstring are already defined, we just implement the body.

**What stays the same:** 
- The function signature: `def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict`
- The docstring describing the contract
- The `from datetime import date` import at the top (already present)
- Everything outside the function body

**What's added inside the function:**
1. Build a set of (normalized_vendor, expense_date) tuples from earlier_claims for O(1) duplicate lookup
2. Initialize an empty checks list to collect the three check results
3. Check FIN-001: Look up meal limit for the grade, compare amount, record check
4. Check FIN-003: Parse expense_date to date object, calculate age in days, record check
5. Check FIN-008: Normalize the claim's vendor, check if (vendor, date) is in the earlier set, record check
6. Apply decision logic based on which checks passed/failed
7. Return the result dict with decision, decided_by, and checks

## Files That Will NOT Change

### Given Files (Read-Only)
- `claim_decision.py` - Gathers data and calls decide_claim, adds desk guardrails
- `receipt_reader.py` - Reads receipt photos with Gemini
- `receipt_flow.py` - Confirm, correct, cancel flow
- `claims_store.py` - Claims database operations
- `handler.py` - Main message handler
- `data/rule_card.csv` - Finance rules data
- `data/employees.csv` - Employee data
- `data/expense_claims.csv` - Existing claims (from Module 3a)

### Test Files (Locked)
- `tests/test_module4.py` - 12 unit tests for decide_claim (LOCKED: cannot change)
- `tests/test_module3a.py` - Module 3a regression tests (from earlier)
- `tests/test_module2.py` - Module 2 regression tests (if exists)
- `tests/test_module1.py` - Module 1 regression tests (if exists)

**Why locked:** The module prompt says "They are locked: don't change them. If you want an extra test, add it in a new file." Tests define the contract; implementation must satisfy them, not the other way around.

## Implementation Details

### Step 1: Build the duplicate detection set (FIN-008 preparation)
Build once at the start for O(1) lookup efficiency.

```python
# Normalize vendor: lowercase and collapse spaces
def normalize_vendor(vendor: str) -> str:
    return " ".join(vendor.split()).lower()

# Build set of (normalized_vendor, expense_date) from earlier claims
earlier_set = {
    (normalize_vendor(c["vendor"]), c["expense_date"]) 
    for c in earlier_claims
}
```

**Why:** The docstring says "Build a set of (vendor, date) pairs from earlier_claims, so each check is one lookup." The requirement says vendors match "ignoring capitals and extra spaces" so we normalize with lowercase and `split()`+`join()` to collapse spaces.

### Step 2: Initialize checks list
```python
checks = []
```

**Why:** We need to collect all three check results to return in the result dict. All checks run before making a decision.

### Step 3: FIN-001 Meal Limit Check
```python
# Get the meal limit for the employee's grade
grade = claim["grade"]
meal_limits = rules["meal_limit"]
limit = meal_limits.get(grade)  # Returns None if grade not found

# Determine if check passes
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

**Why:** 
- Use `.get(grade)` to handle unknown grades (returns None)
- Check passes if `amount <= limit` (at or under the limit)
- Unknown grade fails the check (not clearly fine)
- Record what was compared for auditability

### Step 4: FIN-003 Deadline Check
```python
# Parse expense_date string to date object
expense_date = date.fromisoformat(claim["expense_date"])

# Calculate age in calendar days
age_days = (today - expense_date).days

# Check passes if age <= max_age_days (30)
max_age = rules["max_age_days"]
fin003_passed = age_days <= max_age

checks.append({
    "rule_id": "FIN-003",
    "name": "Expense within deadline",
    "checked": f"expense from {claim['expense_date']} is {age_days} days old, limit is {max_age} days",
    "passed": fin003_passed
})
```

**Why:**
- Use `date.fromisoformat()` to parse YYYY-MM-DD string
- Subtract dates to get timedelta, extract `.days` for integer day count
- 30 days passes (<=), 31 days fails (>)
- Record the actual age and limit for verification

### Step 5: FIN-008 Duplicate Check
```python
# Normalize the current claim's vendor
normalized_vendor = normalize_vendor(claim["vendor"])

# Check if (vendor, date) pair exists in earlier claims
is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
fin008_passed = not is_duplicate

checks.append({
    "rule_id": "FIN-008",
    "name": "No duplicate claim",
    "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']} against earlier claims",
    "passed": fin008_passed
})
```

**Why:**
- Normalize current vendor same way as earlier vendors
- Check membership in set (O(1) operation)
- Duplicate means check fails
- Record vendor and date checked

### Step 6: Determine decision based on check results
```python
# Apply decision logic with priority:
# 1. Duplicate refuses (FIN-008)
# 2. Deadline refuses (FIN-003)
# 3. All pass approves (AUTO-001)
# 4. Otherwise manager review

if not fin008_passed:
    # Duplicate found - refuse
    decision = "refused"
    decided_by = "FIN-008"
elif not fin003_passed:
    # Past deadline - refuse
    decision = "refused"
    decided_by = "FIN-003"
elif fin001_passed and fin003_passed and fin008_passed:
    # All three checks passed - approve
    decision = "approved"
    decided_by = "AUTO-001"
else:
    # Something not clearly fine (e.g., over meal limit, unknown grade) - manager review
    decision = "manager_review"
    decided_by = ""
```

**Why:**
- Duplicate has highest priority (checked first in if-elif chain)
- Then deadline failure
- Approval only if ALL three pass (strict AND condition)
- Anything else (like meal limit failure) goes to manager review with empty decided_by
- This matches the docstring: "refused" with FIN-008 if duplicate, else FIN-003 if late, else "approved" only if all pass, else "manager_review"

### Step 7: Return result
```python
return {
    "decision": decision,
    "decided_by": decided_by,
    "checks": checks
}
```

**Why:** This is the contract specified in the docstring. The result has exactly these three keys.

## Order of Work

1. **Read the current claim_rules.py** to understand the existing structure
2. **Write the helper function** `normalize_vendor()` inside decide_claim (or as a module-level function)
3. **Build the earlier_set** from earlier_claims
4. **Initialize checks list**
5. **Implement FIN-001 check** (meal limit)
6. **Implement FIN-003 check** (deadline)
7. **Implement FIN-008 check** (duplicate)
8. **Implement decision logic** (determine decision and decided_by)
9. **Return result dict**
10. **Verify implementation** with all tests

## Verification Strategy

### 1. Module 4 Unit Tests
**Command:** `uv run pytest tests/test_module4.py -v`

**What it tests:** All 12 unit tests for decide_claim:
- `test_a_claim_that_passes_all_three_rules_is_approved` - Basic approval case
- `test_exactly_at_the_meal_limit_passes` - Boundary: amount == limit
- `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` - Boundary: amount > limit
- `test_the_limit_depends_on_the_grade` - Different grades have different limits
- `test_no_known_limit_for_the_grade_goes_to_the_manager` - Unknown grade handling
- `test_thirty_days_old_passes` - Boundary: age == 30
- `test_thirty_one_days_old_is_refused_by_fin_003` - Boundary: age == 31
- `test_a_duplicate_is_refused_by_fin_008` - Duplicate with vendor normalization
- `test_same_vendor_on_another_day_is_not_a_duplicate` - Same vendor, different date
- `test_a_duplicate_wins_over_the_deadline` - Priority: duplicate > deadline
- `test_each_check_says_what_was_compared` - Check structure validation

**Expected output:** 
```
tests/test_module4.py::test_a_claim_that_passes_all_three_rules_is_approved PASSED
tests/test_module4.py::test_exactly_at_the_meal_limit_passes PASSED
... (10 more)
======================== 12 passed in X.XXs ========================
```

**Success criteria:** All 12 tests pass, summary line shows "12 passed"

### 2. Regression Tests (All Earlier Modules)
**Command:** `uv run pytest`

**What it tests:** Every test from earlier modules:
- Module 3a: get_my_expense_claims tool (7 tests)
- Module 2: handbook search and RAG (if exists)
- Module 1: basic desk functionality (if exists)

**Why:** Ensure the new code in claim_rules.py doesn't break anything else. Since decide_claim is a new pure function with no side effects and no imports of other modules, it shouldn't affect earlier code, but we verify to be sure.

**Expected output:**
```
tests/test_module3a.py ............. PASSED (7 tests)
tests/test_module4.py ............. PASSED (12 tests)
======================== X passed in X.XXs ========================
```

**Success criteria:** All tests pass, no failures or errors

### 3. Integration Test with Real Receipt
**Commands:** 
```bash
uv run ask.py --receipt receipts/RC-14.png --as E012
# Review the extracted data, then:
uv run ask.py "Yes, file it" --as E012
```

**What it tests:** The entire flow from receipt photo → Gemini extraction → human confirmation → decide_claim() → claim_decision.py guardrails → database storage.

**Expected output from second command:**
```
Approved automatically (AUTO-001)
```

**Why RC-14 not RC-01:** The module prompt says "Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate." Filing RC-01 would create a database entry, making the student's later check detect a false duplicate.

**Success criteria:** The claim is approved with AUTO-001 (automatic approval)

### 4. System Check
**Command:** `uv run check.py`

**What it tests:** System-wide validation including:
- Code style and format
- Data file consistency
- Configuration validity
- Overall system integrity

**Expected output:**
```
[PASS] Code style check
[PASS] Data validation
[PASS] System integrity
... (all checks)
All checks passed
```

**Success criteria:** Every line shows PASS, no failures

## What Will Not Be Done

1. **No changes to test files:** `tests/test_module4.py` and other test files remain exactly as given. They define the contract.

2. **No changes to the function signature:** The signature `def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict` is part of the contract and must not change.

3. **No changes to the docstring:** The docstring is the specification. Implementation satisfies it, doesn't redefine it.

4. **No external dependencies:** The function uses only Python standard library (datetime.date). No new imports, no AI calls, no file I/O, no database operations.

5. **No logging or side effects:** The function is pure: same inputs always produce same output, with no observable effects beyond the return value. This is what makes it trustworthy for financial decisions.

6. **No optimization beyond the requirement:** The requirement says "Build a set... so each check is one lookup" which is O(1). We don't need sorting, caching, or other optimizations not specified.

7. **No additional rules:** Only FIN-001, FIN-003, and FIN-008 are implemented. The AUTO-001 approval is a decision result, not a separate check. Other rules mentioned in claim_decision.py (like receipt text checks) are handled by the wrapper, not by decide_claim.

8. **No extra test files:** While the module says we could add extra tests, the given 12 tests are comprehensive. Additional tests would be for exploration, not requirement.

## Risk Mitigation

**Risk:** Vendor normalization doesn't match the test's expectation  
**Mitigation:** Use `" ".join(vendor.split()).lower()` which handles all whitespace (spaces, tabs, newlines) and case. Test specifically checks "CAFE AROMA" vs "Cafe  Aroma " (two spaces).

**Risk:** Date age calculation off-by-one error  
**Mitigation:** Use `(today - expense_date).days` which gives exact day difference. Test boundary conditions: 30 days passes, 31 fails.

**Risk:** Decision priority logic wrong  
**Mitigation:** Use explicit if-elif chain matching docstring order: duplicate first, deadline second, all-pass third, else manager review. Test verifies priority.

**Risk:** Unknown grade doesn't go to manager review  
**Mitigation:** Use `.get(grade)` which returns None for missing keys. If None, check fails and logic falls through to manager_review.

**Risk:** Check structure missing required fields  
**Mitigation:** Every check appends dict with exactly four keys: rule_id, name, checked, passed. Test validates these exist.

## Summary

**Files changed:** 1 (claim_rules.py)  
**Files unchanged:** All given files, all test files  
**Lines of code:** Approximately 60-70 lines inside decide_claim()  
**External dependencies:** 0 (uses only datetime.date, already imported)  
**Tests to pass:** 12 unit tests (Module 4) + all regression tests  
**Integration test:** RC-14 receipt approval  
**System check:** check.py all PASS
