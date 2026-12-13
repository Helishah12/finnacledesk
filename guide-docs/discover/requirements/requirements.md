# Requirements: Module 4 - Claim Decision Logic

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims based on three financial rules. The function must be pure Python—no AI calls, no file access, no database queries—so it's easy to test and impossible for an AI model to manipulate.

## Functional Requirements

### FR1: FIN-001 Meal Limit by Grade
Check the claim amount against the meal limit for the employee's grade from the rules dictionary. A claim exactly at the limit passes; one rupee over fails. If the employee's grade isn't in the meal_limit dictionary (including empty string), the claim goes to manager review because we can't verify it's within policy.

**Test:** `uv run pytest tests/test_module4.py::test_exactly_at_the_meal_limit_passes` and `::test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`

### FR2: FIN-003 Deadline (30-day rule)
Calculate the claim's age as `(today - expense_date).days`. Claims 30 days old or newer pass. Claims 31 days old or older are refused with `decided_by="FIN-003"`. Compare dates as `datetime.date` objects, never as strings.

**Test:** `uv run pytest tests/test_module4.py::test_thirty_days_old_passes` and `::test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: FIN-008 Duplicate Detection
Build a set of `(normalized_vendor, expense_date)` tuples once from `earlier_claims`. Normalize vendors by converting to lowercase and collapsing multiple spaces: `" ".join(vendor.strip().lower().split())`. If the current claim's normalized vendor and date match any pair in the set, refuse it with `decided_by="FIN-008"`.

**Test:** `uv run pytest tests/test_module4.py::test_a_duplicate_is_refused_by_fin_008` and `::test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Decision Logic
Evaluate all three rules and record all three checks. The decision follows this priority:
- If the claim is a duplicate (FIN-008 fails): refuse with `decided_by="FIN-008"`
- Else if the claim is over 30 days old (FIN-003 fails): refuse with `decided_by="FIN-003"`
- Else if the claim is over the meal limit or the grade has no limit (FIN-001 fails): manager review with `decided_by=""`
- Else if all three rules pass: approve with `decided_by="AUTO-001"`

Duplicates take priority over deadline failures (FIN-008 wins over FIN-003).

**Test:** `uv run pytest tests/test_module4.py::test_a_duplicate_wins_over_the_deadline`

### FR5: Checks Array
Return a `checks` array with three check objects, one per rule in order: FIN-001, FIN-003, FIN-008. Each check has:
- `rule_id`: the rule identifier
- `name`: plain-language name of the check
- `checked`: what was compared, with amounts formatted as rupees (e.g., "₹1,200 against the grade 3 limit of ₹2,500")
- `passed`: boolean result

**Test:** `uv run pytest tests/test_module4.py::test_each_check_says_what_was_compared`

### FR6: Return Structure
Return a dictionary with three keys:
- `decision`: one of "approved", "refused", or "manager_review"
- `decided_by`: the rule ID that made the decision (AUTO-001 for approval, FIN-003 or FIN-008 for refusal, "" for manager review)
- `checks`: the array of three check objects

**Test:** `uv run pytest tests/test_module4.py::test_a_claim_that_passes_all_three_rules_is_approved`

## Guardrails

### G1: Pure Function - No External Dependencies
`decide_claim()` receives everything it needs as arguments: the claim, the rules dictionary, the employee's earlier claims, and today's date. It makes no AI calls, reads no files, opens no database connections, and doesn't call `datetime.date.today()`. This isolation makes the function easy to test and impossible for an AI model to manipulate through prompt injection.

**How enforced:** Function signature requires all inputs as parameters. Code review and tests verify no imports of `open()`, database libraries, or AI client code appear inside the function.

### G2: Conservative Decision Making
Any claim that isn't clearly within policy goes to manager review, never to automatic approval. This includes claims over the meal limit, claims from employees whose grade isn't in the rule card, and any unexpected edge cases. The code defaults to human review rather than risk an incorrect approval.

**How enforced:** Explicit checks for grade existence in `meal_limit` dictionary before comparing amounts. Any path through the function that isn't a clear pass on all three rules or an explicit refusal results in `decision="manager_review"`.

**Test:** `uv run pytest tests/test_module4.py::test_no_known_limit_for_the_grade_goes_to_the_manager`

## How Requirements Will Be Tested

1. **Unit tests:** Run `uv run pytest tests/test_module4.py` - all 12 locked tests must pass.
2. **Integration test:** File a receipt with `uv run ask.py --receipt receipts/RC-14.png --as E012`, confirm with "Yes, file it", verify the response shows "Approved automatically (AUTO-001)".
3. **Regression:** Run `uv run pytest` to ensure all earlier module tests still pass.
4. **Code quality:** Run `uv run check.py` to verify formatting and style.
