"""Check VIII's actual Cyrillic characters in final Hexagon PDFs.

This compares current source characters with the corresponding language body,
including the historical decimal i and yat. It does not award visual-reading
credit. Whitespace, wrapping and other scripts are outside this bounded check.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import fitz

ROOT = Path(__file__).resolve().parents[2]
CYR = re.compile(r"[\u0400-\u052f]")


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def check(part):
    folder = ROOT / "out/hexagon" / part
    selection = json.loads((folder / "SOURCE_SELECTION.json").read_text())
    record = folder / "BUILD.json"
    build = json.loads(record.read_text())
    pdf = folder / (part + ".pdf")
    digest = sha(pdf)
    if build["PDF_sha256"] != digest:
        raise RuntimeError("The build record does not bind the current PDF")
    results = {}
    with fitz.open(pdf) as doc:
        for edition, info in selection["editions"].items():
            expected = []
            sources = []
            seen = set()
            for entry in info["files"]:
                path = ROOT / entry["path"]
                if path in seen:
                    continue
                seen.add(path)
                actual_hash = sha(path)
                if actual_hash != entry["sha256"]:
                    raise RuntimeError("Changed current source: " + str(path))
                text = re.sub(r"(?<!\\)%[^\n]*", "", path.read_text())
                characters = "".join(CYR.findall(text))
                if characters:
                    expected.append(characters)
                    sources.append({"path": entry["path"], "sha256": actual_hash,
                                    "Cyrillic_characters": len(characters)})
            first, last = build["body_PDF_pages"][edition]
            observed = "".join(CYR.findall("\n".join(doc[p - 1].get_text()
                                                      for p in range(first, last + 1))))
            expected = "".join(expected)
            missing = Counter(expected) - Counter(observed)
            extra = Counter(observed) - Counter(expected)
            results[edition] = {
                "PDF_body_pages": [first, last], "current_sources": sources,
                "source_characters": len(expected), "PDF_characters": len(observed),
                "source_codepoints": [f"U+{ord(c):04X}" for c in sorted(set(expected))],
                "missing": dict(missing), "extra": dict(extra),
                "Cyrillic_sequence_equal": expected == observed,
                "character_counts_equal": not missing and not extra,
            }
    result = {"PDF_sha256": digest, "editions": results,
              "scope": "Current-source Cyrillic character counts and sequence only; visual page reading is separate."}
    build["cyrillic_current_source_check"] = result
    record.write_text(json.dumps(build, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"part": part, "PDF_sha256": digest,
                      "editions": {ed: {k: v for k, v in data.items()
                                        if k not in {"current_sources", "source_codepoints"}}
                                   for ed, data in results.items()}}, ensure_ascii=False, indent=2))
    if any(not item["character_counts_equal"] for item in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=["VIII." + str(i) for i in range(1, 10)])
    for selected in parser.parse_args().parts:
        check(selected)
