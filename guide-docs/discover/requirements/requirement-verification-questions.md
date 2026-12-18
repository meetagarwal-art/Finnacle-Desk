# Requirements verification questions: Module 2

## Question 1: Rule text boundaries
When extracting rule text, should we include the rule's heading (e.g., "### FIN-001 Meals") in the `text` field, or only the paragraph that follows?

**Options:**
A. Include the heading in the `text` field  
B. Exclude the heading from `text` (it appears only in `full_content`)  
C. Include only the rule ID in `text`  
D. Other (please describe)

**Recommended:** B. The docstring says "text runs from the end of its heading", so the heading itself is not part of the text field. The `full_content` combines them: `"{rule_id} {title}\n\n{text}"`.

[Answer]:B

---

## Question 2: Score clamping
Chroma returns cosine distance, which is normally 0 to 2 for normalized vectors. Should we clamp negative distances (from floating-point error) to zero?

**Options:**
A. Clamp both negative distances and distances > 2 to [0, 2], then compute score  
B. Use the distance as-is, letting score go slightly outside [0, 1]  
C. Only clamp negative distances to 0  
D. Other (please describe)

**Recommended:** A. The requirement says "kept between 0 and 1", so we ensure distance is in [0, 2] before computing score = 1 - distance.

[Answer]:A

---

## Question 3: Rule ID extraction order
When the reply mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also, FIN-001 covers Y."), should it appear once in the list (at its first mention) or twice?

**Options:**
A. Each ID appears only once, at the position of its first mention  
B. Each ID appears as many times as the reply mentions it  
C. Return IDs in the order they appear in passages, ignoring reply order  
D. Other (please describe)

**Recommended:** A. The requirement says "in the order the reply first names them", so each ID is listed once at its first appearance.

[Answer]:A

---

## Question 4: Whitespace in rule text
Should we preserve all whitespace (line breaks, indentation) in the rule's text as it appears in the markdown, or normalize it?

**Options:**
A. Preserve all whitespace exactly as in the markdown file  
B. Strip leading/trailing whitespace only  
C. Normalize all whitespace to single spaces  
D. Other (please describe)

**Recommended:** B. The docstring says "with spaces trimmed", which means strip leading and trailing whitespace but keep internal formatting (line breaks, bullets) as-is.

[Answer]:B

---

## Assumptions

1. **Heading format is strict**: Every rule heading matches `RULE_ID_PATTERN` exactly: `### **RULE-ID Title**`. Headings not matching this pattern are not rules.

2. **Last rule ends at document end**: The final rule's text runs from its heading to the end of the handbook (no next heading to stop it).

3. **No nested headings**: Rules use `###` headings, and there are no `####` or deeper headings within a rule that would confuse the split.

4. **Case sensitivity in rule IDs**: Rule IDs are case-sensitive as written (e.g., FIN-001, AUTO-001), and the regex `RULE_ID` in `found_rule_ids()` matches them case-sensitively.

5. **Chroma query returns all requested results**: When we ask for `TOP_K` results, Chroma returns that many (or fewer if the collection is smaller), each with a distance.
