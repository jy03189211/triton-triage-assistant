# Step 6 — Confirmation gate (mandatory) + eng-project resolution

**This file holds the only confirmation gate in the skill (rule 6).** Nothing may be
created before the user explicitly confirms here. Rendering the description requires the
template in `workflow/ticket-template.md` — read that file when you reach the rendering
step below.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules`
> in `SKILL.md` (rules 1–10) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**Binding rules here:** rule 6 (exactly one gate — never combine the gate call with a creation call), rule 7
(project-key verification; CSV keys skip the probe), rule 9 (ticket bodies are a closed
set), rule 5 (no customer/account name in the body).

**Next:** `workflow/step-C7.md` — **only after an explicit confirmation.**

---

### Step 6 — Confirmation gate (mandatory)

**Implementation (hard rule): the gate MUST be presented via the
`ask_user_input_v0` tool — never as a prose question.** Print the gate
summary block as text first, then call the tool as the LAST action of
the turn:

```
--- BEGIN GATE CALL (send verbatim) ---
ask_user_input_v0({
  questions: [{
    question: "Create these tickets as shown above?",
    options: ["Yes, create", "No, I want changes"],
    type: "single_select"
  }]
})
--- END GATE CALL ---
```

Never combine the tool call with any creation call in the same turn.
The user's tap arrives as the next message; treat "No — stop here" as a
full stop (no tickets, no Slack suggestion).

First pack the technical prerequisites **into ONE turn (A3 — parallel tool calls / a
single bash for the CSV; do not split them across sequential turns)**: `atlassianUserInfo`,
the rule-7 project-key probe (only when a user-supplied key still needs verifying — CSV
keys skip it), and the CSV read. Then, from their results (read-only):

- **TRITON assignee (TRITON ONLY):** `atlassianUserInfo` → `accountId` (assign by accountId, display email;
  resolve via `lookupJiraAccountId` if missing).
- **TRITON project:** `TRITON` — fixed and known, no verification ever needed.
  Issue type is **`Defect`** — no metadata fetch (rule 8).
- **TRITON `components` (from the CSV `Jira Components` column):** take the value(s) from
  the Step-5 matched row's `Jira Components` cell — this column holds real Jira component
  names, so it is the ONLY source. The `Product` and `Component` cells are Step-5 routing
  prose and are **never** used as component names. **Split comma-separated cells and submit
  values one at a time**; never submit a comma-joined cell. A rejected component fails the
  create cleanly (zero-risk, same as rule 8) → try the next value from that cell. Per rule
  3, no Jira calls to pre-verify. **If the `Jira Components` column is missing or the cell
  is empty: STOP and ask (rule 3)** — never substitute a Product/Component prose value.
  Optional diagnostic, only after every `Jira Components` value is rejected: state why, then
  `searchJiraIssuesUsingJql project = TRITON ORDER BY created DESC` with
  `fields: ["components"]` only, `maxResults: 2–3`, never `description`. If a rejection or
  that probe reveals the real component, note it in Step 9 and propose a CSV update.
- **TRITON `Dev Owner Group`:** read BOTH cells of the matched row — `Dev Owner Group`
  (display name, for the gate summary) and **`Dev Owner Group ID` (the option id actually
  submitted at Step 7)**. Either column missing, or either cell empty → STOP and ask
  (rule 3). Never resolve a name to an id by letting Jira reject the create.
- **TRITON constant fields:** Root Cause Category `Defect`, Dev Owner Status `New`, Dev
  Owner Response `Other`, Supporting Tool Used `Other` — fixed values, nothing to resolve.
- **Eng project:** per "Resolving the eng project" below. Project key from the matched CSV
  row's `Project Key` column; issue type is `Defect` first, `Bug` on rejection (rule 8).

Then present in one message: the triage trail (identity → sub-type → eval result/override →
owning team + evidence), labeled **"gate summary — chat-only, never part of any ticket
field" (rule 9)**; the repro-existence declaration restated verbatim as printed in the
Step 2/3 message; the full
TRITON ticket to create — one meta line (project, type, components, summary = Intercom
subject, assignee, label, Affected MRR value or "not set", Dev Owner Group, and the four
constants: Root Cause Category `Defect` / Dev Owner Status `New` / Dev Owner Response
`Other` / Supporting Tool Used `Other`) plus the rendered description
wrapped in payload markers, which Step 7 sends byte-for-byte:
```
--- BEGIN TRITON DESCRIPTION ---
<the rendered description: first line `### Symptom`, last lines the footer>
--- END TRITON DESCRIPTION ---
```
the eng ticket **as a diff, not a second full body** — one line stating
project/type plus "description identical to TRITON except: `Summary` label instead
of `Symptom`, no footer" — the link `TRITON-xxxx is associated with <ENG>-yyyy`, and the
status change `TRITON-xxxx → Awaiting Dev Team` (Step 8c, once linked). Never
render the shared description twice, and do not separately re-list a parsed summary — the
description in the payload markers already carries it (C9). Only the text between the
BEGIN/END markers is ticket content. The drafts at this gate are final content (rule 2 —
missing markers stay). If DOUBLE-MISSING was flagged, restate it and get explicit go-ahead.
The eval's presence in the gate summary is either the one-line ✅ PASS or the rendered
Markdown report — raw judge JSON never appears in any user-facing message (Step 4b
output contract).

Confirm with `ask_user_input_v0` ("Create these tickets as shown above?" →
["Yes, create", "No, I want changes"]); plain yes/no if unavailable. On "No", edit and
re-present.

---

## Resolving the eng project

1. **User-supplied key:** verify per rule 7 (JQL probe); if valid, use it. If the probe
   errors, tell the user and continue below.
2. **CSV (primary):** use the project key from the Step-5 row's `Project Key` column;
   the match holds when the same row resolved ownership in Step 5 (CSV keys need no
   Jira verification — rules 3/7). Issue type per rule 8 (`Defect` first) — the CSV
   carries project keys, not issue types.
3. **No CSV match:** stop and ask (specify vs approved search — same as Step 5). A
   user-given team name is resolved via the CSV `Team` column first (rule 3); only if
   no row matches AND the user approves the search, use `getVisibleJiraProjects`
   (rule 7 — verified query, one search) to fuzzy-match project names/keys; confirm
   the match before creating.
4. **Team ≠ Project Key (hard rule).** The CSV `Team` column is a human-readable team name,
   used only for display and Slack context. The `Project Key` column is the Jira project
   key used for creation. These are different columns and often differ (e.g. Team "PRS" →
   Project Key "MM"). Never use the Team column value as a Jira project key.

The CSV is the live alias authority — always read it at runtime. Confirmed anchor:
`robin → ROB`. When a run confirms a new mapping, propose appending it to the CSV. If
nothing yields a visible project, do not guess — ask.
