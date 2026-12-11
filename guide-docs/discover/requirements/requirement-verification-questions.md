# Requirement Verification Questions - Module 4

## Question 1: FIN-001 Meal Limit - What happens when amount equals the limit?
The rule card shows grade 3 has a meal limit of 2500 rupees. Should a claim for exactly 2500 rupees pass or go to manager review?

A. Exactly at the limit passes (2500 passes, 2501 fails)  
B. Exactly at the limit fails (2499 passes, 2500 fails)  
C. Any amount within 1 rupee of the limit passes  
D. Other (please describe)

**Recommended:** A - The test `test_exactly_at_the_meal_limit_passes()` confirms that exactly 2500 passes, and `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()` shows 2501 goes to manager review. This is standard: "at or under the limit" means <= not <.

[Answer]: A - Exactly at the limit passes (at or under means <=) A — Exactly at the meal limit passes; anything above it goes to manager review.

---

## Question 2: FIN-001 Meal Limit - Unknown grade behavior
If an employee's grade is "" (empty string) or not found in the rule card, what should happen?

A. Go to manager_review with decided_by ""  
B. Go to refused with decided_by "FIN-001"  
C. Assume grade 1 (lowest limit) as a safe default  
D. Other (please describe)

**Recommended:** A - The test `test_no_known_limit_for_the_grade_goes_to_the_manager()` and the docstring say "anything not clearly fine goes to manager review, never to approval... no limit known for the grade". Without a clear limit, we can't approve.

[Answer]: A - Go to manager_review with decided_by "" (not clearly fine) A - Unknown grades go to manager_review with decided_by="".

---

## Question 3: FIN-001 Meal Limit - Check structure
What should the FIN-001 check record in the "checked" field?

A. The amount compared against the limit: "₹2600 against limit of ₹2500 for grade 3"  
B. Just the amount: "₹2600"  
C. Just pass/fail: "passed" or "failed"  
D. Other (please describe)

**Recommended:** A - The test `test_each_check_says_what_was_compared()` requires that `check["checked"]` exists and is truthy. Recording both values (amount and limit) makes the decision auditable: anyone reading the check can verify the decision was correct.

[Answer]: A - Record both amount and limit for auditability A — Record the amount, meal limit, and employee grade compared.

---

## Question 4: FIN-003 Deadline - Age calculation
The rule says "max_age_days: 30" and "30 days passes, 31 fails". If today is 2026-12-09 and expense_date is 2026-11-09, how old is the claim?

