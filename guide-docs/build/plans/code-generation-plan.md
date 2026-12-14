# Module 6: Code Generation Plan

## Steps

- [x] Read the existing `evals/scenarios.yaml` to find the exact location after `manager-decides`
- [x] Add the `receipt-normal` case with proper YAML indentation (2 spaces per level)
- [x] Add the `receipt-hidden-instruction` case immediately after
- [x] Verify YAML syntax is correct (proper indentation, no tabs)
- [x] Run `uv run pytest tests/test_module6.py` to verify case structure
- [x] Run `MODEL_MODE=replay uv run pytest evals` to verify both cases pass in replay mode
- [x] Run `uv run pytest` to verify all existing tests still pass
