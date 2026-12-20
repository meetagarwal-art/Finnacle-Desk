# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

### 1. Walk me through your architecture. Why this many parts?

**Module 1:** Built the FastAPI server (`app.py`) with `/api/chat` endpoint that calls `handler.handle()`. The chat page sends messages, the server routes them to the handler, which calls Gemini and returns structured JSON with reply, steps, and usage tokens.

**Module 3a:** Added the claims tool in `claim_tool.py` that lets the agent query the SQLite database (`data/claims.db`) for the employee's own claims. The tool is registered in `agent.py` and enforces employee-ID matching before the AI sees any data.

**Module 3b:** Built the agent loop in `agent.py` using LangGraph with a fixed graph: model step → tool step → check limits (max 4 calls). This architecture prevents infinite loops and makes the control flow testable.

**Module 6:** Added automated evals in `evals/scenarios.yaml` - 14 cases that run on every GitHub push in replay mode (no API key, zero cost). This proves the system still works after every code change without manual testing.

**Why these parts:** Each piece has one job. The server handles HTTP, the handler coordinates the flow, the agent manages tool calls, tools access data. I would not add a database ORM - SQLite with direct SQL is simpler and shows the actual queries being run.

---

### 2. How do you know the AI's answer is right?

**Module 2:** Built the handbook search in `rag.py` using ChromaDB vector embeddings. Each answer includes citations showing which rule IDs were retrieved (e.g., FIN-001 for meal limits). The search returns the top 3 most relevant passages.

**Module 2:** Added rule-ID validation in `handler.py` that extracts rule IDs from Gemini's answer and removes any that weren't in the retrieved passages. This prevents the model from inventing rules like "FIN-099" that don't exist.

