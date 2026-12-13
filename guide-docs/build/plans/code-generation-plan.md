# Code generation plan: Module 4 - Claim Decision Logic

## Implementation Steps

- [x] **Step 1:** Add helper function `_normalize_vendor(vendor: str) -> str` that converts vendor to lowercase and collapses multiple spaces using `" ".join(vendor.strip().lower().split())`.

- [x] **Step 2:** Add helper function `_format_rupees(amount: float) -> str` that formats amounts as "₹1,200" for whole numbers or "₹1,234.56" for decimals, using Python's f-string formatting with comma separators.

- [x] **Step 3:** In `decide_claim()`, build the duplicate detection set at the start: `earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`.

- [x] **Step 4:** Implement FIN-001 meal limit check. Look up the grade in `rules["meal_limit"]`. If grade not found or empty, mark as failed. If found, compare `claim["amount"] <= limit`. Create the check object with `rule_id="FIN-001"`, `name="Meal expense within grade limit"`, `checked` showing amount vs limit with grade (e.g., "₹1,200 against the grade 3 limit of ₹2,500"), and `passed` boolean.

- [x] **Step 5:** Implement FIN-003 deadline check. Parse the expense date with `date.fromisoformat(claim["expense_date"])`, calculate age as `(today - expense_date).days`, and check if `age <= rules["max_age_days"]` (30). Create the check object with `rule_id="FIN-003"`, `name="Submitted within deadline"`, `checked` showing the age in days (e.g., "25 days old, deadline is 30 days"), and `passed` boolean.

- [x] **Step 6:** Implement FIN-008 duplicate check. Normalize the claim's vendor and check if `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` exists in `earlier_set`. Create the check object with `rule_id="FIN-008"`, `name="Not a duplicate claim"`, `checked` showing vendor and date checked (e.g., "cafe aroma on 2026-12-07 against 15 earlier claims"), and `passed` boolean.

- [x] **Step 7:** Implement decision logic. Check if FIN-008 failed (is duplicate): return `{"decision": "refused", "decided_by": "FIN-008", "checks": [check1, check2, check3]}`. Else if FIN-003 failed (past deadline): return `{"decision": "refused", "decided_by": "FIN-003", "checks": [check1, check2, check3]}`. Else if FIN-001 failed (over limit or no grade): return `{"decision": "manager_review", "decided_by": "", "checks": [check1, check2, check3]}`. Else all passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [check1, check2, check3]}`.

- [x] **Step 8:** Remove the `NotImplementedError` line and verify the function signature remains unchanged: `def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:`.

- [x] **Step 12:** Run `uv run check.py` and verify all style checks pass. Fix any formatting issues.

- [ ] **Step 11:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012`. Verify the response shows "Approved automatically (AUTO-001)".

- [ ] **Step 12:** Run `uv run check.py` and verify all style checks pass. Fix any formatting issues.
