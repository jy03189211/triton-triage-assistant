---
name: "triton-triage-assistant"
description: "Triage a Meltwater Intercom Tracker and create linked TRITON + eng Jira tickets. Classifies the case as (a) premium/licensed content — reroute to Content Engineering; (b) self-resolvable request — match assets/Requests Playbook.csv, no ticket; or (c) defect — Transient vs Reproducible, ticket-quality-eval gate, route via assets/Eng team routing.csv, then create and link a TRITON ticket and an eng ticket. Flag -search: read-only lookup of related Slack, Jira and Confluence material as fixed tables. Flag -log: read-only Coralogix backend-error lookup for the product (Dashboard / Newsletter), past 15 minutes by default, fixed tables plus share link. Neither flag triages or creates tickets. ALWAYS use when given an Intercom tracker link or on requests like \"triage this tracker\", \"create a triton ticket\", \"escalate this to a team\", \"search for related context on this tracker\", or \"check the backend logs / Coralogix for this tracker\".\n"
---

# TRITON Triage Assistant

Triage-first escalation workflow for Meltwater Tier 3. From one Intercom tracker
conversation: decide the case type, route non-defects away from Jira, and escalate only
genuine, evaluated, well-owned defects into two linked Jira tickets.

## Inputs

1. **Intercom tracker link** (required). Trailing numeric segment = conversation ID.
   If missing, ask before doing anything.
2. **Eng team name or Jira project key** (optional). A short uppercase code is verified
   per rule 7 (JQL probe); if valid, use it as the eng project directly and skip Step 5
   research (one-line mapping confirmation at the Step 6 gate). A team name is resolved
   via `assets/Eng team routing.csv`. If omitted, Step 5 recommends a team.
3. **`-search` flag** (optional). Switches the run to search mode:
   `/<skillname> <intercom link> -search`. Ignores input 2 entirely.
4. **`-log` flag** (optional, optionally followed by a window such as `2h`). Switches the
   run to log mode: `/<skillname> <intercom link> -log`. Ignores input 2 entirely. Mutually
   exclusive with `-search` — if both are present, ask by click which one to run (rule 11).

## Required tools (core — Steps 1–3 only)

- Intercom MCP: `get_conversation`, `get_company` / `get_contact`.
- Skill asset: `assets/Requests Playbook.csv` — authoritative Branch-B request playbook;
  read only when Step 3 lands on Branch B (see `branches/branc-B.md`).

Tools are deferred — load schemas with `tool_search` before first call; do not guess
parameter names.

**Staged tool loading (hard rule).** Exactly ONE `tool_search` call happens in the core:

| When | tool_search query | Loads |
|------|-------------------|-------|
| Before Step 2 | `Intercom get_conversation` | Intercom tools |

Do NOT front-load the Jira dump at run start: Branch A/B runs never touch Jira, and
this skill's core value is stopping most runs at A/B — an opening Atlassian load taxes
every non-defect ticket for nothing. The Jira load, the full tool list, the cloudId, and
the `tool_search` query rules live in `branches/branc-C.md` and are read only after Step 3
returns verdict C.

**Slack and Confluence are never loaded by default (hard rule).** In a run with no
`-search` flag, NO Slack or Confluence tool is loaded unless the user explicitly approves
fallback research — which happens only on the Branch-C Step-5 no-CSV-match path or the
Branch-B `approve a Slack search` option. Both are rare and both are user-gated. `-search` mode is the only
path that loads them unconditionally, and it loads no Jira write tools in exchange.
`-log` mode loads Coralogix (`query_dataprime`, `get_datetime`) and nothing else beyond
Intercom — no Slack, no Confluence, no Jira.

## Progressive disclosure (file map — hard rule)

This skill is split so that a run loads only what its branch needs. **Read a file with
`view` only when its trigger fires; never pre-read one "just in case."**

