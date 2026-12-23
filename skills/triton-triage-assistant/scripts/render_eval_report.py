#!/usr/bin/env python3
"""Render the ticket-quality-eval judge JSON into the standard two-table report.

Usage:
    python3 render_eval_report.py eval.json
    cat eval.json | python3 render_eval_report.py

The judge outputs compact JSON (see eval/eval-appendix.md schema); this script emits the
Phase 1 / Phase 2 tables. Rendering here rather than in the response guarantees a stable
format at zero output-token cost, and keeps the judge's reasoning out of the chat.

Every table has the same five columns:
    #  |  Check  |  Source evidence  |  Analysis  |  Verdict
Output is English per triage global rule 5.
"""
import json
import sys

OK, BAD, WARN, INFO = "✅", "❌", "⚠️", "ℹ️"
DASH = "—"
MAXQ = 160  # cell quote budget; longer quotes are elided
# Printed as the last line of every report. Its ABSENCE means the report was
# hand-written instead of rendered — and hand-written tables have malformed
# separators and unescaped pipes, which is why they render as plain text.
RENDER_MARK = "rendered by scripts/render_eval_report.py"

# A bare "#" as a header cell trips some markdown parsers into treating the row as text.
# "ID" plus a uniform separator is the most conservative table form there is.
HEAD = ["| ID | Check | Source evidence | Analysis | Verdict |",
        "| --- | --- | --- | --- | --- |"]

# Verdicts that mean "nothing to act on". Rows carrying these are NOT rendered:
# the report shows only what needs attention. The full record stays in the judge
# JSON, so nothing is lost — only the noise.
CLEAN = {"PASS", "YES", "N/A", "MISSING-CORRECTLY-MARKED"}


def is_clean(status) -> bool:
    return str(status or "").replace("_", "/").upper() in CLEAN


def table(title: str, rows: list) -> list:
    """Render only non-clean rows; say so when everything passed."""
    shown = [r for r in rows if not r[0]]          # r = (clean?, markdown_row)
    out = ["", f"### {title}", ""]
    if not shown:
        return out + [f"{OK} All {len(rows)} checks passed — nothing to action."]
    out += list(HEAD) + [r[1] for r in shown]
    hidden = len(rows) - len(shown)
    if hidden:
        out += ["", f"_{hidden} passing check(s) hidden; "
                    f"full record in the judge JSON._"]
    return out


def _strip_fences(s: str) -> str:
    """Tolerate accidental ```json fences around the judge output."""
    s = s.strip()
    if s.startswith("```"):
        s = s.split("\n", 1)[1] if "\n" in s else ""
        if s.rstrip().endswith("```"):
            s = s.rstrip()[:-3]
    return s.strip()


def cell(v, quote=False) -> str:
    """Make any value safe for a markdown table cell."""
    if v is None or v == "":
        return DASH
    s = " ".join(str(v).split())          # collapse newlines/runs of space
    s = s.replace("|", "\\|")             # a raw pipe would split the row
    if quote:
        if len(s) > MAXQ:
            s = s[:MAXQ - 1].rstrip() + "…"
        s = s.replace('"', "'")           # avoid nested double quotes in the cell
        s = f'"{s}"'
    return s


def verdict_cell(status: str, icon: str = None) -> str:
    s = str(status or "N/A").replace("_", "/")
    if icon is None:
        icon = {"PASS": OK, "YES": OK, "N/A": INFO, "UNCLEAR": WARN,
                "WARN": WARN, "FAIL": BAD, "NO": BAD}.get(s, BAD)
    return f"{icon} {s}"


def row(n, check, evidence, analysis, verdict) -> str:
    return f"| {n} | {check} | {evidence} | {analysis} | {verdict} |"


