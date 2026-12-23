# Mode: `-search` — cross-source context lookup

Reached from `SKILL.md` Step 1 when the invocation carries the `-search` flag. This file is
read with `view` ONLY in that case — default triage runs never load it.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules` in
> `SKILL.md` (rules 1–10) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**This mode is READ-ONLY and terminal.** It searches Slack, Jira and Confluence for
material related to the tracker — **excluding your own prior tickets and threads** (step
3b) — prints the tables below, and **stops**. It never
classifies (Step 3), never evaluates, never routes, and never creates or edits anything.
Steps 3–9 and `branches/` are not executed and not read.

**Binding rules — which apply here:**

| Rule | Status in this mode |
|------|---------------------|
| 1 Intercom is read-only | ✅ **In force** — read the conversation, never edit it |
| 2 No fabrication | ✅ **In force, and it is the main risk here** — see the grounding rule below |
| 4 Slack `response_format: detailed` | ✅ **In force** — required for real permalinks |
| 5 English output + no customer PII | ✅ **In force** — tables are English; no account names in `description` |
| 3 CSV authoritative | ➖ N/A — this mode does no routing and reads no CSV |
| 6 One confirmation gate | ➖ N/A — nothing is created, so there is nothing to confirm. Do NOT invent a gate |
| 7 / 8 / 9 (project keys, issue types, ticket bodies) | ➖ N/A — no ticket is created |

**Grounding rule (rule 2 at its point of use — the hard one for this mode).** Every row in
every table must come from an actual returned search result. **Never write a link you did
not receive from a tool response** — no reconstructed Slack permalinks, no guessed Jira
browse URLs for issues you did not retrieve, no invented Confluence page titles. If a
result lacks a usable link, drop the row rather than synthesising one. `description` is a
one-line summary of what the result actually says — summarise, never extrapolate.

---

## Tool loading (this mode only)

One `tool_search` turn, issued after this file is read. Do NOT load the Branch-C Atlassian
create/edit/link set — this mode uses none of it.

| # | tool_search query | Loads |
|---|-------------------|-------|
| 1 | `Intercom get_conversation` | Intercom read (skip if the core already loaded it) |
| 2 | `Slack search` | `slack_search_public_and_private` |
| 3 | `search Jira issues JQL` | `searchJiraIssuesUsingJql` |
| 4 | `search Confluence pages CQL` | `searchConfluenceUsingCql` (or Rovo `search` if absent) |
| 5 | `Slack look up users by email` — **only if** your own Slack handle cannot be identified from the results (step 3b) | `slack_search_users` |

Issue #2–#4 **in the same turn** (parallel tool calls) — they are independent. Load #5 only
when step 3b actually needs it. A source whose tool fails to load is reported as unavailable
in its table, not silently skipped.

---

## Procedure

**1. Read the tracker (light read).** Call `get_conversation`. Take only
`custom_attributes._default_title_`, `_default_description_`, and human `note` / `comment`
parts. **🤖-prefixed fields are excluded** — same hard rule as triage Step 2: they are
Mel-bot output, and search terms drawn from them chase AI-invented wording.

**This mode does NOT build the excerpt digest.** The digest is an anti-fabrication
instrument for ticket drafting; nothing here is drafted into a ticket, so its cost buys
nothing. (Rule 2 still binds, enforced by the grounding rule above.)

**2. Derive search terms** — 2–5 terms, taken **verbatim** from the conversation: product /
feature nouns, exact error text or error codes, and distinctive symptom wording. Do not
invent synonyms or expand acronyms the source did not use. Print the terms in one line
before searching so the user can see what was queried:

```
Search terms: "<term1>", "<term2>", "<term3>"
```

**3. Search each source.** Slack searches MUST pass `response_format: detailed` (rule 4).
Prefer error text and exact feature names over generic words. One or two queries per
source is enough — this is a context lookup, not an exhaustive sweep.

**3b. EXCLUDE YOUR OWN PRIOR WORK (hard rule).** This mode exists to surface what *other
people* already knew. Your own tickets and threads are things you have already seen, and
worse, they read as independent corroboration when they are just your earlier words coming
back — a self-citation loop. Exclude them:

- **Jira — filter at query time, not after.** Append `AND reporter != currentUser()` to
  every JQL query. `currentUser()` resolves server-side, so no identity lookup and no extra
  call is needed. Do not fetch tickets and then discard them — that pays for rows you throw
  away.
- **Slack — exclude the whole thread when YOU started it.** A thread you opened is dropped
  entirely, including other people's replies in it (the discussion is yours; you already
  have it). A thread someone else started is KEPT even if you replied in it — the useful
  content is theirs. Judge by the **thread parent's** author, not the matched message's.
- **Resolving your Slack identity:** if the search results do not make your own handle
  identifiable, resolve it ONCE with `slack_search_users` on the operator's email, then
  reuse it. **If it cannot be resolved, say so in one line under the Slack table** —
  `Self-authored threads could not be excluded (Slack identity unresolved)` — and show the
  results unfiltered. Never silently skip the filter, and never guess which handle is yours.

**4. Select at most 3 results per source — counted AFTER the 3b exclusions.** Rank by
relevance to the tracker's problem, not by recency. **A source with no genuinely relevant
hits is left empty — do not pad the table with weak matches to reach three**, and never
re-admit an excluded self-authored item to fill a row. An empty result is a useful finding;
a padded one is noise.

---

## Output format (fixed — one table per source, in this order)

Print the search-terms line, then the three sections below. Keep every section, including
empty ones, so the reader can tell "nothing found" from "not searched".

For a source with no relevant results, replace its table with exactly:

```
_No relevant results found._
```

For a source whose tool was unavailable, replace its table with exactly:

```
_Source unavailable — search tool did not load._
```

### 💬 Slack

| Date | Channel | Username | Description | Link |
|------|---------|----------|-------------|------|
| YYYY-MM-DD | #channel-name | display name | one-line summary of what the message says | permalink |

### 🎫 Jira

| Ticket | Title | Description | Link |
|--------|-------|-------------|------|
| KEY-1234 | issue summary | one-line summary of how it relates | browse URL |

### 📄 Confluence

| Title | Description | Link |
|-------|-------------|------|
| page title | one-line summary of the relevant content | page URL |

**Field rules.** Every row must have survived the step-3b self-exclusion — no self-created
Jira tickets, no threads you started. `Date` is `YYYY-MM-DD` from the message timestamp.
`Channel` keeps its leading `#`. `Description` is one line, English, factual, and carries **no customer or
account names** (rule 5) — describe the technical content, not who reported it. `Link` is
the real permalink/URL returned by the tool (rule 2).

---

## After the tables

Close with one line stating what was covered, e.g.
`Searched Slack, Jira and Confluence for <n> terms; <x>/<y>/<z> relevant results.`

Then **stop**. Do not classify the issue, do not draft a ticket, do not suggest creating
one, and do not read any file in `branches/`. If the user wants triage afterwards, they
re-invoke the skill without `-search`.
