"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase and collapse multiple spaces to one."""
    return " ".join(vendor.strip().lower().split())


def _format_rupees(amount: float) -> str:
    """Format amount as rupees: ₹1,200 for whole numbers, ₹1,234.56 for decimals."""
    if float(amount).is_integer():
        return f"₹{int(amount):,}"
    return f"₹{amount:,.2f}"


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
    # Build duplicate detection set once
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # FIN-001: Meal limit check
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"{_format_rupees(amount)} against the grade {grade} limit of {_format_rupees(limit)}"
    else:
        fin001_passed = False
        if grade:
            fin001_checked = f"grade {grade} not found in meal limits"
        else:
            fin001_checked = "no grade provided, cannot determine meal limit"
    
    check_fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal expense within grade limit",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # FIN-003: Deadline check
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"{age_days} days old, deadline is {max_age} days"
    
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Submitted within deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # FIN-008: Duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    claim_key = (normalized_vendor, claim["expense_date"])
    fin008_passed = claim_key not in earlier_set
    fin008_checked = f"{normalized_vendor} on {claim['expense_date']} against {len(earlier_claims)} earlier claims"
    
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    checks = [check_fin001, check_fin003, check_fin008]
    
    # Decision logic: duplicates win over deadline, both win over meal limit
    if not fin008_passed:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not fin003_passed:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif not fin001_passed:
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    else:
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
