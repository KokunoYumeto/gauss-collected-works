"""The page check of our Gauss edition (written for GAUSS_FINISH_ALL; used by GAUSS_STANDARD_CHECK, 9 Dec 2026): every scan page of every edition of every volume, read for what leaves a page not done.

   python tools/check_pages.py PACKAGE_DIR OUT_DIR [REPORT.tsv] [--volume V]

PACKAGE_DIR is the unpacked package as attached (repo/, records/, ...); OUT_DIR is your output tree (out/repo/ laid over repo/, the
records in out/). The editions are those of out/EDITIONS.tsv, and before that file exists the folders of records/VOLUMES.tsv. Each
edition is read as it is built: every main file (a .tex with \\begin{document}), up to its \\end{document}, with its \\input and
\\include expanded in place; the text is cut at the \\SourceLeaf markers. Each scan page is checked for:

  no-text          a page with its \\SourceLeaf marker and nothing else (no word, number, formula, drawing or image), where
                   out/PAGE_RECORD.tsv does not record the page as blank, a cover, a binding or a plate
  image-of-scan    an \\includegraphics of a scan or of a cut from one (a path under scans/ or scans_second/, a scan page's name)
  image-unlisted   an \\includegraphics of a file that out/ILLUSTRATIONS.tsv does not list as a portrait, plate, map or facsimile of
                   handwriting
  image-only       a page whose content is an image and almost no text, other than a portrait, plate or map so listed; a facsimile
                   of handwriting without its text transcribed
  unicode-math     a sign of mathematics written as a Unicode character outside math mode: an operator or relation (∫ ≤ ≠ ± × −),
                   a superscript or subscript digit (x² x₁), or a single Greek letter (β Scorpii is written $\\beta$ Scorpii; a Greek
                   word of two letters or more is Greek text and is not flagged)
  placeholder      text standing for text that is not there: TODO, TBD, FIXME, "lorem ipsum"; a line or a table cell that says only
                   "unchanged", "see above", "as in the original", "not translated", "omitted" or the like; omission marks [...]
                   that the attached transcription of the page (or, in a translation, the original page) does not have
  not-translated   a page of the English or German edition still in the language of a source page in another language (the same
                   words as the original page, or a share of Latin, German, French or English function words that only text in
                   that language has); in the German edition, the old spelling kept (daß, muß, seyn, Theil, giebt, nemlich, ...)
  short            a page of the English or German edition with much less text than the original page (a summary, a sample or an
                   omission)
  missing-page     a scan page that the original edition has, with text on it, and a translation lacks
  no-markers       an edition with no \\SourceLeaf marker at all, whose pages therefore cannot be checked
  unreached-part   a .tex file with \\SourceLeaf markers that no main file of its edition inputs: its pages are not in the book
And, not a defect in itself but listed for us to look at: image-added, an image that the attached edition does not have.

REPORT.tsv (default out/CHECK_PAGES.tsv) has one row for each defect found: volume, edition, scan page, kind, text, exception. An
exception is a row of out/CHECK_PAGES_EXCEPTIONS.tsv (volume, edition, scan page, kind, text, reason): text is the text the report
prints for that place, and reason says, in your own words for that place, why the printed page requires what the check flags (a
Greek letter the page prints as a word, an omission mark the page prints, a list of French titles a translation keeps in French). A
reason text used on more than three rows covers none of them. The exit status is 0 only when every defect has its exception.

Written for the Gauss finishing task by Claude Opus 5.5 (Anthropic) at effort max, 8 Dec 2026; calibrated on the attached edition."""
import collections
import csv
import pathlib
import posixpath
import re
import sys

LEAF = re.compile(r"\\SourceLeaf\{(\d+)[a-z]?\}")
INPUT = re.compile(r"\\(?:input|include|subfile)\{([^}]*)\}")
MATH = re.compile(r"(?<!\\)\$\$.*?(?<!\\)\$\$|(?<!\\)\$(?:\\.|[^$\\])*\$|(?<!\\)\\\[.*?(?<!\\)\\\]|(?<!\\)\\\(.*?(?<!\\)\\\)|"
                  r"\\begin\{(equation|align|alignat|gather|multline|aligned|array|eqnarray|split|cases|matrix|pmatrix|bmatrix|"
                  r"vmatrix|math|displaymath)\*?\}.*?\\end\{\1\*?\}", re.S)
