#!/usr/bin/env python3
"""Build only current-overlay Volume II Hexagon parts at the nine planned work cuts.

Uses the retained Volume I resource/font/build helpers. Source words and formulas
are untouched; source expansion, page size, navigation anchors, fonts and asset
paths are converted. No shell escape; unchanged assets remain attachment references.
"""
import argparse,csv,hashlib,json,pathlib,re,shutil,subprocess,sys
from c4_hexagon_I import sha,active,resource,tex_environment,full_body,INPUT,BOOKMARK,GRAPHIC
ROOT=pathlib.Path(__file__).resolve().parents[2]
NUMBER=1;PART_ID='II.1';PART=ROOT/'out/hexagon/II.1';UPLOAD=PART/'upload';BUILD=ROOT/'_hexagon_build/II.1'
USES_BETA=False
EDS=[('original','orig','latin','original-language/volume-II','source.tex','Theorematis arithmetici demonstratio nova','Original Latin text'),
     ('english','en','english','translations/volume_II/english','main.tex','A New Proof of an Arithmetical Theorem','English translation'),
     ('german','de','ngerman','translations/volume_II/german','main.tex','Ein neuer Beweis eines arithmetischen Satzes','Modern German translation')]
ORIGINAL_LABELS={1:'Original Latin text',2:'Original Latin text',3:'Original Latin and German texts',4:'Original Latin, French and German texts',5:'Original German text',6:'Original German text',7:'Original German text',8:'Original German text',9:'Original Latin and German texts'}
SCOPES={1:('The 1808, 1811 and 1818 memoirs','Quadratic reciprocity and singular series'),2:('Theoria residuorum biquadraticorum','First and second memoirs (1828, 1832)'),3:('Notices and reviews','Analysis residuorum'),4:('Pure equations, periods and numbers of classes','De nexu and the geometry of ternary forms'),5:('Posthumous biquadratic-residue studies','Texts I--VI and Schering\'s remarks'),6:('Complex numbers and arithmetical tables','The letter to Encke (1849)'),7:('The table of the number of classes','Binary quadratic forms'),8:('The table for the division of the circle','Cyclotechny'),9:('Computations, tables and the eighth-section fragment','Letters to Dirichlet, remarks and historical contents')}

def cuts_for(edition,full):
    cuts=[0]
    for native in (75,159,253,323,396):
        at=full.index(r'\SourceLeaf{'+str(native)+'}')
        if native in (75,159) or (native==253 and edition!='original'):
            before=full.rfind(r'\clearpage',max(0,at-70),at)
            if before<0:raise RuntimeError('Work opening lost clearpage')
            at=before
        cuts.append(at)
    for name in ('class_count_459_460.tex','cyclotechnie_487_488.layout144.tex','circuli_507.tex'):
        at=full.index('% source: sections/'+name)
        while at and full[at-1].isspace():at-=1
        cuts.append(at)
    cuts.append(len(full))
    if cuts!=sorted(cuts):raise RuntimeError('Cuts are not consecutive')
    return cuts

def brace_end(text,start):
    depth=0
    for i in range(start,len(text)):
        if i and text[i-1]=='\\':continue
        if text[i]=='{':depth+=1
        if text[i]=='}':
            depth-=1
            if not depth:return i+1
    raise RuntimeError('Unclosed nonprinting definition')

def inherited_context(main_text,full,cut):
    before=main_text.split(r'\begin{document}',1)[0]+'\n'+full[:cut]
    definitions={}
    pattern=re.compile(r'\\(?:(?:re)?newcommand|providecommand)\{\\(BookRunningTitle|Article)\}(?:\[\d+\])?\{|\\(?:gdef|def)\\(BookRunningTitle)\{')
    for m in pattern.finditer(before):definitions[m.group(1) or m.group(2)]=before[m.start():brace_end(before,m.end()-1)]
    return '\n'.join(definitions.values())+'\n'

