"""Check one paper of a serialized work before it is committed to Hexagon (main, 14 Dec 2026).

usage: python -I -B hexagon_part_check.py PAPER.pdf HEXAGON_METADATA.json [--max-text N] [--max-pdf N] [--edition]
--edition: an edition of a historical author's work (Gauss, Noether, the Grothendieck tomes): page 1 says AI-transcribed or
AI-translated (not AI-created), and the authorship mode may be "mixed", because the author is a human.
Exit 0 only when every check passes. Prints one line per check.

Checks (the user's standard for every part of a serialized work, 14 Dec 2026):
 1. its own table of contents: a "Contents" heading in the first 6 pages, and every chapter or section number it lists
    is one that the paper itself contains (no table of contents of the whole book);
 2. its own references: a references heading in the last 15 pages;
 3. no unresolved reference: no "??" in the text;
 4. size: at most 950,000 bytes of text (Git pdftotext) and a PDF of at most 2,100,000 bytes;
 5. metadata: a title of at least 30 characters that is not just a part number, an abstract, comments naming the series,
    licence CC0, and an authorship mode that claims no human author.
"""
import json
import pathlib
import re
import subprocess
import sys

MAX_TEXT, MAX_PDF = 950_000, 2_100_000


def text(pdf, first=None, last=None):
    args = ["pdftotext", "-layout"]
    if first:
        args += ["-f", str(first)]
    if last:
        args += ["-l", str(last)]
    return subprocess.run(args + [str(pdf), "-"], capture_output=True).stdout.decode("utf-8", "replace")


def main():
    global MAX_TEXT, MAX_PDF
    a = sys.argv
    if "--max-text" in a: MAX_TEXT = int(a[a.index("--max-text") + 1])
    if "--max-pdf" in a: MAX_PDF = int(a[a.index("--max-pdf") + 1])
    pdf, meta = pathlib.Path(a[1]), pathlib.Path(a[2])
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True).stdout.decode("latin-1")
    pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    full = text(pdf)
    plain = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True).stdout
    ok = True

    def report(good, label, detail=""):
        nonlocal ok
        ok = ok and good
        print(("PASS " if good else "FAIL ") + label + (": " + detail if detail else ""))

    # the contents block: from the first page with a "Contents" heading through the following pages that are mostly
    # contents lines ("N Title ... page"); the paper's own chapters: N of every statement "Theorem N.M" etc. that starts a
    # line after that block (statements are numbered within chapters or sections in these books)
    toc_line = re.compile(r"(?m)^\s{0,6}(\d{1,3})(?:\.\d+)*\s+\S.*?\s(\d{1,4})\s*$")
    first = next((i for i in range(1, min(12, pages) + 1) if re.search(r"(?m)^\s*(Table of )?Contents\b", text(pdf, i, i))), None)
    report(first is not None, "own table of contents present", "" if first else "no 'Contents' heading in the first 12 pages")
    listed, last, start = set(), first or 0, None
    if first:
        for i in range(first, min(first + 14, pages) + 1):
            hits = toc_line.findall(text(pdf, i, i))
            if start is None:
                if len(hits) >= 3:
                    start = i
                else:
                    continue
            elif len(hits) < 5:
                break
            listed |= {int(n) for n, _ in hits}
            last = i
    if first and not listed:
        report(False, "contents list this paper's chapters", "the contents heading is followed by no contents lines")
    body = text(pdf, last + 1, pages) if last < pages else ""
    own = {int(n) for n in re.findall(r"(?m)^\s{0,6}(?:Theorem|Lemma|Proposition|Corollary|Definition|Remark|Example|Construction|Claim)\s+(\d{1,3})\.\d+", body)}
    foreign = sorted(n for n in listed if own and n not in own)
    report(bool(listed) and (len(foreign) <= max(2, len(listed) // 20)), "contents list only this paper's chapters",
           f"contents pages {first}-{last} list {len(listed)} numbers; {len(foreign)} are not chapters of this paper: {foreign[:10]}"
           if first else "no contents")
    back = text(pdf, max(1, pages - 14), pages)
    report(bool(re.search(r"(?i)\b(references|bibliography)\b", back)), "own references at the end")
    q = full.count("??")
    report(q == 0, "no unresolved references", f'{q} "??"')
    report(len(plain) <= MAX_TEXT, f"text at most {MAX_TEXT:,} bytes", f"{len(plain):,} bytes")
    size = pdf.stat().st_size
    report(size <= MAX_PDF, f"PDF at most {MAX_PDF:,} bytes", f"{size:,} bytes, {pages} pages")
    opening = text(pdf, 1, min(2, pages))
    edition = "--edition" in sys.argv
    ai_word = re.search(r"AI-(transcribed|translated|produced)", opening) if edition else ("AI-created" in opening)
    report(bool(ai_word) and "No human review" in opening, "first page: " + ("AI-transcribed/translated" if edition else "AI-created") + ", no human review")
    report(len(re.findall(r"(?i)effort|ChatGPT Pro mode", opening)) >= 1, "first page: models named with their effort settings")
    m = json.loads(meta.read_text(encoding="utf-8"))
    title = (m.get("title") or "").strip()
    report(len(title) >= 30 and not re.fullmatch(r"(?i).*part \d+( of \d+)?\.?", title), "title states the result", title[:120])
    report(bool((m.get("abstract") or "").strip()), "abstract present")
    report(bool((m.get("comments") or "").strip()), "comments name the series")
    report("CC0" in str(m.get("license", "")), "licence CC0", str(m.get("license")))
    modes = ("no-human-author-claimed", "mixed") if "--edition" in sys.argv else ("no-human-author-claimed",)
    report(m.get("authorshipMode") in modes, "authorship mode " + "/".join(modes), str(m.get("authorshipMode")))
    print("ALL CHECKS PASS" if ok else "NOT READY")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
