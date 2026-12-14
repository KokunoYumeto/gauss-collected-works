"""One exact fifteen-token-per-edition Article 40 beta correction.

This supplement does not replay the earlier Volume III transaction.  The native
and PDF readings were made before this code was written.  Default invocation
saves the current-byte plan; --apply verifies that plan and mutates three files.
"""
import argparse
import hashlib
import json
import re

from c3_records import OUT, active_path, append_markdown, append_tsv, event, read_tsv, update_row
from c3_iii_notation import inventory
from tex_math_spans import scan


D = OUT / "knowledge/CHEATSHEET/cases/G025"
PLAN = D / "beta333_article40_plan.json"
RECEIPT = D / "beta333_article40_receipt.json"
PLACE = "P0758"
FILES = {
    "original": "original-language/volume-III/sections/nachlass_interpolation_332_341.tex",
    "english": "translations/volume_III/english/sections/interpolation39_40_331_334.tex",
    "german": "translations/volume_III/german/sections/interpolation39_40_331_334.tex",
}
LEDGERS = {"original": "CHANGES_ORIGINAL.tsv", "english": "CHANGES_EN.tsv", "german": "CHANGES_DE.tsv"}
NATIVES = [
    "reviews/III/original/detail_iii_figures_s0333_prime_context_left.png",
    "reviews/III/original/detail_iii_figures_s0333_prime_context_right.png",
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def physical_counts(edition, overrides=None):
    files, _, notes = inventory(edition, overrides)
    uses = []
    declarations = []
    for relative, text in files.items():
        excluded = [m.span() for m in re.finditer(r"\\newcommand\{\\varbeta\}", text)]
        for token in re.finditer(r"\\varbeta(?![A-Za-z@])", text):
            record = {"file": relative, "character start": token.start(), "line": text[:token.start()].count("\n") + 1}
            if any(a <= token.start() < b for a, b in excluded):
                declarations.append(record)
            else:
                uses.append(record)
    deferred = [{"note": n["note"], "file": n["file"], "count": len(re.findall(r"\\varbeta(?![A-Za-z@])", n["body"]))}
                for n in notes if re.search(r"\\varbeta(?![A-Za-z@])", n["body"])]
    return {"uses": len(uses), "declarations excluded": declarations, "deferred note uses": deferred,
            "occurrences": uses, "physical input files": len(files)}


def prepare():
    prepared = []
    source_span = None
    for edition, relative in FILES.items():
        before_bytes = active_path(relative).read_bytes()
        text = before_bytes.decode("utf-8")
        start = text.index(r"\SourceLeaf{333}")
        marker = re.search(r"\\SourceLeaf\{\d+\}", text[start+1:])
        stop = start + 1 + marker.start() if marker else len(text)
        spans, problems = scan(text[start:stop])
        assert not problems
        matches = [s for s in spans if r"\delta^{\prime}=\beta^{\prime}" in s.group()]
        assert len(matches) == 1, (edition, len(matches))
        span = matches[0]
        old = span.group()
        assert len(re.findall(r"\\beta(?![A-Za-z@])", old)) == 15
        rows = [line for line in old.splitlines() if line.startswith(r"&\delta")]
        assert len(rows) == 3
        for j, row in enumerate(rows, 1):
            assert row.startswith(r"&\delta^{" + r"\prime"*j + r"}=\beta^{" + r"\prime"*j + "}")
            assert len(re.findall(r"\\beta(?![A-Za-z@])", row)) == 5
            for exponent in [r"\mu-"+str(j), r"\mu+"+str(j), r"2\mu-"+str(j), r"2\mu+"+str(j)]:
                assert r"\beta^{" + exponent + "}" in row
        if edition == "original":
            source_span = old
        else:
            expected = source_span.replace(r"\text{etc.}", r"\text{usw.}") if edition == "german" else source_span
            assert old == expected, "Exact counterpart span differs beyond the documented language word."
        new = re.sub(r"\\beta(?![A-Za-z@])", lambda _: r"\varbeta", old)
        assert new.replace(r"\varbeta", r"\beta") == old
        a, b = start + span.start(), start + span.end()
        after = text[:a] + new + text[b:]
        assert after[:a] + old + after[a+len(new):] == text
        assert old.count(r"\prime") == new.count(r"\prime") == 12
        assert text.count("\r\n") == after.count("\r\n")
        assert re.findall(r"\\SourceLeaf\{\d+\}", text) == re.findall(r"\\SourceLeaf\{\d+\}", after)
        before_count = physical_counts(edition)
        after_count = physical_counts(edition, {relative: after})
        assert before_count["uses"] == 60 and after_count["uses"] == 75
        assert len(before_count["declarations excluded"]) == len(after_count["declarations excluded"]) == 1
        assert sum(r["count"] for r in after_count["deferred note uses"]) == 6
        tokens = [{"relative character start": m.start(), "before": m.group(), "after": r"\varbeta"}
                  for m in re.finditer(r"\\beta(?![A-Za-z@])", old)]
        prepared.append({"edition": edition, "file": relative, "line": text[:a].count("\n") + 1,
                         "character start": a, "character end before": b, "before": old, "after": new,
                         "before file SHA-256": sha(before_bytes), "after file SHA-256": sha(after.encode("utf-8")),
                         "raw CRLF before": text.count("\r\n"), "raw CRLF after": after.count("\r\n"),
                         "prime atoms retained in selected span": 12, "exact token map": tokens,
                         "exact inverse restores entire preimage": True,
                         "physical graph before": before_count, "physical graph after": after_count,
                         "counterpart language map": [] if edition != "german" else [{"original text": r"\text{etc.}", "existing target text": r"\text{usw.}", "occurrences": 3}],
                         "before file text": text, "after file text": after})
    return prepared


def serialise(plans):
    return [{k:v for k,v in p.items() if k not in {"before file text", "after file text"}} for p in plans]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    plans = prepare()
    native = [{"image": p, "SHA-256": sha((OUT/p).read_bytes()), "primary reader": "iii_figures", "independent native reader": "root"} for p in NATIVES]
    data = {"status": "prepared exact supplement", "place": PLACE, "source leaf": 333,
            "glyphs per edition": 15, "exact mathematical spans per edition": 1, "display rows per edition": 3,
            "native images actually opened by both readers": native, "files": serialise(plans),
            "scope": "Only the fifteen beta control sequences in the three Article 40 coefficient rows. Each maps to the already defined varbeta mathord. Every other byte is preserved.",
            "resolved suspicion": r"The first exponent in the later \(\delta^m\) formula is \(m\) in both native and PDF. Tight actual detail views resolved the initial misreading; no exponent is changed.",
            "prior PDF reading receipt": "reviews/III/original/original_iii_figures_notation_review.json"}
    if not args.apply:
        assert not RECEIPT.exists()
        PLAN.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        print({"status": data["status"], "glyphs per edition": 15, "files": 3})
        return
    assert not RECEIPT.exists(), "This exact supplement was already applied."
    assert json.loads(PLAN.read_text()) == data, "The current preimages differ from the prepared supplement."
    for p in plans:
        assert active_path(p["file"]).read_bytes().decode("utf-8") == p["before file text"]
    for p in plans:
        target = OUT / "repo" / p["file"]
        assert target.exists(), "The already active overlay file is expected here."
        target.write_bytes(p["after file text"].encode("utf-8"))
        assert sha(target.read_bytes()) == p["after file SHA-256"]
    for p in plans:
        edition = p["edition"]
        evidence = (r"Native III333 Article 40 has fifteen looped beta signs, five in each of the three rows: the one-/two-/three-prime coefficient and powers \(\mu-j,\mu+j,2\mu-j,2\mu+j\) in the displayed rows \(j=1,2,3\). "
                    "Actually read by iii_figures and independently by root in the two exact native crops recorded with hashes in G025/beta333_article40_receipt.json. "
                    "Only the fifteen beta control sequences map to the existing varbeta mathord; twelve prime atoms, all exponents, operators, delimiters, language words and raw line endings are byte-fixed. "
                    "The earlier first-exponent suspicion was resolved by actual tight crops and causes no edit.")
        append_tsv(LEDGERS[edition], {"volume": "III", "scan page": "333", "file": p["file"], "line": str(p["line"]),
                   "before": p["before"], "after": p["after"], "kind": "local printed beta glyph correction encountered in final prime/PDF comparison",
                   "what the scan shows" if edition == "original" else "why": evidence, "place": PLACE})
        append_tsv("NOTATION_APPLIED.tsv", {"volume": "III", "edition": edition,
                   "section": "Interpolation, Article 40, three displayed coefficient rows",
                   "printed sign": r"fifteen looped beta signs \(\varbeta\)", "the scan pages looked at": "333",
                   "the LaTeX form": r"\varbeta", "the row of NOTATION.tsv": "N102", "occurrences changed": "15", "place ids": PLACE})
    n102 = next(r for r in read_tsv("standards/NOTATION.tsv") if r["id"] == "N102")
    example = n102["print-verified example"]
    basis = n102["basis"]
    assert "Volume III:54 bounded signs" in example
    assert "physical input graph contains60 varbeta uses per edition" in basis
    example = example.replace("Volume III:54 bounded signs", "Volume III:69 bounded signs")
    example += " Fifteen additional looped signs in the three Article40 rows on III333 were actually read by iii_figures and root during the required prime/PDF comparison; G025/beta333_article40_receipt.json records the exact supplement and native hashes."
    basis = basis.replace("physical input graph contains60 varbeta uses per edition", "physical input graph contains75 varbeta uses per edition")
    basis += " The current III count includes the fifteen Article40 positions on333; the exact physical input graph was recounted after the supplement, and its six deferred-note uses and one excluded macro declaration are recorded separately."
    update_row("standards/NOTATION.tsv", "id", "N102", {"print-verified example": example, "basis": basis})
    place = next(r for r in read_tsv("PLACES_DONE.tsv") if r["id"] == PLACE)
    extra = (r" The final PDF/prime comparison on III333 additionally exposed fifteen looped beta signs in the three Article40 rows; iii_figures and root actually read all fifteen. "
             "G025/beta333_article40_receipt.json records the exact three-edition supplement, retaining every prime, exponent and operator. Independent current-fragment verification of this supplement is pending.")
    update_row("PLACES_DONE.tsv", "id", PLACE, {"what the scan shows": place["what the scan shows"] + extra, "checked by": ""})
    data["status"] = "applied; root native second reading complete; independent current-fragment verification and rebuilt-PDF comparison pending"
    RECEIPT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    append_markdown("knowledge/CHEATSHEET/cases/G025/case.md", "\n## Article 40 supplement from the final PDF comparison\n\n"
        r"The required prime comparison on native III333 exposed fifteen looped beta signs in the three displayed coefficient rows. There are five in each row: the primed coefficient and the powers \(\mu-j,\mu+j,2\mu-j,2\mu+j\) for the three displayed values \(j=1,2,3\). "
        "Both iii_figures and root actually opened the two native context crops; their exact hashes are in [beta333_article40_receipt.json](beta333_article40_receipt.json). "
        "The existing original PDF showed conventional beta at all fifteen positions. The supplement changes only those fifteen control sequences in each edition, preserving the twelve explicit prime atoms in the selected span and every remaining byte. "
        "The physical III graph now contains 75 uses per edition, including six deferred-note uses; each edition's single macro declaration is excluded. Historical numerical columns in N102 remain intact.\n\n"
        r"An earlier suspicion about the first exponent in the later \(\delta^m\) expression was withdrawn after opening tight native/PDF details: both show \(m\) alone, followed by \(3m\) on the second term. No exponent was changed. "
        "The pre-repair five-leaf PDF reading receipt remains in reviews/III/original/original_iii_figures_notation_review.json. Root's independent current-fragment check and rebuilt-PDF comparisons follow this exact transaction.\n")
    event("C3-III333-ARTICLE40-BETA-SUPPLEMENT", "iii_figures",
          "Applied fifteen twice-read native beta glyph mappings in one three-row mathematical span per edition under P0758: three files, three exact ledger fragments, forty-five token replacements. Primary native reader iii_figures; independent native reader root; both actual native image hashes are in G025/beta333_article40_receipt.json. Whole-file inverse reconstruction, twelve unchanged prime atoms per span, unchanged line endings and source markers, and exact original/target correspondence were checked. N102 current III physical uses are now75 per edition, including six deferred-note uses and excluding one macro declaration. P0758 checker temporarily cleared only for the pending independent current-fragment check of this supplement; prior root checks remain in append-only events. No exponent correction.",
          kind="targeted proof check")
    print({"status": "applied", "files": 3, "tokens per edition": 15, "current physical uses per edition": 75, "place checker": "pending root current-fragment check"})


if __name__ == "__main__":
    main()
