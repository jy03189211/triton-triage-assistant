# Step 3 — Issue Identity classification + branch dispatch

Read after `workflow/step-2.md`. This step decides which branch the run takes; it creates
nothing.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules`
> in `SKILL.md` (rules 1–10) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**Binding rules here:** rule 2 (classify only on what the conversation says — quote the
deciding sentence), rule 5 (English).

---

### Step 3 — Issue Identity classification (+ Step 4a sub-type in the same message)

Classify into exactly one identity, based only on what the conversation says; quote the
deciding sentence(s). If genuinely ambiguous between two, quote the evidence for each and
ask **by click** (rule 11) — `ask_user_input_v0`, one option per candidate identity, each
reading `A/B/C — <what that branch does>`. Never ask in prose. **When the
verdict is C (Defect), state the Step 4a sub-type in the same message** — the two are one
read-only judgment and need not be split across turns.

**Single-message rule (C11 — Steps 2 and 3 share ONE output turn).** Step 2's digest is
internal and never printed, so there is no separate Step 2 message. The message below is
the FIRST user-visible output of the run and carries everything read-only: the
`source_has_repro` declaration derived in Step 2, the verdict, and (if C) the sub-type.

**FIRST-TOKEN RULE (generation-order constraint — this is the enforceable form).** The
first characters of this response must be `source_has_repro:`. Nothing may precede them: no
digest, no `Identifiers:` block, no draft sections, no `Repro-existence assessment:`
narrative, no "let me analyse…" preamble. **Decide everything BEFORE you start writing** —
generation is one-way, so a "check the message afterwards and delete the extra" instruction
cannot work; the only workable form is not writing it in the first place.

**Precondition:** `.triage/digest.md` must already have been written by Step 2's OUTPUT
GATE. If it was not, write it now — that bash call is the forcing pause Steps 2–3 otherwise
lack, and without it nothing separates your working from your response. Three real runs
printed the entire tagged digest plus draft sections here.

| Identity | Signals |
|----------|---------|
| **A. Premium / licensed content** | Missing/mislabelled licensed content; paywalled/premium sources; feature mislabelled "Premium Content"; NLA/CLA/print licensing; content premium-blocked in one product only |
| **B. Self-resolvable request** | Asking for **data** or a **config change**, not broken behavior: print clip usage pulls, export volume reports, entitlement changes, one-off data corrections |
| **C. Defect** | Product behaves differently from documented/expected behavior: errors, failed sends, wrong results, crashes, broken UI |

Output (the whole Step 2 + Step 3 turn — nothing before it, nothing else in it):

```
source_has_repro: YES | NO
evidence: "<quoted sentence>" [desc|note:<author>] | "no UI actions described"

## 🔎 Issue Identity
Verdict:   A | B | C
Evidence:  "<quoted sentence(s)>"
Confidence: high / medium / low (+ one line why, if not high)
[if C] Sub-type: Transient | Reproducible — <one line of evidence>
```

**Dispatch (hard rule).** After stating the verdict, `view` EXACTLY ONE branch file — the
one the verdict names — and follow it. Do not read the other two. Do not act on a branch
from memory; the file is the authority for its path. The Global rules above stay in force
inside it.

| Verdict | `view` this file | Then |
|---------|------------------|------|
| **A** — Premium / licensed content | `branches/branc-A.md` | Route to a Content Engineer; offer a handover note; **stop, no Jira tickets** |
| **B** — Self-resolvable request | `branches/branc-B.md` | Match `assets/Requests Playbook.csv`; report self-serve or escalation; **stop, no Jira tickets** |
| **C** — Defect | `branches/branc-C.md` | Load Atlassian tools, then Steps 4–9 (eval gate → routing → confirmation gate → create → link → report) |

Branches A and B end the workflow with **no Jira tickets** unless the user explicitly
overrides (record the triage recommendation in the ticket if they do). Branch C is the
only path that reaches Jira, and it does so only after the Step 6 confirmation gate
(rule 6).

---
