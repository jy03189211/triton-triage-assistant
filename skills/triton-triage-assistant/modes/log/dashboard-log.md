# Log mode · Dashboard — Coralogix lookup for Unified Dashboards

Read from `modes/log.md` §3 when the product decision is **Dashboard**. Never read it
otherwise, and never read `newsletter-log.md` in the same run.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** `SKILL.md` Global rules
> 1–11 and the `modes/log.md` binding-rules table + grounding rule + `query_dataprime`
> contract are in force and NOT restated here.

**Architecture (why two stages):** the dashboard calls `unified-search-server` (app
`r4dar-prod`), which calls the horace Search API (`POST …/v2/search?traceId=…`, subsystem
`search_router_service`) and `gandalf-search-api`. One trace ID spans all three: `trace.id`
in unified-search-server / gandalf equals `mdc_trace_id` in horace (verified). Stage 1 finds
the failing request; Stage 2 follows its trace ID into the layer that produced the error.

---

## D1. Get the dashboard link and the dashboard ID

Take the dashboard link from the digest's `Instance URL(s)/name(s)`. Expected shape:

```
https://app.meltwater.com/a/dashboards/editor?company=<companyId>&page=287337&tab=2&workspaceId=null
```

**`page=<digits>` is the dashboard ID** (here `287337`). It is the only parameter you need;
`company` is corroborating context only.

**No link, or only a dashboard name (rule 11):** a name cannot be resolved to an ID, so
ask — `ask_user_input_v0`, `single_select`: `I will paste the dashboard link — free text
follows` / `Stop here — no log lookup`; say the ID is the query key. Never derive an ID
from a name, a screenshot description, or a 🤖 field.

Print, before any query:

```
Dashboard ID: 287337   (from <link>)   Context key: unified-dashboards-287337
```

## D2. Time window

Call `get_datetime`. Default window = **[now − 15 min, now]**, or the user's explicit
window. Format both bounds as `YYYY-MM-DDTHH:MM:SSZ` and print them once:

```
Window: 2026-09-04T07:48:00Z → 2026-09-04T08:03:00Z (past 15 minutes)
```

## D3. Stage 1 — unified-search-server (first-order search)

**Severity rule (hard):** do NOT filter *out* by severity. Real failures surface at `Info`
and `Verbose` as well as `Warning`/`Error` — e.g. horace's "Blocking request. INVALID
alerts returned from Safetynet." is logged at `Info`. Scan all levels; judge by content.

**Sampling rule (hard — a real run got this wrong):** a busy dashboard emits 150+ rows per
15 minutes, mostly `Info` noise. **`limit 100` over the raw stream is a random sample, and
"all 100 rows were noise" proves nothing** — 18 `Warning` rows of a real 400 failure were
cut off exactly that way. Stage 1 runs an *overview* first and an *error probe* second; it
never declares "no error" from an unfiltered sample.

The shared base — the dashboard filter — is this Lucene clause (parenthesised NOT, as
requested; replace the ID):

```
"unified-dashboards-287337" AND (NOT "Missing 'x-credit-pool-id' or 'x-horace-api-key' header")
```

**Q1a — overview (always first, verified form).** Cheap: returns ≤ 30 aggregate rows, tells
you the total volume and whether any non-`Info` rows exist at all.

```
source logs
| filter $l.subsystemname == 'unified-search-server'
| lucene '"unified-dashboards-287337" AND (NOT "Missing \'x-credit-pool-id\' or \'x-horace-api-key\' header")'
| groupby $m.severity, $d['log.logger'] aggregate count() as n
| orderby n desc
| limit 30
```

Print it as a compact table (`severity | log.logger | n`) plus the total. Zero rows → no
logs for this dashboard in the window → treat as S3 below.

**Q1b — error probe (verified form).** Pulls only rows that carry error evidence, at any
severity:

```
source logs
| filter $l.subsystemname == 'unified-search-server'
| lucene '"unified-dashboards-287337" AND (NOT "Missing \'x-credit-pool-id\' or \'x-horace-api-key\' header")'
| filter $d.escapedJson != null || $d['error.message'] != null || $d['error.stack_trace'] != null || $m.severity != INFO || $d.message.contains('Failed') || $d.message.contains('rror') || $d.message.contains('xception') || $d.message.contains('Status 4') || $d.message.contains('Status 5') || $d.message.contains('response: 4') || $d.message.contains('response: 5')
| orderby $m.timestamp desc
| choose $m.severity, $d['@timestamp'], $d.message, $d.escapedJson, $d['error.message'], $d['error.stack_trace'], $d['meltwater.product_type'], $d['meltwater.context'], $d['trace.id'], $d['log.logger']
| limit 100
```

If Q1a reported more than 100 non-`Info` rows, re-run Q1b on a narrower window around the
newest burst instead of raising the limit.

**Known noise — drop these rows in-model, they are not the failure:**

