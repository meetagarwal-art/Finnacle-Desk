# Code generation plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Store each match's start position, rule_id (group 1), and title (group 2)
- [x] For each rule, calculate text boundaries: from end of heading line to start of next heading (or end of document)
- [x] Extract text slice, strip leading and trailing whitespace
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question's embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query collection with `query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results: for each result, get metadata and distance
- [x] Clamp distance to [0, 2] range (handle floating-point errors)
- [x] Calculate score as `1 - distance`
- [x] Build passage dict with rule_id, title, text, source (from metadata) and score
- [x] Return list of passages (already best-first from Chroma)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- [x] Build set of rule IDs from passages list (passage["rule_id"] for each)
- [x] Filter reply IDs: keep only those in the passages set
- [x] Deduplicate while preserving first-mention order
- [x] Return filtered list

## Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py` and confirm all pass
- [x] Run `uv run build_index.py` and confirm "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 citation
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no FIN-099 citation
- [x] Run `uv run check.py` and confirm all checks pass