def selected_body(edition,base,main):
    full,spans,path=full_body(edition,base,main);cuts=cuts_for(edition,full);lo,hi=cuts[NUMBER-1:NUMBER+1];body=full[lo:hi]
    rows=[]
    for row in sorted(spans,key=lambda x:x['flat_start']):
        a=max(lo,row['flat_start']);b=min(hi,row['flat_end'])
        if a<b:rows.append({**row,'selected_start':a-row['flat_start'],'selected_end':b-row['flat_start'],'selected_characters':b-a})
    census={};native=None
    for m in re.finditer(r'\\SourceLeaf\{(\d+)\}|\\varbeta\b',body):
        if m.group(1):native=m.group(1)
        else:census[native]=census.get(native,0)+1
    return body,{'main':path.relative_to(ROOT).as_posix(),'main_sha256':sha(path),'flat_body_sha256':hashlib.sha256(full.encode()).hexdigest(),'flat_interval':[lo,hi],'all_part_cuts':cuts,'files':rows,'source_start':body[:250],'source_end':body[-250:],'nonprinting_context':inherited_context(path.read_text(),full,lo),'beta_native_page_counts':census,'article_sequence':re.findall(r'\\Article\{([^}]*)\}',body)}

def preamble():
    source=active(pathlib.PurePosixPath('translations/volume_II/english/common.tex')).read_text();lines=[]
    for line in source.splitlines():
        if line.startswith(r'\usepackage[paperwidth='):lines.append(r'\usepackage[paperwidth=7in,paperheight=10in,inner=.72in,outer=.72in,top=.75in,bottom=.78in,headheight=14pt]{geometry}')
        elif line.startswith(r'\usepackage{fontspec}'):
            lines += [r'\usepackage[T1]{fontenc}',r'\usepackage[utf8]{inputenc}',r'\usepackage{lmodern,textcomp}',r'\usepackage['+('french,' if NUMBER==4 else '')+r'latin,ngerman,english]{babel}']
        elif line.startswith((r'\setmainfont',r'\newfontfamily\GaussBetaFont',r'\newcommand{\varbeta}')):continue
        elif line.startswith(r'\usepackage[unicode,hidelinks]{hyperref}'):
            lines += [r'\usepackage{xcolor}',r'\usepackage[unicode,colorlinks=true,linkcolor={blue!50!black},urlcolor={blue!50!black},bookmarksnumbered=false,bookmarksopen=true,bookmarksopenlevel=-1,pdfpagemode=UseOutlines,hypertexnames=false,hyperfootnotes=false]{hyperref}',r'\usepackage[user,abspage]{zref}',r'\newcommand{\DepositChapterMarker}[2]{\pdfbookmark[-1]{#1}{#2}\hypertarget{#2}{}\zlabel{#2}}',r'\makeatletter',r'\newcommand{\DepositEntry}[4]{\ifnum#1=0\addvspace{.45em}\begingroup\bfseries\@dottedtocline{0}{0em}{1.8em}{\hyperlink{#4}{\numberline{#2}#3}}{\zref[abspage]{#4}}\endgroup\else\@dottedtocline{1}{1.6em}{2.4em}{\hyperlink{#4}{\numberline{#2}#3}}{\zref[abspage]{#4}}\fi}',r'\makeatother',r'\newcommand{\EdPrefix}{}']
        elif line.startswith(r'\setlength{\emergencystretch}'):lines.append(r'\setlength{\emergencystretch}{3em}')
        elif line.startswith(r'\newcommand{\SourceLeaf}'):lines.append(r'\newcommand{\SourceLeaf}[1]{\hypertarget{\EdPrefix native-#1}{}\label{\EdPrefix native-#1}}')
        elif line.startswith(r'\newcommand{\Article}'):
            lines.append(line.replace('{paper-one-art-#1}',r'{\EdPrefix paper-one-art-#1}'))
        elif line.startswith(r'\fancyhead[L]'):
            lines += [r'\newsavebox{\RunningTitleBox}',r'\fancyhead[L]{\sbox{\RunningTitleBox}{\small\nouppercase{\BookRunningTitle}}\ifdim\wd\RunningTitleBox>\textwidth\resizebox{\textwidth}{!}{\usebox{\RunningTitleBox}}\else\usebox{\RunningTitleBox}\fi}']
        else:lines.append(line)
    lines.append(r'\usepackage{tikz}')
    if USES_BETA:lines += [r'\newcommand{\GaussGlyph}[2]{\leavevmode\pdfliteral page{/Span<</ActualText<FEFF#1>>>BDC}\raisebox{-0.0100em}{\includegraphics[height=0.7260em]{#2}}\pdfliteral page{EMC}}',r'\newcommand{\varbeta}{\mathord{\text{\GaussGlyph{03D0}{GaussBetaSymbol.pdf}}}}']
    return '\n'.join(lines)

