# Requirement verification questions: Module 4

## Question 1: Vendor normalization strictness
When comparing vendors for duplicates, how should we handle punctuation and special characters beyond spaces?

For example, should "Café Aroma", "Cafe Aroma", and "CAFE AROMA" all match as duplicates?

**A. Match only after normalizing spaces and case (as specified)**  
**B. Also strip common punctuation like dots, commas, apostrophes** ⭐ Recommended  
**C. Also normalize accented characters (é→e, ñ→n, etc.)**  
**D. Exact match after normalizing spaces and case only**  
**Other:** (please describe)

Recommendation: B is safer for catching real duplicates while keeping the code simple.

[Answer]:A - Change both vendor names to the same case (e.g., capitals) and remove/collapse extra spaces before comparing them—do not strip punctuation or accents. Build a set of (normalized_vendor, expense_date) pairs once from the earlier claims, and look each new claim up in it.

---

## Question 2: Date comparison for the deadline rule
When checking if a claim is within the 30-day limit, should we:

**A. Count only complete days (expense_date + 30 days, today is day 31)** ⭐ Recommended  
**B. Include the submission day as day 0 (expense_date + 31 days allowed)**  
**C. Use calendar math: expense 30 days ago passes, 31 days ago fails**  
**D. Other:** (please describe)

Recommendation: A matches the test `test_thirty_one_days_old_is_refused_by_fin_003` which expects expense_date "2026-11-08" to fail on "2026-12-09" (31 days).

[Answer]:A - Work out the claim's age as today (the course date) minus the expense date: 30 days passes, 31 days fails and is refused under FIN-003.

---

## Question 3: Order of rule checking
If a claim fails multiple rules (e.g., over limit AND a duplicate), which rule should be reported as `decided_by`?

**A. The first rule that fails in the order: FIN-001, FIN-003, FIN-008** ⭐ Recommended  
**B. The most severe failure (duplicates always win)**  
**C. All failing rules in a list**  
**D. Other:** (please describe)

Recommendation: A, except the test `test_a_duplicate_wins_over_the_deadline` explicitly requires FIN-008 to win over FIN-003.

[Answer]:D - Evaluate all three rules. If a claim is both a duplicate and late, refuse it under FIN-008 (duplicates take priority over deadline failures). If a claim is over the meal limit or has an unknown grade (FIN-001), send it to manager_review. When all three rules pass, approve it with decided_by="AUTO-001".

---

## Question 4: Checks array content for approved claims
Should the `checks` array include results for all three rules even when a claim is approved, or only the rules that were evaluated?

**A. Always return all three checks, showing what was validated** ⭐ Recommended  
**B. Only return checks up to the first failure**  
**C. Only return failing checks**  
**D. Other:** (please describe)

Recommendation: A. The test `test_a_claim_that_passes_all_three_rules_is_approved` expects all three checks.

[Answer]:A - Yes, always evaluate and record all three checks in the checks array.

---

## Question 5: Grade not in rule card
If an employee's grade is "4" or any value not in the meal_limit dictionary, should we:

**A. Send to manager_review with decided_by="" and FIN-001 check failing** ⭐ Recommended  
**B. Refuse the claim**  
**C. Use a default limit (e.g., lowest grade limit)**  
**D. Other:** (please describe)

Recommendation: A. The docstring says "anything not clearly fine goes to manager_review, never to approval" and test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects this.

[Answer]:A - A claim over the meal limit goes to manager_review, and so does a claim from a grade that has no limit on the rule card. Neither is ever approved. A claim exactly at the limit passes, and one rupee over goes to manager_review.

---

## Question 6: Check "checked" field detail level
How detailed should the "checked" field be in each check object?

**A. Show the actual values compared: "₹2501 against limit ₹2500"** ⭐ Recommended  
**B. Generic description: "Amount checked against meal limit"**  
**C. Include the calculation: "2501 > 2500 = False"**  
**D. Other:** (please describe)

Recommendation: A. The test `test_each_check_says_what_was_compared` requires meaningful content, and claim_decision.py already formats similar checks this way.

[Answer]:A - Describe what was compared in plain words, with amounts formatted as whole rupees with commas, for example "₹1,200 against the grade 3 limit of ₹2,500".

---

## Assumptions

1. **Vendor normalization:** Use `" ".join(vendor.strip().lower().split())` to normalize - this handles multiple spaces and case, matching the pattern in claims_store.py's `normalise_vendor()`.

2. **Date arithmetic:** Use `(today - date.fromisoformat(expense_date)).days` to get the age in days, since expense_date arrives as a string "YYYY-MM-DD".

3. **Empty grade handling:** An empty string grade (`grade=""`) means no known grade, so no limit applies - send to manager review.

4. **Check structure:** Each check must have exactly these four keys: `rule_id`, `name`, `checked`, `passed`.

5. **Duplicate set building:** Build the set once at the start: `{(normalize(c["vendor"]), c["expense_date"]) for c in earlier_claims}`.

6. **Decision priority:** If multiple rules fail, return the first failure in order (FIN-001, then FIN-003, then FIN-008), except duplicates (FIN-008) always win over deadline failures (FIN-003) per the test requirement.
