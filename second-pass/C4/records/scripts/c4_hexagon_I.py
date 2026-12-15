#!/usr/bin/env python3
"""Build a current-overlay Hexagon Volume I part, preserving selected source text.

Adapted from the supplied build_hexagon_src.py / flatten_scan.py. The seven
Volume I selections use the planned work/article boundaries. Pass --part I.N.
Run with --stage or --build; without an option, stage and build. Unchanged
illustrations are referenced by FROM_ATTACHMENTS.tsv and linked only in the
temporary build tree, outside out/.
"""
import argparse
import csv
import fcntl
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[2]
NUMBER = 1
PART_ID = "I.1"
PART = ROOT / "out/hexagon/I.1"
UPLOAD = PART / "upload"
BUILD = ROOT / "_hexagon_build/I.1"
INPUT = re.compile(r"\\(?:input|include)\{([^}]+)\}")
BOOKMARK = re.compile(r"\\pdfbookmark\[(-?\d+)\]\{((?:[^{}]|\{[^{}]*\})*)\}\{([^}]*)\}")
GRAPHIC = re.compile(r"(\\includegraphics(?:\[[^\]]*\])?)\{([^}]+)\}")
EDS = [
    ("original", "orig", "latin", "original-language/volume-I", "source.tex", "Disquisitiones Arithmeticae", "Original Latin text"),
    ("english", "en", "english", "translations/volume_I/english", "main.tex", "Arithmetical Investigations", "English translation"),
    ("german", "de", "ngerman", "translations/volume_I/german", "main.tex", r"Untersuchungen \"uber h\"ohere Arithmetik", "Modern German translation"),
]
ARTICLES = {1:(1,93),2:(94,181),3:(182,222),4:(223,265),5:(266,285),6:(286,334),7:(335,366)}
SCOPES = {
    1:("Dedication, Preface and Sections I--III", "Articles 1--93"),
    2:("Section IV and the opening of Section V", "Articles 94--181"),
    3:("Section V", "Articles 182--222"),
    4:("Section V", "Articles 223--265"),
    5:("Section V: the digression on ternary forms", "Articles 266--285"),
    6:("The remainder of Section V and Section VI", "Articles 286--334"),
    7:("Section VII, Additions, Tables I--III,", "Contents and editorial notes; Articles 335--366"),
}
USES_BETA = False


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def active(path):
    for base in (ROOT / "out/repo", ROOT / "repo"):
        candidate = base / path
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(path)


def resource():
    memory = dict(line.split(":", 1) for line in pathlib.Path("/proc/meminfo").read_text().splitlines())
    limit = pathlib.Path("/sys/fs/cgroup/memory.max")
    return {"UTC": datetime.now(timezone.utc).isoformat(), "disk_free_bytes": shutil.disk_usage(ROOT).free,
            "memory_available_KiB": int(memory["MemAvailable"].split()[0]),
            "memory_max": limit.read_text().strip() if limit.exists() else "absent"}