DRAW = re.compile(r"\\begin\{(tikzpicture|tikzcd|picture|pspicture)\}.*?\\end\{\1\}", re.S)
GRAPHICS = re.compile(r"\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}")
GREEK_ZONES = re.compile(r"\\begin\{otherlanguage\*?\}\{(?:ancient|poly)?greek\}.*?\\end\{otherlanguage\*?\}|"
                         r"\\foreignlanguage\{(?:ancient|poly)?greek\}\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}|"
                         r"\\textgreek\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}|\\begin\{greek\}.*?\\end\{greek\}", re.S)
# spacing and line breaks with their lengths, which are not text of the page
SPACING = re.compile(r"\\\\\*?(?:\s*\[[^\]]*\])?|\\(?:hskip|vskip|kern|mkern|hspace|vspace|enspace|quad|qquad)\*?\s*"
                     r"(?:\{[^}]*\}|-?[\d.]+\s*(?:em|ex|pt|mm|cm|in|bp|sp|mu|dd|cc|pc)\b(?:\s*plus\s*[\d.]+\s*\w+)?(?:\s*minus\s*[\d.]+\s*\w+)?)?")
# commands whose arguments are not text of the page
NONTEXT = re.compile(r"\\(SourceLeaf|label|ref|eqref|pageref|cref|Cref|hypertarget|hyperlink|href|url|includegraphics|pdfbookmark|"
                     r"setcounter|addtocounter|setlength|addvspace|vspace|hspace|input|include|begin|end|thispagestyle|"
                     r"pagestyle|markboth|markright|addcontentsline|phantomsection|newcommand|renewcommand|providecommand|"
                     r"fontsize|selectfont|fontspec|setmainfont|newfontfamily|color|textcolor|colorbox|rule|raisebox|resizebox|"
                     r"scalebox|makebox|parbox|framebox|pdfliteral|special|pdfextension|BeginAccSupp|EndAccSupp|"
                     r"multicolumn|multirow|cline|cmidrule|arraystretch|tabcolsep)\*?(?![A-Za-z])")
ONE_ARG = {"begin", "end", "SourceLeaf", "label", "ref", "eqref", "pageref", "cref", "Cref", "input", "include", "thispagestyle",
           "pagestyle", "url", "includegraphics", "fontspec", "setmainfont", "pdfliteral", "special", "color", "selectfont"}
COMMAND = re.compile(r"\\[A-Za-z@]+\*?|\\.")

OPS = set("∫∬∭∮∑∏∐√∛∜∞∂∇±∓×÷⋅∘∙≤≥≦≧≨≩≪≫≠≈≅≃≡≢≐∝∼∽∈∉∋∌⊂⊃⊆⊇⊄⊅⊊⊋∪∩⊎∧∨¬∀∃∄∅→←↑↓↔⇒⇐⇔↦⟶⟵⟹⟸⟺ℕℤℚℝℂ∠∡⊥∥∦⊕⊗⊙⊖≺≻⪯⪰−")
SUPSUB = set("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁱⁿ₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₔₕₖₗₘₙₚₛₜ")
GREEK_LETTER = re.compile(r"[\u0370-\u03FF\u1F00-\u1FFF][\u0300-\u036F]*")
GREEK_RUN = re.compile(r"(?:[\u0370-\u03FF\u1F00-\u1FFF][\u0300-\u036F]*)+")

PLACEHOLDER_ANYWHERE = re.compile(r"\b(?:TODO|TBD|FIXME|PLACEHOLDER|lorem ipsum)\b")
PLACEHOLDER_ALONE = re.compile(
    r"^\W*(?:unchanged|unverändert|see above|as above|same as above|siehe oben|wie oben|as in the (?:original|source)|"
    r"same as (?:the )?(?:original|source)|see (?:the )?(?:original|source|scan)|siehe (?:das )?(?:original|scan|vorlage)|"
    r"wie im original|not (?:yet )?(?:transcribed|translated)|nicht (?:übersetzt|transkribiert)|untranslated|to be (?:transcribed|"
    r"translated)|translation follows|omitted|ausgelassen|text omitted|table omitted|rest as (?:above|in the original))\W*$", re.I)
