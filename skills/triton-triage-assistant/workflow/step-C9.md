# Step 9 — Report back

Read after Step 8. Output-only: no Jira writes, no Slack posting.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules`
> in `SKILL.md` (rules 1–10) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**Binding rules here:** rule 3 (the Slack channel comes ONLY from the matched CSV row — never inferred from a
team name), rule 5 (English), rule 9 (triage trail and eval verdicts are chat-only).

**Next:** Nothing — the run ends here.

---

### Step 9 — Report back

**Formatting rule:** the main result block (triage trail through link line) is rendered
markdown — NOT inside a code fence. Only the Slack raise message and the Intercom title
snippet use code fences (they are meant to be copy-pasted).

Short English result block: triage trail; TRITON key + browse URL + assignee; eng key +
browse URL; link line (note if `Relates` was used). **Status line (always):** if Step 8c
succeeded, one line saying the TRITON status is `Awaiting Dev Team`; otherwise a ⚠️ action
item saying why it was not set and asking the user to set it by hand (after linking, if the
link is also missing). **MRR line (whenever Step 2 found a
value):** report the Step 8b verification outcome — on a match, one line confirming the
field holds the expected value; on a **mismatch after the retry, surface it as a ⚠️ action
item, not a footnote** — expected vs actual and the manual-fix instruction. A run whose
MRR verification failed is reported as "created, with one field needing manual correction",
never as a clean success. **Global-issue advisory:** if the eval
accepted a GLOBAL issue (no specific instance required), state it and advise verifying the
reproduction in the reporter's own buddy account. **E1.2 note (informational):** if the eval's
E1.2 came back `UNCLEAR`, include one line — "E1.2: feature-level identification UNCLEAR —
consider naming the specific metric/page" — never earlier and never as a gate condition.
Browse URL: `https://<site>.atlassian.net/browse/<KEY>` (site host from
`getAccessibleAtlassianResources`). As a courtesy, offer `<triton-key>  <original subject>`
in a code block for manual Intercom title prefixing.

**Slack raise suggestion (defects only):** after the result block, suggest where to raise
the eng ticket. The channel comes ONLY from the `Slack Channel` column of the Step-5
matched CSV row — if empty, say "routing CSV lists no channel for this team" and omit the
suggestion; NEVER infer a channel from the team name (rule 3). Ready-to-paste message in a
code block, fixed format:

```
[≤20-word problem statement]. Can you please take a look? Thanks.
<eng ticket browse URL>
```

Two lines exactly: the message on line 1, the bare eng ticket browse URL alone on line 2.
No product-name prefix (no `UDS:` / `Explore:` etc.) and no dash or other separator before
the URL. The problem statement reuses/compresses the Symptom first sentence — compression
only, no new facts; the 20-word cap counts the problem statement only. Suggesting is the
courtesy; posting to Slack is the user's action.

---