def deposit_title():
    return r"""\begin{titlepage}\centering
{\large Carl Friedrich Gauss\par}\medskip
{\LARGE\bfseries Collected Works (Werke)\par}\medskip
{\large Volume II (G\"ottingen, 1876)\par}
{\large\bfseries Part %d of 9\par}\bigskip
{\Large %s\par}\medskip{\large %s\par}\bigskip
\hyperlink{part-orig}{%s}\par\smallskip
\hyperlink{part-en}{English translation}\par\smallskip
\hyperlink{part-de}{Modern German translation}\par\vfill
\begin{minipage}{.96\textwidth}\small
\textbf{AI-transcribed original; AI-translated English and modern German.}
\mbox{\textbf{No human review.}}\par\medskip
Original transcription: GPT-6 Astra (6.0), OpenAI Codex, reasoning effort max.
Translations: GPT-6.1 Sol, OpenAI Codex, reasoning effort max.
Original combined pdfLaTeX form and navigation: Claude Opus 5.5 (Anthropic), effort max.
Second-pass checks, corrections and current part: GPT-6 Astra (OpenAI), ChatGPT Pro mode.\par\medskip
Gauss's text and the historical editorial matter are in the public domain.
AI-produced transcription, translations, corrections and typesetting: CC0 1.0 wherever rights exist.
\end{minipage}\end{titlepage}
""" % (NUMBER,*SCOPES[NUMBER],ORIGINAL_LABELS[NUMBER])