| Row | Why it is noise |
|-----|-----------------|
| `Request: POST http://darlyng-prod…/exclusion-queries … response: 403 Forbidden` (Warning) | Emitted on every request, healthy or not — verified on a dashboard that loaded fine |
| `Failed to merge aggs` / `error.message: Not combinable fatal` (Warning) | Downstream consequence of an upstream 400 on the same `trace.id`; keep ONE as context, do not count the ~10 repeats as separate errors |

Then classify what remains:

| Shape | How to recognise it | Meaning |
|-------|---------------------|---------|
| **S1 — horace Search API error** | `escapedJson` non-null (JSON with `"errorSource":"SEARCH_API"`, `errorType`, `errors[]`, e.g. safetynet `search.resourceHeavyRequest`), and/or `message` starts `Request: POST https://mi.content.fairhair.ai/v2/search?traceId=` with a non-2xx `response:`, and/or `Status 400 from gandalf` | The backend search call was rejected → Stage 2a |
| **S2 — unified-search-server's own error** | `error.message` / `error.stack_trace` non-null with a `com.meltwater.r4dar…` or Elasticsearch class, `escapedJson` null, not in the noise table | The failure is local → Stage 2b |
| **S3 — nothing wrong** | Q1b empty after dropping noise, and Q1a shows only `Info` | No backend error in window |

**S3 (rule 11):** do not widen silently. Ask by click: `Widen to past 2 hours — re-run Q1a+Q1b`
/ `Widen to past 24 hours` / `Stop here — no backend error found`. If still S3 after
widening, report `No backend error found for unified-dashboards-<ID> in <window>` and go
to D6.

**Stage 1 output (fixed template — one table, one row per S1/S2 hit, newest first, max 10
rows; `—` for a field the record does not carry):**

### 🔍 Stage 1 · unified-search-server — errors for `unified-dashboards-<ID>`

| @timestamp | severity | message | escapedJson | product_type | trace.id |
|------------|----------|---------|-------------|--------------|----------|
| 2026-09-04T08:44:45.334Z | Warning | `Request: POST https://mi.content.fairhair.ai/v2/search?traceId=… response: 400 Bad Request` | `{"error":{"httpStatus":400,…,"errors":[{"reason":"Too many nears in filter view requests"…}]}}` | universal_dashboard | 70d86211941dd2b7a5f2b8eda4246fed |

**Cell-size rules (bounded verbatim):** `message` — stop after the `response: <code>` token
(`… headers omitted`). `escapedJson` — verbatim; over ~1500 chars, print `error.message`,
`errorType`, `errorCode` and every `errors[].reason` verbatim, then `(… full JSON omitted)`.
`error.message` on a `Status 400 from gandalf` row embeds the request body as a curl
command — print its first line only and say so. Never summarise `errors[].reason`.

Collect the **distinct `trace.id` values** of the S1/S2 rows; each drives Stage 2.

## D4. Stage 2a — horace `search_router_service` (when Stage 1 has S1 rows)

For each distinct trace ID (at most 3 — pick the newest if there are more, and say so).
`mdc_trace_id` is a plain key (no brackets). Same window as Q1b unless Stage 1 was widened.

**Q2a — overview (always first, verified form).** horace `message` is low-cardinality, so
this shows every distinct event for the trace in a handful of rows:

```
source logs
| filter $l.subsystemname == 'search_router_service' && $d.mdc_trace_id == '<trace.id>'
| groupby $d.message, $m.severity aggregate count() as n
| orderby n desc
| limit 30
```

Print it (`message | severity | n`). A healthy trace shows only `Search slo reported`; a
rejected one adds `Blocking request. INVALID alerts returned from Safetynet.` and
`An invalid request was made` — **all at `Info`**.

**Q2b — error probe (verified form).** Pulls only the rows that carry the diagnosis:

```
source logs
| filter $l.subsystemname == 'search_router_service' && $d.mdc_trace_id == '<trace.id>'
| filter $d.msg_alerts != null || $d.msg_errorMessage != null || $d.msg_exceptionThrown == true || $d.message.contains('Blocking') || $d.message.contains('nvalid') || $d.message.contains('rror') || $d.message.contains('xception')
| orderby $m.timestamp desc
| choose $m.severity, $d['@timestamp'], $d.message, $d.mdc_savedSearchIds, $d.mdc_productType, $d.msg_alerts, $d.msg_errorMessage, $d.msg_requestOutcome, $d.mdc_userId, $d.mdc_companyName
| limit 50
```

**Why not one raw pull (a real run got this wrong):** an unfiltered `limit 100` returned
43 rows whose `msg_alerts` arrays pushed the result over the size cap into a file; only ~20
rows were read and the run reported "no Blocking / invalid rows" while 9 sat unread. The
oversized-result rule in `modes/log.md` §1 is binding here; Q2a+Q2b keep results small.

**Expected shape of a safetynet rejection, per attempt:** `Blocking request…` (with
`msg_alerts`) → `Search slo reported` (`msg_errorMessage: SearchOrchestrationException…`,
`msg_requestOutcome: invalid-request`) → `An invalid request was made`. Count the attempts,
compare with the `response: 400` rows of Stage 1, print `Attempts: 3 (matches Stage 1)`.

