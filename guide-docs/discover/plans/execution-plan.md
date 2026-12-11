# Execution Plan: Module 5

## Files to change

### 1. `links.py`
**What changes:** Fill in the four empty functions with their implementations.

**Order of implementation:**
1. `sign()` - Base cryptographic primitive, needed by make_token
2. `make_token()` - Builds tokens using sign()
3. `check_token()` - Validates and parses tokens, verifies signatures using sign()
4. `record_decision()` - Database operation for recording decisions

**Why this order:** Build from the bottom up. The signature function is the foundation, then token creation, then token validation, and finally the database operation which is independent of the token functions.

## Tests to run

### Unit tests (Module 5)
- `uv run pytest tests/test_module5.py` - Run all 10 locked tests for the four functions

### Integration tests (all modules)
- `uv run pytest` - Verify no regressions in earlier modules

### Manual terminal tests
- `uv run approvals.py list` - Verify claim RC-10 waiting with Approve and Reject links
- `uv run approvals.py decide "<approve link>"` - Test decision recording
- Run the same decide command again - Verify "already recorded" message

### Code quality
- `uv run check.py` - Verify all checks pass

## What we will NOT do

**No changes to given files:** The files `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` are locked and will not be modified.

**No web server testing:** The manual tests use the command-line interface (`approvals.py`). Testing through the web UI at `/manager` and `/approve` is optional and not part of the success criteria.

**No additional features:** The scope is limited to the four functions. No logging, no metrics, no additional validation beyond what the requirements specify.

**No changes to key management:** The key file handling in `approvals.py` is already complete and working. We only use the key that's passed to our functions.

**No database schema changes:** The `approval_requests` and `claims` tables are already defined in `approvals.py`. We only use the existing schema.