def render_eval_json_to_markdown(json_str: str) -> str:
    data = json.loads(_strip_fences(json_str))
    md = ["## \U0001f9ea Defect Eval"]

    # ---------------- Phase 1 ----------------
    p1 = data.get("phase1") or {}
    rows = []
    for i, (key, desc) in enumerate((
            ("product",  "Product " + DASH + " is the product area identifiable?"),
            ("name",     "Name " + DASH + " is a specific, quotable artifact named?"),
            ("instance", "Instance " + DASH + " a URL, OR a locatable instance name")), 1):
        f = p1.get(key) or {}
        st = f.get("status", "FAIL")
        rows.append((is_clean(st), row(i, desc, cell(f.get("value"), quote=True),
                                       cell(f.get("reason")), verdict_cell(st))))
    md += table("Phase 1 " + DASH + " Information extraction", rows)

    # ---------------- Phase 2 ----------------
    p2 = data.get("phase2") or {}
    rows = []

    shr = p2.get("source_has_repro", "N/A")
    e0 = p2.get("e0_section_check", p2.get("e3_0_section_check", "N/A"))
    e0_note = {
        "PASS": "Source describes real UI actions; step audit ran.",
        "MISSING-CORRECTLY-MARKED": "No steps in source, and the draft correctly marks them missing.",
        "SECTION-INVENTED": "Draft contains steps the source never gave " + DASH + " empty the section.",
    }.get(e0, str(e0))
    rows.append((is_clean(e0), row(
        "E0", f"Does the SOURCE contain reproduction steps? (source_has_repro = {shr})",
        cell(p2.get("source_repro_quote"), quote=True), cell(e0_note),
        verdict_cell(e0, OK if is_clean(e0) else BAD))))

    e1 = p2.get("e1_specificity") or {}
    st = e1.get("status", "FAIL")
    rows.append((is_clean(st), row("E1", "Specificity " + DASH + " actionable by an unfamiliar engineer?",
                                   DASH, cell(e1.get("summary")), verdict_cell(st))))

    e11 = p2.get("e1_1_product_keyword") or {}
    if e11:
        s = str(e11.get("status", "N/A")).replace("_", "/")
        kw = f'keyword: "{cell(e11.get("keyword"))}" ' if e11.get("keyword") else ""
        note = ("Source names no specific product " + DASH + " exempt, do not invent one."
                if s == "N/A" else e11.get("detail"))
        rows.append((is_clean(s), row("E1.1", "Product keyword in the Symptom's first sentence",
                                      cell(e11.get("source_quote"), quote=True),
                                      (kw + cell(note)).strip(),
                                      verdict_cell(s, {"PASS": OK, "FAIL": WARN}.get(s, INFO)))))

    e12 = p2.get("e1_2_feature_identification") or {}
    if e12:
        s = str(e12.get("status", "N/A")).replace("_", "/")
        rows.append((is_clean(s), row("E1.2", "Feature/component identification (informational only)",
                                      cell(e12.get("feature"), quote=True), cell(e12.get("detail")),
                                      verdict_cell(s, {"PASS": OK, "UNCLEAR": WARN}.get(s, INFO)))))

    # e2_missing lists ONLY items the DRAFT is missing. in_source=yes -> the source had it
    # and the draft dropped it (FAIL, fixable). in_source=no -> nobody has it (WARN).
    missing = list(p2.get("e2_missing") or [])
    e2_check = "Completeness " + DASH + " Company ID, timing, scope, environment, evidence"
    dropped = [m for m in missing if str(m.get("in_source")).lower() == "yes"]
    absent = [m for m in missing if str(m.get("in_source")).lower() != "yes"]
    if dropped:
        items = "; ".join(f"{m.get('item')} (in source, dropped by draft)" for m in dropped)
        if absent:
            items += "; " + "; ".join(f"{m.get('item')} (absent from source)" for m in absent)
        rows.append((False, row("E2", e2_check, DASH, cell(items), verdict_cell("FAIL", BAD))))
    elif absent:
        items = "; ".join(f"{m.get('item')} (absent from source)" for m in absent)
        rows.append((False, row("E2", e2_check, DASH, cell(items), verdict_cell("WARN", WARN))))
    else:
        rows.append((True, row("E2", e2_check, DASH, "Nothing missing.", verdict_cell("PASS"))))

    # E3 is ONE check, never split per step. Problem steps are named in Analysis.
    steps = p2.get("e3_steps") or []
    if steps:
        bad = []
        for s in steps:
            g = s.get("grounding", "")
            if g == "grounded" and s.get("concreteness") == "concrete":
                continue
            label = "GENERIC" if g == "grounded" else (g or "SUSPECTED-INVENTED")
            bad.append((s, label))
        if not bad:
            rows.append((True, row("E3", "Reproduction steps " + DASH
                                   + " concrete, grounded, not symptom leakage", DASH,
                                   f"All {len(steps)} steps concrete and grounded.",
                                   verdict_cell("PASS"))))
        else:
            worst = ("SUSPECTED-INVENTED" if any(l == "SUSPECTED-INVENTED" for _, l in bad)
                     else "SYMPTOM-AS-STEP" if any(l == "SYMPTOM-AS-STEP" for _, l in bad)
                     else "GENERIC")
            detail = "; ".join(
                f"step {s.get('step')}: {l}" + (f" {DASH} {s.get('detail')}" if s.get("detail") else "")
                for s, l in bad)
            note = f"{len(bad)} of {len(steps)} steps flagged. " + detail
            rows.append((False, row("E3", "Reproduction steps " + DASH
                                    + " concrete, grounded, not symptom leakage",
                                    cell(bad[0][0].get("quote"), quote=True), cell(note),
                                    verdict_cell(worst, WARN if worst == "GENERIC" else BAD))))

    e4 = p2.get("e4_observation") or {}
    v = e4.get("verdict", "N/A")
    e4_icon = {"PASS": OK, "MISSING-CORRECTLY-MARKED": OK, "FAIL-DROPPED": WARN}.get(v, BAD)
    e4_note = {
        "PASS": "Present and grounded.",
        "MISSING-CORRECTLY-MARKED": "Source has no troubleshooting notes; correctly marked.",
        "FAIL-DROPPED": "Source has notes the draft omitted " + DASH + " restore them.",
        "OBSERVATION-INVENTED": "Diagnostic claim with no basis in the source.",
    }.get(v, str(v))
    rows.append((is_clean(v), row("E4", "Observation " + DASH + " PSE/PSX findings carried over",
                                  cell(e4.get("source_quote"), quote=True),
                                  cell(e4.get("detail") or e4_note), verdict_cell(v, e4_icon))))

    md += table("Phase 2 " + DASH + " Semantic evaluation", rows)

    verdict = data.get("verdict") or {}
    flags = [f for f in (verdict.get("flags") or []) if f and f != "none"] or ["none"]
    md += ["", "### Verdict", "",
           f"Ready for engineering investigation: **{verdict.get('ready', 'N/A')}**"
           + (f" {DASH} {verdict['reason']}" if verdict.get("reason") else ""),
           "", f"Flags: `{'`, `'.join(flags)}`",
           "", f"_{RENDER_MARK}_"]
    return "\n".join(md)


def main() -> None:
    raw = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read()
    try:
        print(render_eval_json_to_markdown(raw))
    except json.JSONDecodeError as e:
        sys.stderr.write(f"Invalid judge JSON: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