def selected_body_I1(edition, base, main):
    selections = []
    main_path = active(base / main)
    source = main_path.read_text(encoding="utf-8")
    body = source.split(r"\begin{document}", 1)[1]
    if edition == "original":
        last = r"\input{sections/source/physical075_078.tex}"
        body = body[:body.index(last) + len(last)]
        boundary = r"physical075_078.tex before \pdfbookmark[0]{Sectio quarta}{section-four}"
    else:
        stop = re.search(r"\\pdfbookmark\[0\]\{[^\n]*\}\{fourth_section_94_111\}", body)
        if not stop:
            raise RuntimeError("Fourth-section boundary absent: " + edition)
        body = body[:stop.start()]
        boundary = "main.tex before fourth_section_94_111 bookmark"

    def expand(text, trail=()):
        def sub(m):
            relative = pathlib.PurePosixPath(m.group(1))
            if not relative.suffix:
                relative = relative.with_suffix(".tex")
            if relative.is_absolute() or ".." in relative.parts or relative in trail:
                raise RuntimeError("Unsafe or recursive source input: " + str(relative))
            path = active(base / relative)
            raw = path.read_text(encoding="utf-8")
            selected = raw
            cut = None
            if edition == "original" and relative.name == "physical075_078.tex":
                marker = r"\pdfbookmark[0]{Sectio quarta}{section-four}"
                selected = raw[:raw.index(marker)]
                cut = marker
            selections.append({"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path),
                               "selected_characters": len(selected), "cut_before": cut})
            inner = expand(selected, trail + (relative,))
            # TeX reads exactly one line ending before returning from an input.
            # Do not inject a blank paragraph at a split word (e.g. nume% / rum).
            if inner.endswith("\n"):
                inner = inner[:-1]
            return "% source: " + str(relative) + "\n" + inner + "\n"
        return INPUT.sub(sub, text)

    body = expand(body)
    numbers = [int(x) for x in re.findall(r"\\Article\{(\d+)\}", body)]
    if numbers != list(range(1, 94)):
        raise RuntimeError("Selected article sequence differs from 1–93: " + edition)
    if r"\varbeta" in body or r"\GaussBetaFont" in body:
        raise RuntimeError("This part needs an explicit pdfLaTeX beta-symbol conversion")
    return body, {"main": main_path.relative_to(ROOT).as_posix(), "main_sha256": sha(main_path),
                  "boundary": boundary, "articles": "1–93", "files": selections}


