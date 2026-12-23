# Branch C — Defect (full escalation path)

Reached from `SKILL.md` Step 3 when the Issue Identity verdict is **C**. This file is read
with `view` ONLY after that verdict — Branch A/B runs never load it.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules` in
> `SKILL.md` (rules 1–10) remain in force for every step below and are NOT restated here.
> If they are not in your context, re-read `SKILL.md` before proceeding.

**Binding rules for this path — all ten, but these bite hardest here:**

| Rule | Short name | Where it bites in this file |
|------|-----------|------------------------------|
| 2 | No fabrication | Step 4b eval, Step 7 body guard — missing markers stay missing |
| 3 | CSV is authoritative | Step 5 routing, Step 6 components — never Jira-verify a CSV value |
| 5 | English + no customer PII in bodies | Step 7 body guard — no account names in the description |
| 6 | Exactly one confirmation gate | Step 6 — nothing creates before the user confirms |
| 7 | Project-key verification | Step 6 packing turn — CSV keys skip the probe |
| 8 | Optimistic creation | Step 7 — `Defect` → `Bug` → metadata only if both fail |
| 9 | Ticket bodies are a closed set | Step 7 + template — only the five template elements |

---

## Required tools (Branch C only)

Load these ONLY now — see the staged-loading table below.

- **Jira MCP (the only tools the happy path loads):** `atlassianUserInfo`,
  `createJiraIssue`, `editJiraIssue`, `createIssueLink`, `lookupJiraAccountId`,
  `searchJiraIssuesUsingJql` (doubles as the rule-7 project-key probe), `getJiraIssue`
  (the Step 8b MRR verification always runs, so this one is core, not fallback),
  `transitionJiraIssue` (Step 8c TRITON status; comes from load #6, not #2).
- **Jira fallback-only tools** — invoked only in their documented fallback cases. They
  ride along with the Jira load when they rank high enough; if one is absent, go straight
  to its documented fallback, do not hunt for it individually:
  `getJiraProjectIssueTypesMetadata` — only after both `Defect` and `Bug` are rejected
  (rule 8); `getIssueLinkTypes` — only if the `Association` link fails;
  `getTransitionsForJiraIssue` — only if the Step 8c transition is rejected;
  `getVisibleJiraProjects` — full project list, only for fuzzy team-name matching when
  the CSV has no row (rule 7; verified query `getVisibleJiraProjects get projects`);
  `getAccessibleAtlassianResources` — only if a call 404s on the known cloudId.
- **Confluence and Slack tools are NOT part of the Branch-C load.** `getConfluencePage` /
  Rovo `search` and `slack_search_public_and_private` are needed ONLY on the Step-5
  no-CSV-match research path, which requires explicit user approval and almost never runs.
  They load then, and only then (loads #4/#5 below). Do not pull them defensively — the
  Atlassian MCP carries a large Confluence surface, and dragging it into every defect run
  to serve a rare fallback is exactly the waste the staged loading exists to prevent.
- Skill asset: `assets/Eng team routing.csv` — authoritative product/component → team /
  Jira project key / ticket type table (Step 5 routing AND Step 6 TRITON `components`).
- Eval files (read only when the defect path runs, Step 4b):
  `eval/ticket-quality-eval.md` (entry) → `eval/phase-1-information-extraction.md` →
  `eval/phase-2-semantic-eval.md` → back to the entry for the anti-pattern case and gate.
- Script: `scripts/render_eval_report.py` — renders the eval JSON into the report tables.
  **It is a PYTHON file: invoke it with `python3`, never with `bash`** (see Step 4b). Runs
  on every eval, including a clean PASS. Never `view` the script itself.

Known Meltwater cloudId: `8b043a69-0478-492e-9dd0-4f20aa87de18`
(re-confirm via `getAccessibleAtlassianResources` only if a call 404s).

**Staged tool loading (hard rule — at most these `tool_search` calls per run):**

| # | When | tool_search query | Loads |
|---|------|-------------------|-------|
| 1 | Before Step 2 (already done in core) | `Intercom get_conversation` | Intercom tools |
| 2 | Now that Branch C is decided (Step 4/5) | `Jira create edit issue link JQL search` | The Jira create/edit/link/search set |
| 3 | **Same turn as #2, always** | `Atlassian user info account` | `atlassianUserInfo` — see the recall note below |
| 4 | **Only** if the user approved Step-5 fallback research | `Confluence page read search` | Confluence tools |
| 5 | **Only** if the user approved the Slack fallback | `Slack search` | Slack tools |
| 6 | **Same turn as #2, always** (`max_results` 2) | `transition Jira issue status` | `transitionJiraIssue`, `getTransitionsForJiraIssue` — query #2 does not recall them |

**Loads #4 and #5 are conditional and normally never fire.** A defect run that matches a
CSV row — the overwhelming majority — issues exactly #2, #3 and #6. Never pre-load Confluence
or Slack "in case Step 5 misses": if the CSV matches, they are dead weight, and if it does
not, Step 5 stops for user approval anyway, which is the natural moment to load them.

**Query #2 is deliberately Jira-worded, not "Atlassian"-worded.** The Atlassian MCP hosts
Jira *and* Confluence; a query built around the word "Atlassian" ranks Confluence page
tools alongside the Jira ones and drags their schemas into every defect run. Keep the Jira
verbs (`create`, `edit`, `link`, `JQL`) in the query and the Confluence surface stays out.
Also keep `max_results` tight — request roughly the number of tools listed above, not a
broad sweep; each extra result is a full schema re-sent.

**`atlassianUserInfo` recall (verified failure — do not re-discover it):** query #2 does
NOT reliably return `atlassianUserInfo`, despite the words "user info" appearing in it.
Issue #3 as a **second call in the SAME turn as #2** (parallel tool calls — never a
separate later turn). Discovering the gap at Step 6 and searching then costs a THIRD full
Atlassian schema dump, ~12 overlapping tool schemas re-sent for one tool. Two queries
issued together cost one dump plus one small delta; two queries issued turns apart cost
two dumps.

No `tool_search` calls outside these six. The Jira dump is deliberately deferred to
this point: Branch A/B runs never touch Jira, and this skill's core value is stopping most
runs at A/B — an opening Atlassian load taxes every non-defect ticket for nothing. A
tool that did not appear in its designated load is treated as unavailable for this
session — go straight to its documented fallback (e.g. manual-link instructions for
`createIssueLink`); do not burn extra searches hunting for it, except the single retry
allowed by the query rules below.

**tool_search query rules:** phrase queries as natural-language descriptions of the
function, never as camelCase tool names. Verified mappings:
- `createIssueLink` → `link between two Jira issues`
- `atlassianUserInfo` → `Atlassian user info account` — **must be its own query (load #3);
  the combined query #2 does not recall it**
- `transitionJiraIssue` / `getTransitionsForJiraIssue` → `transition Jira issue status` (load #6)
- `getConfluencePage` / Rovo `search` → `Confluence page read search`
- `getJiraIssue` → `get Jira issue details`
- `getVisibleJiraProjects` → `getVisibleJiraProjects get projects` (its description is just
  "Get projects" — too short for a natural-language query to match; near-verbatim name is required)

A miss on a name-based query proves nothing. Before declaring a tool unavailable and
degrading to its fallback, retry once with a function-description query — except
`getVisibleJiraProjects`, whose verified query is final (rule 7: its two-word
description defeats any function-description query).

---

## Step index (hard rule — read each file when its step is reached)

This file is an **index only**. Every step lives in its own file so nothing can be silently
truncated (rule 10). Read a step's file when you reach that step; do NOT act on a step from
memory, and do NOT pre-read the whole set at run start.

| Step | File | What it does |
|------|------|--------------|
| 4 | `workflow/step-C4.md` | Sub-type (Transient/Reproducible) + `eval/ticket-quality-eval.md` gate — read-only |
| 5 | `workflow/step-C5.md` | Owning-team recommendation from `assets/Eng team routing.csv` — read-only |
| 6 | `workflow/step-C6.md` | **Confirmation gate (mandatory)** + eng-project resolution |
| — | `workflow/ticket-template.md` | Shared description template (read with Step 6, reused at Step 7) |
| 7 | `workflow/step-C7.md` | Create the TRITON ticket (7a) and the eng ticket (7b) |
| 8 | `workflow/step-C8.md` | Link the tickets + MRR write-back and its mandatory verification (8b) + TRITON status → `Awaiting Dev Team` (8c) |
| 9 | `workflow/step-C9.md` | Report back + Slack raise suggestion |

**One file at a time, in order (hard rule).** Read a step's file, finish that step, then
read the next. Do NOT batch several step files into one turn, and do NOT read ahead — each
step's output is the input to the next, and reading ahead invites acting on a later step
before the current one is settled. Step 6 is a hard stop: nothing past it is read until the
user has confirmed.

`eval/ticket-quality-eval.md` is read at Step 4b; its `eval/eval-appendix.md` (judge prompt + JSON
schema) is read ONLY if that eval comes back FLAGGED.

```
Step 4  Sub-type + eval gate                 (read-only)
Step 5  Team ownership recommendation        (read-only)
Step 6  Confirmation gate (MANDATORY)
Step 7  Create TRITON (7a) + eng (7b)
Step 8  Link + MRR write-back (8b verify) + TRITON status (8c)
Step 9  Report back
```

---

## Failure handling

- **Ambiguous identity** — present both with evidence; ask.
- **Project-key probe inconclusive** — any response that is not a clear valid/invalid
  signal → treat the key as unverified and ask **by click** (rule 11): `retry the probe` /
  `use it anyway` / `give me a different key`. Never guess from an inconclusive response.
- **Eval blocks (`SUSPECTED-INVENTED` etc.)** — hard stop until verified, rewritten to
  source-supported content only, or `override` (recorded).
- **Ownership conflict** — present candidates as clickable options (rule 11), one per
  candidate team plus `none of these`; user decides. Never prose-ask.
- **Component name rejected** — retry the next CSV candidate (Product cell first, one at a
  time); JQL fallback only after all candidates fail (Step 6).
- **Assignee rejected (TRITON ONLY)** — create, then `editJiraIssue`.
- **Issue type rejected** — retry per rule 8 (`Bug`, then metadata); never submit a type
  known to be invalid.
- **`Association` link fails** — `getIssueLinkTypes`, then `Relates` if truly absent; say so.
- **TRITON status not set (Step 8c)** — not linked: leave the status alone; transition
  rejected: one lookup, one retry. Either way, report it in Step 9 as an action item.
- **MRR verification mismatch (Step 8b)** — one `editJiraIssue` retry, one re-read; if it
  still disagrees, stop and report expected vs actual with the manual-fix instruction.
  Never loop against the sync bot, never report the run as clean.
- **Partial completion** — report exactly what exists and what remains; before any retry,
  check for duplicates via `searchJiraIssuesUsingJql` (or `getJiraIssue` with
  `fields: ["key","assignee"]` if the key is known).
