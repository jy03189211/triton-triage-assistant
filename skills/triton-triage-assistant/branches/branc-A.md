# Branch A — Premium / licensed content

Reached from `SKILL.md` Step 3 when the Issue Identity verdict is **A**.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules` in
> `SKILL.md` (rules 1–10) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**Binding rules — these bite hardest on this path:**

| Rule | Short name | Where it bites |
|------|-----------|----------------|
| 1 | Intercom is read-only | Never edit the conversation while rerouting |
| 2 | No fabrication | The handover note carries only source content + missing markers |
| 5 | English + no customer PII | The handover note refers to the account by Company ID |
| 6 | One confirmation gate | This path creates nothing — no Jira, no gate needed |

Branches A and B end the workflow with **no Jira tickets** unless the user explicitly
overrides (record the triage recommendation in the ticket if they do).

**Branch A — Premium / licensed content.** Recommend skipping the TRITON pipeline: route
to a **Content Engineer**. Exception: a *print clip usage data pull* is Branch B —
reclassify. Offer to draft a short handover note (Symptom + Customer Details) for the
Content Engineering queue. Stop.
