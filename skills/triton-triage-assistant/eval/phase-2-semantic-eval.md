# Phase 2 — Semantic eval (LLM judge)

Read after `eval/phase-1-information-extraction.md`. When both phases are judged, return
to `eval/ticket-quality-eval.md` for the **anti-pattern case (study it before deciding PASS)**
and the gate decision table.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** `SKILL.md` rules 1–10
> are in force; rule 2 (no fabrication) is what every check here exists to enforce.

---

#### Phase 2 — Semantic eval (LLM judge)

Checks, in priority order:

- **E0 — Source step-existence (FIRST):** does the SOURCE contain reproduction steps
  actually described by the reporter or the customer? **A reproduction step is an action the reporter
  describes performing on a specific UI surface** ("I clicked X", "open Y and select Z").
  "X succeeds/fails when Y" statements are FINDINGS (they belong in Observation), not steps.
  A source with only findings, or only a claim of repro ability with no described actions,
  → E0 = NO. If NO and the draft repro section is non-empty → `SECTION-INVENTED` (hard
  blocker; fix = empty the section / missing marker, never edit individual steps; skip E3).
  If NO and the section is empty/marked → PASS `missing (correctly marked)`, skip E3. If YES
  → run E1/E2/E3. When unsure whether a sentence is a step or a finding, treat it as a
  finding (fail closed).
- **E1 — Specificity:** symptom states which artifact, observed vs expected behavior, exact
  error text if available. Not actionable by an unfamiliar engineer = FAIL.
- **E1.1 — Product keyword visibility (editable-fix tier — never a hard blocker):** judged
  from the SOURCE's product words only (do not use the Step 5 CSV match). The position test
  applies ONLY to the draft's Symptom first sentence; source-side a product word counts if it
  appears ANYWHERE (title, subject, description, any human note). `PASS` = that first sentence
  carries, verbatim, a product noun present somewhere in source; `FAIL` = source has one but
  the Symptom opens generically ("the feature", "the dashboard") — fix by editing, never by
  blocking; `N/A` = source names no specific product anywhere, and never pressure the draft to
  introduce a noun the customer didn't use (that is fabrication, rule 2).
- **E1.2 — Feature/component identification (INFORMATIONAL ONLY — never gates):** does the
  Symptom name the specific feature/metric/component/page within the product? Same
  fabrication guard — only nouns present in source count. Outcomes: `PASS`, `UNCLEAR`
  (product-level only), `N/A`. Surfaced once as a note in the Step 9 report, nothing more.
- **E2 — Completeness:** Company ID, timing, scope, environment, and **evidence the reporter
  supplied** (recording/screenshot URL *plus its access password*). In source but dropped by
  the draft = FAIL; absent from source too = WARN.

  **Evidence boundary (hard rule).** The evidence item covers ONLY an external URL quoted in
  the conversation text (e.g. a Loom/Drive/Vimeo link, plus any password given for it) —
  content that would be lost if not transcribed. Files attached natively to the Intercom
  conversation (screenshots, images, HAR files, recordings uploaded as attachments) and
  phrases such as "screenshot attached" / "HAR file attached" are OUT of E2 scope: they
  cannot be carried into a Jira description and are reached through the footer's
  `Source Intercom conversation` link. The judge must never emit an `e2_missing` item, FAIL
  or WARN for them, and the draft must not list them under `Evidence`.

  **FAIL-DROPPED is self-correcting — fix the draft, then re-judge. Never report it as a
  blocked run.** The item is already in the digest, so carrying it into the draft is pure
  transcription: add the line, re-render, and the check passes. Do NOT emit a verdict of
  `ready: NO` for it, and never send the reporter a round-trip — they supplied it. Only a
  genuine source gap (`in_source: no`) can hold a run up, and even then only as a WARN.
  **Scope is ANSWERED, not missing, when the reporter reproduced it off the customer's
  account.** "I was able to replicate this on my buddy account" (or a test/internal account)
  is strong positive evidence that the defect is **systemic, not account-specific** — a
  different account hit the same behavior. Record scope as `systemic (reporter reproduced on
  a separate account)` and **do NOT raise a scope WARN**; warning there asks the reporter to
  supply something they already established. The same evidence makes a missing instance
  non-blocking: a defect that reproduces anywhere needs no particular instance to
  investigate — say so rather than treating it as a gap.
- **E3 — Per-step actionability + invention check:** each step must (1) be *concrete* (named
  buttons/menu paths/pages, not "open X and observe the issue"); (2) be *grounded* — output
  the exact source quote with its provenance tag; plausibility is not grounding; no quote or
  no tag = `SUSPECTED-INVENTED`; fail closed when uncertain; (3) not be *symptom leakage* —
  observation used INSTEAD OF actions is `SYMPTOM-AS-STEP`. A step naming a workflow but no
  UI element ("Use Integrated Inbox Email to compose a draft") is GENERIC.

  **An observation step is OPTIONAL — never strip it, never require it, never invent it.**
  When the source has one ("Observe the URL that the platform opens"), it is the verification
  step pointing the engineer at the phenomenon to watch — **KEEP it verbatim**; deleting it
  ends the sequence mid-air. It is not mandatory: a list ending on its last action is
  complete. **Never flag a section for lacking one, and never add one the source does not
  contain** (rule 2).

  **`SYMPTOM-AS-STEP` fires ONLY when observation SUBSTITUTES for actions** — an
  all-observation list, or an "Observe…" line with no concrete UI action before it; never on
  an observation that follows a real action. (The anti-pattern case below failed on
  `E0 = NO`, not on its "Observe…" line.) Three fail-open cases: a **non-UI trigger** ("wait
  a few seconds") is legitimate even when it names the outcome — for timing defects the wait
  IS the trigger; a **MIXED step** (action + outcome) is fixed by SPLIT, never removal; and a
  step quoted verbatim from the reporter's own numbered list, **including its closing
  "Observe…" line**, is presumptively legitimate. Apply this check to steps the DRAFT
  restructured from findings, not to the reporter's own sequencing.
- **E4 — Observation:** if the source has PSE/PSX notes (Coralogix errors, Network-tab
  responses, UI checks) and the draft includes them → PASS; source has them, draft dropped
  them → FAIL (fixable); source has none and the draft uses the missing marker → PASS
  `missing (correctly marked)`. Every claim in a non-empty Observation needs a source quote
  (same standard as E3); no quote — or a non-empty section when the source has no notes —
  = `OBSERVATION-INVENTED` (fail closed when uncertain). Observation should contain only factual 
  findings about the defect — not internal references (ticket numbers, case IDs, linked 
  issues) or role attributions.

`SECTION-INVENTED`, `SUSPECTED-INVENTED`, `OBSERVATION-INVENTED` are hard blockers: verify
with the reporter, or rewrite to only what the source supports (possibly emptying the
section), before submission.