A. 30 days old (count the full days between dates)  
B. 31 days old (count both endpoints)  
C. 29 days old (today doesn't count)  
D. Other (please describe)

**Recommended:** A - The test `test_thirty_days_old_passes()` has today=2026-12-09, expense_date=2026-11-09, and expects it to pass. That's exactly 30 days between the dates (Dec 9 - Nov 9 = 30 days). The test `test_thirty_one_days_old_is_refused_by_fin_003()` uses 2026-11-08 (31 days) and expects refusal.

[Answer]: A - 30 days old (count full days between dates) A — Calculate age using the full number of days between the two dates.

---

## Question 5: FIN-003 Deadline - Date comparison method
How should we calculate the age of a claim?

A. Parse expense_date string to date object, subtract from today (both date objects), get .days from the timedelta  
B. Compare expense_date strings lexicographically  
C. Convert both dates to timestamps and subtract  
D. Other (please describe)

**Recommended:** A - The rules say "Compare dates as dates (datetime.date), never as text" and the checklist says "Dates are compared as dates (datetime.date), not as text". The docstring shows expense_date as "YYYY-MM-DD" string input and today as a date object, so we parse the string with `date.fromisoformat()` then subtract.

[Answer]: A - Parse to date object, subtract, get .days from timedelta A — Parse dates into datetime.date objects and subtract them.

---

## Question 6: FIN-008 Duplicate - Vendor normalization
The test `test_a_duplicate_is_refused_by_fin_008()` has earlier claim with vendor "CAFE AROMA" and new claim with "Cafe  Aroma " (different case, extra spaces). How should we normalize vendors?

A. Convert to lowercase and collapse multiple spaces: "cafe aroma" matches "CAFE AROMA"  
B. Strip leading/trailing spaces only, preserve case  
C. Use exact string match (case and spaces matter)  
D. Other (please describe)

**Recommended:** A - The docstring says "Vendors match ignoring capitals and extra spaces" and the test shows "CAFE AROMA" should match "Cafe  Aroma ". Converting to lowercase handles capitals, and collapsing/stripping spaces handles "Cafe  Aroma " (two spaces) matching "CAFE AROMA" (one space).

[Answer]: A - Convert to lowercase and collapse multiple spaces A — Convert vendors to lowercase and collapse extra spaces before comparing.

---

## Question 7: FIN-008 Duplicate - Duplicate detection data structure
The docstring says "Build a set of (vendor, date) pairs from earlier_claims, so each check is one lookup." How should we build this?

A. Set of tuples: `{(normalized_vendor, expense_date), ...}` built once before checking  
B. Loop through earlier_claims for each check (no pre-built structure)  
C. Dictionary with vendor as key, list of dates as value  
D. Other (please describe)

**Recommended:** A - The docstring explicitly says "Build a set of (vendor, date) pairs... so each check is one lookup" and the checklist says "Duplicates are found with a set (or dict) of (vendor, date) pairs built once from earlier_claims". A set gives O(1) lookup and the tuple (normalized_vendor, date) is hashable. Build it once at the start, then checking is just `(vendor, date) in earlier_set`.

[Answer]: A - Set of (normalized_vendor, expense_date) tuples built once A — Build a set of normalized (vendor, expense_date) pairs once from earlier claims.

---

## Question 8: Decision priority - Which rule wins when multiple rules fail?
The test `test_a_duplicate_wins_over_the_deadline()` has a claim that is both a duplicate (FIN-008) and past the deadline (FIN-003). Which decided_by should be returned?

A. "FIN-008" (duplicate wins)  
B. "FIN-003" (deadline wins)  
C. Return both rule IDs  
D. Other (please describe)

**Recommended:** A - The test expects `decided_by == "FIN-008"` when both rules fail. The docstring says return "refused" with decided_by "FIN-008" if a duplicate, **else** "FIN-003" if past the deadline. This establishes priority: check rules in order (FIN-001, FIN-003, FIN-008), and the first refusal wins.

[Answer]: A - FIN-008 (duplicate wins in priority) A — FIN-008 takes priority over FIN-003 when both fail.

---

## Question 9: Check order and decision logic
Should all three checks run even if the first one fails, or should we stop early?

A. Run all three checks always; decision is based on the results after all checks run  
B. Stop at the first failed check and return immediately  
C. Only run checks until a refusal is found  
D. Other (please describe)

**Recommended:** A - The test `test_a_claim_that_passes_all_three_rules_is_approved()` checks that `result["checks"]` has all three rule_ids ["FIN-001", "FIN-003", "FIN-008"]. This means all checks must run and be recorded, regardless of their pass/fail status. The decision logic then determines the outcome based on which checks passed.

[Answer]: A - Run all three checks always; decide based on results A — Always run and record all three checks, even if one fails.

---

## Question 10: Manager review decision
When a claim goes to manager_review (e.g., over the meal limit), what should decided_by be?

A. Empty string ""  
B. The rule_id that caused the manager review (e.g., "FIN-001")  
C. "MANAGER"  
D. Other (please describe)

**Recommended:** A - The docstring says 'otherwise "manager_review" with decided_by ""' and the test `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()` expects `decided_by` to be `""` (empty string). Manager review means "not clearly fine" but not an automatic refusal, so no specific rule owns the decision.

[Answer]: A - Empty string "" (no rule owns the decision) A — Manager review uses decided_by=""

---

## Question 11: Approval condition
When should a claim have decision="approved" and decided_by="AUTO-001"?

A. Only when all three checks pass (FIN-001, FIN-003, FIN-008 all passed=True)  
B. When FIN-001 passes, regardless of other checks  
C. When no checks explicitly refuse  
D. Other (please describe)

**Recommended:** A - The docstring says '"approved" with decided_by "AUTO-001" only if all three rules pass' and the test `test_a_claim_that_passes_all_three_rules_is_approved()` confirms all three checks have `passed=True` when approved. This is the strictest standard: automatic approval requires everything to be clearly fine.

[Answer]: A - Only when all three checks pass A — Approve automatically only when all three checks pass, using AUTO-001

---

## Question 12: Check field structure
What fields should each check dictionary contain?

A. rule_id, name, checked, passed  
B. rule_id, passed only  
C. rule_id, name, checked, passed, reason  
D. Other (please describe)

**Recommended:** A - The docstring specifies 'Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}' and the test `test_each_check_says_what_was_compared()` verifies that `check["checked"]` exists and `check["passed"]` is a boolean. These four fields make checks auditable and human-readable.

[Answer]: A - rule_id, name, checked, passed A — Each check contains rule_id, name, checked, and passed.

---

## Assumptions

1. **Date format is always valid YYYY-MM-DD:** The expense_date string from the claim will always be in ISO format (YYYY-MM-DD) and can be parsed with `date.fromisoformat()`. Invalid dates are not expected (e.g., "2026-13-45").

2. **Amount is always a valid number:** The amount field will always be a number (int or float), never a string or invalid value. No need to handle "Rs 1,200" or "1200.00 rupees".

3. **Rules dict structure is fixed:** The rules parameter will always have the exact structure `{"meal_limit": {"1": float, "2": float, "3": float}, "max_age_days": int}` as shown in the tests.

4. **Earlier claims always have vendor and expense_date:** Each dict in earlier_claims list will always have both "vendor" and "expense_date" keys, never missing.

5. **Grade is a string:** The grade field will be a string ("1", "2", "3", or "") even though it represents a number. Comparison with rule keys is string-to-string.

6. **Function is called with valid types:** The caller (claim_decision.py) ensures claim is a dict, rules is a dict, earlier_claims is a list, and today is a date object. No type validation needed inside decide_claim().

7. **No timezone complexity:** All dates are calendar dates without time or timezone. The 30-day calculation is purely based on calendar days, not hours or business days.

8. **Vendor normalization is case-insensitive and space-normalized:** "CAFE AROMA", "Cafe Aroma", "cafe  aroma " all normalize to the same string for comparison. Leading/trailing spaces are stripped, internal multiple spaces collapsed to one.

9. **Checks array order matches rule execution order:** The checks list is built in the order the rules are checked: [FIN-001, FIN-003, FIN-008], which helps with debugging and understanding the decision flow.

10. **decide_claim is deterministic and stateless:** Given the same inputs, the function always returns the same output. No random behavior, no external state, no side effects (no logging, no file writes).

11. **Empty earlier_claims means no duplicates:** If earlier_claims is an empty list [], then FIN-008 (duplicate check) automatically passes because there's nothing to duplicate.

12. **Decision hierarchy is strict:** The docstring establishes clear precedence: duplicates (FIN-008) refuse first, then deadline (FIN-003) refuses, then meal limit (FIN-001) can send to manager review. Only if all three pass does the claim get approved with AUTO-001.
