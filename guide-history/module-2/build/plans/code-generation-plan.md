# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] 1.1. Find all rule headings using `RULE_ID_PATTERN.finditer()` to get matches with positions
- [x] 1.2. For each match, extract `rule_id` from group 1 and `title` from group 2
- [x] 1.3. Calculate text boundaries: start after the heading line, end at the next heading's start or EOF
- [x] 1.4. Extract and strip the rule text from the calculated boundaries
- [x] 1.5. Format `full_content` as `f"{rule_id} {title}\n\n{text}"` with exactly two newlines
- [x] 1.6. Create passage dictionary with keys: `rule_id`, `title`, `text`, `full_content`
- [x] 1.7. Return the list of passage dictionaries in handbook order

### Step 2: Verify handbook splitting
- [ ] 2.1. Run `uv run build_index.py` to build the index
- [ ] 2.2. Verify output ends with "Rules indexed: 12"
- [ ] 2.3. Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [ ] 2.4. Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

### Step 3: Implement `search()` in `handbook_search.py`
- [x] 3.1. Call `embed_question(question)` to get the query embedding vector
- [x] 3.2. Call `open_collection()` to get the Chroma collection
- [x] 3.3. Query the collection with `query_embeddings=[embedding]`, `n_results=TOP_K`, `include=["distances", "metadatas"]`
- [x] 3.4. Handle empty results by returning `[]` if no matches found
- [x] 3.5. For each result, calculate score as `max(0.0, min(1.0, 1 - distance))`
- [x] 3.6. Build passage dict with `rule_id`, `title`, `text`, `source` from metadata, plus calculated `score`
- [x] 3.7. Return passages in the order Chroma provides (already best-first by distance)

### Step 4: Verify search functionality
- [ ] 4.1. Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [ ] 4.2. Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

### Step 5: Implement `found_rule_ids()` in `handbook_search.py`
- [x] 5.1. Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] 5.2. Create a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] 5.3. Filter extracted IDs to keep only those in the valid set (case-sensitive comparison)
- [x] 5.4. Remove duplicates while preserving first-appearance order using a seen-set pattern
- [x] 5.5. Return the filtered list of rule IDs in reply order

### Step 6: Verify citation filtering
- [ ] 6.1. Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [ ] 6.2. Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

### Step 7: Run full test suite
- [ ] 7.1. Run `uv run pytest tests/test_module2.py -v` (all tests except live)
- [ ] 7.2. Verify all non-skipped tests pass

### Step 8: Integration testing
- [ ] 8.1. Run `uv run ask.py "What is my meal limit?" --as E012`
- [ ] 8.2. Verify the reply mentions FIN-001 and citations list only includes rule IDs from the reply
- [ ] 8.3. Run `uv run check.py` and verify all checks pass

### Step 9: Final verification
- [ ] 9.1. Confirm no changes to handler.py, main.py, ui/, or test files
- [ ] 9.2. Confirm the index file exists at `chroma_data/`
- [ ] 9.3. Write test report summarizing results with actual output quotes

## Notes

- Each step builds on the previous one; don't skip ahead
- Test after each major function implementation
- Quote actual terminal output in the test report
- The `RULE_ID_PATTERN` and `RULE_ID` regex patterns are already defined in the files
- Use the existing constants `TOP_K`, `CHROMA_DATA_DIR`, `COLLECTION_NAME`
- The `embed_question()` and `open_collection()` functions are already implemented and tested
