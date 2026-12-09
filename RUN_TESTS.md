# Module 2 - Test Execution Guide

## Implementation Complete ✓

All three RAG functions have been implemented:

1. ✅ `split_into_rules()` in `build_index.py`
2. ✅ `search()` in `handbook_search.py`
3. ✅ `found_rule_ids()` in `handbook_search.py`

## Run Tests in This Order

### 1. Quick Verification (Optional)

This runs a quick sanity check on the implementations:

```bash
uv run test_implementation.py
```

### 2. Build the Index

This downloads the handbook, splits it into 12 rules, generates embeddings, and stores them:

```bash
uv run build_index.py
```

**Expected output:** Should end with:
```
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
```

### 3. Run Unit Tests

Test the handbook splitting:
```bash
uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v
uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v
```

Test the search functionality:
```bash
uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v
uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v
```

Test citation filtering:
```bash
uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v
uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v
```

Or run all at once:
```bash
uv run pytest tests/test_module2.py -v
```

**Expected:** All tests pass except the skipped live test

### 4. Integration Test

Test through the command-line interface:
```bash
uv run ask.py "What is my meal limit?" --as E012
```

**Expected:** Reply should cite FIN-001

### 5. System Check

Run all project checks:
```bash
uv run check.py
```

**Expected:** All lines should show PASS

### 6. Test Web Interface (Manual)

Start the server:
```bash
uv run uvicorn main:app --host 127.0.0.1 --port 8000
```

Then open: http://127.0.0.1:8000

Ask a question like "What is my meal limit?" and verify citations appear.

## Troubleshooting

### If build_index.py fails:
- Check that GEMINI_API_KEY is set in .env
- Verify internet connection (downloads handbook from Google Docs)
- Check that uv and dependencies are installed

### If tests fail:
- Ensure build_index.py completed successfully first
- Check that chroma_data/ directory exists
- Verify all three functions are implemented correctly

### If ask.py fails:
- Run build_index.py first
- Check GEMINI_API_KEY in .env
- Verify LANGSMITH_API_KEY in .env (optional but recommended)

## Success Criteria

✅ build_index.py reports "Rules indexed: 12"  
✅ All pytest tests pass (except skipped live test)  
✅ ask.py returns answers with FIN-001 citation  
✅ check.py shows all PASS  
✅ No API keys committed to git  

## Next Steps After Tests Pass

1. Fill in the test report: `guide-docs/build/test-report.md`
2. Stage the changes: `git add build_index.py handbook_search.py`
3. Run key safety check: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`
4. If check returns nothing, proceed to commit
5. Tell me "tests passed" and I'll help with the finish stage
