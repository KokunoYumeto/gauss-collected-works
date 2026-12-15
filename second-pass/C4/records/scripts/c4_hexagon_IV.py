#!/usr/bin/env python3
"""Build current-overlay Volume IV at the nine independently agreed plan cuts.

Preserves all printed source words, formulas and edition-specific note definitions.
Only pdfLaTeX font implementation, navigation, page geometry and bounded grouping
at the work boundaries are adapted. No shell escape; unchanged assets remain
FROM_ATTACHMENTS references materialized only in temporary build directories.
"""
import argparse,csv,hashlib,json,pathlib,re,sys
from c4_hexagon_I import sha,active,resource,tex_environment,full_body,INPUT,BOOKMARK,GRAPHIC
import c4_hexagon_II as previous
ROOT=pathlib.Path(__file__).resolve().parents[2]
NUMBER=1;PART_ID='IV.1';PART=ROOT/'out/hexagon/IV.1';UPLOAD=PART/'upload';BUILD=ROOT/'_hexagon_build/IV.1'
USES_BETA=False
EDS=[('original','orig','latin','original-language/volume-IV','source.tex','Gauss, Werke IV','Original Latin text'),
     ('english','en','english','translations/volume_IV/english','main.tex','Gauss, Collected Works, Volume IV','English translation'),
     ('german','de','ngerman','translations/volume_IV/german','main.tex','Gauss, Werke IV','Modern German translation')]
ORIGINAL_LABELS={1:'Original Latin text',2:'Original Latin and German texts',3:'Original German text',4:'Original German and Latin texts',5:'Original German text',6:'Original German text',7:'Original German text',8:'Original German text',9:'Original German text'}
SCOPES={1:('Theoria combinationis observationum','First (1821) and second (1823) parts'),2:('The Supplement and observational precision','Supplementum (1826), notices and the 1816 paper'),3:("Probability and the professors' widows' fund",'Posthumous actuarial reports and calculations'),4:('Life annuities, mapping and curved surfaces','Annuity tables, conformal mapping and the 1827 Disquisitiones'),5:('Investigations in higher geodesy','First (1843) and second (1846) memoirs with tables'),6:('Geometry and geodesy','Notices, reviews and miscellaneous papers'),7:('The Hanover triangulation','General coordinate register and editorial remarks'),8:('The Abrisse of the Hanover triangulation','First part of the station summaries'),9:('The later Abrisse and survey documents','Later seasons, reports, plans, memoranda, errata and contents')}
EXPECTED_CUTS={
'original':[0,122719,257698,479483,702055,885162,1055317,1240986,1359479,1505710],
'english':[0,141546,274091,477057,695958,871073,1035985,1222352,1342070,1485601],
'german':[0,147410,285876,501363,727479,908062,1082200,1268423,1387936,1533496]}

def cuts_for(edition,full):
    cuts=[0]
    for target in ['supplementum','witwen','tafeln-leibrenten','geodaesie1','anzeigen-curvas','coordinaten-verzeichniss','abrisse','abrisse-470']:
        mark=next(m for m in BOOKMARK.finditer(full) if m.group(3)==target)
        at=full.rfind(r'\clearpage',max(0,mark.start()-700),mark.start())
        if at<0:raise RuntimeError('Work opening lost clearpage: '+target)
        cuts.append(at)
    cuts.append(len(full))
    if cuts!=EXPECTED_CUTS[edition]:raise RuntimeError('Current IV cuts differ from independently agreed source: '+edition+' '+str(cuts))
    return cuts

def brace_end(text,start):
    depth=0
    for i in range(start,len(text)):
        if i and text[i-1]=='\\':continue
        if text[i]=='{':depth+=1
        elif text[i]=='}':
            depth-=1
            if depth==0:return i+1
    raise RuntimeError('Unclosed source definition')

def note_definitions(text):
    found=[]
    for m in re.finditer(r'\\expandafter\\(?:gdef|def)\\csname\s*HistoricalNoteText[^\\]*\\endcsname\s*\{',text):
        found.append(text[m.start():brace_end(text,m.end()-1)])
    return '\n'.join(found)+'\n'

