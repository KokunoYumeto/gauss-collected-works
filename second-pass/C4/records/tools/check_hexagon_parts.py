"""The finish check of the Hexagon parts (messages GAUSS_STANDARD_CHECK_C3_in_003, in_004 and in_005, 14 December 2026).
Since message 005 the checker runs with --edition: page 1 says AI-transcribed or AI-translated, and authorshipMode stays mixed.

    python tools/check_hexagon_parts.py . out              every volume of the item
    python tools/check_hexagon_parts.py . out --part I.1   one part

Reads out/hexagon/PARTS.tsv, every part folder out/hexagon/<part>/ and out/hexagon/COVERAGE_<volume>.tsv, writes
out/hexagon/CHECK_PARTS.tsv, and prints `complete (hexagon parts)` only when every part of every volume below is there
and passes every test, hexagon_part_check.py (beside this file) included. Otherwise it lists each problem.
Since message 004: Hexagon's review limit is the text, at most 780,000 bytes of `pdftotext PART.pdf -` (default mode), with a PDF
of at most 2,100,000 bytes; the 250-page and 1,600,000-byte bounds of message 003 are withdrawn.
"""
import csv, hashlib, json, os, re, subprocess, sys

VOLUMES = ["I", "II", "III", "IV", "VI", "VII", "VIII", "IX"]
RECORDS = {"I": "2612.00714", "II": "2612.00729", "III": "2612.00826", "IV": "2612.00742", "VIII": "2612.00743", "IX": "2612.00744"}
MAX_TEXT = 780000
MAX_BYTES = 2100000
PART_CHECK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hexagon_part_check.py")
PARTS_COLS = ["part", "volume", "number", "of", "record", "title", "works", "original_pdf_pages", "english_pdf_pages",
              "german_pdf_pages", "pdf_pages", "pdf_bytes", "pdf_sha256", "built_utc", "checked_by"]
META_KEYS = ["title", "abstract", "comments", "tags", "mscCodes", "subject", "crossListSubjects", "provenance", "aiSystems",
             "license", "authorshipMode", "humanUnderstanding"]
WORDS_COLS = ["language", "words_in_part_pdf", "words_in_source", "differences", "reason"]
COVER_COLS = ["language", "words_whole_volume", "words_all_parts", "differences", "reason"]
RENDER_COLS = ["pdf_page", "why", "what_was_seen"]
LANGS = {"original", "english", "german"}
FONT_EXT = {".pfb", ".pfa", ".tfm", ".enc", ".otf", ".ttf", ".vf", ".pk", ".mf", ".afm"}


def rows(path, cols):
    with open(path, encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh, delimiter="\t")
        return list(r), [c for c in cols if c not in (r.fieldnames or [])]


def pdf_pages(path):
    try:
        from pypdf import PdfReader
        return len(PdfReader(path).pages)
    except Exception:
        return len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", open(path, "rb").read()))


def log_problems(path):
    text = open(path, encoding="latin-1").read()
    out = ["error: " + m.group(1)[:90] for m in re.finditer(r"^! (.*)$", text, re.M)]
    if re.search(r"There were undefined references|Reference `[^']*' on page \d+\s*undefined|Citation `[^']*' on page \d+\s*undefined", text):
        out.append("undefined references")
    worst = max([float(m.group(1)) for m in re.finditer(r"Overfull \\[hv]box \(([\d.]+)pt too (?:wide|high)\)", text)] or [0.0])
    if worst > 2.0:
        out.append("an overfull box of %.1fpt (bound 2pt)" % worst)
    return out


def counts_ok(path, cols, total_col, bad, name):
    if not os.path.isfile(path):
        bad(name + " missing")
        return
    r, miss = rows(path, cols)
    if miss:
        bad(name + " lacks the columns " + ", ".join(miss))
        return
    if {x["language"].strip() for x in r} != LANGS:
        bad(name + " does not have one row each for original, english and german")
    for x in r:
        d = x["differences"].strip()
        if not d.isdigit():
            bad("%s: differences of %s is not a number" % (name, x["language"]))
        elif int(d) > 0 and not x["reason"].strip():
            bad("%s: %s differences in %s without the reason" % (name, d, x["language"]))
        if not x[total_col].strip().isdigit():
            bad("%s: %s of %s is not a number" % (name, total_col, x["language"]))