def stage():
    global USES_BETA
    USES_BETA=False;UPLOAD.mkdir(parents=True,exist_ok=True)
    for kind in ('about','references'):
        if not (UPLOAD/('gauss_werke_02_'+kind+'.tex')).exists():raise RuntimeError('Metadata inputs missing')
    selections={};assets={};contents=[];groups=[]
    for edition,prefix,language,basedir,entry,running,title in EDS:
        if edition=='original':title=ORIGINAL_LABELS[NUMBER];language='latin' if NUMBER in (1,2,4,9) else 'ngerman'
        base=pathlib.PurePosixPath(basedir);body,selection=selected_body(edition,base,entry);context=selection['nonprinting_context'];USES_BETA |= bool(selection['beta_native_page_counts'])
        # Put initial page anchors after their opening page break/heading, so an
        # anchor alone cannot create a blank page ahead of a chapter/title.
        language_marker=r'\pdfbookmark[-1]{'+title+'}{'+prefix+r'-edition}\hypertarget{part-'+prefix+r'}{}\zlabel{part-'+prefix+'}'
        body_marker=r'\hypertarget{body-'+prefix+r'}{}\zlabel{body-'+prefix+'}'
        opening=[]
        if NUMBER==1 and edition!='original':
            body=body.replace(r'\begin{titlepage}',r'\begin{titlepage}'+language_marker+body_marker,1)
        else:
            first=next(m for m in BOOKMARK.finditer(body) if int(m.group(1))<=0)
            head=body[:first.start()];initial_leaves=re.findall(r'\\SourceLeaf\{\d+\}',head)
            head=re.sub(r'\\SourceLeaf\{\d+\}','',head)
            marker=(language_marker if NUMBER==1 else '')+body_marker+''.join(initial_leaves)
            body=head+marker+body[first.start():]
        entries=[]
        def bookmark(m):
            target=m.group(3) if m.group(3).startswith(prefix+'-') else prefix+'-'+m.group(3)
            # Joint printed article numbers can contain control spaces; only
            # their nonprinting destination component is encoded as safe ASCII.
            target=target.replace('#1',r'\pdfescapehex{\detokenize{#1}}')
            answer=r'\pdfbookmark['+m.group(1)+']{'+m.group(2)+'}{'+target+'}'
            if int(m.group(1))<=0 and '#' not in target:
                entries.append((m.group(2),target));answer+=r'\hypertarget{'+target+r'}{}\zlabel{'+target+'}'
                if edition=='original':
                    name=m.group(3)
                    change={'analysis-residuorum-pars-prior':'latin','bemerkungen-analysis-residuorum':'ngerman','periodes-classes':'french','nexus-prior':'latin','nexus-second-prior':'latin','nexus-fragment-III':'ngerman','nexus-fragment-IV':'ngerman','nexus-fragment-V':'latin','nexus-fragment-VI':'latin','nexus-fragment-VII':'latin','nexus-fragment-VIII':'ngerman','nexus-fragment-IX':'ngerman','nexus-fragment-X':'ngerman','nexus-bemerkungen':'ngerman','ternary-geometry':'ngerman','gemeine-logarithmen':'ngerman','sectio-octava':'latin','gauss-an-dirichlet':'ngerman'}.get(name)
                    if change:answer+=r'\selectlanguage{'+change+'}'
            return answer
        body=BOOKMARK.sub(bookmark,body);context=BOOKMARK.sub(bookmark,context)
        # The already prefixed language marker is a grouping bookmark, not a
        # duplicate entry in the generated numbered Contents.
        entries=[x for x in entries if not x[1].endswith('-edition')]
        def graphic(m):
            path=active(base/pathlib.PurePosixPath(m.group(2)));name=pathlib.PurePosixPath(m.group(2)).name
            row={'path_in_upload':name,'path_in_attachments':path.relative_to(ROOT).as_posix(),'sha256':sha(path)}
            if name in assets and assets[name]['sha256']!=row['sha256']:raise RuntimeError('Asset basename collision')
            assets[name]=row;return m.group(1)+'{'+name+'}'
        body=GRAPHIC.sub(graphic,body)
        filename='gauss_werke_02_'+edition+'.tex';(UPLOAD/filename).write_text('% Current-overlay '+PART_ID+' selected source; layout/anchors/font implementation only.\n'+body)
        selection['generated_body']=filename;selection['generated_sha256']=sha(UPLOAD/filename);selections[edition]=selection
        if NUMBER>1:
            opening=[r'\mainmatter\begin{titlepage}\centering',language_marker,r'\vspace*{1cm}{\Large Carl Friedrich Gauss\par}\bigskip',r'{\LARGE Collected Works (Werke)\par}\bigskip',r'{\Large '+title+r'\par}\medskip',r'{\large Volume II, Part '+str(NUMBER)+r' of 9\par}\bigskip',r'{\large '+SCOPES[NUMBER][0]+r'\par}\medskip',r'{\large '+SCOPES[NUMBER][1]+r'\par}\vfill\end{titlepage}']
        contents.append((title,'part-'+prefix,entries));groups += [r'\clearpage\begingroup\markboth{}{}',r'\renewcommand{\EdPrefix}{'+prefix+'-}',r'\renewcommand{\BookRunningTitle}{'+running+'}',r'\selectlanguage{'+language+'}',r'\let\url\nolinkurl\renewcommand{\href}[2]{#2}','\n'.join(opening),context,r'\typeout{C4BODYBEGIN:'+edition+'}',r'\input{'+filename[:-4]+'}',r'\typeout{C4BODYEND:'+edition+'}',r'\clearpage\endgroup']
    if USES_BETA:
        for name in ('GaussBetaSymbol.pdf','GaussLatitude-OFL.txt'):
            path=ROOT/'GAUSS_HEXAGON_FORM/pipeline/glyphs/latfont'/name;assets[name]={'path_in_upload':name,'path_in_attachments':path.relative_to(ROOT).as_posix(),'sha256':sha(path)}
    toc=[r'\clearpage\chapter*{Contents}\markboth{Contents}{Contents}\hypertarget{deposit-contents}{}\zlabel{deposit-contents}',r'\noindent The numbered entries below contain only this part. Page numbers are absolute pages of this PDF.\par\medskip',r'\DepositEntry{0}{1}{About this part}{deposit-about}']
    for n,(title,target,entries) in enumerate(contents,2):
        toc.append(r'\DepositEntry{0}{'+str(n)+'}{'+title+'}{'+target+'}')
        for k,(heading,anchor) in enumerate(entries,1):
            heading=heading.replace('X^m-1≡0',r'$X^m-1\equiv0$')
            toc.append(r'\DepositEntry{1}{'+str(n)+'.'+str(k)+'}{'+heading+'}{'+anchor+'}')
    toc.append(r'\DepositEntry{0}{5}{References}{deposit-references}')
    metadata=json.loads((PART/'HEXAGON_METADATA.json').read_text())
    main=['% Current corrected Volume II part, pdfLaTeX form only.',r'\def\BookRunningTitle{Gauss, Collected Works, Volume II}',preamble(),r'\hypersetup{pdftitle={'+metadata['title'].replace('–','--')+r'},pdfauthor={Carl Friedrich Gauss}}',r'\begin{document}\frontmatter',deposit_title(),'\n'.join(toc),r'\clearpage\input{gauss_werke_02_about}','\n'.join(groups),r'\clearpage\selectlanguage{english}\renewcommand{\BookRunningTitle}{Gauss, Collected Works, Volume II}',r'\input{gauss_werke_02_references}\end{document}','']
    (UPLOAD/'main.tex').write_text('\n'.join(main));(PART/'SOURCE_SELECTION.json').write_text(json.dumps({'part':PART_ID,'editions':selections},ensure_ascii=False,indent=2)+'\n')
    with (UPLOAD/'FROM_ATTACHMENTS.tsv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['path_in_upload','path_in_attachments','sha256'],delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(assets.values())
    print('Staged',PART_ID,'source files',[len(x['files']) for x in selections.values()],flush=True)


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
    body_ranges={ed:[destinations['body-'+pre]['page']+1,ranges[ed][1]] for ed,pre,*_ in EDS}
    selections=json.loads((PART/'SOURCE_SELECTION.json').read_text())['editions']
    review_locators={}
    for ed,pre,*_ in EDS:
        native={int(k.split('-')[-1]):v['page']+1 for k,v in destinations.items() if k.startswith(pre+'-native-') and k.split('-')[-1].isdigit()}
        pages=sorted(native);samples=([pages[min(len(pages)-1,int((len(pages)-1)*q))] for q in (0,.25,.5,.75,1)] if pages else [])
        review_locators[ed]={'language_opening':ranges[ed][0],'body_first_page':body_ranges[ed][0],
                             **{'source_'+str(s):native[s] for s in samples},'last_body_page':ranges[ed][1]}
        if selections[ed]['beta_native_page_counts']:
            review_locators[ed]['beta_source_pages']={s:native[int(s)] for s in selections[ed]['beta_native_page_counts'] if int(s) in native}
            glyphs=[]
            for n in range(body_ranges[ed][0]-1,body_ranges[ed][1]):
                for block in doc[n].get_text('dict')['blocks']:
                    for line in block.get('lines',[]):
                        for span in line['spans']:
                            if 'ϐ' in span['text']:glyphs.append({'PDF_page':n+1,'size':span['size'],'bbox':span['bbox'],'text':span['text']})
            review_locators[ed]['beta_native_page_counts']=selections[ed]['beta_native_page_counts']
            review_locators[ed]['beta_examples_by_size']=sorted(glyphs,key=lambda x:x['size'])[:2]+sorted(glyphs,key=lambda x:-x['size'])[:2]
    text = subprocess.run(["pdftotext", str(pdf), "-"], check=True, stdout=subprocess.PIPE).stdout
    result = {"part": PART_ID, "preflight": preflight, "passes": iteration,
              "engine": subprocess.run(["pdflatex", "--version"], capture_output=True, text=True).stdout.splitlines()[0],
              "command": "pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex",
              "PDF_sha256": sha(pdf), "pages": len(doc), "PDF_bytes": pdf.stat().st_size,
              "pdftotext_default_bytes": len(text), "language_PDF_pages": ranges, "body_PDF_pages":body_ranges,"navigation_starts": starts,
              "review_locators": review_locators,
              "problems": problems, "maximum_overfull_pt": max(overfull, default=0),
              "source_bytes": sum(p.stat().st_size for p in UPLOAD.glob("*.tex")),
              "contents_PDF_pages":[destinations["deposit-contents"]["page"]+1,starts["deposit-about"]-1]}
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

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--part',required=True,choices=['II.'+str(i) for i in range(1,10)]);p.add_argument('--stage',action='store_true');p.add_argument('--build',action='store_true');a=p.parse_args()
    PART_ID=a.part;NUMBER=int(PART_ID.split('.')[1]);PART=ROOT/'out/hexagon'/PART_ID;UPLOAD=PART/'upload';BUILD=ROOT/'_hexagon_build'/PART_ID
    if a.stage or not a.build:stage()
    if a.build or not a.stage:build()