| File | Read it when | Contains |
|------|--------------|----------|
| `SKILL.md` (this file) | always | Inputs, Global rules, Step 1, pointers |
| `modes/search.md` | Step 1 parsed **`-search`** | Slack/Jira/Confluence lookup + fixed tables; **terminal — Steps 2–9 and `branches/` are skipped** |
| `modes/log.md` | Step 1 parsed **`-log`** | Log-mode spine: opening notice, Coralogix tool contract, Step 2 digest, product decision, dispatch to ONE product file; **terminal — Steps 3–9 and `branches/` are skipped** |
| `modes/log/dashboard-log.md` | `modes/log.md` decided **Dashboard** | Dashboard-ID extraction, Stage 1 unified-search-server query, Stage 2 horace / all-subsystem trace queries, fixed tables, Coralogix share links |
| `modes/log/newsletter-log.md` | `modes/log.md` decided **Newsletter** | Placeholder — reports "not implemented" and stops; no query plan yet |
| `workflow/step-2.md` | every triage run | Conversation read, excerpt digest, draft sections |
| `workflow/step-3.md` | after Step 2 | A/B/C classification + branch dispatch table |
| `branches/branc-A.md` | Step 3 verdict = **A** | Premium/licensed-content handling; stop |
| `branches/branc-B.md` | Step 3 verdict = **B** | Requests-playbook matching; stop |
| `branches/branc-C.md` | Step 3 verdict = **C** | Branch-C spine: Jira tool loading, the **step index** for `workflow/step-C*.md`, failure handling |
| `workflow/step-C4.md` … `step-C9.md` | per the index in `branc-C.md` | One file per Branch-C step (4, 5, 6, 7, 8, 9) |
| `workflow/ticket-template.md` | with Step 6, reused at Step 7 | The shared description template |
| `eval/ticket-quality-eval.md` | Step 4b (inside Branch C) | Eval entry: inputs, anti-pattern case, gate decision |
| `eval/phase-1-information-extraction.md` | from the eval entry, first | Product / Name / Instance checks |
| `eval/phase-2-semantic-eval.md` | from the eval entry, second | E0–E4 and the invention flags |
| `eval/eval-appendix.md` | Step 4b, **FLAGGED branch only** | Judge prompt + judge JSON schema |

**Every file is deliberately kept well under the `view` truncation threshold.** Do not merge
them back together, and do not let one grow past ~250 lines (rule 10).

**Invariant:** the Global rules below stay in force inside every file above. A step or
branch file is a continuation of this one, never a fresh context — it does not restate the
rules, and it never overrides them.

## Global rules (apply to every step and every branch file — never overridden)

These are the skill's invariants. They are stated ONCE here and are binding inside
`branches/branc-A.md`, `branches/branc-B.md`, `branches/branc-C.md`, and
`eval/ticket-quality-eval.md`, and every `workflow/step-*.md`, even though those files do
not repeat them. Each step and branch file opens with a table naming the rules that bite hardest in it, and the safety-critical ones
(2, 5, 9) are re-asserted as executable pre-flight checks at the point of action. **If a
branch file's instruction ever appears to conflict with a rule here, the rule wins —
stop and ask.**