OMISSION = re.compile(r"\[\s*(?:\.\s*){3,}\]|\[\s*…\s*\]")

LATIN = set("et est sunt quod quae qui quam cum ad ut enim autem igitur vel sive seu erit esse hinc atque eius ita etiam sed non nam "
            "ex ab sit fiet inter ubi nisi tamen quoque eorum eam eum hic haec hoc ergo quia unde quum sint erunt adeoque proinde "
            "quibus quas quos simul pro sub".split())
GERMAN = set("und der das ist nicht mit zu den dem des ein eine einer eines einem auch sich auf für wird werden sind als aus bei "
             "nach wie oder aber wir ich sie es durch daß dass welche welcher welches welchen diese dieser dieses noch nur zwischen "
             "seyn sein hat haben wenn im vom zum zur beim habe würde wurde waren kann können muss muß soll sollte über unter an "
             "was man so also die von am war".split())
FRENCH = set("le la les des une que dans pour sur par pas ce cette sont avec du au aux ou mais nous vous il elle sa ses leur été "
             "être fait peut entre".split())
ENGLISH = set("the of and is which that with from this are be by we it as for to on these those its has have would there their "
              "been were not or but into than".split())
# words of the German set that English text has too, and of the English set that German text has too
EN_SHARED = set("an was man so also die von am war in hat".split())
OLD_GERMAN = re.compile(r"\b(?:daß|muß|seyn|[Tt]heil\w*|giebt|[Uu]rtheil\w*|nemlich|Hofrath\w*|bey|Uebereinstimmung|überdieß|"
                        r"[Ww]erth\w*|Rath)\b")
WORD = re.compile(r"[^\W\d_]{2,}")


def tsv(p):
    if not p.exists():
        return None
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def clean(t):
    return re.sub(r"(?<!\\)%[^\n]*", "", t).replace("\r\n", "\n")


def overlay(pkg, out):
    """path -> file, the edition after the run (repo/ with out/repo/ laid over it, minus out/DELETED.tsv)"""
    files = {}
    for base in (pkg / "repo", out / "repo"):
        if base.exists():
            for f in base.rglob("*"):
                if f.is_file():
                    files[f.relative_to(base).as_posix()] = f
    for r in tsv(out / "DELETED.tsv") or []:
        files.pop(r.get("path", ""), None)
    return files


def attached(pkg):
    return {f.relative_to(pkg / "repo").as_posix(): f for f in (pkg / "repo").rglob("*") if f.is_file()}


def editions(pkg, out):
    eds = tsv(out / "EDITIONS.tsv")
    if eds:
        return {(r.get("volume"), r.get("edition")): (r.get("folder") or "").strip("/") for r in eds if (r.get("folder") or "").strip()}
    res = {}
    for v in tsv(pkg / "records" / "VOLUMES.tsv") or []:
        for ed, col in (("original", "original in repo/"), ("english", "English in repo/"), ("german", "German in repo/")):
            f = (v.get(col) or "").strip()
            if f and not f.startswith("("):
                res[(v["volume"], ed)] = f.strip("/")
    return res


def reading_order(files, folder):
    """(the text of the edition as it is built: every main file up to its \\end{document}, with its \\input and \\include
    expanded in place; the .tex files with \\SourceLeaf markers that no main file reaches)"""
    tex = {p: f for p, f in files.items() if p.startswith(folder + "/") and p.endswith(".tex")}
    text = {p: clean(f.read_text(encoding="utf-8", errors="replace")) for p, f in tex.items()}
    seen = set()

    def resolve(name, cur):
        for base in (posixpath.dirname(cur), folder):
            p = posixpath.normpath(posixpath.join(base, name.strip()))
            for c in ((p + ".tex", p) if not p.endswith(".tex") else (p,)):
                if c in text:
                    return c
        return None

    def expand(p):
        if p in seen:
            return ""
        seen.add(p)

        def rep(m):
            q = resolve(m.group(1), p)
            return "\n" + expand(q) + "\n" if q else m.group(0)
        return INPUT.sub(rep, text[p])
    chunks = []
    for m in [p for p in sorted(text) if "\\begin{document}" in text[p]]:
        body = expand(m)
        chunks.append(body.split("\\end{document}")[0])
    unreached = [p for p in sorted(text) if p not in seen and LEAF.search(text[p])]
    return "\n".join(chunks), unreached


