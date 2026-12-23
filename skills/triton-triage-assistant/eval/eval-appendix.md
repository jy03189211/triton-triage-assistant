# Eval appendix — judge prompt + judge JSON schema

Read from `eval/ticket-quality-eval.md` on **every** eval run: the judge JSON is always
materialized to `.triage/eval.json` and rendered by `scripts/render_eval_report.py` into the
two five-column tables. (There is no longer a one-line PASS branch — a clean PASS renders the
same tables with green Verdict cells.)

The anti-pattern case is NOT here — it is calibration to be studied BEFORE judging, so it
lives in `eval/ticket-quality-eval.md` where every run reads it.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** `SKILL.md` rules 1–10 are
> in force; rule 2 (no fabrication) is what every check here exists to enforce.

---

**Judge prompt template (internal):**

```
You are a senior Meltwater support engineer auditing an AI-drafted Defect ticket
against its source conversation. Never rewrite the ticket. Only audit.
When uncertain about grounding, fail closed (SUSPECTED-INVENTED / OBSERVATION-INVENTED).
A reproduction step = an action the reporter describes performing on a specific UI
surface. "X succeeds/fails when Y" statements and bare claims of repro ability are
FINDINGS, not steps; a source with only findings has source_has_repro = NO.
Grounding = a verbatim quote + its digest provenance tag ([title] / [desc] /
[note:<author>]). An untagged quote, or one tagged to a 🤖-prefixed field, is NOT
grounding. 🤖-prefixed field content is AI-generated, never source truth: its step
blocks never make source_has_repro YES, and a Steps section grounded only in 🤖
content = SECTION-INVENTED. If the digest's closing line reads "🤖 fields present:
yes" and the draft's Steps section is non-empty, audit every step's provenance
fail-closed. E1.1 position test is draft-side only: the draft Symptom's FIRST
sentence must carry a product word, but that word may appear anywhere in the source,
including the Tracker title (_default_title_). E1.2 is informational only.
SYMPTOM-AS-STEP fires ONLY when observation substitutes for actions (all-observation
list, or an "Observe…" line with no concrete UI action before it). A TERMINAL observation
step that follows a real action is LEGITIMATE and must be KEPT verbatim; it is OPTIONAL
though — never flag a step list for lacking one, and never invent one (rule 2). Non-UI trigger actions ("wait a few seconds", "leave idle") are legitimate
steps; a mixed action+outcome step is fixed by splitting, never by deleting; and a step
quoted verbatim from the reporter's own numbered list — including its closing "Observe…"
line — is presumptively legitimate.

SOURCE (verbatim excerpt digest, provenance-tagged, ground truth):
---
{excerpt_digest}
---

DRAFT (Symptom + Observation + Steps to Reproduce):
---
{draft_sections}
---

Output the judge JSON per the appendix schema at the end of this file — a single
compact object, no markdown, no code fences, no commentary, on EVERY run including a
clean PASS. Populate `source_quote` / `quote` on every check you can: those become the
report's `Source evidence` column and are what make the verdict auditable. Keep each
`reason` / `summary` / `detail` to ONE sentence — it becomes a single table cell.
```

**Rendering (see triage Step 4b):** every run writes the judge JSON to `.triage/eval.json`
and renders it with `python3 scripts/render_eval_report.py .triage/eval.json`, showing the
stdout verbatim. **Never hand-write the tables** and never `view` the script source — a
hand-typed table gets a malformed separator and unescaped pipes, and then renders as plain
text instead of a table. If the script rejects the input as invalid JSON, fix the JSON and
re-run it. The prose fallback applies ONLY when the script itself fails to execute; say so
explicitly in that case (`render script unavailable — prose summary`) so the reader knows
the report is not the standard one.

---

---

#### Appendix — judge JSON schema

This schema is the input contract of `scripts/render_eval_report.py`. It is NOT a chat
output format: it is materialized only on the FLAGGED branch, piped straight to the
render script, and never shown to the user as raw JSON. On a clean PASS it is never
materialized at all.

```
{
  "phase1": {
    "product":  {"value": "string", "status": "PASS|FAIL", "reason": "string"},
    "name":     {"value": "string", "status": "PASS|FAIL", "reason": "string"},
    "instance": {"value": "string", "status": "PASS|FAIL", "reason": "string"}
  },
  "phase2": {
    "source_has_repro": "YES|NO",
    "source_repro_quote": "string|null",
    "e0_section_check": "PASS|SECTION-INVENTED|MISSING-CORRECTLY-MARKED",
    "e1_specificity": {"status": "PASS|FAIL", "summary": "string"},
    "e1_1_product_keyword": {"status": "PASS|FAIL|N/A",
      "keyword": "string|null", "source_quote": "string|null", "detail": "string"},
    "e1_2_feature_identification": {"status": "PASS|UNCLEAR|N/A",
      "feature": "string|null", "detail": "string"},
    "e2_missing": [{"item": "string", "in_source": "yes|no"}],
    // e2_missing lists ONLY what the DRAFT lacks. Never add an item the draft already
    // carries — listing a satisfied item (e.g. scope confirmed by a buddy-account repro)
    // turns a clean check into a spurious E2 FAIL. in_source "yes" = the source had it and
    // the draft dropped it (FAIL, fixable); "no" = nobody has it (WARN).
    "e4_observation": {
      "source_has_notes": "YES|NO", "source_quote": "string|null",
      "draft_state": "empty-or-marked|present",
      "verdict": "PASS|FAIL-DROPPED|OBSERVATION-INVENTED|MISSING-CORRECTLY-MARKED",
      "detail": "string"
    },
    "e3_steps": [
      {"step": 1,
       "concreteness": "concrete|generic",
       "grounding": "grounded|SUSPECTED-INVENTED|SYMPTOM-AS-STEP",
       "quote": "string|null",
       "detail": "string"}
    ]
  },
  "verdict": {
    "ready": "YES|NO|BLOCKED",
    "reason": "string",
    "flags": ["SECTION-INVENTED|SUSPECTED-INVENTED|OBSERVATION-INVENTED|DOUBLE-MISSING|none"]
  }
}
```

Omit e3_steps (use []) when the step audit was skipped. Set the DOUBLE-MISSING flag ONLY
when both the instance and the repro steps are absent from the source — "no instance"
means the source names no locatable artifact at all, NOT merely that no `https://` URL
survived. A passing Phase 1 `name` almost always means the instance is present via the
name branch; do not set DOUBLE-MISSING on top of it.
