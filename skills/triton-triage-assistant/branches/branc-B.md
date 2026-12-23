# Branch B — Self-resolvable request

Reached from `SKILL.md` Step 3 when the Issue Identity verdict is **B**.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules` in
> `SKILL.md` (rules 1–10) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**Binding rules — these bite hardest on this path:**

| Rule | Short name | Where it bites |
|------|-----------|----------------|
| 1 | Intercom is read-only | Never edit the conversation |
| 2 | No fabrication | Never invent a playbook action, tool, or channel |
| 3 | CSV is authoritative | Step 1/2 below — no matching row → STOP and ask, never improvise |
| 4 | Slack `response_format: detailed` | Only if the user approves the Slack fallback |
| 5 | English + no customer PII | The ready-to-paste message names no account |
| 6 | One confirmation gate | This path creates nothing — no Jira, no gate needed |

Branches A and B end the workflow with **no Jira tickets** unless the user explicitly
overrides (record the triage recommendation in the ticket if they do).

**Branch B — Self-resolvable request.** The playbook lives in
`assets/Requests Playbook.csv` (path relative to this skill folder).

1. **Read the CSV** and semantically match the customer's request against the
   `Request Description` column: pick the row whose description best matches the request's
   meaning (deliberately semantic, unlike Step 5's LITERAL-FIRST rule; the CSV descriptions
   are the controlled vocabulary). Quote both the matched `Request Description` cell and the
   customer sentence it matched. If several rows are plausible, ask **by click** (rule 11) with one
   option per row (`<Request Description> — <Action>`). If none plausibly matches, STOP and
   ask (rule 3): state whether it is (a) no matching row or (b) the file is
   missing/unreadable, then ask **by click** with exactly:
   `add a playbook row — I draft the row text for you to approve` /
   `reclassify — re-run Step 3 with this as a defect or content case` /
   `approve a Slack search — I look for prior handling`. Never improvise.
   **Tool loading:** Branch B loads NO tools of its own — the playbook is a CSV read. Only
   if the user clicks `approve a Slack search`, issue exactly one `tool_search` with the query
   `Slack search`, then search with `response_format: detailed` (rule 4). Never load
   Jira, Confluence or Atlassian tools on this branch: Branch B creates nothing, and this
   branch existing to stay out of Jira is the whole point.
2. **Branch on the matched row's `Escalation Needed` field:**
   - `true` → carry the row's team/channel into the report-back. Channel/team come ONLY
     from the row's columns; if the row lists no channel, say "playbook lists no channel
     for this row" — never guess one.
   - `false` → self-serve. Report which tool to use and what to do, both from the row's
     `Action` field (and tool column if present); do not substitute your own procedure.
3. **Report back (Branch B format, English):** matched row (both quotes), then:
   - Escalation `true`: `Suggest raising this in <#channel> with <team>` + a
     ready-to-paste one-liner (`[Product keyword]: [≤20-word request]. Can you please take
     a look? Thanks`, no eng-ticket URL).
   - Escalation `false`: `Suggested self-serve: use <tool> to <Action cell content>`.
   Offer to draft the customer reply or internal request, then stop. No tickets, no eval.
