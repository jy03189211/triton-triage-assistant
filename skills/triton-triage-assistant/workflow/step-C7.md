# Step 7 — Create the TRITON ticket and the eng ticket

Read ONLY after the Step 6 gate returned an explicit confirmation. **These actions are
irreversible.** Both creates live in this one step: 7a = TRITON, 7b = eng.
The description to submit is the text already rendered between the Step 6 BEGIN/END
markers; the template itself is in `workflow/ticket-template.md`.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules`
> in `SKILL.md` (rules 1–10) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**Binding rules here:** rule 2 (missing markers stay missing), rule 5 (no customer/account name anywhere in the
body), rule 8 (`Defect` → `Bug` → metadata only if both rejected), rule 9 (body = exactly
the five template elements, sent byte-for-byte).

**Next:** `workflow/step-C8.md` — read it after both creates in this step are done.

---

**7a. Create the TRITON ticket.**

`createJiraIssue` in `TRITON`: summary = Intercom subject (unchanged); description = exactly
the text between the Step 6 BEGIN/END markers, byte-for-byte (rule 9); type per rule 8
(`Defect` → retry `Bug` → metadata only if both rejected); components per the CSV
`Jira Components` column (see "TRITON structured fields" below); assignee =
user's `accountId` (assignee rejected at creation → create, then `editJiraIssue`).
**Label:** always set `labels: ["triton-triage-assistant"]` — this marks the ticket as
skill-created for filtering and audit; no other labels unless the user requests them.
**Affected MRR:** DO NOT include in createJiraIssue initial call. The TRITON↔Intercom sync 
bot will overwrite any initial value to 0 (it syncs from Intercom, but the tracker has no 
Triton Key yet at create time). Defer to Step 8. (the TRITON "Affected MRR" field, a
plain number — pass the decimal, no currency symbol or quotes). If Step 2 found no value,
omit the field entirely; never write a placeholder or zero. Eng ticket (Step 8) does NOT
carry this field unless the user asks.

**TRITON structured fields (set at create; these are TRITON-only — the eng ticket in
Step 8 carries NONE of them).**

**Two different things must be right — do not conflate them (verified failure, do not
re-discover it):**

1. **The JSON key** must be the `customfield_XXXXX` id. A human-readable field name as the
   key (`"Dev Owner Group": …`) is always rejected.
2. **The option value** must match a real option. A wrong value is what makes Jira return
   the FULL `allowedValues` list for every field it rejected — 90+ Dev Owner Group options,
   30+ Supporting Tool options, roughly **2.5–3k tokens of pure waste** on top of a burned
   create. It was the single most expensive payload of a real run.

Use the ids in the tables below and both problems disappear on the first attempt.

**Native vs custom fields — only custom select fields need option ids:**

| Field | Kind | Submit as |
|---|---|---|
| `components` | **native** | `"components": [{"name": "<Jira Components cell>"}]` — by NAME; Jira resolves it inside the project. **No option id, and no ID column in the CSV.** |
| `labels`, `assignee`, `issuetype`, `project` | native | as documented elsewhere in this step |
| the five `customfield_*` below | custom select | `{"id": "<option id>"}` |

*Constant defaults — always these exact values, never inferred from the conversation:*

| Jira field | Field ID | Value | Option ID |
|---|---|---|---|
| Root Cause Category | `customfield_12593` | `Defect` | `32565` |
| Dev Owner Status | `customfield_12594` | `New` | `32572` |
| Dev Owner Response | `customfield_12595` | `Other` | `32584` |
| Supporting Tool Used | `customfield_14266` | `Other` | `93990` |

Submit an option field as `{"id": "<option id>"}`. These four are constants, not judgments:
do NOT vary them by symptom, product, or eval outcome, and never ask the user to confirm
them. They are fields this step lists for TRITON, so rule 9 allows them there; it never
allows them on the eng ticket.

*CSV-driven fields — from the Step-5 matched row (the SAME row that gave `Project Key`):*

| Jira field | Field ID | CSV source column | Submit as |
|---|---|---|---|
| Components | native `components` | `Jira Components` | `[{"name": "<cell>"}]` |
| Dev Owner Group | `customfield_12596` | `Dev Owner Group ID` | `{"id": "<cell>"}` |

**Dev Owner Group: use the ID column, not the name column.** The `Dev Owner Group` column
holds the human-readable label (e.g. `Mustangs`, `PRS - Newsletters & Newsfeeds`) — use it
for the Step 6 gate display only. **The two columns can legitimately disagree** (a real
example: the row whose label reads `HEDGE` maps to the Jira option `Hedgehog`), which is
exactly why the ID is authoritative — a name-based submit would fail on that row every run.
**If the `Dev Owner Group ID` column is missing, or its cell is empty on the matched row:
STOP and ask the user (rule 3).** Do NOT resolve a name to an ID by triggering a rejection
to read `allowedValues` — that is the 3k-token mistake this section exists to prevent; ask,
and propose adding the value to the CSV.

Read both off the already-matched row — do not re-match, and per rule 3 never call a Jira
tool to "verify" either value. Split comma-separated cells and submit one value at a time,
same as the existing component pattern. **If the `Jira Components` column is absent or its
cell is empty: STOP and ask (rule 3)** — never fall back to the `Product`/`Component` prose
cells for `Components`.

**Stale-ID fallback (rule 8 pattern).** The IDs above were read from a real rejection
response and are treated as known-good; a Jira admin can still change them. All six fields
go in the initial `createJiraIssue`. If the API rejects one, the create fails cleanly with
no record — drop ONLY the rejected field, retry the create, then set it via `editJiraIssue`
after the key exists. **When a rejection reveals a corrected ID, report it in Step 9 and
propose updating this table** — a wrong ID here costs every future run the same 3k tokens.
Report any field that could not be set; never silently omit one.

**Issue types by project (verified):** `MUSTANGS` accepts `Defect`. `CI` requires `Bug`.
Both follow rule 8 anyway (`Defect` first, `Bug` on rejection) — this note just means the
retry is expected for `CI` and should not be treated as an anomaly.

**Verification (A2 / rule 8, assignee check TRITON ONLY):** read `key` and `assignee` straight from the create response.
Call `getJiraIssue` (`fields: ["key","assignee"]`) ONLY if that response is missing the
assignee. A clean create with the expected assignee needs no follow-up call. (A rejected
assignee is a different case — handled by the assignee-rejected path above, not `getJiraIssue`.)

**Pre-creation body guard (hard rule):** immediately before calling `createJiraIssue`,
re-check the description string being submitted:

- **Repro-declaration recall:** if the Step 2 repro-existence declaration was NO, the Steps
  to Reproduce section MUST contain ONLY the missing marker (or the Transient framing). If
  YES, every step must trace to a `[desc]`/`[note:*]` span. If the declaration is missing,
  STOP and redo it against the digest. Any violation → STOP, rebuild; do not create.
- **Evidence recall:** if the digest's `Evidence` line holds a recording/screenshot URL,
  the `Customer Details` section MUST carry it — with its access password — in the
  `Evidence` bullet. Dropping it strands the engineer with a defect they cannot watch.
- **Template shape:** (1) first line is `### Symptom`; (2) exactly four `###` sections in
  template order — Observation included even when it is the missing marker; (3) the footer
  closes the body (on override, the override blockquote follows the footer); (4) no
  customer/account name appears anywhere in the body (rule 5; cross-check against the
  `🪪 Company Name` / `🪪 Account Name` field values) — the summary carries the Intercom
  title verbatim, the body refers to the account by Company ID only. Any failure → rebuild
  from the template.

**7b. Create the eng ticket** (same step — both creates belong to Step 7).

`createJiraIssue` in the resolved eng project: same summary, shared template with `ENG`
framing; send only the eng fields allowed by rule 9 (same for the `Bug` retry). Read the key from
the create response (no verify call unless it is missing). **Parallelism (A1, conditional):**
the TRITON and eng creates are independent — the keys are only needed together at Step 8's
link — so they MAY be issued in the same turn WHEN the TRITON component is already certain:
the Product-cell first candidate, or a name confirmed by the Step 6 JQL fallback (read off
real TRITON tickets). When the component is a Component-cell candidate (never validated
against Jira), create TRITON first, eng second — a failed TRITON create must never leave an
orphan eng ticket. The pre-creation body guard above applies here too, adjusted for eng framing: first
line `### Summary`, four `###` sections in template order, no footer; no label on the eng
ticket unless requested; the repro-declaration recall is identical.