1. **Intercom MCP is read-only.** Never edit the conversation. Pass the numeric
   conversation ID (fall back to full URL only if the session's MCP requires it).
2. **No fabrication, ever.** Symptom / Observation / Steps / instance / names come only
   from the source conversation. Missing content stays missing, using the exact markers:
   `No reproduction steps provided by customer.` /
   `No preliminary troubleshooting recorded in the conversation.` /
   `Company ID: (not found in conversation)` / `Problem instance: (not found in conversation)`.
   Ticket creation never generates substitute content for gaps the eval identified.
3. **CSV is authoritative.** When a routing/component value comes from
   `assets/Eng team routing.csv`, use it directly. Never call `searchJiraIssuesUsingJql`
   or any other Jira tool to "verify" a CSV value — that is a skill violation. If the CSV
   yields no answer — no matching row, an empty cell, or an unreadable file — STOP and
   ask the user: never improvise a workflow, never guess a team, channel, or action.
4. **Slack searches** always use `response_format: detailed` (real permalinks).
5. **All output is in English** (intermediate messages, eval reports, gates, ticket
   bodies, final summary). **No customer PII in ticket bodies — this includes
   customer/account names** (e.g. "AMER Sports", "Sanrio Co, Ltd"). Company IDs and
   product URLs are fine. The summary line is copied verbatim from the Intercom title
   (which may contain account names); the description body must not repeat them — refer
   to the account by Company ID only.
6. **Exactly one confirmation gate (Step 6).** Steps 1–5 are read-only; nothing after
   Step 5 runs until the user confirms (Jira creation is irreversible; Meltwater policy
   requires human review of AI output). Skippable only if the user said so this session.
7. **Project-key verification.** A project key from a CSV row needs NO verification
   (rule 3 — CSV is authoritative). A user-supplied key not confirmed by any CSV row
   is verified ONCE per run with a JQL probe: `searchJiraIssuesUsingJql
   project = <KEY> ORDER BY created DESC, maxResults: 1` — a valid key returns issues
   or an empty list; an invalid key errors. `getVisibleJiraProjects` is needed ONLY
   when the full project list is required (fuzzy team-name matching when the CSV has
   no row); then search it once with the verified query `getVisibleJiraProjects get
   projects` (its two-word description defeats natural-language queries — never use
   any other query, never retry) and cache the result for the rest of the run.
8. **Optimistic creation — no upfront issue-type metadata.** Never call
   `getJiraProjectIssueTypesMetadata` before creating. `createJiraIssue` with type
   `Defect`; if the API rejects the issue type, retry once with `Bug`; only if both are
   rejected, fetch the project's issue-type metadata and pick a valid type. An invalid
   type fails the create cleanly with no record, so this is zero-risk and skips the single
   most expensive call. Post-create verification is conditional (A2) — see Step 7.
9. **Ticket bodies are a closed set.** The description contains exactly the shared
   template's five elements — nothing before `### {symptom_label}`, nothing after the
   footer. Triage trail, eval verdicts/notes, owning-team evidence, and confidence are
   chat-only (Step 6 gate + Step 9 report); they never enter any ticket field. Sole
   exception: the eval-override blockquote, appended after the footer, on override only.
   **Ticket fields are a closed set too.** The skill sends only the fields its step files
   list. Eng ticket: project, issue type, summary, description, nothing else. Any other
   field is omitted from the create (not sent as null) and never edited afterwards; Jira's
   project rules decide it. Only exception: the user asks for a value in their own message.
   Confirming the gate is not such a request.
10. **Never act on a truncated file.** `view` drops the MIDDLE of a long file — head and
    tail survive — and marks the gap with one easily-missed line like
    `< truncated lines 137-432 >`. Because the tail always survives, reaching the end of a
    file proves nothing; **the truncation marker is the only reliable signal, so scan for it
    after every `view` of a skill file.** If it is present, STOP and complete the read before
    acting: re-read by explicit line range (~100-line chunks) or `cat`/`sed` via bash, which
    has no such limit. Never infer the missing middle, never proceed on the visible portion,
    never assume an unseen step is optional — the dropped middle is exactly where the
    confirmation gate and the creation steps live. Every file here is sized well under the
    threshold, so a marker means a file grew past it: report that, do not work around it.
11. **Every user decision is a click, never typing.** Whenever the skill stops for a user
    decision — a confirmation, an override, a choice between candidates, an approval to
    research — present it with `ask_user_input_v0` as a `single_select` whose options are the
    actual alternatives, and make that call the LAST action of the turn. Never ask a prose
    question and wait for free text, never ask the user to type a keyword such as
    `override`, and never combine the ask with another tool call. Write options as
    `label — what happens if you pick this`, so the consequence is visible before clicking.
    **Sole exception:** when the answer is a value only the user can supply (a missing CSV
    cell, a project key), free text is unavoidable — state exactly what is needed and why,
    and still offer a `single_select` for the surrounding choice where one exists
    (e.g. supply it now / stop here).

---

## Workflow

```
Step 1  Parse inputs  ─── if `-search` ─→ modes/search.md → tables → STOP
        │                                 (Steps 2–9 never run)
        ├──────────────── if `-log` ────→ modes/log.md → Step 2 digest → product →
        │                                 modes/log/<product>-log.md → Coralogix tables → STOP
        │                                 (Steps 3–9 never run)
        ▼ default triage mode
Step 2  Read conversation → summary + relevant-excerpt digest   (this file, read-only)
Step 3  ISSUE IDENTITY: A content / B self-resolvable / C defect  (+ Step 4a sub-type)
        ├─ A → branches/branc-A.md   → stop, no tickets
        ├─ B → branches/branc-B.md   → stop, no tickets
        └─ C → branches/branc-C.md   → Steps 4–9 (eval, routing, gate, create, link)
```

### Step 1 — Parse inputs (mode dispatch first)

**Mode dispatch (do this BEFORE anything else).** Scan the invocation for the `-search`
or `-log` flag (anywhere in the arguments, case-insensitive, with or without the leading
dash doubled). Then:

| Flag present? | Do this |
|---------------|---------|
| **`-search`** | `view` `modes/search.md` and follow it. **STOP there** — Steps 2–9 do not run, no branch file is read, no ticket is ever created. |
| **`-log`** | Print the log-mode opening notice (defined in `modes/log.md` §0) as the first line, then `view` `modes/log.md` and follow it. It runs Step 2 (digest) itself, decides the product, and dispatches to ONE `modes/log/*-log.md`. **STOP there** — Steps 3–9 do not run, no branch file is read, no ticket is ever created. |
| both | Ask by click (rule 11) which single mode to run — never both. |
| none | Continue with the default triage mode below (Steps 2 → 3 → branch). |

The three modes are mutually exclusive: never run a search-mode lookup, a log-mode lookup
and a triage pass in the same invocation. If a flag is present but the Intercom link is
missing, ask for the link — the flag does not remove that requirement.

**Default triage mode.** Extract the conversation ID. Normalize a given team name to
lowercase for lookup (keep the
user's casing for display). If a project key was given, note it — the rule-7 probe runs
ONCE at the Step 6 packing turn (Atlassian tools load only after Branch C); never probe
early.

### Step 2 — Read the conversation, build summary + excerpt digest

**Read `workflow/step-2.md` and follow it.** Mandatory on every triage run — do not draft
any section from memory.

### Step 3 — Issue Identity classification + branch dispatch

**Read `workflow/step-3.md` and follow it.** It carries the A/B/C signal table, the output
block, and the branch dispatch table.

---

## Where the rest lives

Steps 2–9, the ticket template, and the Branch-C machinery are **not** in this file. They
load on demand per the file map above. A run that stops at Branch A or B never reads any of
the Branch-C files.
