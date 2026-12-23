# Step 5 — Team ownership recommendation

Read after Step 4 is finished. READ-ONLY — this produces a recommendation, not a ticket.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules`
> in `SKILL.md` (rules 1–10) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**Binding rules here:** rule 3 (CSV authoritative — never Jira-verify a CSV value; no match → STOP and ask),
rule 5 (English).

**Next:** `workflow/step-C6.md`.

---

### Step 5 — Team ownership recommendation

Skip entirely if a project key was supplied in Step 1 (its rule-7 verification lands at
the Step 6 gate); skip the research (still confirm the mapping) if a team name was
supplied.

**Primary source:** read `assets/Eng team routing.csv`. Match the defect's product/component
to a row → owning team and Jira project key. **A row match IS the recommendation — cite the
row and STOP** (rule 3: no Confluence/Jira/Slack).

**Component matching is LITERAL-FIRST (hard rule):**

1. Extract the product/feature nouns EXACTLY as they appear in the source conversation. The
   match corpus includes the FULL title/subject text — a noun appearing verbatim only in
   `_default_title_` is a legitimate CSV Product/Component match key. These source terms —
   not any paraphrase or inferred category — are the only valid match keys.
2. Scan BOTH the `Product` and `Component` columns of EVERY CSV row for a case-insensitive
   substring match against those exact source terms. Do not stop at the first plausible row.
3. List ALL matching rows before selecting. Exactly one match → that row wins. Multiple →
   pick by specificity (a Component-cell hit on the precise feature beats a broad
   Product-cell hit) and state why. Zero → the no-CSV-match path; never "closest vibe".
4. **NEVER route on a semantic association with a word that does not appear verbatim in the
   source.** If the chosen row's matched cell does not contain a word the conversation
   actually uses, the match is INVALID — restart from step 1 or fall to the no-match path.
   (Real mis-route: an "Outreach Integrated Email draft" defect reframed as "email → social
   publishing" and routed to `Engagement / Publish`, though `Outreach` appears verbatim in
   the Media Relation row and `Publish` appears nowhere in the conversation. Domain
   intuition never overrides literal text.)
5. The evidence line MUST quote both sides of the match — the CSV cell verbatim AND the
   exact source term it matched. An evidence line whose matched source term cannot be found
   verbatim in the digest is invalid; fix the match before presenting Step 5.

**No CSV match: stop and ask by click** (rule 11) — `ask_user_input_v0` with exactly:
`specify the team or project key — you give it, I skip the research` /
`approve fallback research — I search Confluence/Jira/Slack to find the owner` /
`stop here — no ticket`. Only the first option needs the user to then type a value. **This is the ONLY point where Confluence or Slack tools may
be loaded in a triage run** — issue load #4 and/or #5 here, and only for the sources the
approved research actually needs (a Jira-only fallback loads neither). If the user picks
option 1, load nothing.

- Confluence (needs load #4): `getConfluencePage` page ID `2212102262` (Engineering Teams),
  or Rovo `search`/`fetch` if the direct read fails.
- Jira (already loaded): `searchJiraIssuesUsingJql` for similar past defects; note the
  resolving project.
- Slack (needs load #5): `slack_search_public_and_private` for the error text / product
  area — `response_format: detailed` per rule 4.

Present:

```
## 🧭 Recommended owning team
Team:       <name>  →  Jira project <KEY> / ticket type
Evidence:   Eng team routing.csv row <N>, <column> "<matched cell verbatim>"
            — matched source term "<exact word from conversation>"
            [+ fallback refs if approved]
Confidence: high / medium / low
```

Conflicting or inconclusive evidence → present the candidates as **clickable options**
(rule 11): one option per candidate team, each reading `<Team> → <KEY> — <why it matched>`,
plus `none of these — stop and let me specify`. Never create against a low-confidence pick
without the user's explicit choice.