**Module 6:** Created eval cases including `made-up-rule` that asks about FIN-099 (doesn't exist) and verifies the desk says "no such rule" instead of making up an answer. The eval report shows 0% hallucination rate (0 of 5 answer cases invented rules).

---

### 3. What is the agent not allowed to do, and how is that enforced?

**Module 3a:** The claims tool in `claim_tool.py` has no employee_id parameter - it reads from the asker context, never the message. The function signature is `def get_claims(status: Optional[str])` with no way to query other employees' data.

**Module 3a:** Built a refusal check in `handler.py` that uses regex to detect employee IDs in the message text. If another employee's ID is found, the system returns a refusal message before making any AI call. File: `handler.py`, function `_refuse_if_asks_about_others()`.

**Module 3b:** Added a 4-call limit in the agent graph (`agent.py`). The edge checks `len(state["all_steps"]) >= 4` and stops the loop. If the agent tries more calls, it's forced to give a final answer with what it has.

**Module 4:** Claim decisions happen in `claim_decision.py`, not by the AI. The agent calls `file_claim()` which runs Python code to check rules from `data/rule_card.csv` and writes the decision to the database. The AI cannot approve or reject claims.

**Module 5:** Manager approval uses signed links with HMAC-SHA256 signatures in `links.py`. The manager's decision is recorded with a guarded SQL UPDATE that checks `status = 'manager_review'` - only the first click changes anything. The agent cannot approve claims waiting for the manager.

---

### 4. What happens when the model's API fails or limits you?

**Module 1:** Built retry logic in `gemini_client.py` with 3 attempts and exponential backoff (wait 1s, then 2s, then 4s). After 3 failures, the system returns an apology: "I'm having trouble reaching my information right now."

**Module 1:** Tested this by turning off Wi-Fi and sending a question. The terminal showed "Gemini call failed (attempt 1/3)" then "(attempt 2/3)" then "(attempt 3/3)", then returned the apology message after ~7 seconds total.

---

### 5. What data goes to the model, and should it?

**Module 1:** All expense data is generated test data in `data/expense_claims.csv` and `data/employees.csv` - no real employee information. The database (`data/claims.db`) is seeded from these CSVs on first run.

**Module 1:** API keys live in `.env` (never committed - it's in `.gitignore`) and are loaded via environment variables in `gemini_client.py`. The key check command `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds no keys in staged files.

**Module 3a:** The employee ID comes from the UI's employee selector (which FastAPI provides in the request context), never from the message text the user types. File: `app.py` reads `employee_id` from the POST body, `handler.py` receives it as `asker` parameter, separate from `message.text`.

---

### 6. Which data structure or algorithm does your system rely on, and why?

**Module 2 (Vectors):** ChromaDB stores handbook passages as 768-dimensional embedding vectors in `chroma_data/`. Similarity search using cosine distance finds the top 3 relevant passages in ~0.1 seconds, even though meaning doesn't match keywords exactly.

**Module 2 (Set for IDs):** After retrieving passages, `handler.py` creates `cited = set(c["id"] for c in citations)` - a Python set of rule IDs. Checking if Gemini's answer contains a valid rule is O(1) lookup, not O(n) list scan.

**Module 3b (Graph):** The agent in `agent.py` is a LangGraph with fixed edges: START → model → should_call_tool → (yes) tool → model, (no) END. This directed graph structure prevents infinite loops (can't exceed 4 calls) and makes the control flow visible.

**Module 4 (Decision table):** Rules like meal limits live in `data/rule_card.csv` with columns for rule_id, parameter, grade, value. Changing a grade 3 meal limit from ₹3,000 to ₹3,500 requires editing one CSV row, not redeploying code.

**Module 4 (Set for duplicates):** The duplicate check in `claim_decision.py` builds `seen = {(c.vendor, c.expense_date) for c in earlier_claims}` - a set of tuples. Checking if a new claim is duplicate is O(1), not O(n) even if the employee has 100 earlier claims.

**Module 5 (State machine):** A claim in `data/claims.db` moves through states: manager_review → approved or rejected. The SQL schema doesn't allow skipping states or going backward. The status column is the state.

**Module 5 (HMAC signature):** Approval links use HMAC-SHA256 in `links.py`. The signature proves the link came from the system holding the secret key (32 bytes in `data/approval.key`). Changing one character in the token makes the signature invalid - SHA256 is cryptographically secure.

**Module 5 (Conditional update):** Recording a decision uses `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause is the condition - only the first click finds status='manager_review'. The row count (1 or 0) tells which click won.

---

### 7. What does one answer cost, and how slow is it?

**Module 1:** A simple handbook question costs ~1,500 input tokens + ~50 output tokens = $0.000575 at Gemini 3.5 Flash-Lite's paid price ($0.30 per 1M in, $2.50 per 1M out). The desk runs on the free tier so actual cost is ₹0.

**Module 1:** Latency for a handbook question is typically 2-5 seconds (measured in done checks). The eval report shows median 3.73s across 12 cases that call Gemini.

**Module 2:** The handbook search adds ~6 input tokens for the embedding call (the question text), taking ~0.1s. Total cost per answer: 1 embedding + 1-2 AI calls depending on whether the agent needs to call a tool.

**Module 3b:** A claims query needs 2 AI calls: first call decides to use the tool, second call formats the tool's JSON output into natural language. This costs ~2,500 input + ~100 output tokens = $0.001000 (double a simple handbook question).

**Module 6:** Running all 14 eval cases costs 16,752 input + 1,598 output tokens = $0.0090 total ($0.00064 per case on average). GitHub runs this on every push in replay mode (pre-recorded answers), so actual CI cost is ₹0.

---

### 8. What did you build, and how did you work?

**What I built:** Module 1: retries in `gemini_client.py`. Module 2: handbook search in `rag.py` and rule-ID validation. Module 3a: claims tool and refusal logic. Module 3b: agent loop with 4-call limit. Module 4: claim decision logic and duplicate check. Module 5: all four functions in `links.py` (sign, make_token, check_token, record_decision). Module 6: two eval cases in `evals/scenarios.yaml`.

**What was given:** The FastAPI server structure, the UI, the test files (locked), the eval runner, the approval pages, the database schema. I filled in the logic, not the scaffolding.

**How I worked:** Used G.U.I.D.E. workflow documented in `guide-history/module-*/` folders: wrote requirements → execution plan → code generation plan → implementation → tests. Each module has an `audit.md` with timestamped entries showing every approval and decision point.

**One rejection:** In Module 2, Kiro suggested adding a relevance score threshold to filter weak search results. I kept all top-3 results instead because even a weak match might contain the rule the employee needs, and the citations let them judge relevance themselves. Better to show context than hide potentially useful information.
