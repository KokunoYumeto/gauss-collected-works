"""Draft narrow verifier for the two VI already-correct contents counterparts.

This module does not alter source files, records, or the supplied finish checker.
Its proposed checker use requires root's recorded approval of each certificate.
"""
import csv
import hashlib
import json
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def active(root, out, relative):
    relative = relative.removeprefix("repo/")
    assert ".." not in Path(relative).parts and not Path(relative).is_absolute()
    p = out / "repo" / relative
    return p if p.exists() else root / "repo" / relative


def validate(root, out, pid, done, require_approval=True):
    """Return (accepted, explanation); all unlisted/invalid cases fail closed."""
    root, out = Path(root), Path(out)
    try:
        assert pid in {"P0173", "P0174"}, "no reviewed preservation certificate for this place"
        cert = json.loads((out / "COUNTERPARTS_PRESERVED.json").read_text(encoding="utf-8"))
        assert cert["schema"] == "C3 preserved counterparts 1"
        item = next(x for x in cert["places"] if x["id"] == pid)
        assert item["volume"] == done["volume"] == "VI"
        assert done["outcome"] == "corrected" and done["translations"] == "nothing changed"
        assert item["native reader"] == done["read by"] == "vi_pages"
        assert item["independent native reader"] == done["checked by"] == "root"
        assert done["read by"] != done["checked by"]
        if require_approval:
            assert item["checker exception reviewed by"] == "root", "preservation exception awaits root review"
        actual = [r for r in rows(out / "CHANGES_ORIGINAL.tsv") if r.get("place") == pid]
        assert actual == [x["original ledger row"] for x in item["mappings"]]
        assert len(actual) == 2, "certificate must cover both original contents changes"
        for name in ("CHANGES_EN.tsv", "CHANGES_DE.tsv"):
            assert not any(r.get("place") == pid for r in rows(out / name)), "target edits conflict with preservation"
        source = item["original file"]
        baseline = (root / "repo" / source["file"]).read_bytes()
        current = active(root, out, source["file"]).read_bytes()
        assert sha(baseline) == source["input SHA-256"]
        assert sha(current) == source["current SHA-256"]
        forward = baseline
        for mapping in sorted(item["mappings"], key=lambda x:x["original input byte start"], reverse=True):
            row = mapping["original ledger row"]
            assert row["volume"] == "VI" and row["file"].removeprefix("repo/") == source["file"]
            old, new = row["before"].encode(), row["after"].encode()
            assert old != new
            start = mapping["original input byte start"]
            assert forward[start:start+len(old)] == old
            forward = forward[:start] + new + forward[start+len(old):]
            pos = mapping["original current byte start"]
            assert current[pos:pos+len(new)] == new
            atom = mapping["shared selected atom"].encode()
            assert atom in new
            assert {x["edition"] for x in mapping["targets"]} == {"english", "german"}
            assert len(mapping["targets"]) == 2
            for target in mapping["targets"]:
                assert target["file"].startswith("translations/volume_VI/" + target["edition"] + "/sections/")
                original_target = (root / "repo" / target["file"]).read_bytes()
                live_target = active(root, out, target["file"]).read_bytes()
                assert original_target == live_target, "target differs from supplied input"
                assert sha(live_target) == target["input and current SHA-256"]
                start, end = target["byte span"]
                fragment = target["fragment"].encode()
                assert live_target[start:end] == fragment and atom in fragment
                assert target["input byte span"] == target["byte span"]
        assert forward == current, "whole original file is not the exact recorded correction"
        for evidence in item["evidence files"]:
            p = root / evidence["file"]
            assert p.is_file() and sha(p.read_bytes()) == evidence["SHA-256"]
        assert item["native crop hashes"]
        for evidence in item["native crop hashes"]:
            p = root / evidence["image"]
            assert p.is_file() and sha(p.read_bytes()) == evidence["SHA-256"]
        return True, "Both source corrections have independently read, byte-identical input/current English and German counterparts."
    except (AssertionError, KeyError, ValueError, OSError, StopIteration, TypeError) as error:
        return False, str(error) or "preservation certificate validation failed"
