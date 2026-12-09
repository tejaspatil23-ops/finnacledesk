# Requirement Verification Questions - Module 2

Before I write the requirements for the three RAG functions, I need to clarify design decisions with you.

## Question 1: Rule Text Boundaries

When splitting the handbook, where does each rule's text end?

**Options:**
A. At the start of the next heading (the line starting with `###`)
B. At the end of the entire handbook if it's the last rule
C. Both A and B

**Recommended: C**

[Answer]: C — Each rule's text starts after its heading and ends at the next valid rule heading (###) or at the end of the handbook if it is the last rule. Use the given RULE_ID_PATTERN to identify headings, skip sections without valid rule IDs, and assume clean_markdown() has already cleaned the text before split_into_rules() runs.

**Why this matters:** Rules must not "swallow" each other. If FIN-001's text includes FIN-003's heading and content, the search would attribute FIN-003's information to FIN-001, making citations incorrect.

---

## Question 2: Full Content Format

What should the `full_content` field contain (the text that gets embedded)?

**Options:**
A. Just the rule text
B. `{rule_id} {title}\n\n{text}` exactly as specified
C. The original markdown heading plus the text

**Recommended: B**

[Answer]: B — Store the content as {rule_id} {title}\n\n{text} exactly. Include the rule ID and title to improve search matching, and use this full content for embedding only; do not return it in search results.

**Why this matters:** Including the rule ID and title in the embedded content helps the search match questions that mention rule IDs or category names (like "meals" or "conveyance"). The double newline keeps the title separate from the body.

---

## Question 3: Score Calculation

How should we calculate the similarity score from Chroma's cosine distance?

**Options:**
A. `score = 1 - distance` (clamped between 0 and 1)
B. `score = distance` directly
C. Convert distance to a percentage

**Recommended: A**

[Answer]: — A, Calculate the score using 1 - cosine_distance and clamp it between 0.0 and 1.0. The Chroma index is already configured with the cosine distance metric in build_index.py.

**Why this matters:** Chroma returns cosine *distance* (0 = identical, higher = more different). We want a *score* where 1 = best match, 0 = no match. The formula `1 - distance` inverts it correctly. Clamping handles any edge cases where distance might be slightly negative or >1 due to floating point precision.

---

## Question 4: Search Result Ordering

Should `search()` return passages in a specific order?

**Options:**
A. Best match first (highest score), descending order
B. Random order
C. Alphabetical by rule ID

**Recommended: A**

[Answer]: A — Return passages in descending order of similarity, with the best match first. Keep the order returned by Chroma because it already provides results according to relevance.

**Why this matters:** The handler shows the most relevant passages to Gemini and displays citations in order. If the best match is last, Gemini might miss the most relevant rule, and users would see less relevant citations first.

---

## Question 5: Found Rule IDs - Validation Logic

How should `found_rule_ids()` determine which IDs to return?

**Options:**
A. Extract all rule IDs from the reply using regex, then filter to only those found in passages
B. Return all rule IDs mentioned in the reply, regardless of search results
C. Return only rule IDs from passages, regardless of what the reply mentions

**Recommended: A**

[Answer]: A — Extract rule IDs from Gemini's reply using regex and keep only IDs that are present in the retrieved passages. Use the given RULE_ID pattern from handbook_search.py, with exact case-sensitive matching, so made-up rule IDs are never shown as valid citations.

**Why this matters:** This prevents showing made-up rule IDs (like FIN-099) as sources. If Gemini hallucinates a rule ID, users must not see it as a verified citation. We only show IDs that the search actually found.

---

## Question 6: Found Rule IDs - Ordering

What order should `found_rule_ids()` return the IDs?

**Options:**
A. Order they first appear in the reply (preserving Gemini's citation flow)
B. Alphabetical order
C. Order they appear in passages (by relevance score)

**Recommended: A**

[Answer]: A — Return rule IDs in the order they first appear in Gemini's reply, keeping each ID only once. Use plain Python regex and filtering without making another AI call.

**Why this matters:** When a reply says "Per FIN-001 and FIN-003, you can claim meals (FIN-001)...", showing citations as [FIN-001, FIN-003] follows the reply's narrative flow. If FIN-001 appears twice, it should only appear once in the list.

---

## Question 7: Search Implementation - Chroma Query

What parameters should we pass to Chroma's `query()` method?

**Options:**
A. Query with the question's embedding, requesting TOP_K results, include distances and metadatas
B. Query with just the question text string
C. Query with embedding and return all results

**Recommended: A**

[Answer]: A — Pass the question's embedding to Chroma's query() method with n_results=TOP_K (5) and include=["distances", "metadatas"]. Return each passage with rule_id, title, text, source, and score; use full_content only for embedding, not in the returned results.

**Why this matters:** Chroma needs the vector embedding (from `embed_question()`) to find similar passages. We need `n_results=TOP_K` to get exactly 5 passages, `include=["distances", "metadatas"]` to get both the similarity distances and the passage data we stored.

---

## Question 8: Empty Search Results

What should `search()` return if the index is empty or no matches are found?

**Options:**
A. Return an empty list `[]`
B. Raise an exception
C. Return a list with a placeholder passage

**Recommended: A**

[Answer]: A, Return an empty list [] when the index contains no matching results or the search finds nothing. However, if the index has not been built, allow the existing open_collection() error to propagate with its message asking the user to run build_index.py; do not silently catch that error.

**Why this matters:** An empty list is the natural Python way to signal "no results". The handler already checks `if passages:` before building context, so returning `[]` gracefully degrades to asking Gemini without handbook context.

---

## Assumptions I'm Making

Based on the task description and existing code:

1. **Regex Pattern**: The given `RULE_ID_PATTERN` correctly matches headings like `### **FIN-001 Meals**` with group 1 = rule_id, group 2 = title

2. **Text Cleaning**: The `clean_markdown()` function already runs before `split_into_rules()`, so we work with cleaned text

3. **Chroma Configuration**: The index is already created with cosine distance metric (from `build_index.py`)

4. **TOP_K Constant**: We use the given `TOP_K = 5` from `handbook_search.py`

5. **Rule ID Pattern**: The `RULE_ID` regex in `handbook_search.py` matches the format used in the handbook (capital letters, hyphen, three digits)

6. **No Duplicate Handling**: If a rule ID appears multiple times in the reply, we keep it only once in `found_rule_ids()`

7. **Case Sensitivity**: Rule IDs are case-sensitive (FIN-001, not fin-001)

8. **Score Bounds**: We clamp scores between 0.0 and 1.0 to handle any floating-point edge cases

9. **Passage Fields**: Each passage dict returned by `search()` must include at minimum: `rule_id`, `title`, `text`, `source`, `score` (as the test expects)

10. **Full Content Not Returned**: The `full_content` field is used for embedding but not returned in search results (only metadata fields are returned)

---

## Notes

Please review each question, write your answer after `[Answer]:`, and save this file. Once you've answered all questions, let me know and I'll proceed to write the requirements document.

The key insight of RAG: We're not teaching Gemini new facts. We're giving it the right handbook pages for each question, so it can answer from the company's actual rules instead of from its training data or imagination.
