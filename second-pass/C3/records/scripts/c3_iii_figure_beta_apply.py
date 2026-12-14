"""Six native492 glyph positions; exact byte patches after two actual readings."""
import hashlib
import json
import os
from pathlib import Path

from c3_records import OUT, active_path, append_tsv, event, read_tsv

CASE = OUT / "knowledge/CHEATSHEET/cases/G023"
PRODUCTS = [
    (rb"\varepsilon\alpha\beta", "lower-right three-letter product"),
    (rb"\alpha\beta", "lower-right two-letter product"),
    (rb"\alpha\beta\gamma", "bottom three-letter product"),
    (rb"\beta\gamma", "lower-left two-letter product"),
    (rb"\beta\gamma\delta", "left-lower three-letter product"),
]
PREFIXES = {
    "original": "original-language/volume-III",
    "english": "translations/volume_III/english",
    "german": "translations/volume_III/german",
}
MACRO = (
    rb"\newfontfamily\GaussBetaFont{Noto Serif Italic}" + b"\r\n"
    + rb'\newcommand{\varbeta}{\mathord{\text{\GaussBetaFont\symbol{"03D0}}}}'
)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def plan(relative, replacements, edition, glyph_count):
    source = active_path(relative)
    before = source.read_bytes()
    edits = []
    for old, new, position, kind in replacements:
        assert before.count(old) == 1, (relative, old, before.count(old))
        at = before.index(old)
        edits.append({
            "byte offset": at, "old": old.decode(), "new": new.decode(),
            "line": before[:at].count(b"\n") + 1,
            "position": position, "kind": kind,
        })
    after = before
    for edit in sorted(edits, key=lambda x: x["byte offset"], reverse=True):
        at, old, new = edit["byte offset"], edit["old"].encode(), edit["new"].encode()
        assert after[at:at + len(old)] == old
        after = after[:at] + new + after[at + len(old):]
    restored = after
    for edit in edits:
        old, new = edit["old"].encode(), edit["new"].encode()
        assert restored.count(new) == 1
        restored = restored.replace(new, old, 1)
    assert restored == before
    assert after.count(b"\r\n") - before.count(b"\r\n") == (2 if relative.endswith("common.tex") else 0)
    assert after.count(b"\n") - after.count(b"\r\n") == before.count(b"\n") - before.count(b"\r\n")
    return {
        "edition": edition, "file": relative, "source path": str(source),
        "before SHA-256": sha(before), "after SHA-256": sha(after),
        "before CRLF": before.count(b"\r\n"),
        "before bare LF": before.count(b"\n") - before.count(b"\r\n"),
        "after CRLF": after.count(b"\r\n"),
        "after bare LF": after.count(b"\n") - after.count(b"\r\n"),
        "glyph positions changed": glyph_count,
        "inverse byte reconstruction": True, "edits": edits,
        "_after": after,
    }


def main():
    assert not (CASE / "beta_edit_receipt.json").exists()
    plans = []
    for edition, prefix in PREFIXES.items():
        replacements = []
        for product, label in PRODUCTS:
            old = rb"\ensuremath{" + product + b"}"
            replacements.append((old, old.replace(rb"\beta", rb"\varbeta"), label, "source glyph correction"))
        diagram = prefix + "/diagrams/native492_pentagon.tex"
        assert active_path(diagram).read_bytes().count(rb"\beta") == 5
        plans.append(plan(diagram, replacements, edition, 5))
        section = ("/sections/pentagramma_bemerkungen_492_501.tex" if edition == "original"
                   else "/sections/PENTAGRAMMA491_493_ARTICLE2.tex")
        plans.append(plan(prefix + section, [
            (rb"\cos B=\beta", rb"\cos B=\varbeta", "cosine line beneath the pentagon", "source glyph correction")
        ], edition, 1))
        common = prefix + "/common.tex"
        assert rb"\GaussBetaFont" not in active_path(common).read_bytes()
        anchor = rb"\usepackage{fontspec}"
        plans.append(plan(common, [
            (anchor, anchor + b"\r\n" + MACRO, "one glyph definition for the six witnessed positions", "source glyph definition")
        ], edition, 0))
    for edition in PREFIXES:
        assert sum(p["glyph positions changed"] for p in plans if p["edition"] == edition) == 6
    change_lists = {"CHANGES_ORIGINAL.tsv": [], "CHANGES_EN.tsv": [], "CHANGES_DE.tsv": []}
    for p in plans:
        destination = OUT / "repo" / p["file"]
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(".iii_figures_tmp")
        temporary.write_bytes(p["_after"])
        os.replace(temporary, destination)
        assert sha(destination.read_bytes()) == p["after SHA-256"]
        ledger = {"original": "CHANGES_ORIGINAL.tsv", "english": "CHANGES_EN.tsv", "german": "CHANGES_DE.tsv"}[p["edition"]]
        reason_column = "what the scan shows" if p["edition"] == "original" else "why"
        for e in p["edits"]:
            reason = (
                "Native scan 492 " + e["position"] + ": the beta has a curled head and closed lower bowl. "
                "G023/III492_pentagon_native.png and III492_cosines_native.png were personally opened; root independently confirmed all six positions. "
                "Only this glyph command changes at the same variable position."
                if e["kind"] == "source glyph correction" else
                r"Adds the already established mapping \(\varbeta\) to Noto Serif Italic U+03D0 inside an ordinary math atom. The exact two-line definition supports the six native492 glyph readings; all inherited bytes, including the CRLF/bare-LF mixture, reconstruct exactly."
            )
            change_lists[ledger].append({
                "volume": "III", "scan page": "492", "file": p["file"], "line": str(e["line"]),
                "before": e["old"], "after": e["new"],
                "kind": e["kind"] if p["edition"] == "original" else
                        ("source-reading counterpart" if e["kind"] == "source glyph correction" else "source glyph definition"),
                reason_column: reason, "place": "D0058",
            })
        del p["_after"]
    for ledger, rows in change_lists.items():
        assert len(rows) == 7
        assert not any(x.get("place") == "D0058" for x in read_tsv(ledger))
        append_tsv(ledger, rows)
    existing = {x["path"] for x in read_tsv("CHANGED_FILES.tsv")}
    append_tsv("CHANGED_FILES.tsv", [
        {"path": p["file"], "new or changed": "changed",
         "why": "D0058: six native492 looped-beta glyph positions and their one shared definition; exact inverse-byte receipt G023."}
        for p in plans if p["file"] not in existing
    ])
    receipt = {
        "place": "D0058", "worker": "iii_figures", "native scan": 492,
        "root second native reading": "Completed before this byte transaction; active-counterpart check remains for root.",
        "glyphs per edition": 6, "ledger rows per edition": 7,
        "files": plans,
    }
    (CASE / "beta_edit_receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    event("C3-III492-BETA-TRANSACTION", "iii_figures",
          "Applied six separately witnessed beta glyph mappings in each of original, English and German after root's independent native reading: five product labels and the adjacent cosine identity. Added the exact established glyph definition once per III common.tex. Nine files; seven physical change rows per edition; all inherited bytes reconstruct exactly, including mixed CRLF/bare-LF common files. G023/beta_edit_receipt.json records every byte offset and hash. D0058's full figure disposition and root counterpart checker remain pending.",
          kind="computation or formal certificate")
    print({"files": len(plans), "glyph positions": 18, "change rows": 21})


if __name__ == "__main__":
    main()
