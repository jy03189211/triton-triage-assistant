# Step 2 — Read the conversation, build the summary + excerpt digest

Read from `SKILL.md` Step 1 when the run is in default triage mode (no `-search` flag).
Every triage run reads this file.

> **⚠️ You are still inside the TRITON Triage Assistant skill.** The `## Global rules`
> in `SKILL.md` (rules 1–10) remain in force here and are NOT restated. If they are not in
> your context, re-read `SKILL.md` before proceeding.

**Binding rules here:** rule 1 (Intercom read-only), rule 2 (no fabrication — the missing
markers are exact strings), rule 5 (English, no customer PII).

**Next:** `workflow/step-3.md`.

---

## ⛔ OUTPUT GATE — read this before doing anything else in this step

**This step produces NO user-visible text of its own.** Everything it builds — the excerpt
digest, its provenance tags, the Identifiers block, the repro-existence assessment, the four
draft sections — is **internal working material**. The run's first user-visible message is
the combined Step 2+3 block defined in `workflow/step-3.md`, and it **begins with
`source_has_repro:`**.

**Mechanical form — the digest goes into a FILE, not into the chat:**

```
mkdir -p .triage && cat > .triage/digest.md <<'EOF'
<the tagged digest + Identifiers block>
EOF
```

**Issue that bash call before you answer.** This step has no other tool call, so without it
there is nothing structurally separating your reasoning from your response — and that gap is
exactly where the leak happens. The file also makes the digest durable for the Step 4b eval,
which then reads it instead of rebuilding it.

**Why a "check your draft and delete the extra" rule cannot work:** generation is one-way.
By the time a digest span is written, it is sent. The only workable form is **never writing
it into the response** — decide, write the file, then answer.

**Three real runs violated this.** Recognisable shape: the response opened with tagged digest
spans, then `Draft sections (for eval input):`, then Phase 1 / E0–E4 walkthroughs. **If your
response has begun with anything other than `source_has_repro:`, the violation has already
happened** — there is no recovering it mid-message.

---

### Step 2 — Read the conversation, build summary + excerpt digest

Call `get_conversation`. Capture the current subject/title
(`custom_attributes._default_title_.value` for Trackers, else `source.subject`) — this
exact string becomes both ticket summaries.

**Terminology:** the *reporter* is the L2 support teammate who escalated the
tracker (Intercom author type `admin`); the *customer* is the end user at the
account (author type `contact`). Never use "agent" for either — it collides
with the AI agent running this skill.

**Tracker conversations — extraction priority:** the reporter's write-up is the
primary material. The ONLY narrative sources are `_default_title_`,
`_default_description_`, and conversation parts with `part_type` `note` or `comment`
written by a human admin/contact. The Tracker title (`_default_title_`) counts as
human-authored.

**🤖-field hard rule (no narrative exception):** 🤖-prefixed custom_attributes
(`🤖 Detail`, `🤖 Summary`, `🤖 Handling`, `🤖 Meta`, …) are Mel-bot AI output — NOT
source. Never quote, paraphrase, summarize, or expand them; never let them seed or enrich
a draft section, enter the digest, or serve as grounding for the eval. Their "Steps to
reproduce" blocks are frequently invented (procedural steps synthesized from a one-line
problem statement) and are treated as non-existent: if the only steps come from a 🤖
field, the source has NO steps and the Steps section gets the missing marker (E0).
Expanding a 🤖 step outline into a fuller procedure is fabrication, not summarization.
When building the digest, scan only the human-authored sources above.

**Title extraction rule:** the title has no fixed format — do NOT expect a "… | Product"
suffix or any delimiter. Scan the FULL title text for product/feature nouns and put the
title verbatim into the digest as a labeled `[title]` span — a product word appearing
only in `_default_title_` is common and fully legitimate source material.

Company ID: check `custom_attributes` first — the `🪪` fields are CRM-synced facts, fine
for metadata like Company ID (the 🤖 hard rule targets narrative content, not
identifiers). When present there, skip `get_company` / `get_contact`.

**Affected MRR (structured metadata, not body):** read `custom_attributes."Affected MRR"`
(a decimal, e.g. `3632.74`) — a CRM-synced financial figure, treated like Company ID, not
narrative. It is NEVER written into the description body (rule 5 — it is account-linked
PII); it goes ONLY into the TRITON ticket's structured Jira field at Step 7. If the field
is absent or null, carry `Affected MRR: (not found in conversation)` and set no Jira field.

