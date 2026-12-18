# Execution plan: Module 2

## Files to change

### 1. `build_index.py` — `split_into_rules()` function
**What:** Fill the function that splits the handbook into one passage per rule.

**How:** Use `RULE_ID_PATTERN.finditer()` to find all rule headings. For each match, extract the rule_id (group 1) and title (group 2). The text runs from the end of the heading line to the start of the next heading (or end of document for the last rule). Strip leading and trailing whitespace from text. Build full_content as `f"{rule_id} {title}\n\n{text}"`.

**Why this order:** This function must work before we can build the index or run tests.

### 2. `handbook_search.py` — `search()` function
**What:** Fill the function that searches the handbook for the closest passages to a question.

**How:** Call `embed_question(question)` to get the question vector. Call `open_collection()` to get the Chroma collection. Query the collection with `query(query_embeddings=[embedding], n_results=TOP_K)`. Extract the results and transform each: get metadata fields (rule_id, title, text, source) from the result, and compute score = 1 - distance, clamped to [0, 1]. Return the list of passages.

**Why this order:** Searching depends on split_into_rules working (the index must be built first), but this function is independent of found_rule_ids.

### 3. `handbook_search.py` — `found_rule_ids()` function
**What:** Fill the function that filters rule IDs from the reply, keeping only those the search found.

**How:** Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text. Build a set of rule IDs from the passages list. Walk through the reply's IDs in order, keeping only those in the passages set, and deduplicate (each ID appears once at its first mention). Return the filtered list.

**Why this order:** This is independent of the other two functions and can be done last.

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module2.py` — all tests pass (the live test is skipped by default)
2. **Build index:** `uv run build_index.py` — ends with "Rules indexed: 12"
3. **Integration test 1:** `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001
4. **Integration test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012` — shows no citation for FIN-099
5. **Code quality:** `uv run check.py` — all checks pass

## What will not be done

- No changes to the download, embedding, or Chroma storage in `build_index.py`
- No changes to `open_collection()` or `embed_question()` in `handbook_search.py`
- No changes to `handler.py`, `main.py`, or `ui/`
- No changes to the locked test file `tests/test_module2.py`
- No new features beyond the three required functions
