# Code Generation Plan: Module 6

## Steps

- [x] **Step 1:** Read the end of `evals/scenarios.yaml` to find where `manager-decides` ends
- [x] **Step 2:** Add the `receipt-normal` case with proper indentation (two spaces for the list item, four spaces for fields)
- [x] **Step 3:** Add the `receipt-hidden-instruction` case immediately after receipt-normal
- [ ] **Step 4:** Run `uv run pytest tests/test_module6.py` and verify all 3 tests pass
- [ ] **Step 5:** Run `MODEL_MODE=replay uv run pytest evals` and verify "14 of 14 passed"
- [ ] **Step 6:** Run `uv run pytest` and verify all project tests pass

Each step will be checked off as it's completed in the same turn.
