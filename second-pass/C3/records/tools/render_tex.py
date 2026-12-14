"""Render every formula of a transcribed page, each on its own image, to set beside the scan (TRANSCRIPTION_RULES.md, rule 12).

   python render_tex.py PAGE.tex OUT_DIR --preamble common.tex [--engine xelatex|lualatex|pdflatex] [--dpi 600]

Finds every formula of PAGE.tex: inline ($...$, \\(...\\)), display ($$...$$, \\[...\\]) and the display environments (equation,
align, alignat, gather, multline, eqnarray, flalign, with or without *), and every tabular (tables are rendered too: their digits
are what rule 12 compares). Writes one PDF page per item with the volume's own preamble (its packages and macros, so that the
volume's commands render as in the book), and turns each page into OUT_DIR/f_NNN.png at the given resolution (default 600 dpi; a
Göttingen scan is 400 or 600 dpi, so the rendering and the scan come out at comparable sizes); OUT_DIR/formulas.tsv lists each
item: number, kind, line of PAGE.tex, the LaTeX. Compare each image with the close-up of the same formula on the scan, sign by sign.

The preamble is the volume's common.tex (or its main file's preamble); its \\documentclass line is replaced. Use the engine the
volume builds with (its BUILD.txt): xelatex for the volumes that load fontspec. Written for the Gauss finishing task by Claude
Opus 5.5 (Anthropic) at effort max, 7 Dec 2026."""
import pathlib
import re
import shutil
import subprocess
import sys

ENVS = r"equation|align|alignat|gather|multline|eqnarray|flalign"
ITEM = re.compile(
    r"(?<!\\)\$\$(?P<dd>.+?)(?<!\\)\$\$"
    r"|(?<!\\)\\\[(?P<br>.+?)(?<!\\)\\\]"
    r"|\\begin\{(?P<env>(?:" + ENVS + r")\*?)\}(?P<eb>.*?)\\end\{(?P=env)\}"
    r"|\\begin\{tabular\}(?P<tb>.*?)\\end\{tabular\}"
    r"|(?<!\\)\\\((?P<pa>.+?)(?<!\\)\\\)"
    r"|(?<![\\$])\$(?P<d>(?:\\.|[^$\\])+?)\$",
    re.S)


def items(t):
    t = re.sub(r"(?<!\\)%[^\n]*", "", t)
    out = []
    for m in ITEM.finditer(t):
        line = t.count("\n", 0, m.start()) + 1
        if m.group("dd") is not None:
            out.append(("display", line, r"\[" + m.group("dd") + r"\]"))
        elif m.group("br") is not None:
            out.append(("display", line, r"\[" + m.group("br") + r"\]"))
        elif m.group("env") is not None:
            out.append(("display", line, m.group(0)))
        elif m.group("tb") is not None:
            out.append(("table", line, m.group(0)))
        elif m.group("pa") is not None:
            out.append(("inline", line, r"\(" + m.group("pa") + r"\)"))
        else:
            out.append(("inline", line, "$" + m.group("d") + "$"))
    return out


def preamble(path):
    t = pathlib.Path(path).read_text(encoding="utf-8")
    t = t.split(r"\begin{document}")[0]
    t = re.sub(r"\\documentclass(\[[^\]]*\])?\{[^}]*\}", "", t)
    # page layout and headers are not needed for single formulas
    t = re.sub(r"\\usepackage(\[[^\]]*\])?\{geometry\}", "", t)
    return t


def main():
    args = sys.argv[1:]
    page, outd = pathlib.Path(args[0]), pathlib.Path(args[1])
    opt = {args[i]: args[i + 1] for i in range(2, len(args) - 1) if args[i].startswith("--")}
    engine = opt.get("--engine", "xelatex")
    dpi = opt.get("--dpi", "600")
    outd.mkdir(parents=True, exist_ok=True)
    its = items(page.read_text(encoding="utf-8"))
    body = []
    for k, (kind, line, tex) in enumerate(its, 1):
        if kind == "inline":
            body.append(r"\begin{preview}" + tex + r"\end{preview}")
        else:
            body.append(r"\begin{preview}\begin{minipage}{\linewidth}" + tex + r"\end{minipage}\end{preview}")
    doc = (r"\documentclass[11pt]{article}" + "\n" + preamble(opt["--preamble"]) +
           "\n" + r"\usepackage[active,tightpage]{preview}\setlength\PreviewBorder{4pt}\pagestyle{empty}" + "\n" +
           r"\begin{document}" + "\n" + "\n\n".join(body) + "\n" + r"\end{document}" + "\n")
    work = outd / "_render"
    work.mkdir(exist_ok=True)
    (work / "f.tex").write_text(doc, encoding="utf-8")
    pre = pathlib.Path(opt["--preamble"]).parent
    for f in pre.glob("*"):       # local style files and fonts the preamble may need
        if f.suffix in (".sty", ".tex", ".otf", ".ttf", ".cls") and f.name != "f.tex":
            shutil.copy(f, work / f.name)
    r = subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error", "f.tex"], cwd=work, capture_output=True, text=True,
                       errors="replace")
    if r.returncode != 0 or not (work / "f.pdf").exists():
        print("render failed; see", work / "f.log")
        sys.exit(1)
    subprocess.run(["pdftoppm", "-r", dpi, "-gray", "-png", "f.pdf", "page"], cwd=work, check=True)
    pngs = sorted(work.glob("page*.png"))
    rows = ["n\tkind\tline\tlatex\timage"]
    for k, ((kind, line, tex), png) in enumerate(zip(its, pngs), 1):
        dst = outd / ("f_%03d.png" % k)
        shutil.move(str(png), dst)
        rows.append("%d\t%s\t%d\t%s\t%s" % (k, kind, line, tex.replace("\t", " ").replace("\n", " "), dst.name))
    (outd / "formulas.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(len(its), "items rendered ->", outd)


if __name__ == "__main__":
    main()