def cut_pages(t):
    out = collections.OrderedDict()
    ms = list(LEAF.finditer(t))
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
        out.setdefault(int(m.group(1)), []).append(t[m.start():end])
    return {k: "\n".join(v) for k, v in out.items()}


def drop_args(t):
    """remove the commands of NONTEXT with their optional and braced arguments"""
    out, i = [], 0
    while True:
        m = NONTEXT.search(t, i)
        if not m:
            out.append(t[i:])
            break
        out.append(t[i:m.start()])
        j, n = m.end(), 0
        while j < len(t) and n < 3:
            k = j
            while k < len(t) and t[k] in " \t":
                k += 1
            if k >= len(t) or t[k] not in "[{":
                break
            opener = t[k]
            close = "]" if opener == "[" else "}"
            d, k2 = 0, k
            while k2 < len(t):
                ch = t[k2]
                if ch == "\\":
                    k2 += 2
                    continue
                if ch == opener:
                    d += 1
                elif ch == close:
                    d -= 1
                    if d == 0:
                        break
                k2 += 1
            j = k2 + 1
            if opener == "{":
                n += 1
                if m.group(1) in ONE_ARG:
                    break
        i = j
    return "".join(out)


def page_parts(raw):
    """(the page's text without mathematics, commands and spacing; its mathematics; its drawings; its images)"""
    graphics = GRAPHICS.findall(raw)
    drawings = [m.group(0) for m in DRAW.finditer(raw)]
    t = DRAW.sub(" ", raw)
    t = GREEK_ZONES.sub(" ", t)
    maths = [m.group(0) for m in MATH.finditer(t)]
    t = MATH.sub(" ", t)
    t = SPACING.sub(" ", t)
    t = drop_args(t)
    t = COMMAND.sub(" ", t)
    t = t.replace("{", " ").replace("}", " ").replace("~", " ")
    t = re.sub(r"-?\d*\.?\d+\s*(?:em|ex|pt|mm|cm|bp|sp|mu|dd|pc)\b", " ", t)
    return t, maths, drawings, graphics


def lines_and_cells(raw):
    """the page's lines and table cells, each without mathematics, commands and spacing"""
    t = SPACING.sub("\n", MATH.sub(" ", DRAW.sub(" ", raw)))
    for line in t.split("\n"):
        for cell in re.split(r"(?<!\\)&", line):
            c = COMMAND.sub(" ", drop_args(cell)).replace("{", " ").replace("}", " ")
            c = re.sub(r"\s+", " ", c).strip()
            if c:
                yield c


def words(t):
    return [w.lower() for w in WORD.findall(GREEK_RUN.sub(" ", t))]


def letters(t):
    return sum(ch.isalpha() for ch in t)


def share(ws, vocab):
    return sum(w in vocab for w in ws) / len(ws) if ws else 0.0


def language(ws):
    """the language of a page of the original, by its function words: latin, german, french, english, or '' for too few words"""
    if len(ws) < 15:
        return ""
    s = {"latin": share(ws, LATIN), "german": share(ws, GERMAN - EN_SHARED), "french": share(ws, FRENCH),
         "english": share(ws, ENGLISH)}
    best = max(s, key=s.get)
    return best if s[best] >= 0.05 else ""


