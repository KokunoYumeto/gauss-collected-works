"""Exercise C4's bounded VI accounting repair without mutating edition files."""
import copy
import csv
import json
from pathlib import Path
from unittest.mock import patch

import counterpart_preservation as preservation


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DONE = {row["id"]: row for row in preservation.rows(OUT / "PLACES_DONE.tsv")}
CERT = json.loads((OUT / "COUNTERPARTS_PRESERVED.json").read_text(encoding="utf-8"))
READ_BYTES = Path.read_bytes
ROWS = preservation.rows
count = 0


def expect(label, pid, wanted, done=None):
    global count
    accepted, reason = preservation.validate(ROOT, OUT, pid, done or DONE[pid])
    if accepted != wanted:
        raise RuntimeError(f"{label}: expected {wanted}, got {accepted}: {reason}")
    count += 1
    print(f"PASS {label}: {reason}")


for pid in ("P0173", "P0174"):
    item = next(entry for entry in CERT["places"] if entry["id"] == pid)
    expect(pid + " exact inherited/current records", pid, True)
    for language in ("english", "german"):
        target = next(entry for entry in item["mappings"][0]["targets"] if entry["edition"] == language)
        target_path = preservation.active(ROOT, OUT, target["file"]).resolve()
        position = target["byte span"][0]

        def altered_target(path, selected=target_path, offset=position):
            data = READ_BYTES(path)
            return data[:offset] + bytes([data[offset] ^ 1]) + data[offset + 1:] if path.resolve() == selected else data

        with patch.object(Path, "read_bytes", altered_target):
            expect(pid + " changed exact " + language + " target byte", pid, False)

    def missing_ledger(path, selected=pid):
        data = ROWS(path)
        if path.name == "CHANGES_ORIGINAL.tsv":
            removed = False
            filtered = []
            for row in data:
                if row.get("place") == selected and not removed:
                    removed = True
                else:
                    filtered.append(row)
            return filtered
        return data

    with patch.object(preservation, "rows", missing_ledger):
        expect(pid + " missing original correction row", pid, False)

    def invented_target_edit(path, selected=pid):
        data = ROWS(path)
        return data + [{"place": selected}] if path.name == "CHANGES_EN.tsv" else data

    with patch.object(preservation, "rows", invented_target_edit):
        expect(pid + " conflicting target change row", pid, False)

    for filename in preservation.EVIDENCE:
        evidence_path = (OUT / "knowledge" / "CHEATSHEET" / "cases" / "G032" / filename).resolve()

        def missing_evidence(path, selected=evidence_path):
            if path.resolve() == selected:
                raise FileNotFoundError("test: required inherited reading evidence is absent")
            return READ_BYTES(path)

        with patch.object(Path, "read_bytes", missing_evidence):
            expect(pid + " missing " + filename, pid, False)

    same_reader = copy.copy(DONE[pid])
    same_reader["checked by"] = same_reader["read by"]
    expect(pid + " duplicate native reader", pid, False, same_reader)

expect("unlisted place remains rejected", "P0175", False)
print(f"{count} focused checks passed; no source file or ledger was mutated by this test.")
