#!/usr/bin/env python3
"""Locate the applied VIII notation changes for actual rendered review.

This is a work list, not a reading or approval record. It reads the exact
application-ledger slices, current source contexts and active SourceLeaf input
graph. --bind adds current built-PDF destination ranges; it does not render.
"""
import argparse
import bisect
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out"
sys.path.insert(0, str(OUT / "scripts"))
from c3_records import active_path
from c4_viii_notation_inventory import BASES, INCLUDE, LEAF, comment_ranges, inside

APPLICATION = OUT / "knowledge/CHEATSHEET/cases/G081/notation_application_result.json"
OUTPUT = OUT / "reviews/VIII/notation_review_worklist.json"
FONT_RECORD = OUT / "analysis/C4_VIII_font_preflight.json"


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for b in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def source_map(edition):
    """Map current physical character intervals to inherited source leaves."""
    spec = json.loads(active_path(BASES[edition] + "/volume.json").read_text())
    texts, intervals, parts = {}, collections.defaultdict(list), {}
    for part in spec["parts"]:
        proot = Path(BASES[edition]) / "parts" / part["id"]
        current_leaf = None
        stack = []

        def append(text, rel, start, end):
            nonlocal current_leaf
            comments = comment_ranges(text)
            cursor = start
            for m in LEAF.finditer(text, start, end):
                if inside(m.start(), comments):
                    continue
                if cursor < m.start():
                    intervals[rel].append((cursor, m.start(), current_leaf))
                current_leaf = int(m[1])
                cursor = m.start()
            if cursor < end:
                intervals[rel].append((cursor, end, current_leaf))

        def walk(rel):
            if rel in stack:
                raise ValueError("Input cycle: " + rel)
            stack.append(rel)
            text = active_path(rel).read_bytes().decode("utf-8")
            texts[rel] = text
            parts[rel] = part["id"]
            comments, cursor = comment_ranges(text), 0
            for m in INCLUDE.finditer(text):
                if inside(m.start(), comments):
                    continue
                name = m[1]
                if "#" in name or "\\" in name:
                    raise ValueError("Dynamic input in current VIII source")
                append(text, rel, cursor, m.start())
                child = (proot / (name if name.endswith(".tex") else name + ".tex")).as_posix()
                walk(child)
                cursor = m.end()
            append(text, rel, cursor, len(text))
            stack.pop()

        walk((proot / part["main"]).as_posix())
    return texts, intervals, parts


def current_fragment(text, line, before, after):
    lines = text.splitlines(keepends=True)
    first = line - 1
    count = max(1, before.count("\n") + 1, after.count("\n") + 1)
    last = min(len(lines), first + count)
    if not 0 <= first < len(lines):
        raise ValueError("Changed source line is outside current file")
    start = sum(len(x) for x in lines[:first])
    stop = start + sum(len(x) for x in lines[first:last])
    return start, stop, "".join(lines[first:last]), last


def priorities(page, file, context, joint_pages):
    tags = []
    if "figure" in Path(file).stem:
        tags.append("editable diagram labels")
    if r"\SourceUncertain" in context:
        tags.append("displayed uncertainty and alternative")
    if page in joint_pages:
        tags.append("prime and following power placement")
    if re.search(r"(?:\\prime\s*){4}", context):
        tags.append("quadruple-prime spacing")
    elif re.search(r"(?:\\prime\s*){3}", context):
        tags.append("triple-prime spacing")
    if r"\circ" in context:
        tags.append("round ring distinct from zero")
    if r"\phantom" in context or r"\hphantom" in context:
        tags.append("nonprinting alignment retained")
    if r"\overset" in context and r"\prime" in context:
        tags.append("raised punctuation placement")
    if page == 74:
        tags.append("exceptional left prime and uncertainty")
    if page == 152:
        tags.append("double prime before decimal comma")
    if page in (77, 82):
        tags.append("shared prime/lambda exponent")
    if page in (281, 282, 283):
        tags.append("situs table or diagram primes")
    return tags or ["ordinary explicit notation"]


