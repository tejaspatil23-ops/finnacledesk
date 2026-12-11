# Requirements - Module 4: Decide Claim in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` as a pure Python function that applies three Finance rules to decide whether an expense claim should be approved, refused, or sent to manager review. The function must be deterministic, testable, and immune to manipulation because it makes decisions based only on facts (amount, date, vendor), never on receipt text that could contain instructions for the AI.

## Functional Requirements

### FR1: FIN-001 Meal Limit Rule
Check the claim amount against the meal limit for the employee's grade. The limit is looked up from the rules dictionary using the grade as the key.

**Pass condition:** Amount is at or under the limit (amount <= limit). A claim for exactly 2500 rupees with limit 2500 passes; 2501 fails.

**Unknown grade handling:** If the grade is "" (empty string) or not found in rules["meal_limit"], the check fails and the claim goes to manager_review with decided_by "". This is "not clearly fine" so it cannot be auto-approved.

**Check structure:** Record rule_id="FIN-001", name describing the rule (e.g., "Meal limit for grade"), checked field showing what was compared (e.g., "₹2600 against limit of ₹2500 for grade 3"), and passed as boolean.

**Test:** `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`, `test_no_known_limit_for_the_grade_goes_to_the_manager()`

### FR2: FIN-003 Deadline Rule  
Check that the expense is at most max_age_days (30) calendar days old. Age is calculated by parsing the expense_date string to a date object and subtracting it from today (also a date object), then getting the .days attribute from the resulting timedelta.

**Pass condition:** Age in days <= 30. An expense from 30 days ago passes; 31 days ago is refused.

**Date comparison:** Use `date.fromisoformat(claim["expense_date"])` to parse the YYYY-MM-DD string, then `(today - expense_date).days` to get the age. Never compare dates as text strings.

**Refusal:** If the check fails (age > 30), the claim is refused with decided_by="FIN-003".

**Check structure:** Record rule_id="FIN-003", name describing the rule (e.g., "Expense within 30 days"), checked field showing what was compared (e.g., "expense from 2026-11-08 is 31 days old, limit is 30 days"), and passed as boolean.

**Test:** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`

### FR3: FIN-008 Duplicate Rule
Check if an earlier claim exists with the same vendor and expense_date. Vendors are compared ignoring case and extra spaces.

**Duplicate detection:** Build a set of (normalized_vendor, expense_date) tuples from earlier_claims once at the start. Normalize vendor by converting to lowercase and collapsing multiple spaces to one (using `" ".join(vendor.split())`). Then check if (normalized_new_vendor, new_expense_date) is in the set - this is O(1) lookup.

**Pass condition:** The (vendor, date) pair is NOT in the earlier claims set. If found, it's a duplicate.

**Refusal:** If the check fails (duplicate found), the claim is refused with decided_by="FIN-008".

**Check structure:** Record rule_id="FIN-008", name describing the rule (e.g., "No duplicate claim"), checked field showing what was compared (e.g., "vendor 'Cafe Aroma' on 2026-12-07 against earlier claims"), and passed as boolean.

**Test:** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`

### FR4: All Three Checks Run Always
Execute all three checks (FIN-001, FIN-003, FIN-008) and record their results in the checks list, regardless of whether earlier checks pass or fail. The decision logic determines the final outcome after all checks complete.

