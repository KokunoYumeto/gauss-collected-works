#!/usr/bin/env python3
"""Compare a Hexagon part's words with source-only XeLaTeX references.

Adapted from GAUSS_HEXAGON_FORM/pipeline/compare_words.py. Preparation selects
only I.1 from the current out/repo overlay. Comparison retains token sequences
and count differences; it never certifies a part from percentage agreement.
Reference PDFs and diagnostic text are scratch intermediates, not deliverables.
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import csv
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
import unicodedata
import xml.etree.ElementTree as ET

LANGUAGES = ("original", "english", "german")
BASES = {
    "original": "original-language/volume-I",
    "english": "translations/volume_I/english",
    "german": "translations/volume_I/german",
}
RUNNING = {
    "original": "Disquisitiones Arithmeticae",
    "english": "Arithmetical Investigations",
    "german": "Untersuchungen über höhere Arithmetik",
}
WORD = re.compile(r"\w+", re.UNICODE)
INPUT = re.compile(r"\\input\{([^}]+)\}")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalized(text):
    return unicodedata.normalize("NFKC", text).replace("\u00ad", "")


def prepare(root: Path, scratch: Path):
    """Independent selection from the edition entry points, not converted files."""
    refs = {}
    for language in LANGUAGES:
        base = root / "out/repo" / BASES[language]
        main = base / ("source.tex" if language == "original" else "main.tex")
        pre, body = main.read_text().split(r"\begin{document}", 1)
        # Stop on the source's section-IV boundary, never on a planned PDF page.
        if language == "original":
            end_input = r"\input{sections/source/physical075_078.tex}"
            body = body[:body.index(end_input)] + end_input + "\n"
        else:
            marker = (r"\pdfbookmark[0]{Fourth section:" if language == "english"
                      else r"\pdfbookmark[0]{Vierter Abschnitt:")
            body = body[:body.index(marker)]
        selected = []

        def inline(match):
            path = base / match.group(1)
            text = path.read_text()
            boundary = None
            if language == "original" and path.name == "physical075_078.tex":
                boundary = r"\pdfbookmark[0]{Sectio quarta}{section-four}"
                text = text[:text.index(boundary)]
            selected.append({"file": str(path.relative_to(root)),
                             "SHA-256": sha(path), "stop before": boundary})
            # TeX's one final line end; never introduce an extra paragraph.
            return (text[:-1] if text.endswith("\n") else text) + "\n"

        body = INPUT.sub(inline, body)
        articles = [int(x) for x in re.findall(r"\\Article\{(\d+)\}", body)]
        assert articles == list(range(1, 94)), (language, articles)
        assert r"\Article{94}" not in body
        d = scratch / "reference" / language
        d.mkdir(parents=True, exist_ok=True)
        # Preserve current common.tex, and resolve its inputs/assets from base.
        pre = pre.replace(r"\input{common.tex}", (base / "common.tex").read_text())
        # Page furniture is not source content. Removing it in the reference
        # avoids counting running titles once per reference-layout page.
        pre += "\n" + r"\AtBeginDocument{\pagestyle{empty}}" + "\n"
        body = re.sub(r"(\\includegraphics(?:\[[^]]*\])?)\{([^}]+)\}",
                      lambda m: m.group(1) + "{" + str(base / m.group(2)) + "}", body)
        tex = pre + r"\begin{document}" + "\n" + body + r"\end{document}" + "\n"
        (d / "reference.tex").write_text(tex)
        (d / "selected_body.tex").write_text(body)
        refs[language] = {"source entry point": str(main.relative_to(root)),
                          "entry SHA-256": sha(main), "files": selected,
                          "common SHA-256": sha(base / "common.tex"),
                          "article range": [1, 93],
                          "reference tex": str(d / "reference.tex"),
                          "reference pdf": str(d / "reference.pdf")}
    (scratch / "source_selection.json").write_text(json.dumps(refs, indent=2) + "\n")
    return refs


def build_references(scratch: Path):
    from c3_tex_env import ensure_xelatex
    env = ensure_xelatex()

    def build(language):
        d = scratch / "reference" / language
        result = subprocess.run(["xelatex", "-no-shell-escape", "-interaction=nonstopmode",
                                 "-halt-on-error", "reference.tex"], cwd=d, env=env,
                                capture_output=True, text=True)
        (d / "build.stdout").write_text(result.stdout + result.stderr)
        if result.returncode:
            raise RuntimeError(f"{language} reference failed: {(result.stdout + result.stderr)[-1800:]}")
        log = (d / "reference.log").read_text(errors="replace")
        assert "Missing character:" not in log, language + " reference has a missing character"
        return language, sha(d / "reference.pdf")

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for language, digest in pool.map(build, LANGUAGES):
            print(language, "reference PDF", digest)


def source_lexicon(body: str):
    """Words used only to justify joining an explicit line-end hyphen.

    This is not the counted source: the counted source is its XeLaTeX PDF.
    Nonprinting marker arguments are removed to prevent accidental joins.
    """
    body = re.sub(r"(?<!\\)%[^\n]*", "", body)
    body = re.sub(r"\\(?:SourceLeaf|label|hypertarget)\{[^}]*\}", "", body)
    body = re.sub(r"\\(?:pdfbookmark)(?:\[[^]]*\])?\{[^}]*\}\{[^}]*\}", "", body)
    body = re.sub(r"\\[A-Za-z@]+\*?", "", body)
    body = body.replace(r"\-", "").replace("{", "").replace("}", "")
    return set(WORD.findall(normalized(body)))


def spaced_headings(body: str):
    """Literal content of explicitly letterspaced source headings only."""
    headings = []
    for match in re.finditer(r"\\textls(?:\[[^]]*\])?\{", body):
        start, depth, end = match.end(), 1, match.end()
        while depth and end < len(body):
            if body[end] == "{" and body[end - 1] != "\\":
                depth += 1
            elif body[end] == "}" and body[end - 1] != "\\":
                depth -= 1
            end += 1
        content = body[start:end - 1]
        content = re.sub(r"\\(?:textsc|textit|emph|textbf)\{([^{}]*)\}", r"\1", content)
        assert "\\" not in content and "{" not in content, content
        headings.append(normalized(content))
    return headings


def compare_selected_bodies(root: Path, scratch: Path, language: str):
    """Check the conversion separately from extraction and page reflow.

    Whitespace is ignored here, so the subsequent PDF word comparison remains
    necessary to catch bad paragraph/word joins. All printed TeX content,
    including every mathematical token and footnote, remains in this check.
    """
    def content(text):
        text = re.sub(r"(?<!\\)%[^\n]*", "", text)
        text = re.sub(r"\\pdfbookmark(?:\[[^]]*\])?\{[^}]*\}\{[^}]*\}", "", text)
        text = re.sub(r"\\hypertarget\{[^}]*\}\{\}", "", text)
        text = re.sub(r"\\zlabel\{[^}]*\}", "", text)
        text = re.sub(r"(\\includegraphics(?:\[[^]]*\])?)\{[^}]*\}", r"\1{IMAGE}", text)
        return re.sub(r"\s+", "", text)

    source = scratch / "reference" / language / "selected_body.tex"
    converted = root / "out/hexagon/I.1/upload" / f"gauss_werke_01_{language}.tex"
    original, packaged = content(source.read_text()), content(converted.read_text())
    assert original == packaged, language + ": converted body changed printed source content"
    return {"result": "equal", "converted body": str(converted.relative_to(root)),
            "converted SHA-256": sha(converted),
            "content SHA-256": hashlib.sha256(original.encode()).hexdigest(),
            "normalization": "Only comments, nonprinting bookmarks/anchors, image path names and whitespace removed. Printed TeX content retained exactly. PDF comparison separately checks joins/reflow."}


def extract_lines(pdf: Path, first: int | None, last: int | None, language: str):
    args = ["pdftotext", "-enc", "UTF-8", "-bbox-layout"]
    if first is not None:
        args += ["-f", str(first), "-l", str(last)]
    result = subprocess.run(args + [str(pdf), "-"], check=True, capture_output=True)
    xml = ET.fromstring(result.stdout)
    lines, removed = [], []
    for page_index, page in enumerate(xml.iter("{http://www.w3.org/1999/xhtml}page"), first or 1):
        height = float(page.attrib["height"])
        for line in page.iter("{http://www.w3.org/1999/xhtml}line"):
            words = [normalized(w.text or "") for w in line]
            text = " ".join(words)
            y0, y1 = float(line.attrib["yMin"]), float(line.attrib["yMax"])
            reason = None
            if y1 < 52 and text == RUNNING[language]:
                reason = "running title above body"
            elif y0 > height - 52 and re.fullmatch(r"(?:\d+|[ivxlcdm]+)", text):
                reason = "page number in footer zone"
            row = {"page": page_index, "text": text, "y": [y0, y1]}
            if reason:
                row["reason"] = reason
                removed.append(row)
            else:
                lines.append(row)
    return lines, removed


def tokens_from_lines(lines, lexicon, headings=()):
    """Join only printed line-end hyphens whose full word is in the source."""
    lines = [dict(x) for x in lines]
    joins = []
    for i, line in enumerate(lines):
        for heading in headings:
            target = "".join(WORD.findall(heading))
            group = [i]
            for j in range(i + 1, min(i + 5, len(lines))):
                if lines[j]["page"] == line["page"] and abs(lines[j]["y"][0] - line["y"][0]) < 0.1:
                    group.append(j)
                else:
                    break
            for length in range(1, len(group) + 1):
                chosen = group[:length]
                pieces = [word for j in chosen for word in WORD.findall(lines[j]["text"])]
                if "".join(pieces) == target and pieces != WORD.findall(heading):
                    joins.append({"page": line["page"], "pieces": pieces, "word": heading,
                                  "reason": "source textls heading: exact letters on one baseline; extraction split its letterspacing"})
                    line["text"] = heading
                    for j in chosen[1:]:
                        lines[j]["text"] = ""
                    break
    for i in range(len(lines) - 1):
        a = re.search(r"([^\W\d_]+)-$", lines[i]["text"], re.UNICODE)
        if a:
            for j in range(i + 1, min(i + 6, len(lines))):
                b = re.match(r"^([^\W\d_]+)", lines[j]["text"], re.UNICODE)
                if b and a.group(1) + b.group(1) in lexicon:
                    whole = a.group(1) + b.group(1)
                    joins.append({"page": lines[i]["page"], "continuation page": lines[j]["page"],
                                  "pieces": [a.group(1), b.group(1)], "word": whole,
                                  "intervening extraction lines": j - i - 1,
                                  "reason": "explicit line-end hyphen; joined spelling exists in selected source; intervening fraction/superscript extraction lines retained"})
                    lines[i]["text"] = lines[i]["text"][:a.start()] + whole
                    lines[j]["text"] = lines[j]["text"][b.end():]
                    break
    tokens, locations = [], []
    for line in lines:
        found = WORD.findall(line["text"])
        tokens.extend(found)
        locations.extend([{"page": line["page"], "y": line["y"]}] * len(found))
    return tokens, joins, locations


def diagnostic(root: Path, scratch: Path, pdf: Path, ranges):
    rows = {}
    refs = json.loads((scratch / "source_selection.json").read_text())
    for language in LANGUAGES:
        d = scratch / "reference" / language
        body = (d / "selected_body.tex").read_text()
        lexicon, headings = source_lexicon(body), spaced_headings(body)
        source_lines, source_furniture = extract_lines(d / "reference.pdf", None, None, language)
        a, b = ranges[language]
        part_lines, part_furniture = extract_lines(pdf, a, b, language)
        source, source_joins, source_locations = tokens_from_lines(source_lines, lexicon, headings)
        part, part_joins, part_locations = tokens_from_lines(part_lines, lexicon, headings)
        matcher = difflib.SequenceMatcher(None, source, part, autojunk=False)
        deltas = []
        for tag, i, j, k, l in matcher.get_opcodes():
            if tag != "equal":
                deltas.append({"operation": tag, "source token span": [i, j], "PDF token span": [k, l],
                               "source": source[i:j], "PDF": part[k:l],
                               "source PDF pages": sorted({v["page"] for v in source_locations[i:j]}),
                               "part PDF pages": sorted({v["page"] for v in part_locations[k:l]}),
                               "left context": source[max(0, i - 8):i], "right context": source[j:j + 8],
                               "reason": "unexplained"})
        sc, pc = collections.Counter(source), collections.Counter(part)
        rows[language] = {"PDF pages": [a, b], "words_in_part_pdf": len(part), "words_in_source": len(source),
                          "source-only word counts": dict(sc - pc), "PDF-only word counts": dict(pc - sc),
                          "sequence deltas": deltas, "normalization": {"source footer/header lines": source_furniture,
                          "PDF footer/header lines": part_furniture, "source hyphen joins": source_joins,
                          "PDF hyphen joins": part_joins}, "source": refs[language],
                          "source-to-converted-body": compare_selected_bodies(root, scratch, language),
                          "reference PDF SHA-256": sha(d / "reference.pdf")}
        (scratch / f"{language}_source_tokens.txt").write_text("\n".join(source) + "\n")
        (scratch / f"{language}_part_tokens.txt").write_text("\n".join(part) + "\n")
    result = {"part": "I.1", "PDF": str(pdf), "PDF SHA-256": sha(pdf), "languages": rows,
              "status": "diagnostic only; all sequence deltas need reasons before WORDS.tsv is written"}
    (scratch / "word_diagnostic.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    for lang, r in rows.items():
        print(lang, "source", r["words_in_source"], "part", r["words_in_part_pdf"],
              "sequence deltas", len(r["sequence deltas"]))
    return result


def finish(root: Path, scratch: Path, output: Path):
    """Publish the required three rows only after every residual was explained.

    Reviewers fill the exact residual reasons in scratch/word_diagnostic.json.
    The complete residuals and normalization operations are retained in the
    required WORDS.tsv reason cells, not in an additional audit register.
    """
    result = json.loads((scratch / "word_diagnostic.json").read_text())
    assert sha(result["PDF"]) == result["PDF SHA-256"], "Final PDF changed after comparison"
    rows = []
    for language in LANGUAGES:
        row = result["languages"][language]
        entry = root / row["source"]["source entry point"]
        assert sha(entry) == row["source"]["entry SHA-256"]
        assert sha(entry.with_name("common.tex")) == row["source"]["common SHA-256"]
        for file in row["source"]["files"]:
            assert sha(root / file["file"]) == file["SHA-256"], file["file"] + " changed"
        assert sha(scratch / "reference" / language / "reference.pdf") == row["reference PDF SHA-256"]
        assert sha(root / row["source-to-converted-body"]["converted body"]) == row["source-to-converted-body"]["converted SHA-256"]
        assert all(d["reason"] and d["reason"] != "unexplained" for d in row["sequence deltas"]), language
        assert not row["counter balance proof"]["unexplained source-only counts"]
        assert not row["counter balance proof"]["unexplained PDF-only counts"]
        # Keep each required TSV cell below csv's standard field limit. Shared
        # explanations are defined once; every exact token delta is retained.
        explanations = {}
        def why(text):
            for key, value in explanations.items():
                if value == text:
                    return key
            key = "R" + str(len(explanations) + 1)
            explanations[key] = text
            return key
        deltas = [{"op": d["operation"], "source_span": d["source token span"],
                   "PDF_span": d["PDF token span"], "source": d["source"], "PDF": d["PDF"],
                   "source_pages": d["source PDF pages"], "PDF_pages": d["part PDF pages"],
                   "why": why(d["reason"])} for d in row["sequence deltas"]]
        groups = [{"indices": g["delta indices"], "locations": g["source locations"],
                   "category": g["category"], "why": why(g["reason"]),
                   "source_only": g["source-only tokens"], "PDF_only": g["PDF-only tokens"]}
                  for g in row.get("order groups", [])]
        norm = {}
        for key, values in row["normalization"].items():
            if "footer/header" in key:
                norm[key] = [{"page": x["page"], "text": x["text"],
                              "kind": "header" if "running" in x["reason"] else "footer"} for x in values]
            else:
                norm[key] = [{"page": x["page"], "pieces": x["pieces"], "joined": x["word"],
                              "kind": "letterspacing" if "textls" in x["reason"] else "line-end hyphen",
                              **({"continuation_page": x["continuation page"]} if x.get("continuation page", x["page"]) != x["page"] else {}),
                              **({"intervening_math_lines": x["intervening extraction lines"]} if x.get("intervening extraction lines") else {})}
                             for x in values]
        reason = {
            "method": "Ordered Unicode NFKC regex-word tokens, including mathematical letters and numbers; case preserved. Only identified page furniture, explicit line-end hyphenation justified by the selected source, and literal source textls heading fragments are normalized. Exact residual token sequences are listed below.",
            "part PDF SHA-256": result["PDF SHA-256"],
            "final normalized token SHA-256": row["final normalized token SHA-256"],
            "PDF pages": row["PDF pages"],
            "source": row["source"],
            "source-to-converted-body": row["source-to-converted-body"],
            "reference PDF SHA-256": row["reference PDF SHA-256"],
            "normalization": norm,
            "source-only word counts": row["source-only word counts"],
            "PDF-only word counts": row["PDF-only word counts"],
            "counter balance proof": row["counter balance proof"],
            "mathematical extraction checks": row["mathematical extraction checks"],
            "reason codes": explanations,
            "order groups": groups,
            "residual differences": deltas,
            "differences count convention": "sum of the larger token count in each residual source/PDF sequence delta; relocations may appear as matching deletion and insertion deltas",
        }
        explanation = json.dumps(reason, ensure_ascii=False, separators=(",", ":"))
        assert len(explanation) < 131072, (language, len(explanation))
        rows.append({"language": language, "words_in_part_pdf": row["words_in_part_pdf"],
                     "words_in_source": row["words_in_source"],
                     "differences": sum(max(len(d["source"]), len(d["PDF"])) for d in row["sequence deltas"]),
                     "reason": explanation})
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["language", "words_in_part_pdf", "words_in_source", "differences", "reason"], delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    print("Wrote", output, "for final PDF", result["PDF SHA-256"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--scratch", type=Path)
    p.add_argument("--prepare", action="store_true")
    p.add_argument("--build-references", action="store_true")
    p.add_argument("--pdf", type=Path)
    p.add_argument("--ranges", type=Path, help="JSON mapping language to inclusive absolute PDF page pair")
    p.add_argument("--finish", type=Path, help="write WORDS.tsv after all scratch diagnostic reasons are filled")
    args = p.parse_args()
    scratch = args.scratch or args.root / "_hexagon_i1_words"
    scratch.mkdir(parents=True, exist_ok=True)
    if args.prepare:
        prepare(args.root, scratch)
        print("Prepared three source-only references for I.1; no final comparison credit.")
    if args.build_references:
        build_references(scratch)
    if args.pdf:
        assert args.ranges, "--pdf requires --ranges"
        diagnostic(args.root, scratch, args.pdf, json.loads(args.ranges.read_text()))
    if args.finish:
        finish(args.root, scratch, args.finish)


if __name__ == "__main__":
    main()