def full_body(edition, base, main):
    """Expand historical inputs, recording their positions separately from the editorial appendix."""
    main_path=active(base/main)
    text=main_path.read_text(encoding="utf-8").split(r"\begin{document}",1)[1].rsplit(r"\end{document}",1)[0]
    pieces=[]; spans=[]; length=0
    def append(s):
        nonlocal length
        pieces.append(s);length+=len(s)
    def expand(s,trail=()):
        position=0
        for m in INPUT.finditer(s):
            append(s[position:m.start()]);relative=pathlib.PurePosixPath(m.group(1))
            if not relative.suffix:relative=relative.with_suffix('.tex')
            if relative.is_absolute() or '..' in relative.parts or relative in trail:raise RuntimeError('Unsafe input')
            if relative.as_posix() == 'editorial_references/references.tex':
                # Whole-edition bibliography has its own generated section in
                # every Hexagon part. It is not a last historical work/input.
                if s[m.end():].strip():
                    raise RuntimeError('Editorial references must be the final document input')
                position=m.end()
                if s[position:position+1]=='\n':position+=1
                continue
            path=active(base/relative);raw=path.read_text(encoding='utf-8')
            if r'\endinput' in raw:raise RuntimeError('Input requires explicit endinput handling: '+str(path))
            append('% source: '+str(relative)+'\n');start=length
            expand(raw[:-1] if raw.endswith('\n') else raw,trail+(relative,));append('\n')
            spans.append({'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'flat_start':start,'flat_end':length,'source_characters':len(raw)})
            position=m.end()
        append(s[position:])
    expand(text)
    return ''.join(pieces),spans,main_path


def part_cuts(edition, full):
    """Headings introducing an article belong to that article's next part."""
    headers={
        'original':[(12,'Applicationes speciales ad discerptionem'),(12,'DISQUISITIONES ULTERIORES DE FORMIS.'),(11,'DIGRESSIO CONTINENS TRACTATUM DE FORMIS TERNARIIS.'),(16,'QUAEDAM APPLICATIONES AD THEORIAM FORMARUM BINARIARUM.')],
        'english':[(12,'Special applications to writing numbers'),(12,'FURTHER INVESTIGATIONS INTO FORMS.'),(11,'DIGRESSION CONTAINING A TREATMENT OF TERNARY FORMS.'),(16,'SOME APPLICATIONS TO THE THEORY OF BINARY FORMS.')],
        'german':[(12,'Besondere Anwendungen auf die Zerlegung'),(12,'WEITERE UNTERSUCHUNGEN ÜBER FORMEN.'),(11,'EXKURS MIT EINER BEHANDLUNG DER TERNÄREN FORMEN.'),(16,'EINIGE ANWENDUNGEN AUF DIE THEORIE DER BINÄREN FORMEN.')],
    }
    if edition=='original':
        second=full.index(r'\pdfbookmark[0]{Sectio quarta}{section-four}')
        seventh=full.index(r'\SourceLeaf{417}')
    else:
        second=re.search(r'\\pdfbookmark\[0\]\{[^\n]*\}\{fourth_section_94_111\}',full).start()
        seventh=re.search(r'\\pdfbookmark\[0\]\{[^\n]*\}\{seventh_section\}',full).start()
    cuts=[0,second]
    for need,heading in headers[edition]:
        at=full.index(heading)
        cut=full.rfind(r'\Needspace{'+str(need)+r'\baselineskip}',0,at)
        if cut<0 or at-cut>400:raise RuntimeError('Heading cut not adjacent: '+heading)
        cuts.append(cut)
    cuts.extend([seventh,len(full)])
    if cuts!=sorted(cuts):raise RuntimeError('Part cuts out of order')
    return cuts


def original_late_context():
    text=active(pathlib.PurePosixPath('original-language/volume-I/source.tex')).read_text()
    return text[text.index(r'\newcommand{\ContentsEntry}'):text.index(r'\input{work_i352_361/body.tex}')]


def selected_body(edition,base,main):
    if NUMBER==1:return selected_body_I1(edition,base,main)
    full,spans,path=full_body(edition,base,main);cuts=part_cuts(edition,full)
    lo,hi=cuts[NUMBER-1:NUMBER+1];body=full[lo:hi]
    first,last=ARTICLES[NUMBER]
    numbers=[int(x) for x in re.findall(r'\\Article\{(\d+)\}',body)]
    if numbers!=list(range(first,last+1)):raise RuntimeError(f'{edition} {PART_ID}: article sequence {numbers}')
    selected=[]
    for row in sorted(spans,key=lambda x:x['flat_start']):
        begin=max(lo,row['flat_start']);end=min(hi,row['flat_end'])
        if begin<end:
            item=dict(row);item['selected_start']=begin-row['flat_start'];item['selected_end']=end-row['flat_start'];item['selected_characters']=end-begin;selected.append(item)
    return body,{'main':path.relative_to(ROOT).as_posix(),'main_sha256':sha(path),
                 'articles':f'{first}–{last}','flat_body_sha256':hashlib.sha256(full.encode()).hexdigest(),
                 'flat_interval':[lo,hi],'all_part_cuts':cuts,'files':selected,
                 'source_start':body[:250],'source_end':body[-250:],
                 'nonprinting_context':original_late_context() if edition=='original' and NUMBER==7 else ''}


def preamble():
    source = active(pathlib.PurePosixPath("translations/volume_I/english/common.tex")).read_text(encoding="utf-8")
    lines = []
    for line in source.splitlines():
        if line.startswith(r"\usepackage{fontspec}"):
            lines += [r"\usepackage[T1]{fontenc}", r"\usepackage[utf8]{inputenc}",
                      r"\usepackage{lmodern,textcomp}", r"\usepackage[latin,ngerman,english]{babel}"]
        elif line.startswith((r"\setmainfont{", r"\newfontfamily\GaussBetaFont", r"\newcommand{\varbeta}")):
            # Those unused fontspec definitions cannot be loaded by pdfLaTeX.
            continue
        elif line.startswith(r"\usepackage[unicode,hidelinks]{hyperref}"):
            lines += [r"\usepackage{xcolor}",
                      r"\usepackage[unicode,colorlinks=true,linkcolor={blue!50!black},urlcolor={blue!50!black},bookmarksnumbered=false,bookmarksopen=true,bookmarksopenlevel=-1,pdfpagemode=UseOutlines,hypertexnames=false,hyperfootnotes=false]{hyperref}",
                      r"\usepackage[user,abspage]{zref}",
                      r"\newcommand{\DepositChapterMarker}[2]{\pdfbookmark[-1]{#1}{#2}\hypertarget{#2}{}\zlabel{#2}}",
                      r"\newcommand{\DepositEntry}[4]{\par\noindent\ifnum#1=0\medskip\textbf{\hyperlink{#4}{#2\quad#3}}\else\hspace*{1.6em}\hyperlink{#4}{#2\quad#3}\fi\dotfill\zref[abspage]{#4}\par}",
                      r"\newcommand{\EdPrefix}{}"]
        elif line.startswith(r"\setlength{\emergencystretch}"):
            lines.append(r"\setlength{\emergencystretch}{3em}")
        elif line.startswith(r"\newcommand{\SourceLeaf}"):
            lines.append(r"\newcommand{\SourceLeaf}[1]{\hypertarget{\EdPrefix native-#1}{}\label{\EdPrefix native-#1}}")
        else:
            lines.append(line)
    if USES_BETA:
        lines += [r"% Same supplied U+03D0 Type 1 text-PDF mechanism as the Hexagon standard; math style is inherited through \text.",
                  r"\newcommand{\GaussGlyph}[2]{\leavevmode\pdfliteral page{/Span<</ActualText<FEFF#1>>>BDC}\raisebox{-0.0100em}{\includegraphics[height=0.7260em]{#2}}\pdfliteral page{EMC}}",
                  r"\newcommand{\varbeta}{\mathord{\text{\GaussGlyph{03D0}{GaussBetaSymbol.pdf}}}}"]
    return "\n".join(lines)


TITLE = r"""\begin{titlepage}
\centering
{\large Carl Friedrich Gauss\par}\medskip
{\LARGE\bfseries Collected Works (Werke)\par}\medskip
{\large Volume I (G\"ottingen, 1863)\par}
{\large\bfseries Part 1 of 7\par}\bigskip
{\LARGE Disquisitiones Arithmeticae\par}\medskip
{\large Dedication, Preface and Sections I--III\par}
{\large Articles 1--93\par}\bigskip
\hyperlink{part-orig}{Original Latin text}\par\smallskip
\hyperlink{part-en}{English translation}\par\smallskip
\hyperlink{part-de}{Modern German translation}\par
\vfill
\begin{minipage}{0.96\textwidth}\small
\textbf{AI-transcribed original; AI-translated English and modern German.}
\mbox{\textbf{No human review.}}\par\medskip
Original transcription: GPT-6 Astra (6.0), OpenAI Codex, reasoning effort max.
Translations: GPT-6.1 Sol, OpenAI Codex, reasoning effort max.
Package: Claude Opus 5.5 (Anthropic), effort high; original pdfLaTeX form and navigation: effort max.
Second-pass checks, corrections and current part: GPT-6 Astra (OpenAI), ChatGPT Pro mode.\par\medskip
Gauss's text and Schering's editorial matter are in the public domain.
AI-produced transcription, translations, corrections and typesetting: CC0 1.0 wherever rights exist.
\end{minipage}
\end{titlepage}
"""


def stage():
    global USES_BETA
    USES_BETA=False
    UPLOAD.mkdir(parents=True, exist_ok=True)
    required = [UPLOAD / ("gauss_werke_01_" + x + ".tex") for x in ("about", "references")]
    if not all(x.is_file() for x in required):
        raise RuntimeError("About/References inputs have not been supplied")
    assets = {}
    all_selections = {}
    contents = []
    groups = []
    for edition, prefix, language, basedir, main, running, title in EDS:
        if NUMBER==7 and edition=='original':title='Original Latin and German text'
        base = pathlib.PurePosixPath(basedir)
        body, selection = selected_body(edition, base, main)
        context=selection.get('nonprinting_context','')
        USES_BETA=USES_BETA or r'\varbeta' in body
        source_pages={int(x) for x in re.findall(r'\\SourceLeaf\{(\d+)\}',body)}
        entries = []

        def bookmark(m):
            target = prefix + "-" + m.group(3)
            answer = r"\pdfbookmark[" + m.group(1) + "]{" + m.group(2) + "}{" + target + "}"
            native_conditional={'section-seven':417,'additamenta':470,'tabulae':472,'contenta':476,'anhang':480,'closing-remarks':482}
            available=m.group(3) not in native_conditional or native_conditional[m.group(3)] in source_pages
            if int(m.group(1)) <= 0 and '#' not in target and available:
                entries.append((m.group(2), target))
                answer += r"\hypertarget{" + target + r"}{}\zlabel{" + target + "}"
            return answer

        body = BOOKMARK.sub(bookmark, body)
        context = BOOKMARK.sub(bookmark, context)
        # A target before frontmatter/titlepage would be shipped on a blank page.
        marker = (r"\pdfbookmark[-1]{" + title + "}{" + prefix + "-edition}"
                  + r"\hypertarget{part-" + prefix + r"}{}\zlabel{part-" + prefix + "}")
        if NUMBER>1:
            opening_title=[r'\mainmatter',r'\begin{titlepage}',r'\centering',marker,r'\vspace*{1cm}',
                           r'{\Large Carl Friedrich Gauss\par}\bigskip',
                           r'{\LARGE '+running+r'\par}\bigskip',
                           r'{\Large '+title+r'\par}\medskip',
                           r'{\large Volume I, Part '+str(NUMBER)+r' of 7\par}\bigskip',
                           r'{\large '+SCOPES[NUMBER][0]+r'\par}',
                           r'{\large '+SCOPES[NUMBER][1]+r'\par}',r'\vfill',r'\end{titlepage}',
                           r'\hypertarget{body-'+prefix+r'}{}\zlabel{body-'+prefix+'}']
            if not entries:
                heading=SCOPES[NUMBER][0]+': '+SCOPES[NUMBER][1]
                target=prefix+'-selected-works';entries.append((heading,target))
                opening_title.append(r'\pdfbookmark[0]{'+heading+'}{'+target+r'}\hypertarget{'+target+r'}{}\zlabel{'+target+'}')
        elif edition == "original":
            opening = r"\SourceLeaf{2}"
            if opening not in body:
                raise RuntimeError("Original historical opening is absent")
            body = body.replace(opening, marker + "\n" + opening, 1)
        else:
            opening = r"\begin{titlepage}"
            if opening not in body:
                raise RuntimeError("Selected language has no inherited title page: " + edition)
            body = body.replace(opening, opening + "\n" + marker, 1)

        def graphic(m):
            source = active(base / m.group(2))
            name = pathlib.PurePosixPath(m.group(2)).name
            identity = {"path_in_upload": name, "path_in_attachments": source.relative_to(ROOT).as_posix(), "sha256": sha(source)}
            if name in assets and assets[name]["sha256"] != identity["sha256"]:
                raise RuntimeError("Asset basename collision: " + name)
            assets[name] = identity
            return m.group(1) + "{" + name + "}"

        body = GRAPHIC.sub(graphic, body)
        for macro in ("ContentsEntry", "ContentsHeading"):
            body = body.replace("\\newcommand{\\" + macro + "}", "\\renewcommand{\\" + macro + "}")
            context = context.replace("\\newcommand{\\" + macro + "}", "\\renewcommand{\\" + macro + "}")
        filename = "gauss_werke_01_" + edition + ".tex"
        (UPLOAD / filename).write_text(f"% Current-overlay {PART_ID} selected text; only joining, anchors and image paths converted.\n" + body, encoding="utf-8")
        selection["generated_body"] = filename
        selection["generated_sha256"] = sha(UPLOAD / filename)
        all_selections[edition] = selection
        contents.append((title, "part-" + prefix, entries))
        groups.extend([r"\clearpage", r"\renewcommand{\EdPrefix}{" + prefix + "-}",
                       r"\renewcommand{\BookRunningTitle}{" + running + "}",
                       r"\selectlanguage{" + language + "}",
                       r"\begingroup", r"\markboth{}{}",
                       r"\let\url\nolinkurl", r"\renewcommand{\href}[2]{#2}",
                       "\n".join(opening_title)+"\n"+context if NUMBER>1 else "",
                       r"\typeout{C4BODYBEGIN:"+edition+"}",
                       r"\input{" + filename[:-4] + "}", r"\typeout{C4BODYEND:"+edition+"}",r"\clearpage", r"\endgroup"])
    if USES_BETA:
        for name in ('GaussBetaSymbol.pdf','GaussLatitude-OFL.txt'):
            source=ROOT/'GAUSS_HEXAGON_FORM/pipeline/glyphs/latfont'/name
            assets[name]={'path_in_upload':name,'path_in_attachments':source.relative_to(ROOT).as_posix(),'sha256':sha(source)}
    metadata = json.loads((PART / "HEXAGON_METADATA.json").read_text())
    toc = [r"\clearpage", r"\chapter*{Contents}", r"\markboth{Contents}{Contents}",
           r"\noindent The numbered entries below contain only this part. Page numbers are absolute pages of this PDF.\par\medskip",
           r"\DepositEntry{0}{1}{About this part}{deposit-about}"]
    for n, (title, target, entries) in enumerate(contents, 2):
        toc.append(r"\DepositEntry{0}{" + str(n) + "}{" + title + "}{" + target + "}")
        for k, (heading, anchor) in enumerate(entries, 1):
            if NUMBER == 2 and n == 4 and k == 2:
                # The long German navigation title needs a deliberate wrap so
                # the page number retains its leader and right-margin space.
                heading = heading.replace("und unbestimmte", r"und\newline\hspace*{3.2em}unbestimmte")
            toc.append(r"\DepositEntry{1}{" + str(n) + "." + str(k) + "}{" + heading + "}{" + anchor + "}")
    toc.append(r"\DepositEntry{0}{5}{References}{deposit-references}")
    title_text=TITLE.replace('Part 1 of 7',f'Part {NUMBER} of 7').replace('Dedication, Preface and Sections I--III',SCOPES[NUMBER][0]).replace('Articles 1--93',SCOPES[NUMBER][1])
    if NUMBER==7:title_text=title_text.replace('Original Latin text','Original Latin and German text')
    main = [f"% C4 {PART_ID}, built from current corrected edition sources by c4_hexagon_I.py.",
            r"\def\BookRunningTitle{Gauss, Collected Works, Volume I, Part "+str(NUMBER)+"}", preamble(),
            r"\hypersetup{pdftitle={" + metadata["title"].replace("–", "--") + r"},pdfauthor={Carl Friedrich Gauss}}",
            r"\begin{document}", r"\frontmatter", title_text, "\n".join(toc),
            r"\clearpage", r"\input{gauss_werke_01_about}",
            "\n".join(groups), r"\clearpage", r"\selectlanguage{english}",
            r"\renewcommand{\BookRunningTitle}{Gauss, Collected Works, Volume I, Part "+str(NUMBER)+"}",
            r"\input{gauss_werke_01_references}", r"\end{document}", ""]
    (UPLOAD / "main.tex").write_text("\n".join(main), encoding="utf-8")
    with (UPLOAD / "FROM_ATTACHMENTS.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["path_in_upload", "path_in_attachments", "sha256"], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(assets[k] for k in sorted(assets))
    (PART / "SOURCE_SELECTION.json").write_text(json.dumps({"part": PART_ID, "editions": all_selections}, ensure_ascii=False, indent=2) + "\n")
    print("Staged "+PART_ID+":", {k: len(v["files"]) for k, v in all_selections.items()}, "source files;", len(assets), "referenced assets", flush=True)


def tex_environment():
    sys.path.insert(0, str(ROOT / "out/scripts"))
    from c3_tex_env import environment
    env = environment()
    # This host's generated map contained only the two C3 runtime repairs.
    # Merge installed, unchanged Type 1 map entries; never ship font files.
    fontmap = ROOT / "texmf-c3/fonts/map/pdftex/c3/pdftex.map"
    maps = [pathlib.Path("/usr/share/texmf/fonts/map/dvips/lm/lm.map")]
    maps += [pathlib.Path("/usr/share/texlive/texmf-dist/fonts/map/dvips/amsfonts") / x
             for x in ("cm.map", "cmextra.map", "symbols.map", "latxfont.map", "euler.map")]
    with fontmap.with_suffix(".lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        original = fontmap.read_text()
        existing = {line.split()[0] for line in original.splitlines() if line.strip() and not line.startswith("%")}
        additions = []
        for path in maps:
            for line in path.read_text().splitlines():
                if line.strip() and not line.startswith("%") and line.split()[0] not in existing:
                    additions.append(line)
                    existing.add(line.split()[0])
        if additions:
            temporary = fontmap.with_suffix(".I1-tmp")
            temporary.write_text(original + "\n".join(additions) + "\n")
            temporary.replace(fontmap)
    fmt = ROOT / "texmf-c3/web2c/pdflatex.fmt"
    if not fmt.exists():
        run = subprocess.run(["pdftex", "-ini", "-etex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "-jobname=pdflatex", "pdflatex.ini"], cwd=fmt.parent, env=env, capture_output=True, text=True)
        (fmt.parent / "pdflatex-format-build.txt").write_text(run.stdout + run.stderr)
        if run.returncode or not fmt.exists():
            raise RuntimeError("pdfLaTeX format failed: " + run.stdout[-3000:] + run.stderr[-1000:])
    return env


def build():
    preflight = resource()
    print("Build preflight:", json.dumps(preflight), flush=True)
    if preflight["disk_free_bytes"] < 1_000_000_000:
        raise RuntimeError("Insufficient build disk")
    BUILD.mkdir(parents=True, exist_ok=True)
    for source in UPLOAD.glob("*.tex"):
        target = BUILD / source.name
        if target.is_symlink():
            target.unlink()
        shutil.copyfile(source, target)
    with (UPLOAD / "FROM_ATTACHMENTS.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            source = ROOT / row["path_in_attachments"]
            if sha(source) != row["sha256"]:
                raise RuntimeError("Inherited asset hash changed: " + str(source))
            target = BUILD / row["path_in_upload"]
            if target.is_symlink() or target.exists():
                target.unlink()
            target.symlink_to(source)
    env = tex_environment()
    previous_aux = None
    for iteration in range(1, 6):
        run = subprocess.run(["pdflatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "main.tex"], cwd=BUILD, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        (BUILD / f"pass{iteration}.out").write_text(run.stdout)
        if run.returncode:
            raise RuntimeError("pdfLaTeX failed: " + run.stdout[-6000:])
        aux = (BUILD / "main.aux").read_bytes()
        print("Completed pdfLaTeX pass", iteration, flush=True)
        if iteration >= 3 and aux == previous_aux:
            break
        previous_aux = aux
    log = (BUILD / "main.log").read_text(errors="replace")
    overfull = [float(x) for x in re.findall(r"Overfull \\[hv]box \(([-.\d]+)pt too (?:wide|high)\)", log)]
    problems = {"overfull_over_2pt": [x for x in overfull if x > 2],
                "missing_characters": len(re.findall(r"Missing character", log)),
                "undefined_references": len(re.findall(r"Reference .* undefined|Citation .* undefined|There were undefined references", log)),
                "font_shape_substitutions": len(re.findall(r"Font shape .* undefined", log)),
                "rerun_warnings": len(re.findall(r"Rerun to get|may have changed. Rerun", log))}
    for extension in ("pdf", "log"):
        temporary = PART / (PART_ID+"." + extension + ".tmp")
        shutil.copyfile(BUILD / ("main." + extension), temporary)
        temporary.replace(PART / (PART_ID+"." + extension))
    import fitz
    pdf=PART/(PART_ID+'.pdf')
    doc = fitz.open(pdf)
    destinations = doc.resolve_names()
    starts = {key: destinations[key]["page"] + 1 for key in ("part-orig", "part-en", "part-de", "deposit-about", "deposit-references")}
    ranges = {"original": [starts["part-orig"], starts["part-en"] - 1],
              "english": [starts["part-en"], starts["part-de"] - 1],
              "german": [starts["part-de"], starts["deposit-references"] - 1]}
    body_ranges={ed:[destinations['body-'+pre]['page']+1 if NUMBER>1 else ranges[ed][0],ranges[ed][1]] for ed,pre,*_ in EDS}
    review_locators={}
    for ed,pre,*_ in EDS:
        native={int(k.split('-')[-1]):v['page']+1 for k,v in destinations.items() if k.startswith(pre+'-native-')}
        pages=sorted(native);samples=([30,59,67,75] if NUMBER==1 else [pages[min(len(pages)-1,int((len(pages)-1)*q))] for q in (0,.25,.5,.75,1)] if pages else [])
        review_locators[ed]={'language_opening':ranges[ed][0],'body_first_page':body_ranges[ed][0],
                             **{'source_'+str(s):native[s] for s in samples},'last_body_page':ranges[ed][1]}
        if NUMBER in (2,6,7):
            review_locators[ed]['beta_source_pages']={str(s):native[s] for s in ([152,156] if NUMBER==2 else [362,363,390] if NUMBER==6 else [424,435,437,438,455,456,457,458,459,463]) if s in native}
            glyphs=[]
            for n in range(body_ranges[ed][0]-1,body_ranges[ed][1]):
                for block in doc[n].get_text('dict')['blocks']:
                    for line in block.get('lines',[]):
                        for span in line['spans']:
                            if 'ϐ' in span['text']:glyphs.append({'PDF_page':n+1,'size':span['size'],'bbox':span['bbox'],'text':span['text']})
            review_locators[ed]['beta_examples_by_size']=sorted(glyphs,key=lambda x:x['size'])[:2]+sorted(glyphs,key=lambda x:-x['size'])[:2]
    text = subprocess.run(["pdftotext", str(pdf), "-"], check=True, stdout=subprocess.PIPE).stdout
    result = {"part": PART_ID, "preflight": preflight, "passes": iteration,
              "engine": subprocess.run(["pdflatex", "--version"], capture_output=True, text=True).stdout.splitlines()[0],
              "command": "pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex",
              "PDF_sha256": sha(pdf), "pages": len(doc), "PDF_bytes": pdf.stat().st_size,
              "pdftotext_default_bytes": len(text), "language_PDF_pages": ranges, "body_PDF_pages":body_ranges,"navigation_starts": starts,
              "review_locators": review_locators,
              "problems": problems, "maximum_overfull_pt": max(overfull, default=0),
              "source_bytes": sum(p.stat().st_size for p in UPLOAD.glob("*.tex"))}
    # Keep a concrete earlier-overflow account if an active reviewer supplied it.
    prior = PART / "BUILD.json"
    if prior.exists():
        prior_result = json.loads(prior.read_text())
        if "earlier_overflow_over_10pt" in prior_result:
            result["earlier_overflow_over_10pt"] = prior_result["earlier_overflow_over_10pt"]
    elif not overfull:
        result['earlier_overflow_over_10pt']={'count':0,'note':'No overfull box in the initial document build passes.'}
    (PART / "BUILD.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2), flush=True)
    if any(problems.values()) or result["PDF_bytes"] > 2_100_000 or len(text) > 780_000:
        raise RuntimeError("Build requires the reported layout or size repair")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--part',default='I.1',choices=['I.'+str(i) for i in range(1,8)])
    parser.add_argument("--stage", action="store_true")
    parser.add_argument("--build", action="store_true")
    options = parser.parse_args()
    PART_ID=options.part;NUMBER=int(PART_ID.split('.')[1]);PART=ROOT/'out/hexagon'/PART_ID;UPLOAD=PART/'upload';BUILD=ROOT/'_hexagon_build'/PART_ID
    if options.stage or not options.build:
        stage()
    if options.build or not options.stage:
        build()