**Excerpt digest (provenance-anchored ground-truth extract — goes to `.triage/digest.md`,
never to the chat; see the OUTPUT GATE above).** Immediately after
reading, distill the conversation into a *relevant-excerpt digest*: verbatim quoted spans
covering only narrative material relevant to Symptom, Observation, reproduction steps,
and timing/scope. Company ID, instance URLs/names, and Affected MRR are NOT spans — they
are collected in the closing Identifiers block (below). **Provenance tags (mandatory):**
every span is tagged with its source field — `[title]`, `[desc]`, or `[note:<author>]`
(covers both `note` and `comment` part_types) — then speaker + rough position. Format:
`[tag] (speaker, position) "verbatim quote"` — e.g. `[desc] (reporter, opening) "draft
creation fails when using Integrated Email"`. An untagged span is invalid. **Position
labels** name the content's role (`opening`, `steps`, `observed`, `expected`, `follow-up`,
…); the words `meta` / `metadata` are BANNED as position labels — `🤖 Meta` is an
excluded Intercom field, and the wording invites confusion with it. The digest ends with:

    Identifiers (structured facts — never from 🤖 fields):
    Company ID: <value | (not found in conversation)> [🪪 custom_attributes | desc | note:*]
    Instance URL(s)/name(s): <value(s) | (not found in conversation)> [desc | note:* | title]
    Evidence: <recording/screenshot URL(s) + access password | (not found in conversation)> [desc | note:*]
    Affected MRR: <value | (not found in conversation)> [custom_attributes] — TRITON field only, never in body
    🤖 fields present: yes|no — excluded from ground truth

Each value carries its own source marker. A Company ID pulled from a 🪪 field is
tagged `🪪 custom_attributes`, never `[desc]` — tagging a value with a field it does
not literally appear in is a provenance violation, same standard as a mis-tagged quote.

**Instance capture is NAME-OR-URL, not URL-first (real missed case).** The field reads
"URL(s)/name(s)" and the name half is equally valid — a quoted artifact name such as
`CICERO Daily Newsletter` is a complete instance identifier on its own. Three rules:

- **Capture anchor labels.** Rich-text links arrive with the href stripped but the visible
  label intact. `CICERO Daily Newsletter - 7th August` IS the instance name — record it.
  Never write `(not found in conversation)` just because no `https://` survived.
- **A name given while describing a WORKING case still counts.** If the source names
  newsletters/dashboards/searches that behaved correctly, that still identifies the
  artifact; the broken occurrence is the same artifact on another date. Record the name and
  let the date pin the occurrence — do not discard it as "not the affected instance."
- **Record every named artifact you find, even if unsure it is the affected one.** The
  Step 4b eval decides relevance; omitting it here makes that decision impossible and is
  what produces a false DOUBLE-MISSING.
Drop internal support references: linked ticket numbers, case IDs, internal staff names,
escalation trails — these are workflow metadata, not problem description. **Evidence links
are NOT in that category — capture them.** A Zoom/Loom recording, a screenshot or a video
the reporter attached is primary evidence of the defect; record the URL **and any access
password together** (a link without its password is useless downstream). Never discard one
as "internal" — a real ticket lost its reproduction recording exactly that way. This digest —
not the full raw text — is the ground truth passed to the Step 4b eval, so quotes must be
**verbatim**. If a claim cannot be settled from the digest during the eval, re-read the
conversation.

**What the digest is for (and what it is NOT).** It is an anti-fabrication instrument: it
forces every downstream claim to be pinned to a tagged, verbatim, human-authored span
BEFORE any drafting begins, which is what keeps 🤖-invented repro steps out of tickets
(E0/E3). **It is NOT a token-saving device — do not "optimize" it on that basis.** The
`get_conversation` payload stays in context for the whole run; the digest is appended to
it, never a replacement for it, so it is a net token *cost*. That cost buys the provenance
guarantee, and the trade is worth it — a single invented repro step costs an engineer
hours. A future maintainer tempted to trim the tagging to "save tokens" would be paying
the cost while discarding the only thing it purchases. (The "replacement" framing would
only become true if the eval ran in a separate clean context — which Step 4b explicitly
forbids: the judge is this same context.)