def check_part(out, row, problems):
    p = row["part"]
    d = os.path.join(out, "hexagon", p)

    def bad(msg):
        problems.append((p, msg))

    if p != "%s.%s" % (row["volume"], row["number"]):
        bad("the part id is not <volume>.<number>")
    if row["volume"] in RECORDS and row["number"] == "1" and RECORDS[row["volume"]] not in row["record"]:
        bad("Part 1 goes up as version 2 of hexagon:%s; the record column says %r" % (RECORDS[row["volume"]], row["record"]))
    up = os.path.join(d, "upload")
    if not os.path.isfile(os.path.join(up, "main.tex")):
        bad("upload/main.tex missing")
    for root, _, files in os.walk(up):
        for f in files:
            if os.path.splitext(f)[1].lower() in FONT_EXT:
                bad("a font file in upload/ (Hexagon refuses them): " + f)
    fa = os.path.join(up, "FROM_ATTACHMENTS.tsv")
    if os.path.isfile(fa):
        r, miss = rows(fa, ["path_in_upload", "path_in_attachments", "sha256"])
        if miss:
            bad("FROM_ATTACHMENTS.tsv lacks the columns " + ", ".join(miss))
    pdf = os.path.join(d, p + ".pdf")
    if not os.path.isfile(pdf):
        bad(p + ".pdf missing")
    else:
        n, size = pdf_pages(pdf), os.path.getsize(pdf)
        h = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
        if size > MAX_BYTES:
            bad("%d bytes (bound %d)" % (size, MAX_BYTES))
        if row["pdf_sha256"].strip().lower() != h:
            bad("pdf_sha256 in PARTS.tsv is not the SHA-256 of the PDF")
        if row["pdf_pages"].strip() != str(n) or row["pdf_bytes"].strip() != str(size):
            bad("pdf_pages or pdf_bytes in PARTS.tsv is not the PDF's")
        try:
            tb = len(subprocess.run(["pdftotext", pdf, "-"], capture_output=True).stdout)
            if tb > MAX_TEXT:
                bad("%d bytes of text (bound %d, pdftotext in its default mode)" % (tb, MAX_TEXT))
        except FileNotFoundError:
            bad("pdftotext is not available (poppler-utils): the text bound cannot be checked")
        if not os.path.isfile(PART_CHECK):
            bad("hexagon_part_check.py is not beside check_hexagon_parts.py")
        elif os.path.isfile(os.path.join(d, "HEXAGON_METADATA.json")):
            r2 = subprocess.run([sys.executable, PART_CHECK, pdf, os.path.join(d, "HEXAGON_METADATA.json"), "--max-text", str(MAX_TEXT),
                                 "--max-pdf", str(MAX_BYTES), "--edition"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            for ln in (r2.stdout or "").splitlines():
                if ln.startswith("FAIL "):
                    bad("hexagon_part_check: " + ln[5:])
            if r2.returncode != 0 and "FAIL " not in (r2.stdout or ""):
                bad("hexagon_part_check.py did not run: " + (r2.stderr or "")[-200:])
    log = os.path.join(d, p + ".log")
    if not os.path.isfile(log):
        bad(p + ".log missing")
    else:
        for x in log_problems(log):
            bad("final build: " + x)
    mj = os.path.join(d, "HEXAGON_METADATA.json")
    m = None
    if not os.path.isfile(mj):
        bad("HEXAGON_METADATA.json missing")
    else:
        try:
            m = json.load(open(mj, encoding="utf-8"))
        except Exception as e:
            bad("HEXAGON_METADATA.json does not parse: %s" % e)
    if m is not None:
        for k in META_KEYS:
            if not m.get(k):
                bad("metadata: %s missing or empty" % k)
        ab = m.get("abstract") or ""
        if len(ab) > 1920:
            bad("the abstract has %d characters (bound 1,920)" % len(ab))
        if "\\" in ab or "$" in ab:
            bad("the abstract holds TeX, which Hexagon shows literally")
        if len(m.get("comments") or "") > 2000:
            bad("the comments have more than 2,000 characters")
        if len(m.get("tags") or []) > 10:
            bad("more than 10 tags")
        if len(m.get("mscCodes") or []) > 5:
            bad("more than 5 MSC codes")
        if m.get("license") != "CC0 1.0":
            bad("license is not CC0 1.0")
        for s in m.get("aiSystems") or []:
            name = s.get("model", "") if isinstance(s, dict) else str(s)
            if "effort" not in name and "Pro mode" not in name:
                bad("aiSystems names a model without its setting: " + name[:70])
        if "AI-assisted" in json.dumps(m, ensure_ascii=False):
            bad("the metadata says AI-assisted")
        if "Part %s of %s" % (row["number"], row["of"]) not in (m.get("title") or ""):
            bad("the title does not say Part %s of %s" % (row["number"], row["of"]))
    counts_ok(os.path.join(d, "WORDS.tsv"), WORDS_COLS, "words_in_part_pdf", bad, "WORDS.tsv")
    rd = os.path.join(d, "RENDERED.tsv")
    if not os.path.isfile(rd):
        bad("RENDERED.tsv missing")
    else:
        r, miss = rows(rd, RENDER_COLS)
        if miss:
            bad("RENDERED.tsv lacks the columns " + ", ".join(miss))
        else:
            if "1" not in {x["pdf_page"].strip() for x in r}:
                bad("RENDERED.tsv: the title page (PDF page 1) was not looked at")
            if any(not x["what_was_seen"].strip() for x in r):
                bad("RENDERED.tsv: a page without what was seen on it")


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__)
        sys.exit(2)
    out = a[1]
    only = a[a.index("--part") + 1] if "--part" in a else None
    pt = os.path.join(out, "hexagon", "PARTS.tsv")
    if not os.path.isfile(pt):
        print("out/hexagon/PARTS.tsv missing")
        sys.exit(1)
    r, miss = rows(pt, PARTS_COLS)
    if miss:
        print("PARTS.tsv lacks the columns", ", ".join(miss))
        sys.exit(1)
    problems = []
    if only:
        sel = [x for x in r if x["part"] == only]
        if not sel:
            print("PARTS.tsv has no row for", only)
            sys.exit(1)
        for x in sel:
            check_part(out, x, problems)
    else:
        for v in VOLUMES:
            vr = [x for x in r if x["volume"] == v]
            if not vr:
                problems.append((v, "no parts"))
                continue
            ofs = {x["of"].strip() for x in vr}
            n = int(next(iter(ofs))) if len(ofs) == 1 and next(iter(ofs)).isdigit() else -1
            if n < 0:
                problems.append((v, "the parts disagree on how many there are: %s" % sorted(ofs)))
            if sorted(x["number"].strip() for x in vr) != sorted(str(i) for i in range(1, n + 1)):
                problems.append((v, "the parts are not numbered 1 to %d, each once" % n))
            counts_ok(os.path.join(out, "hexagon", "COVERAGE_%s.tsv" % v), COVER_COLS, "words_whole_volume",
                      lambda msg, v=v: problems.append((v, msg)), "COVERAGE_%s.tsv" % v)
            for x in vr:
                check_part(out, x, problems)
        other = sorted({x["volume"] for x in r} - set(VOLUMES))
        if other:
            problems.append(("PARTS.tsv", "volumes outside this item: %s" % ", ".join(other)))
    with open(os.path.join(out, "hexagon", "CHECK_PARTS.tsv"), "w", encoding="utf-8", newline="") as fh:
        fh.write("part\tproblem\n" + "".join("%s\t%s\n" % x for x in problems))
    for x in problems:
        print("%s: %s" % x)
    if problems:
        print("not complete: %d problems" % len(problems))
        sys.exit(1)
    print("part %s passes" % only if only else "complete (hexagon parts)")


if __name__ == "__main__":
    main()