def bind_pdf(edition, pages):
    import fitz
    pdf = OUT / "builds/VIII" / edition / ("VIII_" + edition + ".pdf")
    process = json.loads((pdf.parent / "process_result.json").read_text())
    if sha(pdf) != process.get("pdf sha256"):
        raise ValueError("PDF is not the current completed build: " + edition)
    with fitz.open(pdf) as doc:
        names = {int(m[1]): name for name in doc.resolve_names()
                 if (m := re.fullmatch(r"native-(\d+)", name))}
        available = sorted(names)
        for row in pages:
            leaf = row["native leaf"]
            if leaf not in names:
                raise ValueError("Missing native destination: " + str(leaf))
            start = doc.resolve_link("#" + names[leaf])
            n = bisect.bisect_right(available, leaf)
            nxt = available[n] if n < len(available) else None
            stop = doc.resolve_link("#" + names[nxt]) if nxt is not None else (
                len(doc) - 1, 0, doc[-1].rect.height - 45)
            clips = []
            for index in range(start[0], stop[0] + 1):
                page = doc[index]
                top = max(40, start[2] - 16 if index == start[0] else 40)
                bottom = min(page.rect.height - 38,
                             stop[2] + 20 if index == stop[0] else page.rect.height - 38)
                if bottom > top:
                    clips.append({"PDF page": index + 1,
                                  "clip points": [43, top, page.rect.width - 43, bottom]})
            row["PDF destination"] = {"name": names[leaf], "start": list(start),
                                     "next native leaf": nxt, "stop": list(stop)}
            row["PDF contexts"] = clips
    return {"path": pdf.relative_to(OUT).as_posix(), "sha256": sha(pdf),
            "status": process["status"]}


