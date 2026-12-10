# Requirements Document

## Introduction

This module adds Retrieval-Augmented Generation (RAG) to FinnacleDesk. RAG finds the most relevant handbook sections for each question, then provides them as context to Gemini. This prevents hallucinated policy answers by grounding the AI's responses in the company's actual rules.

The system implements three functions in `handbook_search.py`: `split_into_rules()` parses the handbook into searchable passages, `search()` retrieves the top 5 most relevant passages for a question, and `found_rule_ids()` extracts which rule IDs Gemini actually cited in its reply. These functions integrate with the existing Chroma vector database (built by `build_index.py`) and are called by the HTTP handler.

## Glossary

- **RAG (Retrieval-Augmented Generation)**: A technique where an AI retrieves relevant documents before generating a response, grounding its answer in real data rather than training memory.
- **Passage**: A single handbook rule with its metadata (rule ID, title, text, source file).
- **Embedding**: A vector representation of text that captures semantic meaning, used for similarity search.
- **Chroma**: The vector database that stores passage embeddings and performs similarity searches.
- **Rule ID**: A formatted identifier like `FIN-001` that uniquely identifies a handbook rule.
- **Similarity Score**: A number between 0 and 1 indicating how relevant a passage is to a question (1 = perfect match, 0 = no match).
- **Context**: The retrieved passages that are shown to Gemini along with the user's question.
- **Citation**: A rule ID that appears in Gemini's reply, indicating which sources it referenced.

## Requirements

### Requirement 1: Split Handbook into Rules

As a system component, the handbook must be parsed into individual rule passages so that each rule can be searched and cited independently.

#### Acceptance Criteria

1.1. WHEN `split_into_rules()` receives cleaned handbook text, THE system SHALL identify rule headings using the given `RULE_ID_PATTERN` regex.

1.2. WHEN a valid rule heading is found, THE system SHALL extract the rule ID from regex group 1 and the title from regex group 2.

1.3. WHILE processing rule text, THE system SHALL define each rule's text as starting after its heading and ending at the next valid rule heading or at the end of the handbook.

1.4. WHERE a section heading does not match the `RULE_ID_PATTERN`, THE system SHALL skip that section and not create a passage for it.

1.5. WHEN creating each passage, THE system SHALL store `full_content` as `{rule_id} {title}\n\n{text}` with exactly two newlines between title and text.

1.6. WHEN creating each passage, THE system SHALL store metadata fields: `rule_id`, `title`, `text`, and `source` (the handbook filename).

1.7. WHEN `split_into_rules()` completes, THE system SHALL return a list of passage dictionaries in the order they appear in the handbook.

**Test:** Parse a sample handbook with three rules (two sequential, one at EOF) and verify that each passage has correct boundaries, all metadata fields, and properly formatted `full_content`.

### Requirement 2: Search Relevant Passages

As a user asking a handbook question, I need the system to find the most relevant rules so that Gemini can answer from the company's actual policies.

#### Acceptance Criteria

2.1. WHEN `search()` receives a question, THE system SHALL call `embed_question()` to convert the question into a vector embedding.

2.2. WHEN querying the Chroma index, THE system SHALL pass the embedding with `n_results=TOP_K` (5) and `include=["distances", "metadatas"]`.

2.3. WHEN Chroma returns results, THE system SHALL calculate each passage's similarity score as `max(0.0, min(1.0, 1 - cosine_distance))`.

2.4. WHEN building result passages, THE system SHALL include fields: `rule_id`, `title`, `text`, `source`, and `score`.

2.5. WHEN building result passages, THE system SHALL NOT include the `full_content` field in returned results.

2.6. WHEN returning search results, THE system SHALL maintain descending order by similarity score (best match first).

2.7. IF the Chroma collection does not exist, THEN THE system SHALL allow the `open_collection()` error to propagate with its message.

2.8. IF the search finds no matching passages, THEN THE system SHALL return an empty list.

**Test:** Search with a known question, verify exactly 5 passages returned (or fewer if index has <5 rules), all passages have required fields, scores are between 0 and 1, and results are ordered by score descending.

### Requirement 3: Extract Cited Rule IDs

As a user viewing a reply, I need to see which handbook rules Gemini actually referenced so I can verify the sources and know the citations are real.

#### Acceptance Criteria

3.1. WHEN `found_rule_ids()` receives a reply and passages, THE system SHALL extract all rule IDs from the reply using the `RULE_ID` regex pattern from `handbook_search.py`.

3.2. WHEN filtering extracted IDs, THE system SHALL keep only IDs that match a `rule_id` field in the provided passages.

3.3. WHEN matching rule IDs, THE system SHALL use case-sensitive comparison.

3.4. WHEN an extracted ID does not appear in passages, THE system SHALL exclude that ID from the returned list.

3.5. WHEN a rule ID appears multiple times in the reply, THE system SHALL include it only once in the returned list.

3.6. WHEN returning rule IDs, THE system SHALL preserve the order they first appear in the reply.

3.7. WHEN processing the reply, THE system SHALL NOT make additional AI calls to interpret or validate the reply text.

**Test:** Provide a reply mentioning three rule IDs (one twice, one hallucinated) with passages containing two of them, and verify the function returns only the two valid IDs in reply order without duplicates.

## Guardrails

### Citation Integrity

**What must never happen:** The system must never show a rule ID as a citation if that rule was not retrieved by the search.

**How code enforces it:** `found_rule_ids()` filters all extracted rule IDs against the `passages` list before returning them. If Gemini mentions FIN-099 but that ID doesn't appear in any passage's `rule_id` field, FIN-099 is excluded from the citation list. The handler only displays rule IDs returned by this function.

### Rule Boundary Accuracy

**What must never happen:** One rule's text must never include another rule's heading or content.

**How code enforces it:** `split_into_rules()` uses the `RULE_ID_PATTERN` regex to identify rule headings and defines each rule's text as ending at the next valid heading. When the regex finds `### **FIN-003`, that line belongs to FIN-003, not to FIN-001. The last rule's text ends at the handbook's end, not beyond it.

### Score Validity

**What must never happen:** Similarity scores must never fall outside the range 0.0 to 1.0.

**How code enforces it:** `search()` calculates `max(0.0, min(1.0, 1 - distance))` for each passage's score. The `max` and `min` clamp the value between 0.0 and 1.0 even if floating-point precision causes the distance to be slightly negative or greater than 1.0.

### Search Result Count

**What must never happen:** The system must never return more than TOP_K (5) passages from a search.

**How code enforces it:** `search()` passes `n_results=TOP_K` to Chroma's `query()` method. Chroma guarantees it will return at most `n_results` passages. The function does not add any additional passages after receiving Chroma's results.
