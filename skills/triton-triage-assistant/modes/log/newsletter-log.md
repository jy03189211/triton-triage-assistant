# Log mode · Newsletter — Coralogix lookup (PLACEHOLDER — not yet specified)

Read from `modes/log.md` §3 when the product decision is **Newsletter**.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** `SKILL.md` Global rules
> 1–11 and the `modes/log.md` binding rules are in force and NOT restated here.

**This file has no query plan yet.** The Newsletter lookup (instance-ID extraction, first-
and second-order Coralogix queries, fixed output tables) has not been authored. Rule 2 and
rule 3's "never improvise a workflow" principle apply: do NOT adapt `dashboard-log.md` by
analogy, do NOT guess a newsletter context key, do NOT run exploratory Coralogix queries.

**Do exactly this:** print

```
Log mode for Newsletter is not yet implemented (modes/log/newsletter-log.md is a placeholder).
No Coralogix query was run.
```

then `ask_user_input_v0`, `single_select`:
`Stop here` / `Re-run without -log for normal triage`. Make that call the last action of
the turn.

<!-- Authoring notes for when this file is written (from live data, 2026-09-04):
     horace search_router_service rows for newsletters carry mdc_productType = "newsletter"
     and mdc_consumerName like "mi-newsletters-searches-request-replay"; mdc_external-trace-id
     starts with "Newsletter__key--…". Verify the unified-search-server / newsletter-service
     context key before writing a Q1 — do not assume "unified-newsletters-<id>". -->