**Stage 2a output (fixed template — one table per trace ID, newest first; `msg_alerts`
lists EVERY item verbatim, one per line inside the cell; `—` for a field the record does
not carry):**

### 🧭 Stage 2a · horace search_router_service — trace `<trace.id>`

| @timestamp | message | mdc_savedSearchIds | mdc_productType | msg_alerts | msg_errorMessage | mdc_userId | mdc_companyName |
|------------|---------|--------------------|-----------------|------------|------------------|------------|-----------------|
| 2026-09-04T08:44:45.354Z | Blocking request. INVALID alerts returned from Safetynet. | [28994169, 28994190, …] | universal_dashboard | ResourcePredictionSafetynetAlert(name=max_nears_in_filters, message=Too many nears in filter view requests, warning_threshold=2, invalid_threshold=4, current=6, level=invalid, where=viewRequests, …)<br>ResourcePredictionSafetynetAlert(name=max_slop_in_filters, …)<br>ResourcePredictionSafetynetAlert(name=max_wildcards_in_filters, …) | — | 65e563780f72130008df308e | <as returned> |
| 2026-09-04T08:44:45.354Z | Search slo reported | [28994169, …] | universal_dashboard | — | SearchOrchestrationException: Request was invalidated because of performance issues | 65e563780f72130008df308e | <as returned> |

`msg_alerts` items carry `name`, `current`, `warning_threshold`, `invalid_threshold`,
`where` — print them; `current` vs `invalid_threshold` is what engineering needs.
`mdc_savedSearchIds` names the searches in the rejected request — it is the hand-off to
query optimisation. `mdc_companyName` is an account name: chat only, never in a ticket
body (rule 5).

**No causal narrative without a row (rule 2)** — e.g. never write "the rejection fired
before horace received the call" unless a row says so. If Q2b is empty and Q2a shows only
`Search slo reported`, print `horace accepted every call on this trace — see Stage 2b` and run D5.

## D5. Stage 2b — same trace, all subsystems (when Stage 1 has S2 rows)

For each S2 trace ID, query the trace **without a subsystem filter** — the cause may sit in
unified-search-server itself, in `gandalf-search-api`, or in horace:

**Q3** (verified form):

```
source logs
| filter $d['trace.id'] == '<trace.id>'
| orderby $m.timestamp desc
| choose $l.subsystemname, $m.severity, $d['@timestamp'], $d.escapedJson, $d.message, $d['error.stack_trace'], $d['error.message'], $d['meltwater.product_type'], $d['trace.id']
| limit 100
```

Keep rows where `error.message`, `error.stack_trace` or `escapedJson` is non-null, or
`message` contains `invalid` / `error` / `Blocking` / `exception`.

**Stage 2b output (fixed template):**

### 🧩 Stage 2b · all subsystems — trace `<trace.id>`

| @timestamp | subsystem | escapedJson | message | error.message | error.stack_trace | product_type | trace.id |
|------------|-----------|-------------|---------|---------------|-------------------|--------------|----------|
| … | unified-search-server | — | … | … | first ~15 lines, then `(… N more)` | universal_dashboard | … |

A run may need both D4 and D5 (mixed S1 + S2 rows). Run each stage once per trace ID;
never re-run Stage 1 except through the D3 widening click.

## D6. Share links, then stop

Built from values the run holds — no tool needed:

```
https://meltwater.coralogix.com/explore?dataset=default%2Flogs&queryType=lucene&page=logs&viz=table&query=<URL-encoded Lucene>&from=<epoch ms>&to=<epoch ms>
```

**Which links (hard rule — no redundancy):** if Stage 2 ran, print ONE link per followed
trace and nothing else — the trace link already contains every Stage 1 row of that trace.
Print the Stage 1 link only when Stage 2 did not run (S3 after widening, or S2 with no trace).

| Case | Lucene to encode |
|------|------------------|
| Stage 2a trace | `mdc_trace_id.keyword:"<trace.id>"` |
| Stage 2b trace | `trace.id.keyword:"<trace.id>"` |
| Stage 1 only | `"unified-dashboards-<ID>" AND (NOT "Missing 'x-credit-pool-id' or 'x-horace-api-key' header")` |

**Time bounds:** follow the share-link bounds rule in `modes/log.md` §1 — a trace link's
`from`/`to` come from that trace's own row timestamps (± 5 min), a Stage 1 link's from the
last Q1a/Q1b run, converted with the bash one-liner there, and self-checked before printing.

### 🔗 Coralogix links

- Trace `<trace.id>` (window 2026-09-04T08:39Z → 08:50Z) — `<link>`

Say in one line that the links are built from the run's queries and row timestamps (not
clicked). Close with `Queried Coralogix for unified-dashboards-<ID>, window <start> → <end>;
<n> Stage-1 hits, <m> traces followed.` Then **stop** — no classification, no ticket, no `branches/`.
