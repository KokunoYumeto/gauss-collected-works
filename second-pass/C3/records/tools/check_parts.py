"""Checks a translated part of Gauss's Werke against the source part it translates (fork 2, Claude Opus 5.5 at effort max, 7 Dec 2026;
after tools/check_pages.py of the archive prompts). Compared: the page markers (\\SourceLeaf), the formulas (the words inside \\text,
\\mathrm and the like are left out: they are translated), the environments, the drawings (tikz and picture code), labels and
references, footnote counts, and the balance of braces. The number of lines is a note, not a failure (keep one line of the
translation for each line of the source).
   python check_parts.py SOURCE_DIR TRANSLATION_DIR [REPORT.tsv]     (both folders hold parts/*.tex under the same names)
   python check_parts.py SOURCE_DIR TRANSLATION_DIR [REPORT.tsv] --by-page
        for a translation laid out in other files than its source (Volumes I-IX): both trees are cut at their \\SourceLeaf markers
        and compared scan page by scan page.
Prints one line for each part that fails and a summary; with REPORT.tsv it writes every part's result."""
import collections
import pathlib
import re
import sys

# a backslash before \[, \( or $ is a line break with spacing (\\[3pt]) or a literal dollar, not mathematics (7 Dec: the check of our
# Volume VIII English took \\[3pt] for a display)
MATH = re.compile(r"(?<!\\)\$\$.*?(?<!\\)\$\$|(?<!\\)\$(?:\\.|[^$\\])*\$|(?<!\\)\\\[.*?(?<!\\)\\\]|(?<!\\)\\\(.*?(?<!\\)\\\)|"
                  r"\\begin\{(equation|align|alignat|gather|multline|aligned|array|eqnarray|split|cases|matrix|pmatrix|bmatrix|"
                  r"vmatrix)\*?\}.*?\\end\{\1\*?\}", re.S)
DRAW = re.compile(r"\\begin\{(tikzpicture|tikzcd|picture)\}.*?\\end\{\1\}", re.S)
LEAF = re.compile(r"\\SourceLeaf\{[^}]*\}")
ENV = re.compile(r"\\(begin|end)\{([^}]*)\}")
REFS = re.compile(r"\\(label|ref|eqref|pageref|hypertarget|hyperlink|cite[a-z]*)(?:\[[^\]]*\])?\{([^}]*)\}")
WORDY = re.compile(r"\\(?:text|mathrm|textrm|textit|textbf|textsc|mbox|hbox|operatorname|mathit|emph)\s*\{")
SIGN = re.compile(r"^\$?\s*[.,;:]?\s*\$?$")


def clean(t):
    return re.sub(r"(?<!\\)%[^\n]*", "", t).replace("\r\n", "\n")


def drop_words(s):
    out, i = [], 0
    while i < len(s):
        m = WORDY.match(s, i)
        if not m:
            out.append(s[i])
            i += 1
            continue
        d, j = 1, m.end()
        while j < len(s) and d:
            if s[j] == "\\":
                j += 2
                continue
            d += 1 if s[j] == "{" else -1 if s[j] == "}" else 0
            j += 1
        out.append("#")
        i = j
    return "".join(out)


def unwrap(s):
    """a formula without its delimiters: $...$, $$...$$, \\(...\\) and \\[...\\] count the same"""
    for a, b in (("$$", "$$"), ("\\[", "\\]"), ("\\(", "\\)"), ("$", "$")):
        if s.startswith(a) and s.endswith(b) and len(s) >= len(a) + len(b):
            return s[len(a):len(s) - len(b)]
    return s


def formulas(t):
    return collections.Counter(drop_words(unwrap(re.sub(r"\s+", "", m.group(0)))) for m in MATH.finditer(t))


def drawings(t):
    out = []
    for m in DRAW.finditer(t):
        s = m.group(0)
        while True:
            s2 = re.sub(r"\{[^{}]*\}", "", s)
            if s2 == s:
                break
            s = s2
        out.append(re.sub(r"\s+", "", s))
    return out


def compare(src, tr):
    bad = []
    src, tr = clean(src), clean(tr)
    if LEAF.findall(src) != LEAF.findall(tr):
        bad.append(("page markers", "%s / %s" % (LEAF.findall(src)[:4], LEAF.findall(tr)[:4])))
    fs, ft = formulas(src), formulas(tr)
    if fs != ft:
        gone, new = fs - ft, ft - fs
        bad.append(("formulas", "only in the source: %s; only in the translation: %s"
                    % ([k[:70] for k in list(gone)[:3]], [k[:70] for k in list(new)[:3]])))
    if ENV.findall(src) != ENV.findall(tr):
        bad.append(("environments", "the sequence of \\begin/\\end differs"))
    if drawings(src) != drawings(tr):
        bad.append(("drawings", "the drawing code differs"))
    if REFS.findall(src) != REFS.findall(tr):
        bad.append(("labels and references", "%s / %s" % (REFS.findall(src)[:3], REFS.findall(tr)[:3])))
    for k in ("footnote", "footnotemark", "footnotetext", "includegraphics", "pdfbookmark", "clearpage", "newpage"):
        a, b = len(re.findall(r"\\%s\b" % k, src)), len(re.findall(r"\\%s\b" % k, tr))
        if a != b:
            bad.append(("commands", "\\%s: source %d, translation %d" % (k, a, b)))
    if src.count("{") - src.count("}") != tr.count("{") - tr.count("}"):
        bad.append(("braces", "source %d, translation %d" % (src.count("{") - src.count("}"), tr.count("{") - tr.count("}"))))
    return bad


LEAFNUM = re.compile(r"\\SourceLeaf\{(\d+[a-z]?)\}")


