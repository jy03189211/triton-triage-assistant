# Phase 1 — Information extraction

Read from `eval/ticket-quality-eval.md` as the FIRST of the two check phases. Extract from
the draft (and the digest where ambiguous), then continue to
`eval/phase-2-semantic-eval.md`.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** `SKILL.md` rules 1–10
> are in force; rule 2 (no fabrication) is what every check here exists to enforce.

---

#### Phase 1 — Information extraction

Extract from the draft (and digest where ambiguous):

| Field | PASS | FAIL |
|-------|------|------|
| Product | Maps to a known Meltwater product area | Cannot tell which product |
| Name | A specific, quotable artifact name exists | Only generic references ("the newsletter") |
| Instance | ≥1 `https://` URL to the affected instance, **OR** a specific unambiguous instance name an engineer can locate | Neither; or only a generic app landing URL |

Each field PASS/FAIL with a one-line reason. A FAIL means the info genuinely isn't in the
source — the fix is a round-trip to the reporter (who may need to ask the customer), never to invent a value.

**Instance: the name branch is a full PASS, not a consolation prize.** No URL required — a
quoted artifact name (`CICERO Daily Newsletter`) passes alone. Three traps that produced a
WRONG FAIL on a real run:

- **A name given while describing a WORKING case still identifies the artifact.** Source
  named the 7th/10th Aug newsletters as working; the defect was the 6th. Reading that as
  "those are the working ones" is WRONG — same artifact, another date. → Instance = PASS.
- **Rich-text links lose the href, never the label.** The anchor text arrives as plain text;
  treat it as an instance name. Never record "no instance" just because no `https://` survived.
- **Consistency guard (before the verdict):** `Name = PASS` with `Instance = FAIL` is a
  CONTRADICTION unless the artifact is genuinely ambiguous across instances — and then name
  the ambiguity. Re-check this pair before emitting Phase 1.