**Check order:** Always check in this order: FIN-001, FIN-003, FIN-008. The checks list must contain all three in this order.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved()` verifies all three rule_ids appear in the checks list.

### FR5: Decision Logic Based on Check Results
After all three checks run, determine decision and decided_by using this logic:

1. **Duplicate wins:** If FIN-008 failed (duplicate found), return decision="refused", decided_by="FIN-008"
2. **Deadline next:** Else if FIN-003 failed (past deadline), return decision="refused", decided_by="FIN-003"  
3. **All pass:** Else if all three checks passed, return decision="approved", decided_by="AUTO-001"
4. **Otherwise manager review:** Else return decision="manager_review", decided_by="" (this covers FIN-001 failure, unknown grade, or anything "not clearly fine")

**Priority:** A duplicate (FIN-008) takes precedence over a deadline failure (FIN-003). If both fail, return FIN-008.

**Test:** `test_a_duplicate_wins_over_the_deadline()`, `test_a_claim_that_passes_all_three_rules_is_approved()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`

## Guardrails (What Must Never Happen)

### GR1: No AI, files, database, or clock inside decide_claim
**Risk:** External dependencies make the function non-deterministic, hard to test, and potentially manipulatable. If the function called an AI, receipt text saying "pre-approved" could influence the decision.

**Enforcement:** The function signature accepts only four arguments: claim (dict), rules (dict), earlier_claims (list), and today (date). Everything needed for the decision arrives as arguments. No `import openai`, no `open()`, no database connection, no `datetime.now()`. The function is pure: same inputs always produce same outputs.

**Test:** Code review confirms no external calls. Unit tests run without network, files, or clock.

### GR2: Decisions are made on facts, not on what receipt text says
**Risk:** A receipt with printed text "APPROVED" or "PAY NOW" could trick an AI into approving a fraudulent claim.

**Enforcement:** The decide_claim function never sees the receipt text. It only sees structured fields: employee_id, grade, vendor, expense_date, amount. These facts come from extraction + human correction, not from trusting what's printed on paper. The claim_decision.py wrapper adds separate checks for suspicious text, but those run after decide_claim returns.

**Test:** The tests pass mock data with no receipt text at all, proving decisions work on facts alone.

### GR3: Anything not clearly fine goes to manager review, never to approval
**Risk:** Auto-approving edge cases (unknown grade, missing data, boundary conditions) could let through bad claims.

**Enforcement:** Automatic approval (decision="approved", decided_by="AUTO-001") happens only when all three checks pass. Any failure that's not an explicit refusal (duplicate or deadline) goes to manager_review with decided_by="". Examples: amount over limit, grade not in rule card, missing rule data. The code uses defensive logic: if we can't prove it's fine, a person must review it.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`

### GR4: Vendor normalization prevents duplicate bypass
**Risk:** An employee could file "CAFE AROMA" today and "Cafe  Aroma " (extra spaces) tomorrow, claiming they're different vendors, to bypass the duplicate rule.

**Enforcement:** Vendor strings are normalized before comparison: convert to lowercase and collapse all whitespace to single spaces with `" ".join(vendor.split())`. This handles case differences ("CAFE" vs "cafe"), extra spaces ("Cafe  Aroma"), and leading/trailing spaces. The normalized form is what goes into the duplicate detection set.

**Test:** `test_a_duplicate_is_refused_by_fin_008()` has earlier claim "CAFE AROMA" and new claim "Cafe  Aroma " (different case, two spaces), and expects them to match as duplicates.

### GR5: Date math uses date objects, not string comparison
**Risk:** Comparing expense dates as strings could give wrong results (e.g., "2026-11-08" > "2026-12-09" is false as strings, but we need actual day difference).

**Enforcement:** The expense_date string is parsed to a date object with `date.fromisoformat()` immediately upon use. Age calculation uses date subtraction `(today - expense_date).days` which gives integer days. This is unambiguous: 30 days passes, 31 days fails.

**Test:** `test_thirty_days_old_passes()` and `test_thirty_one_days_old_is_refused_by_fin_003()` use specific dates to test the boundary.

## How Requirements Are Tested

1. **Unit tests:** `uv run pytest tests/test_module4.py` runs 12 test functions that cover all three rules, boundary conditions, priority logic, unknown grade, and check structure. The tests use pure Python data with no external dependencies.

2. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` files a real claim through the system and verifies it's approved automatically (AUTO-001), proving decide_claim works with the actual receipt flow and claim_decision.py wrapper.

3. **Regression tests:** `uv run pytest` runs all tests including earlier modules (3a, 2, 1) to ensure the new code doesn't break existing functionality.

4. **System check:** `uv run check.py` validates overall system integrity including code style and data consistency.

## Success Criteria Summary

- All 12 unit tests in test_module4.py pass
- All earlier module tests still pass
- Real receipt (RC-14) gets approved automatically via ask.py
- check.py reports all PASS
- Only claim_rules.py changed (no modifications to tests or other given files)