INPUT = re.compile(r"\\(?:input|include|subfile)\{([^}]*)\}")


def reading_order(d):
    """the tree's text in reading order: from each main file (a .tex with \\begin{document}), every \\input and \\include
    expanded in place; files no main file reaches follow in name order"""
    d = pathlib.Path(d)
    seen, chunks = set(), []

    def expand(f):
        if f in seen or not f.exists():
            return ""
        seen.add(f)
        t = clean(f.read_text(encoding="utf-8", errors="replace"))

        def rep(m):
            name = m.group(1).strip()
            for base in (f.parent, d):
                p = base / name
                if not p.suffix:
                    p = p.with_suffix(".tex")
                if p.exists():
                    return "\n" + expand(p) + "\n"
            return m.group(0)
        return INPUT.sub(rep, t)
    mains = [f for f in sorted(d.rglob("*.tex")) if "\\begin{document}" in f.read_text(encoding="utf-8", errors="replace")]
    for m in mains:
        chunks.append(expand(m))
    for f in sorted(d.rglob("*.tex")):
        if f not in seen:
            chunks.append(expand(f))
    return "\n".join(chunks)


def pages(d):
    """the text of every scan page of a tree in reading order, cut at its \\SourceLeaf markers (for trees whose translation is
    laid out in other files than its source); text before the first marker is left out"""
    t = reading_order(d)
    out = collections.OrderedDict()
    ms = list(LEAFNUM.finditer(t))
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
        out.setdefault(m.group(1), []).append(t[m.start():end])
    return {k: "\n".join(v) for k, v in out.items()}


CONTENT_ENVS = re.compile(r"\\begin\{(tabular\*?|array|equation\*?|align\*?|alignat\*?|gather\*?|multline\*?|eqnarray\*?|"
                          r"cases|matrix|pmatrix|bmatrix|vmatrix|tikzpicture|picture|longtable)\}")


def compare_content(src, tr):
    """for --by-page: what a page says, not how its files are laid out (page breaks, bookmarks and wrapping environments are left
    out)"""
    bad = []
    fs, ft = formulas(src), formulas(tr)
    if fs != ft:
        gone, new = fs - ft, ft - fs
        bad.append(("formulas", "only in the source: %s; only in the translation: %s"
                    % ([k[:70] for k in list(gone)[:3]], [k[:70] for k in list(new)[:3]])))
    if collections.Counter(CONTENT_ENVS.findall(src)) != collections.Counter(CONTENT_ENVS.findall(tr)):
        bad.append(("environments", "tables, displays or drawings differ: %s / %s"
                    % (dict(collections.Counter(CONTENT_ENVS.findall(src))), dict(collections.Counter(CONTENT_ENVS.findall(tr))))))
    if drawings(src) != drawings(tr):
        bad.append(("drawings", "the drawing code differs"))
    for k in ("footnote", "footnotemark", "footnotetext", "includegraphics"):
        a, b = len(re.findall(r"\\%s\b" % k, src)), len(re.findall(r"\\%s\b" % k, tr))
        if a != b:
            bad.append(("commands", "\\%s: source %d, translation %d" % (k, a, b)))
    return bad


def by_page(S, T, report):
    """--by-page: compare the two trees scan page by scan page"""
    ps, pt = pages(S), pages(T)
    rows, fails = [], 0
    for k in ps:
        if k not in pt:
            rows.append(("page " + k, "NO TRANSLATION", "", ""))
            fails += 1
            continue
        bad = compare_content(ps[k], pt[k])
        rows.append(("page " + k, "OK" if not bad else "; ".join(x[0] for x in bad), " | ".join(x[1] for x in bad), ""))
        fails += bool(bad)
        if bad:
            print(rows[-1])
    for k in pt:
        if k not in ps:
            rows.append(("page " + k, "ONLY IN THE TRANSLATION", "", ""))
            fails += 1
    if report:
        pathlib.Path(report).write_text("part\tresult\tdetail\tnote\n" + "".join("\t".join(x.replace("\t", " ") for x in r) + "\n"
                                                                              for r in rows), encoding="utf-8", newline="\n")
    print(len(ps), "pages;", fails, "to look at")


if __name__ == "__main__":
    if "--by-page" in sys.argv:
        a = [x for x in sys.argv[1:] if x != "--by-page"]
        by_page(a[0], a[1], a[2] if len(a) > 2 else None)
        sys.exit(0)
    S, T = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    rows, fails, n, nl = [], 0, 0, 0
    for f in sorted(S.rglob("*.tex")):
        rel = f.relative_to(S)
        e = T / rel
        n += 1
        if not e.exists():
            rows.append((rel.as_posix(), "NO TRANSLATION", "", ""))
            fails += 1
            continue
        a, b = f.read_text(encoding="utf-8", errors="replace"), e.read_text(encoding="utf-8", errors="replace")
        bad = compare(a, b)
        la, lb = len(clean(a).split("\n")), len(clean(b).split("\n"))
        note = "" if la == lb else "lines: source %d, translation %d" % (la, lb)
        nl += la != lb
        rows.append((rel.as_posix(), "OK" if not bad else "; ".join(x[0] for x in bad), " | ".join(x[1] for x in bad), note))
        fails += bool(bad)
        if bad:
            print(rows[-1])
    if len(sys.argv) > 3:
        pathlib.Path(sys.argv[3]).write_text("part\tresult\tdetail\tnote\n" + "".join("\t".join(x.replace("\t", " ") for x in r) + "\n"
                                                                                        for r in rows), encoding="utf-8", newline="\n")
    print(n, "parts;", fails, "to look at;", nl, "with another number of lines (a note)")
