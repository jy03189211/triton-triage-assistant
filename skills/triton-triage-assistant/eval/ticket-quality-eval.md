---
name: ticket-quality-eval
description: >
 "Quality gate for AI-drafted Defect support tickets before escalation to Engineering. Verifies against the source conversation that nothing was invented, missing information is marked as missing (never filled in), and the draft is specific and actionable. On a clean PASS the judge outputs exactly one summary line; only flagged runs materialize the compact judge JSON (appendix schema), which scripts/render_eval_report.py renders into the user-facing Markdown report."
---

### Defect quality eval (runs ONLY when issue type = Defect)

Skip entirely for any other issue type.

**Inputs:** (1) the drafted TRITON description (Symptom / Observation / Steps to Reproduce
/ Customer Details); (2) the **excerpt digest** from triage Step 2 — verbatim,
provenance-tagged (`[title]` / `[desc]` / `[note:*]`) spans covering
symptom/observation/steps/timing/Company-ID/instance material — which is the ground truth.
Do NOT pass the full raw Intercom text; if a claim cannot be settled from the digest,
re-read the conversation, extend the digest, then re-judge. Ground truth is HUMAN-authored
content only: `_default_title_` (often the only place the product name appears),
`_default_description_`, and human notes/comments. `🤖`-prefixed fields are AI-generated and
often carry synthesized "Steps to reproduce" — a 🤖 quote is NOT grounding and never makes
source_has_repro YES. The E2/E4 "dropped from source" checks are only as good as the digest;
Phase 1 (Instance) and the E2 Company-ID check ground against the digest's closing.

**Purpose (two guarantees):** nothing in the draft was AI-invented (every detail traceable
to source), and missing information is marked missing, never filled in — an empty/marked
repro section is the CORRECT outcome for a conversation without steps. The Identifiers block
holds structured facts (🪪/human-sourced); all other checks ground against narrative spans,
and the 🤖 exclusion applies to both.

---

## The two check phases (read in order)

| Order | File | Contains |
|-------|------|----------|
| 1 | `eval/phase-1-information-extraction.md` | Product / Name / Instance, and the Instance name-branch traps |
| 2 | `eval/phase-2-semantic-eval.md` | E0, E1, E1.1, E1.2, E2, E3, E4 and the invention flags |

Read Phase 1, then Phase 2, then come back here for the anti-pattern case and the gate
decision. `SECTION-INVENTED`, `SUSPECTED-INVENTED` and `OBSERVATION-INVENTED` (defined in
Phase 2) are hard blockers.

---

#### Anti-pattern case (real missed defect — STUDY THIS BEFORE JUDGING)

**Read this before deciding PASS.** It exists because a real defect was wrongly PASSED,
so it is calibration against a FALSE PASS — the failure mode a clean-looking draft
produces. It is deliberately kept in this file, not in `eval/eval-appendix.md`: gating it
behind the FLAGGED branch would load it only once the eval had already caught something,
which is exactly when it is no longer needed.

Source contained only: "I was able to reproduce the behaviour from my side", plus findings
("draft creation fails when using Integrated Email with larger attachments", "succeeds when
using an Approved Sender workflow") and an exact backend error. No UI actions were described
anywhere. The draft nonetheless packaged these findings into three procedural steps — **not
one of which corresponded to an action the source described**.

Correct verdict: **E0 = NO → `SECTION-INVENTED`** — empty the section to the missing
marker. Two misses let it through: E0 accepted findings as quasi-steps, and E3 concreteness
passed a step whose only "specific" element was a workflow name. Note the information is not
lost by emptying the section: the size threshold, the Integrated vs Approved Sender
contrast, and the error text all belong in Observation, where they were already correctly
captured. An emptied steps section costs the ticket almost nothing; invented steps cost
engineering a false trail.

**What this case is NOT about.** The flaw is that the ACTIONS were invented, so `E0 = NO`
voids the whole section (E3 is skipped entirely). It is **not** about the draft's closing
"Observe…" line — with real actions present, such a line is the legitimate verification step
and must be KEPT (E3). Never generalise this case into "delete Observe steps".

---

#### Gate decision

**Two remedy families — never mix them.** *Absent from source* → the source-gap prompt
(`continue` / `round-trip`, built from the gaps actually found; `workflow/step-C4.md`).
*Present in source but lost by the draft* → fix the draft; never send the reporter back for
something they already provided.

| Result | Action |
|--------|--------|
| Phase 1 all PASS + E0 clean + no E1 FAIL + no invention flags | ✅ render the tables (all Verdict cells green); proceed |
| `SECTION-INVENTED` | ❌ BLOCK — empty the repro section to the missing marker |
| Any `SUSPECTED-INVENTED` | ❌ BLOCK — verify with the reporter, or rewrite to source-supported content |
| Any `OBSERVATION-INVENTED` | ❌ BLOCK — remove the unsourced claims, or use the missing marker |
| E2 / E4 FAIL-DROPPED (in source, draft lost it) | 🔧 **Fix the draft yourself, re-render, and continue** — the item is in the digest, so carrying it over is transcription, not a judgment. **Never a round-trip, never `ready: NO`.** Only ask the user if restoring it is somehow ambiguous |
| E1.1 FAIL (product keyword) | ⚠️ editable fix: lead the Symptom's first sentence with the source's product word; never a block |
| Phase 1 FAIL (absent from source) | ⚠️ **source-gap prompt** |
| E1 FAIL (in source, draft not actionable) | ⚠️ ask: fix the draft / override and proceed |
| **DOUBLE-MISSING** (no instance AND no repro) | ⚠️ strongest source-gap case — show prominently, recommend `round-trip`; gaps stay marked missing. **Before setting it, re-read Phase 1 Instance:** it means NO locatable artifact is named, not merely that no URL survived — a passing `Name` almost always makes this flag wrong. |
| Only E2 WARNs (absent from source) | ⚠️ show the missing-item list, then the **source-gap prompt** |

**Every row above is presented with `ask_user_input_v0` — override is a CLICKED option,
never a typed keyword (rule 11)**, reading `override — submit anyway; the eval flags are
recorded on the ticket`. When chosen, append as the final line of the TRITON description,
after the footer — the only non-template line ever allowed (rule 9):

```
> ⚠️ Eval override: submitted despite eval flags. Reviewer: {assignee email}.
```

Do not proceed to ticket creation until the user has confirmed. Downstream ticket creation
carries explicit missing markers and NEVER generates substitute content (triage rule 2) —
E0/E3 exist precisely to catch draft steps the customer never gave.

---

## Judge prompt and JSON schema

Both live in **`eval/eval-appendix.md`**, and every run needs them: the judge JSON is always
written to `.triage/eval.json` and rendered by `scripts/render_eval_report.py` into the two
five-column tables (`ID | Check | Source evidence | Analysis | Verdict`). **Never hand-write
those tables** — the script generates them, so the format cannot drift and the text costs no
output tokens. (The anti-pattern case is deliberately NOT in the appendix: it guards against
a false PASS, so it must be read before judging, above.)
