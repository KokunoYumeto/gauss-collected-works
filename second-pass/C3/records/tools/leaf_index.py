"""Aligns the editions of one volume of Gauss's Werke by their page markers (fork 2, Claude Opus 5.5 at effort max, 7 Dec 2026). Every
edition of a volume (the original-language text, the English, the modern German) marks the start of each page of the printed volume
with \\SourceLeaf{N}, N being the page of the witness scan. This script reads each edition in reading order (from its main file,
every \\input and \\include expanded in place, then any file no main file reaches), cuts it at those markers and writes, for every
page, the text of each edition side by side, so that a term can be followed from the source into both translations.
   python leaf_index.py ORIGINAL_DIR ENGLISH_DIR GERMAN_DIR OUT.tsv        (any of the three may be '-' when an edition is missing)
OUT.tsv: page, then for each edition its text (newlines as ' / '). A page that has a text in the original but none in a translation is
a gap of that translation; the script prints the gaps at the end."""
import collections
import pathlib
import re
import sys

LEAF = re.compile(r"\\SourceLeaf\{(\d+)[a-z]?\}")
INPUT = re.compile(r"\\(?:input|include|subfile)\{([^}]*)\}")


def clean(t):
    return re.sub(r"(?<!\\)%[^\n]*", "", t).replace("\r\n", "\n")


def reading_order(d):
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


def split(d):
    """page -> list of texts, in reading order"""
    out = collections.OrderedDict()
    if d == "-":
        return out
    t = reading_order(d)
    ms = list(LEAF.finditer(t))
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(t)
        out.setdefault(int(m.group(1)), []).append(t[m.end():end].strip())
    return out


if __name__ == "__main__":
    o, e, g, path = sys.argv[1:5]
    eds = [split(o), split(e), split(g)]
    leaves = sorted(set().union(*[set(x) for x in eds]))
    rows = ["page\toriginal\tenglish\tgerman"]
    gaps = {"english": [], "german": []}
    for n in leaves:
        cells = []
        for ed in eds:
            cells.append(" / ".join(ed.get(n, [])).replace("\t", " ").replace("\n", " / "))
        rows.append("%d\t%s" % (n, "\t".join(cells)))
        if eds[0].get(n):
            for k, ed in (("english", eds[1]), ("german", eds[2])):
                if (e if k == "english" else g) != "-" and not ed.get(n):
                    gaps[k].append(n)
    pathlib.Path(path).write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(len(leaves), "pages;", sum(1 for n in leaves if eds[0].get(n)), "in the original;",
          "gaps: english %d %s, german %d %s" % (len(gaps["english"]), gaps["english"][:12], len(gaps["german"]), gaps["german"][:12]))
