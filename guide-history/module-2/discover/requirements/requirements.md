# Requirements: Module 2 RAG over the Finance handbook

## Goal
The Finance help desk answers questions using the company handbook instead of Gemini's training data. The desk searches the handbook for the closest rules, gives them to Gemini as context, and shows only the rules the search actually found as sources. This prevents hallucinated rule IDs (like FIN-099) from appearing.

## Functional requirements

### FR1: Split the handbook into searchable rules
The handbook is split into one passage per rule. Each passage has:
- `rule_id`: the rule identifier (e.g., FIN-001)
- `title`: the rule's title (e.g., Meals)
- `text`: the rule's content, from the end of its heading to the start of the next heading, with leading and trailing whitespace trimmed
- `full_content`: the text that is embedded, formatted as `"{rule_id} {title}\n\n{text}"`

The split uses the given `RULE_ID_PATTERN` regex: `### **RULE-ID Title**`. The handbook has 12 rules.

**How tested:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` check the count, structure, and boundaries. `uv run build_index.py` ends with "Rules indexed: 12".

### FR2: Search by meaning, return closest passages with scores
Given a question, the search returns the TOP_K (5) closest handbook passages, ordered best-first by cosine similarity. Each passage includes all metadata (rule_id, title, text, source) plus a `score` from 0 to 1, where score = 1 - cosine_distance, clamped to [0, 1].

The search embeds the question using the given `embed_question()` (Gemini with task type RETRIEVAL_QUERY), queries the Chroma collection (cosine distance), and transforms distances to scores.

**How tested:** `test_the_closest_rule_comes_first()` checks that FIN-003 is first when the fake embedder points at it. `test_passages_are_best_first_with_all_their_fields()` verifies ordering, score range, and fields.

### FR3: Show only rule IDs that the search found
The desk cites only rule IDs that appear in both the reply and the search results. If Gemini invents a rule ID (like FIN-099) that the search never found, it is never shown as a source.

The function `found_rule_ids(reply, passages)` extracts rule IDs from the reply using the regex `\b[A-Z]+-\d{3}\b`, keeps only those present in the passages list, and returns them in the order the reply first mentions them (each ID listed once).

**How tested:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` check filtering and ordering. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

## Guardrails

### GR1: No hallucinated sources
A rule ID the search didn't find is never shown as a source. This is enforced by `found_rule_ids()` filtering the reply's IDs against the passages list before handler.py builds the citations.

### GR2: No rule text swallowing
Each rule's text stops at the next rule's heading (or document end for the last rule), so rule boundaries are correct. The regex `RULE_ID_PATTERN` and text slicing enforce this.

### GR3: Keys stay in .env
The Gemini API key is never printed or staged in git. The check at Finish ensures this: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### GR4: No changes to given parts
Only `split_into_rules()` in `build_index.py` and `search()`, `found_rule_ids()` in `handbook_search.py` are changed. The download, embedding, collection setup, and locked tests stay as given.
