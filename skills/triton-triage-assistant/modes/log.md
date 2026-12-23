# Mode: `-log` — Coralogix backend-error lookup (spine)

Reached from `SKILL.md` Step 1 when the invocation carries the `-log` flag:
`/<skillname> <intercom link> -log`. This file is read with `view` ONLY in that case —
default triage runs and `-search` runs never load it.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules` in
> `SKILL.md` (rules 1–11) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**This mode is READ-ONLY and terminal.** It reads the tracker, builds the Step 2 digest,
decides which product the problem instance belongs to, then runs that product's Coralogix
lookup file under `modes/log/`, prints fixed tables, offers a share link, and **stops**. It
never classifies (Step 3), never evaluates, never routes, never creates or edits anything.
Steps 3–9 and `branches/` are not executed and not read. If the user wants triage
afterwards, they re-invoke the skill without `-log`.

**Binding rules — which apply here:**

| Rule | Status in this mode |
|------|---------------------|
| 1 Intercom is read-only | ✅ **In force** |
| 2 No fabrication | ✅ **In force, and it is the main risk** — every table cell is a value returned by `query_dataprime`; every link is built only from returned values (see the grounding rule) |
| 5 English output + no customer PII | ✅ **In force** — tables are English. Account names returned by Coralogix (e.g. `mdc_companyName`) stay in this chat output only; they never go into any ticket body |
| 10 Never act on a truncated file | ✅ **In force** — scan every `view` for the truncation marker |
| 11 Every user decision is a click | ✅ **In force** — product ambiguity, missing link, empty-window widening are all `single_select` |
| 3 / 6 / 7 / 8 / 9 | ➖ N/A — no routing, no creation, no ticket body. Do NOT invent a confirmation gate |

**Grounding rule (rule 2 at its point of use).** A table row exists only if a returned
record carries it. Never paraphrase `message`, `escapedJson`, `msg_alerts` or a stack
trace — print them verbatim (truncate a stack trace after its first ~15 lines and say so).
A field the record does not carry is printed as `—`, never guessed. A Coralogix link is
built ONLY from values you actually received (the query you ran, the `metadata.logid` of a
returned row, the timestamps you actually passed).

---

## 0. Opening notice (print BEFORE any tool call — hard rule)

The very first user-visible line of a `-log` run is this notice, verbatim:

```
🪵 Log mode. Coralogix queries in this run default to the **past 15 minutes**.
Please reproduce the issue in the platform now so the relevant logs are ingested before the query runs.
```

Then continue without waiting — reading the tracker takes long enough for the reproduction
to land. If the user typed an explicit window after the flag (e.g. `-log 2h`), honour it
and say so in the notice instead of "past 15 minutes".

---

## 1. Tool loading

| # | tool_search query | Loads | When |
|---|-------------------|-------|------|
| 1 | `Intercom get_conversation` | Intercom read | now (skip if the core already loaded it) |
| 2 | `Coralogix query_dataprime get_datetime` | `query_dataprime`, `get_datetime` | now, same turn as #1 |

No Slack, Jira, Confluence or Atlassian write tool is loaded in this mode.

**`query_dataprime` contract (verified against the live MCP on 2026-09-04):**

- `start_date` and `end_date` are **REQUIRED** despite the docstring's "default 15 minutes".
  Omitting either returns `Input validation error`. Always call `get_datetime` first, then
  compute both bounds yourself as ISO 8601 UTC, e.g. `2026-09-04T07:48:00Z` →
  `2026-09-04T08:03:00Z`.
- The query language is **DataPrime**, not Lucene. A Lucene expression is embedded with
  the `lucene '<expr>'` command; escape single quotes inside it as `\'`.
- Keys that contain a dot or `@` (`trace.id`, `error.stack_trace`, `meltwater.context`,
  `@timestamp`) are **flat keys, not nested paths**. `$d.trace.id` silently resolves to
  `null` and `$d.meltwater.context` warns `keypath does not exist`. Address them with
  bracket syntax: `$d['trace.id']`, `$d['@timestamp']`. Backticks are rejected.
- Records are large (~5 KB each because of `resource.attributes`). **Always project with
  `choose …`** or at least `remove $d.resource, $d.attributes, $d.scope`; an unprojected
  result over ~10 rows is truncated to a file and costs a second read.
- Severity is `$m.severity` (`Info`, `Warning`, `Error`, `Verbose`); in a `filter` it is a
  bare enum: `$m.severity != INFO`. Subsystem is `$l.subsystemname`; the `metadata.logid`
  of every returned record is what a per-log Coralogix link needs.
- **Oversized results are saved to a file, not returned (hard rule).** When the tool result
  says the output was saved to a path, you have seen NONE of the rows. Either read that
  file completely (in chunks) or re-run with a narrower filter / `groupby` overview. Never
  report "no matching rows" from a partial read — a real run did, and missed 9 error rows.
  Pattern to prevent it: aggregate first (`groupby … aggregate count()`), then pull only
  rows that carry error evidence.
- **Share-link time bounds (hard rule — a real run got this wrong).** A run that widened or
  re-queried after the opening `get_datetime` holds several windows; a link that reuses the
  first window can exclude the rows it points at (a 09:02 trace was linked with a window
  ending 08:59). Derive each link's `from`/`to` from the rows it must show: for a trace link,
  earliest row `@timestamp` − 5 min → latest + 5 min; for a first-stage link, the bounds
  actually passed to the last run of that query. Convert to epoch ms with bash, never by
  mental arithmetic:
  `python3 -c "import datetime as d;print(int(d.datetime.fromisoformat('2026-09-04T08:57:00+00:00').timestamp()*1000))"`.
  Before printing, confirm every `@timestamp` in the link's table lies inside `[from, to]`
  and print the window in readable UTC beside the link; a link that fails the check is a
  rule-2 violation — fix it, do not print it.

---

## 2. Read the tracker and build the digest

**Read `workflow/step-2.md` and follow it in full** — the OUTPUT GATE included: the digest
goes to `.triage/digest.md`, not into the chat. Rule 2 binds here exactly as in triage:
the product decision and every identifier below must come from human-authored source
fields, never from 🤖 fields.

The only digest content this mode consumes is the **Identifiers block**: `Instance
URL(s)/name(s)` is where the product link lives.

---

## 3. Decide the product, dispatch to ONE product file

Decide from the digest which product the problem instance belongs to. Signals, in order
of strength: an instance URL path, then the exact product noun in `[title]` / `[desc]`.

| Product | URL / noun signal | `view` this file |
|---------|-------------------|------------------|
| **Dashboard** | `app.meltwater.com/a/dashboards/…`, "dashboard", "widget", "Unified Dashboard" | `modes/log/dashboard-log.md` |
| **Newsletter** | `app.meltwater.com/a/newsletters/…`, "newsletter", "edition" | `modes/log/newsletter-log.md` |

Print one line before dispatching so the choice is visible:

```
Product: Dashboard — evidence: "<quoted span>" [desc|title|note:<author>]
```

**Ambiguous or unmatched (hard rule, rule 11):** if the digest names two products, or
neither table row matches, do NOT guess — `ask_user_input_v0`, `single_select`, one option
per candidate product (`Dashboard — run modes/log/dashboard-log.md`, …) plus
`Stop here — no log lookup`. Make that call the last action of the turn.

**Dispatch (hard rule).** `view` EXACTLY ONE product file and follow it to its end. Do not
read the other one. The product file owns the query plan, the fixed output tables, and the
share-link step; it ends the run.
