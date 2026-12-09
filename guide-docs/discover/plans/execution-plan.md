# Execution Plan - Module 2: RAG over the handbook

## Overview

This module implements three functions that enable Retrieval-Augmented Generation for FinnacleDesk. The work is confined to `build_index.py` and `handbook_search.py`, leaving the existing handler, UI, and embedding infrastructure unchanged. The locked test file `tests/test_module2.py` validates the implementation.

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()` function

**Current state:** Contains a stub that raises `NotImplementedError`.

**Changes:**
- Implement `split_into_rules(text: str) -> list[dict]` to parse the cleaned handbook text
- Use the existing `RULE_ID_PATTERN` regex to find rule headings
- Extract rule ID and title from regex groups 1 and 2
- Define each rule's text as starting after its heading and ending at the next valid heading or EOF
- Return a list of passage dictionaries with fields: `rule_id`, `title`, `text`, `full_content`
- Format `full_content` as `{rule_id} {title}\n\n{text}` exactly

**Dependencies:** Relies on `clean_markdown()` being called first (already done in `main()`).

**Testing:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` validate the output.

---

### 2. `handbook_search.py` - Add `search()` function

**Current state:** Contains a stub that raises `NotImplementedError`.

**Changes:**
- Implement `search(question: str) -> List[dict]` to retrieve relevant passages
- Call `embed_question(question)` to get the question's vector embedding
- Call `open_collection()` to access the Chroma index
- Query the collection with `n_results=TOP_K` and `include=["distances", "metadatas"]`
- Calculate each passage's score as `max(0.0, min(1.0, 1 - distance))`
- Build result dictionaries with fields: `rule_id`, `title`, `text`, `source`, `score`
- Return passages in descending order by score (best match first)
- Return empty list `[]` if no matches found
- Allow `open_collection()` error to propagate if index doesn't exist

**Dependencies:** Uses existing `embed_question()` and `open_collection()` functions, plus constants `TOP_K` and `CHROMA_DATA_DIR`.

**Testing:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` validate the search behavior.

---

### 3. `handbook_search.py` - Add `found_rule_ids()` function

**Current state:** Contains a stub that raises `NotImplementedError`.

**Changes:**
- Implement `found_rule_ids(reply: str, passages: List[dict]) -> List[str]` to extract valid citations
- Use the existing `RULE_ID` regex pattern to find all rule IDs mentioned in the reply
- Filter extracted IDs to keep only those present in `passages` (matching the `rule_id` field)
- Use case-sensitive comparison when matching IDs
- Remove duplicates while preserving order of first appearance in the reply
- Return the filtered list in reply order

**Dependencies:** Uses existing `RULE_ID` regex constant.

**Testing:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` validate the filtering logic.

---

## Files That Will Not Change

These files are given and must remain unchanged:

- **`build_index.py`**: The download, cleaning, embedding, and indexing logic (only `split_into_rules()` is added)
- **`handbook_search.py`**: The `open_collection()` and `embed_question()` functions
- **`handler.py`**: The HTTP request handler that calls the search functions
- **`main.py`**: The FastAPI application entry point
- **`ui/`**: The web interface assets
- **`tests/test_module2.py`**: The locked test file (additional tests may be added in a new file if needed)
- **Configuration files**: `.env`, `pyproject.toml`, existing handbook file

## Tests to Run

1. **Unit tests**: `uv run pytest tests/test_module2.py`
   - Validates splitting, searching, and citation filtering
   - Most tests use fake data and don't require API keys
   - The `live` test is skipped unless `RUN_LIVE=1` is set

2. **Build index**: `uv run build_index.py`
   - Should end with "Rules indexed: 12"
   - Downloads handbook (or uses local copy) and builds the Chroma index

3. **Command-line test**: `uv run ask.py "What is my meal limit?" --as E012`
   - Should cite FIN-001 in its reply
   - Citations should only include rule IDs that appear in the reply

4. **System check**: `uv run check.py`
   - All checks should pass

5. **Web interface test**: Start server with `uv run uvicorn main:app --host 127.0.0.1 --port 8000`, then test via the chat page at `http://127.0.0.1:8000`
   - Ask a handbook question and verify citations appear
   - (This is verified manually per the module checklist after code is complete)

## What This Module Does Not Do

- Does not modify the HTTP API endpoints or routes
- Does not change the embedding model or vector database configuration
- Does not alter the UI styling or layout
- Does not add new dependencies beyond what's already in `pyproject.toml`
- Does not implement new RAG techniques beyond basic similarity search
- Does not add caching or performance optimizations
- Does not change how Gemini generates replies (only provides context)
- Does not modify employee data handling or authentication

## Implementation Order

1. **Split function** (`build_index.py`): Parse handbook into rules, then run `uv run build_index.py` to verify 12 rules are indexed
2. **Search function** (`handbook_search.py`): Retrieve and score passages, then run unit tests to verify search behavior
3. **Citation extraction** (`handbook_search.py`): Filter rule IDs to prevent hallucinations, then run full test suite
4. **Integration verification**: Run `ask.py` and `check.py` to confirm end-to-end behavior

## Success Criteria

- All tests in `tests/test_module2.py` pass (except skipped live test)
- `build_index.py` reports exactly 12 rules indexed
- `ask.py` returns answers with valid citations from the handbook
- `check.py` shows all PASS
- No API keys or secrets are committed to the repository
- Code follows the existing project style and conventions