def make(bind):
    report = json.loads(APPLICATION.read_text())
    if report["status"] != "applied and read back; exact required ledgers verified":
        raise ValueError("The notation application is not finalized")
    changes = {r["file"]: r for r in report["changed_files"]}
    result = {
        "scope": "Planned actual rendered review of applied VIII notation and all other current VIII changes, including uncertainties, German modernization, contents, price and Cyrillic font contexts. No image was opened by this work-list program; no reading or whole-page credit.",
        "application": {"path": APPLICATION.relative_to(OUT).as_posix(), "sha256": sha(APPLICATION)},
        "renderer": "Existing c3_pdf_leaf_review.py source-leaf geometry, with image output directed to scratch by the reviewing worker.",
        "editions": {},
    }
    fonts = json.loads(FONT_RECORD.read_text()) if FONT_RECORD.exists() else None
    if fonts:
        result["font preflight"] = {"path": FONT_RECORD.relative_to(OUT).as_posix(),
                                   "sha256": sha(FONT_RECORD)}
    for edition, ledger in report["required_change_ledgers"].items():
        texts, intervals, part_of = source_map(edition)
        with (ROOT / ledger["path"]).open(encoding="utf-8", newline="") as stream:
            all_rows = list(csv.DictReader(stream, delimiter="\t"))
        start, stop = ledger["first_data_row"], ledger["last_data_row"]
        application_rows = all_rows[start - 1:stop]
        if len(application_rows) != ledger["rows_appended"]:
            raise ValueError("Application ledger slice length changed")
        selected = [(i, row, start <= i <= stop) for i, row in enumerate(all_rows, 1)
                    if row["volume"] == "VIII"]
        grouped = {}
        joint = {int(p) for p in report["per_edition"][edition]["combined_prime_and_following_power"]}
        source_hashes = {file: sha(active_path(file)) for file in texts}
        extra_rows = collections.defaultdict(list)
        for number, row, is_application in selected:
            if not is_application:
                extra_rows[row["file"]].append(number)
        for number, row, is_application in selected:
            file, leaf, line = row["file"], int(row["scan page"]), int(row["line"])
            if file not in texts:
                raise ValueError("Changed file is not active: " + file)
            if is_application and file not in changes:
                raise ValueError("Application file is absent from the transaction")
            if (is_application and source_hashes[file] != changes[file]["after_sha256"]
                    and not extra_rows[file]):
                raise ValueError("Changed notation file no longer matches final application: " + file)
            a, b, context, last = current_fragment(texts[file], line, row["before"], row["after"])
            leaves = {p for x, y, p in intervals[file] if x < b and y > a and p is not None}
            support = Path(file).name == "source.tex" and r"\providecommand{\SourceUncertain}" in context
            if leaf not in leaves and not support:
                raise ValueError(("Ledger leaf differs from current SourceLeaf context", file, line, leaf, leaves))
            key = (leaf, file, line, last)
            if key not in grouped:
                excerpt = re.sub(r"\s+", " ", context).strip()
                grouped[key] = {
                    "file": file, "current sha256": source_hashes[file],
                    "part": part_of[file], "line range": [line, last],
                    "source leaves in context": sorted(leaves),
                    "preamble support only": support,
                    "current context excerpt": excerpt[:360],
                    "excerpt complete": len(excerpt) <= 360,
                    "required ledger rows": [], "places": set(), "units": set(),
                    "change kinds": set(),
                    "review targets": set(priorities(leaf, file, context, joint)),
                }
            item = grouped[key]
            item["required ledger rows"].append(number)
            item["places"].update(x for x in re.split(r"[,;\s]+", row["place"]) if x)
            explanation = row.get("why", row.get("what the scan shows", ""))
            item["units"].update(re.findall(r"\b(?:A|B|C|D)\d{2}\b", explanation))
            item["change kinds"].add(row["kind"])
            if not is_application:
                item["review targets"].add(row["kind"])
        if fonts:
            for font_index, locus in enumerate(fonts["source_loci"], 1):
                file = locus["file"]
                if not file.startswith(BASES[edition] + "/"):
                    continue
                line = locus["line"]
                a, b, context, last = current_fragment(texts[file], line, "", "")
                leaves = {p for x, y, p in intervals[file] if x < b and y > a and p is not None}
                if len(leaves) != 1:
                    raise ValueError("Cyrillic context has no unique current SourceLeaf")
                leaf = next(iter(leaves))
                key = (leaf, file, line, last)
                if key not in grouped:
                    excerpt = re.sub(r"\s+", " ", context).strip()
                    grouped[key] = {
                        "file": file, "current sha256": source_hashes[file],
                        "part": part_of[file], "line range": [line, last],
                        "source leaves in context": [leaf], "preamble support only": False,
                        "current context excerpt": excerpt[:360],
                        "excerpt complete": len(excerpt) <= 360,
                        "required ledger rows": [], "places": set(), "units": set(),
                        "change kinds": set(), "review targets": set(),
                    }
                item = grouped[key]
                item["review targets"].add("historical Cyrillic glyphs and four-style font coverage")
                item["font preflight source loci"] = item.get("font preflight source loci", []) + [font_index]
        by_leaf = collections.defaultdict(list)
        for (leaf, _, _, _), item in grouped.items():
            for field in ("places", "units", "review targets", "change kinds"):
                item[field] = sorted(item[field])
            by_leaf[leaf].append(item)
        pages = []
        for leaf in sorted(by_leaf):
            contexts = sorted(by_leaf[leaf], key=lambda x: (x["file"], x["line range"]))
            pages.append({
                "native leaf": leaf, "anchor": f"native-{leaf}",
                "affected source files": sorted({x["file"] for x in contexts}),
                "change rows": sum(len(x["required ledger rows"]) for x in contexts),
                "review targets": sorted({t for x in contexts for t in x["review targets"]}),
                "current source contexts": contexts,
                "PDF contexts": None,
            })
        data = {"ledger": ledger["path"], "ledger data rows": [start, stop],
                "other VIII ledger rows": sum(not x[2] for x in selected),
                "native leaves": len(pages), "source files in work list": len({x["file"] for x in grouped.values()}),
                "unique source contexts": len(grouped), "pages": pages}
        if bind:
            data["PDF"] = bind_pdf(edition, pages)
        result["editions"][edition] = data
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    pending = OUTPUT.with_suffix(".tmp")
    pending.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    pending.replace(OUTPUT)
    print(json.dumps({ed: {k: v[k] for k in ("native leaves", "source files in work list", "unique source contexts")}
                      for ed, v in result["editions"].items()}, indent=2))
    print(OUTPUT, sha(OUTPUT), "PDFs bound" if bind else "source contexts only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bind", action="store_true", help="bind current completed whole-volume PDF destinations")
    make(parser.parse_args().bind)