def check(pkg, out, only=None):
    files = overlay(pkg, out)
    orig_files = attached(pkg)
    eds = editions(pkg, out)
    # GAUSS_STANDARD_CHECK (9 Dec 2026): the pages with no translation yet in a language are not 'missing pages' of that edition
    untranslated = {(r.get("volume"), r.get("scan page"), r.get("language")) for r in tsv(pkg / "records" / "UNTRANSLATED.tsv") or []}
    rec = {(r.get("volume"), r.get("scan page")): r for r in tsv(out / "PAGE_RECORD.tsv") or []}
    ill = {(r.get("file") or "").strip(): (r.get("kind") or "").strip() for r in tsv(out / "ILLUSTRATIONS.tsv") or []}
    vols = [v["volume"] for v in tsv(pkg / "records" / "VOLUMES.tsv") or []]
    defects, read = [], collections.Counter()
    pages_of = {}
    for vol in vols:
        if only and vol != only:
            continue
        for ed in ("original", "english", "german"):
            folder = eds.get((vol, ed))
            if not folder:
                continue
            body, unreached = reading_order(files, folder)
            pages_of[(vol, ed)] = cut_pages(body)
            read[(vol, ed)] = len(pages_of[(vol, ed)])
            if not pages_of[(vol, ed)]:
                defects.append((vol, ed, "", "no-markers", "%s has no \\SourceLeaf marker" % folder))
            for p in unreached:
                defects.append((vol, ed, "", "unreached-part", p))
        if eds.get((vol, "original")):
            pages_of[(vol, "attached")] = cut_pages(reading_order(orig_files, eds[(vol, "original")])[0])
    for vol in vols:
        if only and vol != only:
            continue
        orig = pages_of.get((vol, "original"), {})
        att = pages_of.get((vol, "attached"), {})
        for ed in ("original", "english", "german"):
            pages = pages_of.get((vol, ed))
            if pages is None:
                continue
            folder = eds[(vol, ed)]
            for n, raw in pages.items():
                def add(kind, text):
                    defects.append((vol, ed, str(n), kind, re.sub(r"\s+", " ", text).strip()[:300]))
                text, maths, drawings, graphics = page_parts(raw)
                kind = ((rec.get((vol, str(n))) or {}).get("kind") or "").strip()
                content = sum(ch.isalnum() for ch in text) + sum(len(m) for m in maths) + len(drawings) + len(graphics)
                if content == 0 and kind not in ("blank", "cover", "binding", "plate"):
                    add("no-text", "nothing on the page but its marker")
                for g in graphics:
                    path = posixpath.normpath(posixpath.join(folder, g))
                    low = g.lower()
                    if not any(k in orig_files for k in (path, path + ".png", path + ".jpg", path + ".pdf")):
                        add("image-added", g)
                    if re.search(r"(^|/)scans?(_second)?/", low) or re.search(r"_s\d{3,4}(\b|_|\.)", low) or "scan" in low.split("/")[-1]:
                        add("image-of-scan", g)
                    keys = [path, path + ".png", path + ".jpg", path + ".pdf", g, posixpath.basename(g)]
                    listed = [ill[k] for k in keys if k in ill]
                    if not listed or listed[0] not in ("portrait", "plate", "map", "handwriting"):
                        add("image-unlisted", g)
                    elif listed[0] == "handwriting" and letters(text) < 40:
                        add("image-only", "facsimile of handwriting without its text transcribed: " + g)
                if graphics and letters(text) < 40:
                    kinds = [next((ill[k] for k in (posixpath.normpath(posixpath.join(folder, g)), g, posixpath.basename(g))
                                   if k in ill), "") for g in graphics]
                    if not all(k in ("portrait", "plate", "map") for k in kinds):
                        add("image-only", "the page is %s and %d letters of text" % (", ".join(graphics), letters(text)))
                bad = [ch for ch in text if ch in OPS or ch in SUPSUB]
                single = [m.group(0) for m in GREEK_RUN.finditer(text) if len(GREEK_LETTER.findall(m.group(0))) == 1]
                if bad or single:
                    signs = bad + single
                    i = min(text.find(s) for s in set(signs))
                    add("unicode-math", "%d signs outside math mode (%s): ...%s..." % (
                        len(signs), "".join(sorted(set(signs)))[:20], text[max(0, i - 40):i + 40]))
                for m in PLACEHOLDER_ANYWHERE.finditer(text):
                    add("placeholder", text[max(0, m.start() - 40):m.end() + 40])
                for c in lines_and_cells(raw):
                    if PLACEHOLDER_ALONE.match(c):
                        add("placeholder", c)
                if ed == "original":
                    extra = len(OMISSION.findall(raw)) - len(OMISSION.findall(att.get(n, "")))
                    if extra > 0:
                        add("placeholder", "%d omission marks [...] that the attached transcription of this page does not have" % extra)
                    continue
                o = orig.get(n)
                if o is None:
                    continue
                otext = page_parts(o)[0]
                ow, tw = words(otext), words(text)
                src = language(ow)
                extra = len(OMISSION.findall(raw)) - len(OMISSION.findall(o))
                if extra > 0:
                    add("placeholder", "%d omission marks [...] more than the original page" % extra)
                target = "english" if ed == "english" else "german"
                if len(ow) >= 25 and src and src != target and re.sub(r"\W+", "", otext) == re.sub(r"\W+", "", text):
                    add("not-translated", "the page's words are those of the %s original: %s" % (src, " ".join(tw[:20])))
                elif len(tw) >= 25:
                    if ed == "english":
                        foreign, own = share(tw, (LATIN | GERMAN | FRENCH) - ENGLISH - EN_SHARED), share(tw, ENGLISH)
                    else:
                        foreign, own = share(tw, (LATIN | FRENCH | ENGLISH) - GERMAN), share(tw, GERMAN)
                    if foreign >= 0.08 and foreign > own / 2:
                        add("not-translated", "%.0f%% of the words are function words of another language: %s" % (
                            100 * foreign, " ".join(tw[:20])))
                if ed == "german":
                    old = OLD_GERMAN.findall(text)
                    if old:
                        add("not-translated", "old spelling kept: " + ", ".join(old[:8]))
                lo, lt = letters(otext), letters(text)
                if lo >= 300 and lt < 0.55 * lo:
                    add("short", "%d letters of text against %d on the original page (%.0f%%)" % (lt, lo, 100 * lt / lo))
            if ed != "original":
                for n, o in orig.items():
                    if (vol, str(n), ed) in untranslated:
                        continue    # a page records/UNTRANSLATED.tsv lists as not translated yet in this language (GAUSS_STANDARD_CHECK)
                    if n not in pages and letters(page_parts(o)[0]) > 0:
                        defects.append((vol, ed, str(n), "missing-page", "the original has this page; this edition has no marker for it"))
    return defects, read


