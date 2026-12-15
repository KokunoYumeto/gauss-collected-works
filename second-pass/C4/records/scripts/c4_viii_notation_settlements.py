"""Write VIII's required notation records from the completed source application.

No edition or CHANGES file is written by this program.  The native-reading
records name their actual readers; this writer does not assume their credit.
"""
from pathlib import Path
import argparse
import collections
import hashlib
import json
import re

import c3_records as records

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out"
CASE = OUT / "knowledge/CHEATSHEET/cases/G081"
RESULT = CASE / "notation_application_result.json"
WHO = "GPT-6 Astra (OpenAI), ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker vi_german"
records.WHO = "GPT-6 Astra (OpenAI), ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker "

PLACE_FAMILIES = {
    "p1": {"english": "P0552", "german": "P0553", "original": "P0554"},
    "p2": {"english": "P0604", "german": "P0605", "original": "P0606"},
    "p3": {"english": "P0645", "german": "P0646", "original": "P0647"},
    "p4": {"english": "P0672", "german": "P0673", "original": "P0674"},
    "zero": {"english": "P0781", "german": "P0782", "original": "P0783"},
    "zero-retained": {"english": "P0817", "german": "P0818", "original": "P0819"},
}

# Each census row states an actual, family-specific native observation.  These
# are deliberately distinct rather than a repeated generic completion text.
READINGS = {
    "P0552": r"Native17's manuscript equation prints one raised oblique stroke on \(p\) in the middle term and repeats it in the compact final equation; the neighboring double-prime term remains distinct. The corresponding English single-prime census contains2549 raw runs:2548 visible runs and one nonprinting native115 phantom. All2549 are now explicit prime atoms in their original positions. Section witnesses, combined-power contexts and the separately read unusual placements are bound in G081; source counts do not claim individual views of every ordinary single prime.",
    "P0553": r"On native105, comparison with unprimed \(f\) on the same page shows one added upper-right stroke touching the terminal of the primed letter; both theorem products repeat this one-stroke form. The German body retains that count and placement using \(\prime\). Its2549 converted raw single-prime runs include the one hidden layout run, which receives no printed-glyph credit. The native74 left prime and the late curved-surface prime/power forms are preserved by their exact position maps rather than moved to a uniform right-superscript position.",
    "P0554": r"Native74's second inverse-differential proof visibly places a single prime before \(f\), on an empty base; it is retained as \({}^{\prime}f\). Native115's third \(G\) is visibly unprimed, so its single-prime phantom is recorded only as a hidden layout conversion. The original's2549 raw single-prime runs are now explicit atoms, with2548 visible runs and one phantom distinguished. Three already explicit single-prime runs are separately retained without a change claim. Local article, note and letter witnesses supply the ordinary forms.",
    "P0604": r"Native17 has two separately visible oblique strokes on the final \(p\), in both the expanded term and the compact equation, whereas the preceding term has only one. English's946 raw double-prime runs now contain exactly two explicit prime atoms each. The actual source-unit witnesses distinguish these from quotation punctuation and from a following numeral power. The already explicit double-prime and above-comma cases are separately accounted for; they are not added to this946-run census.",
    "P0605": r"The continuation on native152 prints two raised stroke axes after the leading zero and before the baseline decimal comma, giving \(0^{\prime\prime},01\); the strokes touch near their tops, but their two axes remain visible. German preserves this pre-decimal placement. Its946 raw double-prime runs are normalized to two prime atoms without changing numeral order or inferring units. Native151's coefficient list supplies a separate same-letter comparison of single and double forms.",
    "P0606": r"In native122's equations, the double-prime \(G\) has two oblique strokes followed by a separate raised square numeral; it differs visibly from both single-prime \(G\) squared and unprimed \(G\) squared. The original's946 double-prime runs now use two explicit atoms. The combined form \(G^{\prime\prime2}\) keeps the printed prime/power order and level, as do the other individually pinned combined expressions. Native152's double prime before a decimal comma is retained in its own position.",
    "P0645": r"Native29's lower algebraic row contains six individually read triple-prime targets, each with three exposed oblique strokes; the preceding rows distinguish single and double runs. The English edition's135 raw triple-prime runs now contain three explicit atoms each. All rare triple positions were individually read, including the dense later groups; two already explicit triple runs in the native77/82 shared prime-and-\(\lambda\) expressions are retained separately with zero changes.",
    "P0646": r"The situs diagram and table on native281–283 contain twelve individually counted triple-prime labels. Even the heavy diagram \(a\) label and table-row \(b\) label expose three tips or stroke axes; nearby Roman indices are distinct. These readings belong to the German edition's135 converted raw triple-prime runs. Each retains exactly three prime atoms, while the two already explicit shared-exponent triple runs remain separate from the change count.",
    "P0647": r"Native77 and82 show three separate prime strokes both on the third coefficient and on its \(\lambda\), retaining the shared raised arrangement. Native115's interior \(\xi\) and \(\eta\) have three strokes, visibly distinct from the four-stroke factors that follow. The original's135 raw triple runs are converted to exactly three atoms; the two previously explicit triple runs are unchanged. The individual target maps cover every rare triple, with actual primary and independent readers named by group.",
    "P0672": r"Native115's two left-hand equations end in \(\xi\) with four exposed oblique stroke axes. The first equation's interior \(\xi\) has only three, so the four-stroke count is determined by the ink rather than an expected progression. English retains four atoms in these factors and in the remaining four-prime targets. There are exactly six raw four-prime runs:four on native115 and the two prose endpoints on native120, all individually read by restore and vi_german.",
    "P0673": r"The right-hand native115 equations print four distinct strokes on each final \(\eta\); the interior first-row \(\eta\) has three and the lower interior term has two. German preserves the four-stroke factors as \(\eta^{\prime\prime\prime\prime}\). The six-run four-prime census is fully accounted for by native115's four formula factors and native120's two letter endpoints. All six were actually counted twice; N006's rule to retain longer runs does not shorten them to triples.",
    "P0674": r"Native120's editorial prose ends one sequence with \(p\) bearing four separate oblique strokes and another with similarly marked \(q\). These two endpoints, together with the four \(\xi\)/\(\eta\) factors on native115, settle all six original four-prime runs. The application preserves four explicit prime atoms in each, under N006's exact-count extension. These are individual native readings by restore, independently repeated by vi_german, not a count inferred from the source spelling.",
    "P0781": r"The raised angular mark on native49 is a narrow vertical zero, and the separately keyed zero positions retain that contour rather than becoming rings because of their angular role. The English pool initially spelled with unbraced zero contains208 positions:199 independently classified digit zeros now use \(^{0}\), while nine actually round diagram marks on native320 use \(^{\circ}\). Every position in this mixed lexical pool was classified individually; no ordinal-letter conclusion is inferred from its function.",
    "P0782": r"Native320's nine selected diagram labels have round raised rings, unlike the vertical digit zeros in the other individually keyed contexts of this pool. The German edition therefore changes those nine initially zero-coded marks to \(^{\circ}\) and braces the other199 as \(^{0}\), accounting for all208 initially unbraced candidates. The actual native320 primary reading is restore's and the independent reading is vi_english's; the other groups retain their separately named reader pairs.",
    "P0783": r"On native73–74, the raised \(V\) and \(W\) zeros have vertical contours distinct from the adjacent oblique primes; the matched native73 photograph clarifies small filled footnote contours without establishing physical-copy independence. Across the original's208 unbraced candidates,199 such digit zeros and nine native320 rings are individually distinguished. The application uses \(^{0}\) or \(^{\circ}\) accordingly, with no certain letter-marker claim and no inference from the old encoding alone.",
    "P0817": r"Native64's logarithmic numerator powers and native80's coefficient-extraction \(t\)/\(q\) marks have raised digit-zero contours; the tiny native80 inner apertures were actually inspected at nearest-neighbor enlargement. English's113 initially braced candidates contain100 confirmed zeros already in the selected form, eleven confirmed rings that change to \(^{\circ}\), and the two explicit doubts A0147/A0148. The100 unchanged zero forms have zero change counts; the doubtful contours are excluded from certain N001/N002/N003 assertions.",
    "P0818": r"Native196's book-format mark is a nearly circular ring, distinct from the tall zeros on native197. The mixed native229–230 and233 leaves likewise distinguish body zeros from drawing rings, while the lower native267 mark remains inseparable from a ray. German's113 initially braced candidates consequently retain100 certain zeros, convert eleven certain rings, and preserve the two bounded A0147/A0148 doubts. The book-format role itself does not identify a raised letter, and no N003 classification is asserted.",
    "P0819": r"Native143's small raised sign is a tilted oval with unequal stroke weight in both principal and photographic witnesses; zero, ring and italic-letter identity remain unresolved. Native267's lower label is also unresolved where the mark meets a ray. These are A0148 and A0147, separately marked in the original rather than used as certain shape evidence. The remaining111 positions in the113-member braced pool comprise100 unchanged digit zeros and eleven converted rings, including the distinct drawing and book-format contours documented in G081.",
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def space_prose(text):
    """Keep human prose spaced without altering TeX, identifiers or hashes."""
    chunks = re.split(r"(`[^`]*`|\\\(.*?\\\))", text, flags=re.S)
    return "".join(c if i % 2 else re.sub(r"(?<![A-Za-z\\])([A-Za-z][a-z]+)(?=\d)", r"\1 ", c)
                   for i, c in enumerate(chunks))


def reader_pair(group, family):
    if group == "A":
        return ("root" if family.startswith("zero") else "restore", "vi_german")
    return {"B": ("vi_german", "restore"), "C": ("restore", "vi_english"), "D": ("vi_english", "root")}[group]


def printed_description(row):
    fam, form, scope = row["source_family"], row["one_LaTeX_form"], row["source_scope"]
    n = row["source_occurrences"]
    if scope == "phantom/layout":
        return r"No printed prime: native115's third \(G\) is unprimed. One hidden single-prime layout argument is normalized without printed-ink credit."
    if row["NOTATION_row"] == "N041":
        return r"Two prime strokes centered above the decimal comma after \(4\), independently read under A0145; numeral and comma order preserved."
    if fam.startswith("zero"):
        if row["NOTATION_row"] == "N001":
            desc = r"Raised digit zero, individually identified from its actual contour; \(^{0}\) is not inferred from angular, enumerator or exponent use."
        else:
            desc = r"Round raised ring individually distinguished from neighboring digit zeros and from a raised letter; retain \(^{\circ}\)."
    elif fam.startswith("explicit-prime-run-"):
        count = int(fam.rsplit("-", 1)[1])
        desc = f"Already explicit {count}-prime run in its actually read local setting; atom count and raised placement retained."
    else:
        count = int(fam[1:])
        words = {1: "Single", 2: "Two", 3: "Three", 4: "Four"}[count]
        desc = f"{words} raised oblique prime stroke" + ("s" if count != 1 else "") + "; preserve the count in this source unit."
        if form.endswith("2}") or form.endswith("3}"):
            desc += " The following raised numeral remains after the prime run at its printed level."
        if row["section_id"] == "A09" and fam == "p1":
            desc += r" Includes native74's empty-base prime before \(f\), kept on the left."
        if row["section_id"] == "A17":
            desc += r" The native105 single prime touches the \(f\) terminal; same-page unprimed letters distinguish the added stroke."
        if row["section_id"] == "A28" and fam == "p2":
            desc += " Includes the native152 two-stroke mark before the baseline decimal comma."
    desc += f" {n} selected physical source occurrence" + ("s." if n != 1 else ".")
    if row["occurrences_changed"] == 0:
        desc += " Already in the selected form; no source-change claim."
    return space_prose(desc)


def notation_rows(result):
    rows = []
    for a in result["notation_aggregation"]:
        if a["NOTATION_row"] is None:
            assert a["owning_places"] in (["A0147"], ["A0148"])
            continue
        primary, second = reader_pair(a["group"], a["source_family"])
        ids = sorted(set(a["census_places"]) | {p for p in a["owning_places"] if p.startswith("A")})
        if not ids and a["source_family"].startswith("explicit-prime-run-"):
            fam = "p" + a["source_family"].rsplit("-", 1)[1]
            ids = [PLACE_FAMILIES[fam][a["edition"]]]
        pages = ", ".join(map(str, sorted(set(a["native_witness_pages"]))))
        if a["source_family"] == "p4":
            pages = {"A21":"115", "A23":"120"}[a["section_id"]]
        if a["source_scope"] == "phantom/layout":
            pages = "115 (visible unprimed G; hidden argument has no printed glyph)"
        assert pages and ids
        rows.append({
            "volume": "VIII", "edition": a["edition"],
            "section": f"{a['section_id']} — {a['section']}; {a['source_family']}; primary {primary}, independent {second}",
            "printed sign": printed_description(a), "the scan pages looked at": pages,
            "the LaTeX form": a["one_LaTeX_form"], "the row of NOTATION.tsv": a["NOTATION_row"],
            "occurrences changed": a["occurrences_changed"], "place ids": ", ".join(ids),
        })
    return rows


def aggregate_readers(result, family):
    groups = sorted({r["group"] for r in result["notation_aggregation"] if r["source_family"] == family})
    pairs = [(g, *reader_pair(g, family)) for g in groups]
    if len(pairs) == 1:
        return pairs[0][1], pairs[0][2]
    return ("; ".join(f"{g}: {p}" for g, p, s in pairs), "; ".join(f"{g}: {s}" for g, p, s in pairs))


def done_rows(result):
    places = records.places()
    rows = []
    for family, editions in PLACE_FAMILIES.items():
        readers, checkers = aggregate_readers(result, family)
        for edition, pid in editions.items():
            p = places[pid]
            text = space_prose(READINGS[pid] + " Exact unit, family and edition application counts are in NOTATION_APPLIED.tsv; G081/case.md and notation_application_result.json bind the actual views, counterpart map and applied source result. Bounded readings only.")
            rows.append({
                "id": pid, "volume": "VIII", "scan page": p["scan page"],
                "file (under repo/)": p["file (under repo/)"].removeprefix("repo/"), "line": p["line"],
                "what the scan shows": text, "outcome": "notation applied",
                "translations": "carried into English and German", "read by": readers, "checked by": checkers,
            })
    return rows


def case_text(result, result_hash, nrows):
    evidence = result["evidence_bindings"]
    lines = [
        "# G081 — Volume VIII: prime atoms and mixed raised contours",
        "",
        "## What was settled",
        "",
        "The eighteen notation census places are settled against actual bounded native readings, then applied to the original, English and German sources. The application was performed by vi_english; this case and the required settlement records were assembled by vi_german from the named readers' evidence. No worker is credited with reading the entire volume or every ordinary prime occurrence.",
        "",
        "| Reading group | Source scopes | Primary reader | Independent reader | Individually classified zero-coded positions |",
        "|---|---|---|---|---|",
        "| A | Parts01–05 | root for raised signs; restore for prime supplement | vi_german | 58 zeros; one A0148 doubt |",
        "| B | Parts06–08 | vi_german | restore | 114 zeros; 11 rings; one A0147 doubt |",
        "| C | Part09 | restore | vi_english | 89 zeros; 9 rings |",
        "| D | Parts10–11 | vi_english | root | 38 zeros |",
        "",
        "There are200 true source units in the map,150 containing candidates;108 prime-bearing units have actual local form witnesses. Every one of321 zero-coded positions was classified individually. All rare triple/quadruple and unusual combined or displaced prime targets have separately pinned actual readings. Ordinary single/double-prime applications use the actual witnesses in their own article, letter, manuscript note or editorial unit; the application count is not an all-occurrence view count.",
        "",
        "## Raised zero, ring and unresolved shape",
        "",
        "| Initial source pool, per edition | Certain digit zeros | Certain rings | Explicit doubts | Source occurrences changed |",
        "|---|---:|---:|---:|---:|",
        r"| `^0` | 199 | 9 | 0 | 208 |",
        r"| `^{0}` | 100 | 11 | 2 | 13, including the two explicit doubt marks |",
        "| Total | 299 | 20 | 2 | 221 |",
        "",
        r"A degree-like role does not identify a glyph. Native229–230 and233 mix vertical body zeros with round drawing rings; native196's book-format mark is actually round and is not called a letter merely because it denotes format. Native320 contributes nine independently read rings. Matched photographs clarify specific small or filled contours on73,170–171,215,230 and232. Their physical-copy independence is unestablished.",
        "",
        r"Native267's lower Fig.8 mark intersects a ray in both witnesses. A0147 therefore keeps the shown zero with a ring alternative: `90^{\SourceUncertain{0}{\circ}}`. Native143's tilted oval remains compatible with a zero, ring or raised italic letter in both witnesses; A0148 keeps `2^{\SourceUncertain{0}{\circ,o}}`. Neither position contributes a certain N001, N002 or N003 assertion. Their primary receipts preserve the earlier unapplied proposal state; the completed application is bound below, and root owns their required doubt/settlement rows.",
        "",
        "## Primes, hidden material and placement",
        "",
        "| Initially raw prime run, per edition | Physical source runs | Application |",
        "|---|---:|---|",
        r"| Single | 2549 | One `\prime` atom; includes one nonprinting phantom |",
        r"| Double | 946 | Two `\prime` atoms |",
        r"| Triple | 135 | Three `\prime` atoms |",
        r"| Quadruple | 6 | Four `\prime` atoms; N006 preserves longer exact counts |",
        "",
        r"These3636 raw runs contain4870 apostrophe characters, replaced by4870 explicit prime atoms in each edition. Ten pre-existing explicit runs contain19 further prime atoms: seven runs remain byte-unchanged, while the three A0145 placements move the same two-prime groups above their decimal commas. The result has4889 explicit prime atoms including one hidden layout atom. The phantom at native115 is separate from all printed-glyph counts: its third \(G\) is visibly unprimed.",
        "",
        r"The native74 prime remains before \(f\) on an empty base. Native152's two strokes remain before the baseline decimal comma. Native77/82 retain the shared raised prime-and-\(\lambda\) arrangement. Fifty-seven prime-plus-power contexts preserve the order and vertical level of the prime run and following numeral; the current-engine node proof binds the actual forms. Native105's single prime touches the \(f\) terminal, established by comparison with same-page unprimed forms. Native121's drawing primes remain distinct from indices and rays.",
        "",
        r"A0145 separately restores the three actual double-prime groups over the decimal comma on native409/411 using `\overset{\prime\prime}{,}`. A0146's photographic lower \(\eta\)-prime on native455 corroborates the retained prime; it does not add a new notation occurrence. Root owns these added-place decisions. Their observations are not inferred from source encodings.",
        "",
        "## Applied source and required records",
        "",
        f"[notation_application_result.json](notation_application_result.json), SHA-256 `{result_hash}`, records the completed application and read-back,3967 matched physical source positions per edition, zero counterpart mismatches,227 changed files per edition, and1494 required CHANGES rows per edition. Its exact source-byte forward/inverse and required-ledger replay checks passed; no bytes outside the selected regions changed. The required CHANGES ledgers retain exact fragments, and CHANGED_FILES retains file identities; this case does not duplicate that machinery.",
        "",
        f"`NOTATION_APPLIED.tsv` contains{nrows} VIII rows, split by true source unit, family, edition and selected form. Already-standard explicit runs and braced zeros carry zero change counts. The nonprinting phantom has its own row. Six aggregation entries for A0147/A0148 (two places across three editions) are excluded from certain notation rows and remain in the explicit doubt records. Each edition-specific census place receives its own DONE row with a concrete native observation and the actual group reader pairs.",
        "",
        "## Evidence and how to use this case",
        "",
        "The group records retain exact source and image hashes, crop boxes and native/nearest-neighbor scale. All retained close-ups are at most1800 pixels wide; full-leaf locators remain in scratch. The blank native233 preparation crop receives no glyph credit. No PAGE_RECORD whole-page credit is added.",
        "",
        "| Evidence | Record | SHA-256 |",
        "|---|---|---|",
    ]
    for key in ["A_zero_primary", "A_prime_primary", "A_second", "B_primary", "B_second", "C_primary", "C_second", "D_primary", "D_second", "node_proof"]:
        b = evidence[key]
        rel = Path(b["path"]).relative_to(Path("out/knowledge/CHEATSHEET/cases/G081"))
        lines.append(f"| {key} | [{rel}]({rel}) | `{b['sha256']}` |")
    lines += ["", "For another place, compare the actual neighboring contours before selecting the standard row. Keep unit boundaries, prime counts, displaced positions and invisible layout arguments separate. A photograph may resolve a filled contour, but a neighboring clear sign cannot settle a different mark crossed by a ray. Record residual type doubt explicitly instead of converting it by function.", ""]
    return space_prose("\n".join(lines))


def main(commit=False):
    result = json.loads(RESULT.read_text())
    assert result["status"] == "applied and read back; exact required ledgers verified"
    assert result["source_edits_performed"] == 681 and not result["evidence_pending"]
    assert result["counterpart_proof"]["mismatches"] == 0
    assert result["source_changes_outside_selected_regions"] == 0
    expected = {"p1":2549,"p2":946,"p3":135,"p4":6,"zero":208,"zero-retained":113,"explicit-prime-run-1":3,"explicit-prime-run-2":5,"explicit-prime-run-3":2}
    for edition, data in result["per_edition"].items():
        assert data["initial_families"] == expected
        assert (data["certain_raised_digit_zeros_after"],data["certain_rings_after"],data["explicit_glyph_doubts"]) == (299,20,2)
        assert data["applied_source_bytes_match_validated_plan"]
        assert result["required_change_ledgers"][edition]["rows_appended"] == 1494
    for binding in result["evidence_bindings"].values():
        assert sha(ROOT/binding["path"]) == binding["sha256"], binding["path"]
    rows, done = notation_rows(result), done_rows(result)
    assert len(rows)==813 and len(done)==18
    assert len({r["what the scan shows"] for r in done})==18
    assert not any(r["the row of NOTATION.tsv"]=="N003" for r in rows)
    assert all(r["read by"]!=r["checked by"] for r in done)
    if not commit:
        print(json.dumps({"notation_rows":len(rows),"done_rows":len(done),"per_edition_rows":dict(collections.Counter(r["edition"] for r in rows)),"source_writes":0}))
        return
    assert not any(r["volume"]=="VIII" for r in records.read_tsv("NOTATION_APPLIED.tsv"))
    existing={r["id"] for r in records.read_tsv("PLACES_DONE.tsv")}
    assert not existing & {r["id"] for r in done}
    assert not any(r["case"]=="G081" for r in records.read_tsv("knowledge/CHEATSHEET/CASES.tsv"))
    assert not (CASE/"case.md").exists()
    result_hash=sha(RESULT)
    (CASE/"case.md").write_text(case_text(result,result_hash,len(rows)))
    records.append_tsv("NOTATION_APPLIED.tsv",rows)
    records.append_tsv("PLACES_DONE.tsv",done)
    records.append_tsv("knowledge/CHEATSHEET/CASES.tsv",{
        "case":"G081","volume":"VIII","scan page":"actual group/unit witness pages 17–462; individual raised-sign map 49–450",
        "printed page":"exact local mappings retained in group evidence",
        "kind":"section-specific prime atoms; individually mixed zero/ring contours; displaced primes; two explicit type doubts",
        "files":"cases/G081/case.md; cases/G081/notation_application_result.json; group_A–D native and independent reading records; native/NN close-ups",
        "decision":"18 notation census places applied in all three editions: 299 certain zeros, 20 certain rings and 2 separate doubts; exact prime counts and placement retained, existing explicit runs and one phantom distinguished.",
        "checked by":"A:vi_german; B:restore; C:vi_english; D:root; every true unit has a different second reader",
        "written by":WHO,
    })
    records.append_markdown("knowledge/CHEATSHEET/INDEX.md", "\n- [G081 — Volume VIII prime atoms and mixed raised contours](cases/G081/case.md): eighteen notation census places; 321 individually classified zero-coded positions per edition partitioned into 299 zeros, 20 rings and two explicit doubts; 108 local prime-bearing units, exact rare/combined/displaced prime readings, and applied all-three source counts. Primary and independent readers are named by group; no whole-page credit.\n")
    records.append_markdown("OPEN_DECISIONS.md", "\n## C4 VIII notation: volume-wide census rows aggregate distinct reader pairs\n\nThe 18 notation places are volume/edition/family census rows, while the actual readings and application are split into true articles, letters, manuscript notes and editorial units. Their DONE reader fields therefore list the responsible pair by group: A raised signs root/vi_german, A primes restore/vi_german, B vi_german/restore, C restore/vi_english, D vi_english/root. Every individual unit has a different independent worker even though workers rotate between units. The aggregation does not claim that one worker read all scopes or that every ordinary single/double prime was individually opened. The exact per-unit witness pages and application counts are in NOTATION_APPLIED and G081's final result. All 321 zero-coded positions were individually classified: 299 certain zeros, 20 certain rings and A0147/A0148 as explicit doubts, excluded from certain N001/N002/N003 claims. Existing explicit runs and the native115 nonprinting phantom remain separate; zero-change notation verification creates no no-op CHANGES row.\n")
    records.event("C4-VIII-NOTATION-SETTLEMENT-vi_german","vi_german",f"Recorded 813 true-unit/family/edition NOTATION_APPLIED rows and 18 distinct notation census DONE rows after actual source application. Named primary/independent pairs are aggregated by group; no single-worker whole-volume claim. A0147/A0148 excluded from certain glyph assertions; already explicit runs and the phantom separated. G081/case.md SHA256 {sha(CASE/'case.md')}; applied result SHA256 {result_hash}. No source or CHANGES writes by this settlement program.","used and rechecked in this run")
    print(json.dumps({"notation_rows_appended":len(rows),"done_rows_appended":len(done),"case_sha256":sha(CASE/'case.md'),"application_result_sha256":result_hash,"source_writes":0}))


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--commit",action="store_true")
    main(parser.parse_args().commit)
