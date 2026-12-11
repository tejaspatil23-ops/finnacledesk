"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Helper function for vendor normalization
    def normalize_vendor(vendor: str) -> str:
        """Normalize vendor for comparison: lowercase and collapse spaces."""
        return " ".join(vendor.split()).lower()

    # Format amount for display
    def format_amount(amount: float) -> str:
        """Format rupee amount with commas, no decimals if whole number."""
        if float(amount).is_integer():
            return f"₹{int(amount):,}"
        return f"₹{amount:,.2f}"

    # Build duplicate detection set once
    earlier_set = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }

    # Initialize checks list
    checks = []

    # FIN-001: Meal Limit Check
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade)

    if limit is not None:
        fin001_passed = claim["amount"] <= limit
        checked_msg = f"{format_amount(claim['amount'])} against limit of {format_amount(limit)} for grade {grade}"
    else:
        fin001_passed = False
        checked_msg = f"grade '{grade}' has no known meal limit"

    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_msg,
        "passed": fin001_passed
    })

    # FIN-003: Deadline Check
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

    # FIN-008: Duplicate Check
    normalized_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    fin008_passed = not is_duplicate

    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']} against earlier claims",
        "passed": fin008_passed
    })

    # Apply decision logic with priority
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

    # Return result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