def pre_document_notes(base,main_text):
    files=[]
    def expand(text,trail=()):
        def sub(m):
            rel=pathlib.PurePosixPath(m.group(1));rel=rel if rel.suffix else rel.with_suffix('.tex')
            if rel.name=='common.tex':return ''
            if rel.is_absolute() or '..' in rel.parts or rel in trail:raise RuntimeError('Unsafe preamble input')
            path=active(base/rel);raw=path.read_text();files.append({'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path)})
            return '% pre-document source: '+str(rel)+'\n'+expand(raw,trail+(rel,))
        return INPUT.sub(sub,text)
    raw=expand(main_text.split(r'\begin{document}',1)[0])
    raw=re.sub(r'\\usepackage(?:\[[^]]*\])?\{[^}]+\}', '', raw)
    return raw,files

def selected_body(edition,base,entry):
    full,spans,path=full_body(edition,base,entry);cuts=cuts_for(edition,full);lo,hi=cuts[NUMBER-1:NUMBER+1];body=full[lo:hi]
    rows=[]
    for row in sorted(spans,key=lambda x:x['flat_start']):
        a=max(lo,row['flat_start']);b=min(hi,row['flat_end'])
        if a<b:rows.append({**row,'selected_start':a-row['flat_start'],'selected_end':b-row['flat_start'],'selected_characters':b-a})
    leaves=list(re.finditer(r'\\SourceLeaf\{([^}]+)\}',full[:lo]));native=leaves[-1].group(1) if leaves else None
    census={};diagrams=[]
    for m in re.finditer(r'\\SourceLeaf\{([^}]+)\}|\\varbeta\b|\\begin\{tikzpicture\}',body):
        if m.group(1):native=m.group(1)
        elif m.group().startswith(r'\varbeta'):census[native]=census.get(native,0)+1
        else:diagrams.append(native)
    notes,notes_files=pre_document_notes(base,path.read_text())
    headers={}
    for m in re.finditer(r'\\fancyhead\[([^]]+)\]\{',full[:lo]):headers[m.group(1)]=full[m.start():brace_end(full,m.end()-1)]
    header='\n'.join(headers.values())
    article=''
    for m in re.finditer(r'\\renewcommand\{\\Article\}\[1\]\{',full[:lo]):article=full[m.start():brace_end(full,m.end()-1)]
    common=active(base/'common.tex')
    return body,{'main':path.relative_to(ROOT).as_posix(),'main_sha256':sha(path),'common':common.relative_to(ROOT).as_posix(),'common_sha256':sha(common),'flat_body_sha256':hashlib.sha256(full.encode()).hexdigest(),'flat_interval':[lo,hi],'all_part_cuts':cuts,'files':rows,'pre_document_files':notes_files,'pre_document_notes':notes,'inherited_note_definitions':note_definitions(full[:lo]),'inherited_header':header,'inherited_article_definition':article,'boundary_prefix':'', 'boundary_suffix':'', 'source_start':body[:250],'source_end':body[-250:],'beta_native_page_counts':census,'diagram_native_pages':diagrams,'article_sequence':re.findall(r'\\(?:[A-Za-z]*Article)\{([^}]*)\}',body)}

def converted_common(base):
    text=active(base/'common.tex').read_text();lines=[]
    for line in text.splitlines():
        if line.startswith((r'\documentclass',r'\usepackage',r'\hypersetup',r'\setmainfont',r'\newfontfamily\GaussBetaFont',r'\newcommand{\varbeta}',r'\newcommand{\SourceLeaf}')):continue
        if line.startswith(r'\setlength{\emergencystretch}'):lines.append(r'\setlength{\emergencystretch}{3em}')
        else:lines.append(line)
    return '\n'.join(lines)+'\n'

def preamble():
    text=r"""\documentclass[11pt,oneside,openany]{book}
\usepackage[paperwidth=7in,paperheight=10in,inner=.72in,outer=.72in,top=.75in,bottom=.78in,headheight=14pt]{geometry}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern,textcomp}
\usepackage[latin,german,ngerman,english]{babel}
\usepackage{amsmath,amssymb,graphicx,microtype,fancyhdr,needspace,longtable,pdflscape,pict2e,tikz,xcolor}
\usepackage[unicode,colorlinks=true,linkcolor={blue!50!black},urlcolor={blue!50!black},bookmarksnumbered=false,bookmarksopen=true,bookmarksopenlevel=-1,pdfpagemode=UseOutlines,hypertexnames=false,hyperfootnotes=false]{hyperref}
\usepackage[user,abspage]{zref}
\newcommand{\DepositChapterMarker}[2]{\pdfbookmark[-1]{#1}{#2}\hypertarget{#2}{}\zlabel{#2}}
\makeatletter
\newcommand{\DepositEntry}[4]{\ifnum#1=0\addvspace{.45em}\begingroup\bfseries\@dottedtocline{0}{0em}{1.8em}{\hyperlink{#4}{\numberline{#2}#3}}{\zref[abspage]{#4}}\endgroup\else\@dottedtocline{1}{1.6em}{2.4em}{\hyperlink{#4}{\numberline{#2}#3}}{\zref[abspage]{#4}}\fi}
\makeatother
\newcommand{\EdPrefix}{}
\newcommand{\SourceLeaf}[1]{\hypertarget{\EdPrefix native-#1}{}\label{\EdPrefix native-#1}}
\newcommand{\BookRunningTitle}{Gauss, Collected Works, Volume IV}
\newsavebox{\CfourRunningTitleBox}
\newcommand{\CfourFittedHeader}[1]{\sbox{\CfourRunningTitleBox}{#1}\ifdim\wd\CfourRunningTitleBox>\textwidth\resizebox{\textwidth}{!}{\usebox{\CfourRunningTitleBox}}\else\usebox{\CfourRunningTitleBox}\fi}
\NewCommandCopy\CfourOriginalFancyhead\fancyhead
\renewcommand{\fancyhead}[2][]{\CfourOriginalFancyhead[#1]{\CfourFittedHeader{#2}}}
\pagestyle{fancy}\fancyhf{}\fancyhead[L]{\small\nouppercase{\BookRunningTitle}}\fancyfoot[C]{\thepage}\renewcommand{\headrulewidth}{.25pt}
\setlength{\emergencystretch}{3em}
\widowpenalty=10000\clubpenalty=10000\displaywidowpenalty=10000\raggedbottom
"""
    if USES_BETA:text+=r"""\newcommand{\GaussGlyph}[2]{\leavevmode\pdfliteral page{/Span<</ActualText<FEFF#1>>>BDC}\raisebox{-0.0100em}{\includegraphics[height=0.7260em]{#2}}\pdfliteral page{EMC}}
\newcommand{\varbeta}{\mathord{\text{\GaussGlyph{03D0}{GaussBetaSymbol.pdf}}}}
"""
    return text

def deposit_title():
    return r"""\begin{titlepage}\centering
{\large Carl Friedrich Gauss\par}\medskip
{\LARGE\bfseries Collected Works (Werke)\par}\medskip
{\large Volume IV (G\"ottingen, 1873)\par}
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
        if not (UPLOAD/('gauss_werke_04_'+kind+'.tex')).exists():raise RuntimeError('Metadata inputs missing')
    selections={};assets={};contents=[];groups=[]
    for edition,prefix,language,basedir,entry,running,title in EDS:
        if edition=='original':title=ORIGINAL_LABELS[NUMBER];language='latin' if NUMBER in (1,2) else 'german'
        base=pathlib.PurePosixPath(basedir);body,selection=selected_body(edition,base,entry)
        USES_BETA|=bool(selection['beta_native_page_counts'])
        common=converted_common(base);notes=selection['pre_document_notes']+selection['inherited_note_definitions']+selection['inherited_article_definition']
        entries=[]
        def bookmark(m):
            target=m.group(3) if m.group(3).startswith(prefix+'-') else prefix+'-'+m.group(3)
            target=target.replace('#1',r'\pdfescapehex{\detokenize{#1}}')
            answer=r'\pdfbookmark['+m.group(1)+']{'+m.group(2)+'}{'+target+'}'
            if (int(m.group(1))<=0 or (NUMBER==9 and m.group(3).startswith('abrisse-'))) and '#' not in target:
                entries.append((m.group(2),target));answer+=r'\hypertarget{'+target+r'}{}\zlabel{'+target+'}'
            if edition=='original' and m.group(3) in ('anzeigen','genauigkeit','superficies'):
                answer=r'\selectlanguage{'+('latin' if m.group(3)=='superficies' else 'german')+'}'+answer
            return answer
        language_marker=r'\pdfbookmark[-1]{'+title+'}{'+prefix+r'-edition}\hypertarget{part-'+prefix+r'}{}\zlabel{part-'+prefix+'}'
        body_marker=r'\hypertarget{body-'+prefix+r'}{}\zlabel{body-'+prefix+'}'
        if NUMBER==1:
            if edition=='original':body=body.replace(r'\SourceLeaf{002}',language_marker+body_marker+r'\SourceLeaf{002}',1)
            else:
                body=body.replace(r'\thispagestyle{empty}',r'\thispagestyle{empty}'+language_marker+body_marker,1)
                first_title='Theory of the Combination of Observations. First Part' if edition=='english' else 'Theorie der Kombination von Beobachtungen. Erster Teil'
                body=body.replace(r'\SourceLeaf{008}',r'\pdfbookmark[0]{'+first_title+r'}{theoria-prior}\SourceLeaf{008}',1)
        else:
            body=body.replace(r'\clearpage',r'\clearpage'+body_marker,1)
        body=BOOKMARK.sub(bookmark,body);common=BOOKMARK.sub(bookmark,common);notes=BOOKMARK.sub(bookmark,notes)
        entries=[x for x in entries if not x[1].endswith('-edition')]
        def graphic(m):
            path=active(base/pathlib.PurePosixPath(m.group(2)));name=pathlib.PurePosixPath(m.group(2)).name
            row={'path_in_upload':name,'path_in_attachments':path.relative_to(ROOT).as_posix(),'sha256':sha(path)}
            if name in assets and assets[name]['sha256']!=row['sha256']:
                name=prefix+'_'+name;row['path_in_upload']=name
            assets[name]=row;return m.group(1)+'{'+name+'}'
        body=GRAPHIC.sub(graphic,body)
        filename='gauss_werke_04_'+edition+'.tex';(UPLOAD/filename).write_text('% Current-overlay '+PART_ID+' selected source; layout/anchors/font implementation only.\n'+body)
        selection['generated_body']=filename;selection['generated_sha256']=sha(UPLOAD/filename);selections[edition]=selection
        opening=[]
        if NUMBER>1:
            opening=[r'\mainmatter\begin{titlepage}\centering',language_marker,r'\vspace*{1cm}{\Large Carl Friedrich Gauss\par}\bigskip',r'{\LARGE Collected Works (Werke)\par}\bigskip',r'{\Large '+title+r'\par}\medskip',r'{\large Volume IV, Part '+str(NUMBER)+r' of 9\par}\bigskip',r'{\large '+SCOPES[NUMBER][0]+r'\par}\medskip',r'{\large '+SCOPES[NUMBER][1]+r'\par}\vfill\end{titlepage}']
        contents.append((title,'part-'+prefix,entries))
        layout_context=''
        if NUMBER==3 and edition=='english':
            layout_context=r'\NewCommandCopy\CfourOriginalSourceLeaf\SourceLeaf\NewCommandCopy\CfourOriginalTabular\tabular\renewcommand{\SourceLeaf}[1]{\CfourOriginalSourceLeaf{#1}\ifnum#1=175\renewcommand{\tabular}{\setlength{\tabcolsep}{.15pt}\CfourOriginalTabular}\fi}'
        if NUMBER==4 and edition in ('english','german'):
            layout_context=r'\NewCommandCopy\CfourOriginalSourceLeaf\SourceLeaf\renewcommand{\SourceLeaf}[1]{\CfourOriginalSourceLeaf{#1}\ifnum#1=260\setlength{\emergencystretch}{6em}\else\ifnum#1=261\setlength{\emergencystretch}{3em}\fi\fi}'
        groups += [r'\clearpage\begingroup\markboth{}{}',r'\renewcommand{\EdPrefix}{'+prefix+'-}',common,notes,r'\selectlanguage{'+language+'}',r'\let\url\nolinkurl\renewcommand{\href}[2]{#2}\renewcommand{\hyperlink}[2]{#2}','\n'.join(opening),selection['inherited_header'],layout_context,selection['boundary_prefix'],r'\typeout{C4BODYBEGIN:'+edition+'}',r'\input{'+filename[:-4]+'}',selection['boundary_suffix'],r'\typeout{C4BODYEND:'+edition+'}',r'\clearpage\endgroup']
    if USES_BETA:
        for name in ('GaussBetaSymbol.pdf','GaussLatitude-OFL.txt'):
            path=ROOT/'GAUSS_HEXAGON_FORM/pipeline/glyphs/latfont'/name;assets[name]={'path_in_upload':name,'path_in_attachments':path.relative_to(ROOT).as_posix(),'sha256':sha(path)}
    toc=[r'\clearpage\chapter*{Contents}\markboth{Contents}{Contents}\hypertarget{deposit-contents}{}\zlabel{deposit-contents}',r'\noindent The numbered entries below contain only this part. Page numbers are absolute pages of this PDF.\par\medskip',r'\DepositEntry{0}{1}{About this part}{deposit-about}']
    for n,(title,target,entries) in enumerate(contents,2):
        toc.append(r'\DepositEntry{0}{'+str(n)+'}{'+title+'}{'+target+'}')
        for k,(heading,anchor) in enumerate(entries,1):
            if NUMBER==6 and anchor=='de-anzeigen-mollweide-1814':
                heading=heading.replace('Mollweide: ',r'Mollweide:\newline ')
            if NUMBER==5 and anchor in ('de-geodaesie1','de-geodaesie2'):
                heading=heading.replace('. Erste',r'.\newline Erste').replace('. Zweite',r'.\newline Zweite')
            toc.append(r'\DepositEntry{1}{'+str(n)+'.'+str(k)+'}{'+heading+'}{'+anchor+'}')
    toc.append(r'\DepositEntry{0}{5}{References}{deposit-references}')
    metadata=json.loads((PART/'HEXAGON_METADATA.json').read_text())
    main=['% Current corrected Volume IV part, pdfLaTeX form only.',preamble(),r'\hypersetup{pdftitle={'+metadata['title'].replace('–','--')+r'},pdfauthor={Carl Friedrich Gauss}}',r'\begin{document}\frontmatter',deposit_title(),'\n'.join(toc),r'\clearpage\input{gauss_werke_04_about}','\n'.join(groups),r'\clearpage\selectlanguage{english}\renewcommand{\BookRunningTitle}{Gauss, Collected Works, Volume IV}',r'\input{gauss_werke_04_references}\end{document}','']
    (UPLOAD/'main.tex').write_text('\n'.join(main));(PART/'SOURCE_SELECTION.json').write_text(json.dumps({'part':PART_ID,'editions':selections},ensure_ascii=False,indent=2)+'\n')
    with (UPLOAD/'FROM_ATTACHMENTS.tsv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=['path_in_upload','path_in_attachments','sha256'],delimiter='\t',lineterminator='\n');wr.writeheader();wr.writerows(assets.values())
    print('Staged',PART_ID,'source files',[len(x['files']) for x in selections.values()],flush=True)

def build():
    for key in ('ROOT','NUMBER','PART_ID','PART','UPLOAD','BUILD','EDS'):setattr(previous,key,globals()[key])
    previous.build()
    import fitz
    pdf=PART/(PART_ID+'.pdf');doc=fitz.open(pdf);destinations=doc.resolve_names();result=json.loads((PART/'BUILD.json').read_text());selections=json.loads((PART/'SOURCE_SELECTION.json').read_text())['editions']
    for ed,pre,*_ in EDS:
        result['review_locators'][ed]['diagram_source_pages']={n:destinations[pre+'-native-'+n]['page']+1 for n in selections[ed]['diagram_native_pages'] if pre+'-native-'+n in destinations}
    for region in result.get('earlier_overflow_over_10pt',{}).get('regions',[]):
        anchor=region.get('final_page_resolve_from')
        if anchor in destinations:region['final_PDF_page']=destinations[anchor]['page']+1
    if NUMBER==3:
        result['layout_adjustments']=[{'edition':'english','source':'Native175–177 membership tables','change':'Reduce tabular column padding from1pt to.15pt at these three tables through a local SourceLeaf/tabular wrapper; retain source font size and every body byte.','final_PDF_pages':[destinations['en-native-'+str(n)]['page']+1 for n in (175,176,177)]}]
    if NUMBER==4:
        result['layout_adjustments']=[{'edition':ed,'source':'Native260 paragraph before displayed formula[8]','change':'Use6em emergency paragraph stretch from SourceLeaf260 to261, restoring3em; every body byte retained.','final_PDF_page':destinations[pre+'-native-260']['page']+1} for ed,pre in [('english','en'),('german','de')]]
    if NUMBER==6:
        result['layout_adjustments']=[{'source':'Translation notices referring to the two geodesy memoirs','change':'Preserve visible cross-reference labels as plain text with local hyperlink wrapper; title/Contents navigation remains active.'},{'source':'Generated Contents entry4.7','change':'Wrap after Mollweide: so the historical year1814 remains visibly separated from absolute page127; all selected body bytes unchanged.','final_PDF_page':3}]
    if NUMBER==5:
        result['layout_adjustments']=[{'source':'Generated Contents entries4.1 and4.3','change':'Wrap before Erste Abhandlung and Zweite Abhandlung to keep absolute page numbers144 and179 visibly separate; all selected body bytes unchanged.','final_PDF_page':2}]
    result['landscape_pages']=[i+1 for i,p in enumerate(doc) if p.rect.width>p.rect.height]
    (PART/'BUILD.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--part',required=True,choices=['IV.'+str(i) for i in range(1,10)]);p.add_argument('--stage',action='store_true');p.add_argument('--build',action='store_true');a=p.parse_args()
    PART_ID=a.part;NUMBER=int(PART_ID.split('.')[1]);PART=ROOT/'out/hexagon'/PART_ID;UPLOAD=PART/'upload';BUILD=ROOT/'_hexagon_build'/PART_ID
    if a.stage or not a.build:stage()
    if a.build or not a.stage:build()