def evaluate(pkg, out, only=None):
    """(every defect with the reason of its exception or '', the defects left without one by kind, the pages read)"""
    defects, read = check(pkg, out, only)
    exc_rows = tsv(out / "CHECK_PAGES_EXCEPTIONS.tsv") or []
    norm = lambda s: re.sub(r"\s+", " ", s or "").strip()
    reasons = collections.Counter(norm(r.get("reason")).lower() for r in exc_rows)
    exc = {}
    for r in exc_rows:
        reason = norm(r.get("reason"))
        if reason and reasons[reason.lower()] <= 3:
            exc[(r.get("volume"), r.get("edition"), r.get("scan page"), r.get("kind"), norm(r.get("text")))] = reason
    rows, left = [], collections.Counter()
    for d in defects:
        e = exc.get(d)
        rows.append(d + (e or "",))
        if not e and d[3] not in INFORMATION:
            left[d[3]] += 1
    return rows, left, read


# kinds the report lists for us to look at, which are not defects in themselves
INFORMATION = {"image-added"}


def write_report(report, rows, left, read):
    report.parent.mkdir(parents=True, exist_ok=True)
    with open(report, "w", encoding="utf-8", newline="\n") as f:
        f.write("volume\tedition\tscan page\tkind\ttext\texception\n")
        for r in rows:
            f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in r) + "\n")
    print("pages read:", ", ".join("%s %s %d" % (v, e, n) for (v, e), n in sorted(read.items())))
    info = sum(1 for r in rows if r[3] in INFORMATION)
    print("defects without an exception: %d (%s); with an exception: %d; images the attached edition does not have: %d; report: %s" % (
        sum(left.values()), ", ".join("%s %d" % kv for kv in sorted(left.items())) or "none",
        len(rows) - info - sum(left.values()), info, report))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    if "--volume" in sys.argv:
        only = sys.argv[sys.argv.index("--volume") + 1]
        args = [a for a in args if a != only]
    pkg, out = pathlib.Path(args[0]), pathlib.Path(args[1])
    report = pathlib.Path(args[2]) if len(args) > 2 else out / "CHECK_PAGES.tsv"
    rows, left, read = evaluate(pkg, out, only)
    write_report(report, rows, left, read)
    sys.exit(1 if left else 0)


if __name__ == "__main__":
    main()
