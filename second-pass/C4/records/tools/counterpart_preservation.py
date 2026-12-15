"""Verify the two VI contents corrections whose translations were already right.

This continues C3's prepared certificate. C4 checks its exact source/target
bytes and retained reading evidence; it does not confer a new scan reading.
Reproducible crop PNGs were intentionally omitted from checkpoint 10. Their
identities and actual-reader records remain in the hash-checked manifests.
"""
import csv
import hashlib
import json
from pathlib import Path


REVIEWER = "GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker restore"
KNOWN = {"P0173": (666, "contents666.tex", "P0187"),
         "P0174": (667, "contents667_668.tex", "P0188")}
EVIDENCE = {
    "contents_flag_receipt.json": "cc952f5fd6aa5fd916ced99cdc7488603d6c5f19d5bf2689051482af61849cf3",
    "contents_crop_manifest.json": "95799fbe39a97493ef44f2dc06c3e1b065c4971f3c156ca164178a4f666abdf5",
    "contents_trace_crop_manifest.json": "658123c8ddd1f2cb3545bdb37d41f0895f8ce7e0fa3bd48cd35314f6e1023b15",
}


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def active(root, out, relative):
    relative = relative.removeprefix("repo/")
    require(".." not in Path(relative).parts and not Path(relative).is_absolute(), "invalid source path")
    path = out / "repo" / relative
    return path if path.exists() else root / "repo" / relative


def validate(root, out, pid, done):
    """Return (accepted, explanation); unlisted or incomplete cases fail."""
    root, out = Path(root), Path(out)
    try:
        require(pid in KNOWN, "no checked preservation record for this place")
        scan, filename, counterpart_id = KNOWN[pid]
        cert = json.loads((out / "COUNTERPARTS_PRESERVED.json").read_text(encoding="utf-8"))
        require(cert["schema"] == "C3 preserved counterparts 1", "unknown preservation schema")
        items = [item for item in cert["places"] if item["id"] == pid]
        require(len(items) == 1, "preservation record must be unique")
        item = items[0]
        require(item["volume"] == done["volume"] == "VI" and item["scan page"] == scan,
                "preservation volume or scan differs")
        require(done["outcome"] == "corrected" and done["translations"] == "nothing changed",
                "preservation outcome differs")
        require(item["native reader"] == done["read by"] == "vi_pages" and
                item["independent native reader"] == done["checked by"] == "root",
                "distinct inherited native readers are required")
        require(item["checker exception reviewed by"] == REVIEWER, "accounting reconciliation is not recorded")
        actual = [row for row in rows(out / "CHANGES_ORIGINAL.tsv") if row.get("place") == pid]
        require(actual == [mapping["original ledger row"] for mapping in item["mappings"]] and len(actual) == 2,
                "record must cover both original ledger changes exactly")
        for name in ("CHANGES_EN.tsv", "CHANGES_DE.tsv"):
            require(not any(row.get("place") == pid for row in rows(out / name)),
                    "target edits conflict with preservation")
        source = item["original file"]
        require(source["file"] == "original-language/volume-VI/edition-20261114/sections/" + filename,
                "unexpected original contents file")
        baseline = (root / "repo" / source["file"]).read_bytes()
        current = active(root, out, source["file"]).read_bytes()
        require(sha(baseline) == source["input SHA-256"] and sha(current) == source["current SHA-256"],
                "original file hash differs")
        forward = baseline
        for mapping in sorted(item["mappings"], key=lambda value: value["original input byte start"], reverse=True):
            row = mapping["original ledger row"]
            require(row["volume"] == "VI" and row["file"].removeprefix("repo/") == source["file"],
                    "original ledger location differs")
            old, new = row["before"].encode(), row["after"].encode()
            start = mapping["original input byte start"]
            require(old != new and forward[start:start + len(old)] == old, "original before-fragment differs")
            forward = forward[:start] + new + forward[start + len(old):]
            position = mapping["original current byte start"]
            atom = mapping["shared selected atom"].encode()
            require(current[position:position + len(new)] == new and atom in new,
                    "original corrected fragment differs")
            require(len(mapping["targets"]) == 2 and
                    {target["edition"] for target in mapping["targets"]} == {"english", "german"},
                    "both language counterparts are required")
            for target in mapping["targets"]:
                require(target["file"] == "translations/volume_VI/" + target["edition"] + "/sections/" + filename,
                        "unexpected target contents file")
                original_target = (root / "repo" / target["file"]).read_bytes()
                live_target = active(root, out, target["file"]).read_bytes()
                require(original_target == live_target, "target differs from supplied input")
                require(sha(live_target) == target["input and current SHA-256"], "target file hash differs")
                start, end = target["byte span"]
                fragment = target["fragment"].encode()
                require(live_target[start:end] == fragment and atom in fragment and
                        target["input byte span"] == target["byte span"], "target selected fragment differs")
                entry_start, entry_end = target["full entry byte span"]
                require(entry_start <= start < end <= entry_end and
                        live_target[entry_start:entry_end] == target["full entry"].encode(),
                        "target full-entry context differs")
        require(forward == current, "whole original file is not the exact recorded correction")
        evidence_data = {}
        require(len(item["evidence files"]) == len(EVIDENCE), "reading evidence is incomplete")
        for evidence in item["evidence files"]:
            name = Path(evidence["file"]).name
            require(name in EVIDENCE and evidence["file"] == "out/knowledge/CHEATSHEET/cases/G032/" + name and
                    evidence["SHA-256"] == EVIDENCE[name], "reading evidence identity differs")
            data = (out / "knowledge" / "CHEATSHEET" / "cases" / "G032" / name).read_bytes()
            require(sha(data) == EVIDENCE[name], "reading evidence file hash differs")
            evidence_data[name] = json.loads(data)
        require(set(evidence_data) == set(EVIDENCE), "reading evidence is incomplete")
        receipt = evidence_data["contents_flag_receipt.json"]
        require(receipt["worker"] == "vi_pages" and receipt["places"][pid][:3] == ["english", scan, "corrected"] and
                receipt["places"][counterpart_id][:3] == ["german", scan, "right as it stands"] and
                receipt["target mutations"] == 0 and receipt["independent reading"].startswith("Root opened"),
                "inherited primary and independent reading record differs")
        manifests = evidence_data["contents_crop_manifest.json"] + evidence_data["contents_trace_crop_manifest.json"]
        by_image = {entry["image"]: entry for entry in manifests}
        crops = item["native crop hashes"]
        require(len(crops) == 8 and len({crop["image"] for crop in crops}) == 8,
                "all six bands and two witness-detail identities are required")
        for crop in crops:
            entry = by_image[crop["image"]]
            require(entry.get("sha256", entry.get("SHA-256")) == crop["SHA-256"] and
                    entry["actually opened"] is True and entry["read by"] == item["native reader"] and
                    crop["actual primary reader"] == item["native reader"] and
                    crop["independent reader"].startswith(item["independent native reader"] + " "),
                    "crop identity or actual-reader record differs")
            path = root / crop["image"]
            if path.exists():
                require(sha(path.read_bytes()) == crop["SHA-256"], "available crop bytes differ from the reading record")
        return True, "Both originals' corrections match the independently read, byte-identical input/current English and German counterparts."
    except (KeyError, ValueError, OSError, StopIteration, TypeError, IndexError) as error:
        return False, str(error) or "preservation record validation failed"
