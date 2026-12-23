# Step 8 — Link the tickets + MRR write-back + TRITON status

Read after Step 7. Was Step 9 before the Step 7/8 merge — the MRR verification inside it
is now **Step 8b**.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules`
> in `SKILL.md` (rules 1–10) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**Binding rules here:** rule 2 (the Step 2 MRR value is ground truth — never a placeholder or zero).

**Next:** `workflow/step-C9.md`.

---

### Step 8 — Link, MRR overwrite, TRITON status

Call `createIssueLink` directly with the known **`Association`** type (id `10009`, "is
associated with"), direction reading naturally from the TRITON side. Only if that call
fails, call `getIssueLinkTypes` to find `Association`; if genuinely absent, fall back to
`Relates` and say so.

If `createIssueLink` was not loaded by the Branch-C tool load, retry once with the verified
query `link between two Jira issues`. If still absent, do not search further — output
manual-link instructions in Step 9 instead: link type `Association` ("is associated with"),
the two issue keys, and where to add it (TRITON side).

After `createIssueLink` completes, unconditionally overwrite the MRR field:

Call `editJiraIssue` on the TRITON ticket with `fields: {"customfield_10865": <value>}`,
where `<value>` is the Affected MRR captured in Step 2 (a plain number, no currency
symbol). If Step 2 found no value, skip the MRR write and 8b, and go straight to 8c.

**Rationale:** The TRITON↔Intercom sync bot overwrites MRR to ~0 at create time
because the Intercom tracker lacks a Triton Key. Writing after linking bypasses this
race condition. Unconditional overwrite is safe — the Step 2 value is the ground truth.

**8b. MRR write-back verification (MANDATORY — the one verification rule 8's optimistic
pattern does NOT cover).** `editJiraIssue` returning success only proves the API accepted
the call; it does NOT prove the value survived. The sync bot writes the same field, so a
successful edit can still be clobbered. Verified failure: **TRITON-37661 reported success
here and the field was still wrong.** Therefore, immediately after the edit:

1. Call `getJiraIssue` on the TRITON key with `fields: ["customfield_10865"]` — narrow
   read, never the full issue, never `description`.
2. Compare the returned value to the Step 2 Affected MRR **numerically, not as strings**
   (`3632.74`, `"3632.74"` and `3632.7400` are all matches; `0`, `null` and absent are
   all failures).
3. **Match** → done; state the confirmed value in the Step 9 report.
   **Mismatch (including `0`/`null`)** → the sync bot clobbered it. Retry `editJiraIssue`
   ONCE, then re-read once more.
4. **Still mismatched after the single retry** → STOP retrying. Do not loop against the
   bot. Report it prominently in Step 9 as an explicit action item for the user:
   the TRITON key, the expected Step 2 value, the actual field value, and the manual fix
   (set "Affected MRR" on the TRITON ticket by hand). Never report the run as fully
   successful while this field is known-wrong, and never silently drop the discrepancy.

**Honest limit of this check:** it proves the value landed at read time, not that it will
persist — the bot can still overwrite later. It converts a silent failure into a visible
one, which is the achievable guarantee here; it is not a permanent fix. If mismatches
recur across runs, the durable fix is on the sync-bot side, not in this skill — say so
rather than adding more retries.

**8c. Set the TRITON status to `Awaiting Dev Team`.** Condition: the TRITON ticket is linked
to the eng ticket, meaning `createIssueLink` succeeded above (`Association` or `Relates`).
The MRR outcome does not matter: run 8c even if the MRR write was skipped or 8b ended in a
mismatch.

Call `transitionJiraIssue` on the TRITON key with `transition: {"id": "111"}` and no
`fields`. `111` is the TRITON transition to `Awaiting Dev Team`; it is available from every
status and has no required fields. A successful response is enough, no follow-up read.

- **Not linked** (link failed, or Step 9 will give manual-link instructions): leave the
  status alone. In Step 9, ask the user to set it by hand after linking.
- **Transition rejected:** call `getTransitionsForJiraIssue` once on the TRITON key (no
  `expand`), take the transition whose `to.name` is exactly `Awaiting Dev Team`, and retry
  once. Report the corrected ID in Step 9 and propose updating this file. If there is no
  exact match or the retry fails, stop and report it in Step 9. Never pick a similar status.
- **Tool not loaded:** retry once with the verified query `transition Jira issue status`. If
  it is still absent, report it in Step 9.

TRITON only: never transition the eng ticket. This is the workflow status, not the
`Dev Owner Status` field, which stays `New`.