**Digest is an INTERNAL artifact — do not print it as its own output block (C11).** The
tagging, quoting and completeness rules above are fully binding: build the digest and
reason over it. But it is working material, not a deliverable. Do NOT emit it as a
standalone message and do NOT wait for a turn between it and Step 3 — fold the digest turn
into the Step 3 verdict message (see Step 3's output block), which costs one fewer round
trip. The only digest-derived content the user sees is the `source_has_repro` declaration,
which Step 3 prints. Every guard survives: the digest still exists, still grounds the
Step 4b eval, and is still re-derivable on demand — it is simply not rendered.

**Digest completeness hard rule:** the digest is an intermediate artifact — omissions in
it become blind spots for the eval's "dropped from source" checks (E2/E4). Any PSE/PSX
troubleshooting notes (Observation material) or reproduction steps in the conversation
MUST appear in the digest verbatim; when the conversation is long or multi-thread, re-scan
once specifically for these two categories before finalizing. Label repro material as
**steps** (described UI actions) vs **findings** ("succeeds/fails when …" statements) —
E0 depends on the distinction; findings belong in Observation, never in Steps.

**Repro-existence declaration (mandatory; derived immediately after the digest, PRINTED in
the Step 3 message per C11, restated verbatim in the Step 6 gate):** before drafting Steps
to Reproduce, settle:

    source_has_repro: YES | NO
    evidence: "<quoted sentence>" [desc|note:<author>] | "no UI actions described"

The test: does the source contain at least one sentence describing an ACTION the reporter
performed on a SPECIFIC UI SURFACE ("I clicked X", "open Y and select Z")? "X
succeeds/fails when Y" statements, claims of repro ability ("I was able to reproduce"),
and workflow-level descriptions are FINDINGS, not steps. The evidence quote must carry its
provenance tag; a quote from a 🤖 field is invalid evidence and forces NO. If NO: the
Steps section MUST use the missing marker; writing ANY steps is SECTION-INVENTED. The
findings belong in Observation.

Then produce this summary, tightly, in the customer's own factual terms:

- **Symptom** — 1–3 sentences: what is broken/requested from the customer's view + exact
  error text if any. **Primary product keyword rule (when available):** the first sentence
  must contain the most specific product/feature noun the source uses, verbatim —
  title/subject text counts as a keyword source (a product word appearing only in
  `_default_title_` fully satisfies this rule). Use the customer's word, never a
  routing-table substitute (e.g. `Outreach`, not "Media Relations"). If the source names
  multiple products, lead with the one Step 5's LITERAL-FIRST match lands on — the same
  verbatim word then chains through Symptom first sentence, CSV match key, and TRITON
  component. (Draft with the best source noun now; update at the Step 6 gate if Step 5
  matches a different noun.) If the source contains no product name, this rule is exempt —
  never invent one. **Account-name exclusion:** never name the customer or account in the
  Symptom (or any description section). Replace account names with "the account" or the
  Company ID — the summary already carries the Intercom title verbatim, so engineering can
  see the account name there; repeating it in the body adds no signal and leaks customer
  context into a ticket that may be widely visible.
- **Observation** — troubleshooting findings *as reported in the conversation*. Write in
  direct factual or passive voice — state what was tested and what happened, not who did
  it. Never name people, roles, or internal ticket numbers. Distinct from Symptom. If none,
  use the missing marker (rule 2).
- **Steps to Reproduce** — numbered list only when the repro-existence declaration is YES
  (every step traces to a `[desc]`/`[note:*]` span); otherwise the missing marker.
- **Customer Details** — three bullets, always all three:
  1. **Company ID** (from conversation / `get_company` / `get_contact`; else the missing marker).
  2. **Problem instance** (actual URL(s) or exact instance name; list all if several).
  3. **Evidence** — **copy it straight from the digest's `Evidence` line, verbatim, with its
     access password.** If the digest captured a recording or screenshot, this bullet is
     filled; only an empty digest line gets the missing marker.
     **This is mechanical, not a judgment call: the reporter already supplied it, so carrying
     it across is transcription.** Omitting it makes the eval raise `E2 FAIL-DROPPED` and
     bounces the run for something you could simply have copied — a real run lost a Zoom
     link and its password exactly this way.
