"""One witnessed continuous boundary, after two native readings."""
import hashlib
import json
import os

from c3_records import OUT, active_path, append_tsv, event, read_tsv

CASE = OUT / "knowledge/CHEATSHEET/cases/G023"
PREFIXES = {
    "original": "original-language/volume-III",
    "english": "translations/volume_III/english",
    "german": "translations/volume_III/german",
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    receipt_path = CASE / "strip486_edit_receipt.json"
    assert not receipt_path.exists()
    plans = []
    for edition, prefix in PREFIXES.items():
        relative = prefix + "/diagrams/native486_strip.tex"
        source = active_path(relative)
        before = source.read_bytes()
        newline = b"\r\n" if b"\r\n" in before else b"\n"
        old = (rb"\draw[line width=2.5bp] (86,221) -- (184,221);" + newline
               + rb"\draw[line width=2.5bp] (251,221) -- (728,221);")
        new = rb"\draw[line width=2.5bp] (86,221) -- (728,221);"
        assert before.count(old) == 1
        at = before.index(old)
        after = before[:at] + new + before[at + len(old):]
        assert after.count(new) == 1
        assert after.replace(new, old, 1) == before
        plans.append({
            "edition": edition, "file": relative,
            "source path": str(source), "before SHA-256": sha(before),
            "after SHA-256": sha(after), "byte offset": at,
            "line": before[:at].count(b"\n") + 1,
            "old": old.decode(), "new": new.decode(),
            "inverse byte reconstruction": True, "_after": after,
        })
    for p in plans:
        destination = OUT / "repo" / p["file"]
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(".iii_figures_tmp")
        temporary.write_bytes(p.pop("_after"))
        os.replace(temporary, destination)
        assert sha(destination.read_bytes()) == p["after SHA-256"]
        ledger = {"original": "CHANGES_ORIGINAL.tsv", "english": "CHANGES_EN.tsv", "german": "CHANGES_DE.tsv"}[p["edition"]]
        assert not any(r.get("place") == "D0057" for r in read_tsv(ledger))
        reason = (
            "The native486 strip lower boundary crosses the alleged gap continuously; "
            "G023/III486_lower_boundary_native4x.png shows uninterrupted black connection "
            "at native x1216–1283, y2441. The matched grey crop has the same continuous boundary. "
            "Both iii_figures and root actually opened these crops before this patch. "
            "The exact replacement joins the collinear endpoints; all labels and curved bracket paths retain their bytes."
        )
        append_tsv(ledger, {
            "volume": "III", "scan page": "486", "file": p["file"], "line": str(p["line"]),
            "before": p["old"], "after": p["new"],
            "kind": "source contour correction" if p["edition"] == "original" else "source-reading counterpart",
            ("what the scan shows" if p["edition"] == "original" else "why"): reason,
            "place": "D0057",
        })
    existing = {r["path"] for r in read_tsv("CHANGED_FILES.tsv")}
    append_tsv("CHANGED_FILES.tsv", [
        {"path": p["file"], "new or changed": "changed", "why": "D0057: native486 continuous lower strip boundary, exact three-edition byte transaction in G023."}
        for p in plans if p["file"] not in existing
    ])
    receipt_path.write_text(json.dumps({
        "place": "D0057", "worker": "iii_figures", "native scan": 486,
        "root second native reading": "Completed before the transaction; active-counterpart check pending.",
        "physical patches per edition": 1, "files": plans,
    }, ensure_ascii=False, indent=2) + "\n")
    event("C3-III486-BOUNDARY-TRANSACTION", "iii_figures",
          "Applied the individually read native486 continuous lower-boundary counterpart in original, English and German after root's independent principal/grey reading. Three files, one exact two-line-to-one-line patch each; inverse byte reconstruction succeeds for all three. G023/strip486_edit_receipt.json preserves the exact fragments, coordinates and hashes.",
          kind="computation or formal certificate")
    print({"files": len(plans), "physical patches": len(plans)})


if __name__ == "__main__":
    main()
