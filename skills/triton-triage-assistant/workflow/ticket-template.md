# Shared ticket description template

Read at Step 6 (to render the description for the gate) and used again at Step 7 (submitted
byte-for-byte). Read it once — it stays in context for both.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules`
> in `SKILL.md` (rules 1–10) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**Binding rules here:** **rule 9 — this template is EXHAUSTIVE. Any line not in it does not
belong in a ticket.** The corollary bit once: evidence the reporter supplied (a Zoom
recording, a screenshot) had no slot here and was therefore dropped from a real ticket. The
`Evidence` bullet is that slot — **an access password travels WITH its link**, because a
recording link without its password is worthless to the engineer who receives it. Plus rule 2 (missing sections keep their header and the exact missing
marker) and rule 5 (no customer/account name in the body).

---

## Shared description template (parameterized)

One template for both tickets. **It is exhaustive — any line not in it does not belong in
the ticket (rule 9).** Headers are `###` markdown for BOTH projects — Jira Cloud stores
descriptions as ADF and the create path converts markdown to ADF; wiki markup (`h3.`) is
NOT converted and renders as literal text. Parameters: `{symptom_label}` = `Symptom` for
TRITON, `Summary` for eng; `{footer}` = the TRITON footer block for TRITON, empty for eng.
Missing sections keep their header with the exact missing marker (rule 2); Transient repro
section reads:
`Transient — occurred at <timestamp/edition/date>; not currently reproducible. Investigation is log-driven.`

```
### {symptom_label}
<1–3 sentences; exact error text if any>

### Observation
<PSE/PSX findings from the conversation, or the missing marker>

### Steps to Reproduce
<numbered steps, or the missing marker, or the Transient framing>

### Customer Details
* Company ID: <value or missing marker>
* Problem instance: <URL(s) / exact name / missing marker>
* Evidence: <external recording/screenshot URL(s) + any access password, or the missing marker — never native Intercom attachments (screenshots/HAR); those are reached via the footer link>
{footer}
```

TRITON footer:

```
----
Source Intercom conversation: <full intercom link>
```

(The one-line AI note is required by Meltwater's AI-usage policy. Do not expand it back to
a full sentence with the reviewer's email — the assignee field already identifies the
reviewer. Jira Cloud converts markdown/plain text to ADF automatically.)

---
