#!/usr/bin/env python3
"""Volume VI Hexagon adapter, current C4 sources and sixteen agreed work cuts.

Source boundaries are pinned and independently agreed. Original live scopes are
replayed outside the exact body slices. Named astronomical macros and current
vector drawing instructions are adapted to the supplied pdfLaTeX form.
No later volume is read; no font files are copied to upload.
"""
import argparse, csv, hashlib, json, pathlib, re, sys, functools
from c4_hexagon_I import sha, active, resource, full_body, INPUT, BOOKMARK, GRAPHIC
import c4_hexagon_IV as inherited
import c4_hexagon_II as previous
ROOT=pathlib.Path(__file__).resolve().parents[2]
EDS=[('original','orig','german','original-language/volume-VI/edition-20261114','source.tex','Gauss, Werke VI','Original German text'),
     ('english','en','english','translations/volume_VI/english','main.tex','Gauss, Collected Works, Volume VI','English translation'),
     ('german','de','ngerman','translations/volume_VI/german','main.tex','Gauss, Werke VI','Modern German translation')]
NUMBER=1;PART_ID='VI.1';PART=ROOT/'out/hexagon/VI.1';UPLOAD=PART/'upload';BUILD=ROOT/'_hexagon_build/VI.1'
EXPECTED_CUTS={'original': [0, 191049, 430546, 645323, 822629, 981667, 1116023, 1281820, 1445433, 1610132, 1718462, 1887756, 2045418, 2200882, 2374294, 2545263, 2728235], 'english': [0, 172446, 389686, 601352, 798940, 1012132, 1173718, 1360454, 1543102, 1716362, 1854030, 2051156, 2211546, 2383542, 2574867, 2761473, 2957899], 'german': [0, 179210, 401855, 621366, 825583, 1046532, 1214592, 1406355, 1596298, 1777365, 1919899, 2119479, 2291364, 2473288, 2676382, 2872086, 3075700]}
ASTRO_SLOTS={'AscendingNode':('260A',19),'DescendingNode':('260B',20),'Opposition':('260D',87),'Jupiter':('2643',88),'Earth':('2641',38),'Mercury':('263F',39),'Taurus':('2649',93),'Virgo':('264D',96),'Aquarius':('2652',101),'MoonLeft':('263D',37)}
ASTEROIDS={'Ceres':('26B3','GaussCeres.pdf'),'Pallas':('26B4','GaussPallas.pdf'),'Juno':('26B5','GaussJuno.pdf')}
EXPECTED_HASHES={'original': '9dd7362b6d95f268f1b5e15f1e2405d762d086c0600d33659505197eebfbfcda', 'english': '34e78f1223fc82e5d9a300e5f04e4e4a286c55339c00b5db74eb20cc10cb4408', 'german': 'db6130a9b74fa7675640385c32119375ca28aa46c7cfd43f5ca862cd7a59d7ca'}
SCOPES={1: ('Pallas, the comet of 1813 and determination of latitude', 'Notices and the first miscellaneous astronomical papers'), 2: ('Miscellaneous astronomical papers', 'Easter, planetary places, aberration, nutation and orbit methods'), 3: ('Astronomical tables and letters', 'Reports on Ceres and Pallas, 1801--1802'), 4: ('Reports on Ceres, Pallas and Juno', 'October 1802--April 1805'), 5: ('Reports on Juno, comets, Pallas and Vesta', 'May 1805--early 1808'), 6: ('Reports on the four minor planets', 'March 1808--August 1811'), 7: ('Pallas and the great comet of 1811', 'Reports through April 1813'), 8: ('Comets, minor planets and instruments', 'May 1813--March 1818'), 9: ('Comets, instruments and the Moon', 'March 1818--February 1822'), 10: ('Astronomical observations and reports', 'April 1822--August 1844'), 11: ('Late astronomical observations and reports', "August 1844--1852; Schering's notice"), 12: ('Reviews of works by others, I', 'From Rohde to the Connaissance des tems for 1810'), 13: ('Reviews of works by others, II', "From Lindenau's solar-diameter report"), 14: ('Reviews of works by others, III', "From Burckhardt's lunar tables to Piazzi's star catalogue"), 15: ('Reviews of works by others, IV', "From Müller's eclipse guide"), 16: ('Reviews of works by others, V', "Brambilla, the later reviews, Schering's remarks and contents")}

def argument(text,start):
    assert text[start]=='{';depth=1;end=start+1
    while depth:
        if text[end]=='{' and text[end-1]!='\\':depth+=1
        elif text[end]=='}' and text[end-1]!='\\':depth-=1
        end+=1
    return text[start+1:end-1],end

def comment_mask(text):
    masked=list(text)
    for link in re.finditer(r'\\(?:href|url)\s*\{',text):
        _,end=argument(text,link.end()-1)
        for pos in range(link.end(),end):
            if masked[pos]=='%':masked[pos]='_'
    safe=''.join(masked);spans=list(re.finditer(r'(?<!\\)%[^\n]*',safe))
    result=list(text)
    for match in spans:result[match.start():match.end()]=[' ']*len(match.group())
    return ''.join(result)

def scoped_declarations(text):
    """Replay live declarations only, respecting explicit, brace and environment scopes.

    Definitions are consumed as opaque balanced arguments: their inner settings
    are not executed while selecting context. Closed source scopes contribute
    nothing. Active explicit groups retain their original nesting for later
    source endgroup tokens; layout and note definitions are not printed here.
    """
    clean=comment_mask(text)
    frames=[{'kind':'root','start':0,'items':{}}];i=0;command=re.compile(r'\\([A-Za-z@]+|.)',re.S)
    def put(key,start,end):frames[-1]['items'][key]=(start,text[start:end])
    while i<len(clean):
        c=clean[i]
        if c=='{':frames.append({'kind':'brace','start':i,'items':{}});i+=1;continue
        if c=='}':
            assert len(frames)>1 and frames[-1]['kind']=='brace',('brace',i,frames[-1]['kind'])
            frames.pop();i+=1;continue
        if c=='$':
            marker='$$' if clean[i:i+2]=='$$' else '$'
            if frames[-1]['kind']=='math:'+marker:frames.pop()
            else:frames.append({'kind':'math:'+marker,'start':i,'items':{}})
            i+=len(marker);continue
        if c!="\\":i+=1;continue
        m=command.match(clean,i);name=m.group(1);start=i;j=m.end()
        if name in ['[','(']:frames.append({'kind':'math:'+name,'start':i,'items':{}});i=j;continue
        if name in [']',')']:
            assert frames[-1]['kind']=='math:'+({']':'[',')':'('}[name]),(name,i,frames[-1]['kind'])
            frames.pop();i=j;continue
        if name in ['newcommand','renewcommand','providecommand','newenvironment','renewenvironment']:
            if clean[j:j+1]=='*':j+=1
            while clean[j].isspace():j+=1
            key,j=argument(clean,j)
            while clean[j].isspace():j+=1
            while clean[j:j+1]=='[':
                j=clean.index(']',j)+1
                while clean[j].isspace():j+=1
            _,j=argument(clean,j)
            if name.endswith('environment'):
                while clean[j].isspace():j+=1
                _,j=argument(clean,j)
            put('definition:'+key,start,j);i=j;continue
        if name=='expandafter' and clean.startswith(r'\def\csname',j):
            endname=clean.index(r'\endcsname',j);key=clean[j+len(r'\def\csname'):endname]
            j=endname+len(r'\endcsname')
            while clean[j].isspace():j+=1
            _,j=argument(clean,j);put('csname:'+key,start,j);i=j;continue
        if name in ['def','gdef','xdef']:
            q=re.match(r'\\([A-Za-z@]+)',clean[j:]);assert q,(name,j)
            key=q.group(1);j=clean.index('{',j+len(q.group()))
            _,j=argument(clean,j);put('definition:'+key,start,j);i=j;continue
        if name in ['begingroup','bgroup']:
            frames.append({'kind':'explicit','start':start,'items':{}});i=j;continue
        if name in ['endgroup','egroup']:
            assert len(frames)>1 and frames[-1]['kind']=='explicit',('endgroup',start,frames[-1]['kind'])
            frames.pop();i=j;continue
        if name in ['begin','end']:
            while clean[j].isspace():j+=1
            env,j=argument(clean,j)
            if name=='begin':frames.append({'kind':'environment:'+env,'start':start,'items':{}})
            else:
                assert frames[-1]['kind']=='environment:'+env,(start,env,frames[-1]['kind'])
                frames.pop()
            i=j;continue
        if name in ['fancyhead','fancyfoot','fancyhf','pagestyle','setlength','addtolength','setcounter','addtocounter','fontsize']:
            option=''
            if clean[j:j+1]=='[':end=clean.index(']',j)+1;option=clean[j:end];j=end
            while clean[j].isspace():j+=1
            if clean[j:j+1]!='{':i=j;continue
            key,j=argument(clean,j)
            if name in ['setlength','addtolength','setcounter','addtocounter','fontsize']:
                while clean[j].isspace():j+=1
                _,j=argument(clean,j)
            put(name+option+(':'+key if name not in ['fancyhead','fancyfoot','fancyhf','pagestyle','fontsize'] else ''),start,j)
            i=j;continue
        if name in ['frenchspacing','nonfrenchspacing','sloppy','fussy','raggedbottom','flushbottom','normalsize','small','footnotesize','selectfont']:
            put(name,start,j);i=j;continue
        i=j
    assert all(f['kind'] in ['root','explicit'] for f in frames),[(f['kind'],f['start']) for f in frames]
    return frames


def cuts_for(edition, full):
    cuts=EXPECTED_CUTS[edition]
    if cuts[-1]!=len(full) or hashlib.sha256(full.encode()).hexdigest()!=EXPECTED_HASHES[edition]:
        raise RuntimeError('VI source changed; recheck source cuts: '+edition)
    return cuts


def engine_syntax(text):
    """Keep every drawing operator, dimension and ActualText value unchanged.

    pdfTeX's default pdfliteral places drawing coordinates at the current point;
    direct/page suppress that translation. See the primary pdfTeX manual, §4.14:
    https://mirrors.ibiblio.org/CTAN/systems/doc/pdftex/manual/pdftex-a.pdf
    """
    text=re.sub(r'\\special\{pdf:bcontent\}\s*\\special\{pdf:code ([^{}]*)\}\s*\\special\{pdf:econtent\}',
                lambda m:r'\pdfliteral{'+m.group(1)+'}',text)
    text=re.sub(r'\\special\{pdf:literal direct ([^{}]*)\}',lambda m:r'\pdfliteral page{'+m.group(1)+'}',text)
    if r'\special{pdf:' in text:raise RuntimeError('Unconverted VI PDF special')
    text=text.replace(r'\addfontfeatures{LetterSpace=10}',r'\lsstyle{}')
    return text


def namespace(text, prefix):
    return re.sub(r'\\(hypertarget|label|hyperlink|ref|pageref)\{(native-[^}]+)\}',
                  lambda m:'\\'+m.group(1)+'{'+prefix+'-'+m.group(2)+'}',text)


def drop_metadata(text):
    while True:
        m=re.search(r'\\hypersetup\s*\{',text)
        if not m:return text
        _,end=argument(text,m.end()-1);text=text[:m.start()]+text[end:]


@functools.lru_cache(maxsize=3)
def expanded(edition,basedir,entry):
    return full_body(edition,pathlib.PurePosixPath(basedir),entry)


def selected_body(edition,base,entry):
    full,spans,path=expanded(edition,str(base),entry);cuts=cuts_for(edition,full)
    lo,hi=cuts[NUMBER-1:NUMBER+1];body=full[lo:hi]
    frames=scoped_declarations(full[:lo]) if lo else [{'kind':'root','start':0,'items':{}}]
    end_frames=scoped_declarations(full[:hi])
    pieces=[]
    for i,frame in enumerate(frames):
        if i:pieces.append(r'\begingroup')
        pieces.extend(value for _,value in sorted(frame['items'].values()))
    context='\n'.join(pieces)
    ending='\n'.join([r'\endgroup']*(len(end_frames)-1))
    rows=[]
    for row in sorted(spans,key=lambda x:x['flat_start']):
        a=max(lo,row['flat_start']);b=min(hi,row['flat_end'])
        if a<b:rows.append({**row,'selected_start':a-row['flat_start'],'selected_end':b-row['flat_start'],'selected_characters':b-a})
    notes,note_files=inherited.pre_document_notes(base,path.read_text())
    notes=drop_metadata(notes)
    natives=list(re.finditer(r'\\SourceLeaf\{([^}]+)\}',full[:lo]));native=natives[-1].group(1) if natives else None
    beta={};signs={};vectors={};figures=[]
    macros=list(ASTRO_SLOTS)+list(ASTEROIDS)+['CeresReversed','varbeta','MeanMotionGlyph']
    source_vectors=set()
    for source in (full,notes):
        for m in re.finditer(r'\\newcommand\{\\([A-Za-z]+)\}(?:\[[^]]*\])?\s*\{',source):
            value,_=argument(source,m.end()-1)
            if r'\special{pdf:code' in value:source_vectors.add(m.group(1))
    scan=re.compile(r'\\SourceLeaf\{([^}]+)\}|\\('+ '|'.join(macros+sorted(source_vectors))+r')\b|\\begin\{picture\}')
    for m in scan.finditer(body):
        if m.group(1):native=m.group(1)
        elif m.group(2)=='varbeta':beta[native]=beta.get(native,0)+1
        elif m.group(2) in macros:
            key=m.group(2);signs.setdefault(key,{})[native]=signs.setdefault(key,{}).get(native,0)+1
        elif m.group(2):vectors.setdefault(m.group(2),set()).add(native)
        else:figures.append(native)
    common=active(base/'common.tex')
    return body,{'main':path.relative_to(ROOT).as_posix(),'main_sha256':sha(path),'common':common.relative_to(ROOT).as_posix(),'common_sha256':sha(common),
        'flat_body_sha256':hashlib.sha256(full.encode()).hexdigest(),'flat_interval':[lo,hi],'all_part_cuts':cuts,'files':rows,
        'pre_document_files':note_files,'pre_document_notes':notes,'inherited_nonprinting_context':context,
        'context_frames':[{'kind':f['kind'],'source_flat_start':f['start'],'declaration_keys':list(f['items'])} for f in frames],
        'boundary_suffix':ending,'source_start':body[:250],'source_end':body[-250:],
        'beta_native_page_counts':beta,'astronomy_macro_native_counts':signs,'vector_macro_native_pages':{k:sorted(v,key=lambda x:int(x or 0)) for k,v in vectors.items()},
        'diagram_native_pages':list(dict.fromkeys(figures)),
        'engine_conversion_counts':{'body_vector_triples':body.count(r'\special{pdf:bcontent}'),'body_ActualText_spans':body.count(r'\special{pdf:literal direct')},
        'article_sequence':re.findall(r'\\(?:[A-Za-z]*Article)\{([^}]*)\}',body)}


def converted_common(base):
    text=active(base/'common.tex').read_text();lines=[]
    converted=set(ASTRO_SLOTS)|set(ASTEROIDS)|{'CeresReversed','varbeta'}
    for line in text.splitlines():
        if line.startswith((r'\documentclass',r'\usepackage',r'\hypersetup',r'\setmainfont',r'\newfontfamily',r'\newcommand{\SourceLeaf}')):continue
        if any(line.startswith('\\newcommand{\\'+name+'}') for name in converted):continue
        if line.startswith(r'\setlength{\emergencystretch}'):lines.append(r'\setlength{\emergencystretch}{6em}\tolerance=2000')
        else:lines.append(line)
    return '\n'.join(lines)+'\n'


def preamble():
    inherited.USES_BETA=False
    text=inherited.preamble().replace('Volume IV','Volume VI').replace(r'\usepackage[T1]{fontenc}',r'\usepackage[LGR,T1]{fontenc}\usepackage{textalpha}')
    text=text.replace(r'\setlength{\emergencystretch}{3em}',r'\setlength{\emergencystretch}{6em}\tolerance=2000')
    text+=r"""
\makeatletter\renewcommand{\@pnumwidth}{3em}\renewcommand{\@tocrmarg}{4.2em}\makeatother
\newcommand{\LatitudeSymbols}{\fontencoding{LGR}\fontfamily{lmr}\selectfont}
\DeclareFontFamily{U}{wasy}{}
\DeclareFontShape{U}{wasy}{m}{n}{<-5.5> wasy5 <5.5-6.5> wasy6 <6.5-7.5> wasy7 <7.5-8.5> wasy8 <8.5-9.5> wasy9 <9.5-> wasy10}{}
\DeclareFontShape{U}{wasy}{b}{n}{<-> ssub * wasy/m/n}{}
\DeclareFontShape{U}{wasy}{bx}{n}{<-> ssub * wasy/m/n}{}
\newcommand{\GaussWasy}[1]{{\usefont{U}{wasy}{m}{n}\char#1\relax}}
\input{glyphtounicode}\input{wasy_tounicode}\pdfgentounicode=1
\newcommand{\GaussGlyph}[2]{\leavevmode\pdfliteral page{/Span<</ActualText<FEFF#1>>>BDC}%
\ifnum\pdfstrcmp{#1}{03D0}=0 \raisebox{-0.0100em}{\includegraphics[height=0.7260em]{#2}}%
\else\raisebox{-0.1255em}{\includegraphics[height=0.8569em]{#2}}\fi\pdfliteral page{EMC}}
\newcommand{\varbeta}{\mathord{\text{\GaussGlyph{03D0}{GaussBetaSymbol.pdf}}}}
"""
    for name,(_,slot) in ASTRO_SLOTS.items():text+='\\newcommand{\\'+name+r'}{\ensuremath{\mathord{\text{\GaussWasy{'+str(slot)+'}}}}}\n'
    for name,(unicode,asset) in ASTEROIDS.items():text+='\\newcommand{\\'+name+r'}{\ensuremath{\mathord{\text{\GaussGlyph{'+unicode+'}{'+asset+'}}}}}\n'
    text+=r'\newcommand{\CeresReversed}{\ensuremath{\mathord{\text{\reflectbox{\GaussGlyph{26B3}{GaussCeres.pdf}}}}}}'+'\n'
    if NUMBER==4:text+=r'\begingroup\fontencoding{T1}\fontfamily{lmr}\selectfont\endgroup\DeclareFontShape{T1}{lmr}{m}{scit}{<->ec-lmcsco10}{}'+'\n'
    return text


def deposit_title():
    labels={i:('Original Latin and German texts' if i==1 else 'Original German text') for i in range(1,17)}
    inherited.NUMBER=NUMBER;inherited.SCOPES=SCOPES;inherited.ORIGINAL_LABELS=labels
    return inherited.deposit_title().replace('Volume IV','Volume VI').replace('1873','1874').replace(' of 9',' of 16')


def stage():
    UPLOAD.mkdir(parents=True,exist_ok=True)
    for kind in ('about','references'):
        if not (UPLOAD/('gauss_werke_06_'+kind+'.tex')).exists():raise RuntimeError('VI metadata inputs missing')
    selections={};assets={};contents=[];groups=[]
    for edition,prefix,language,basedir,entry,running,title in EDS:
        if edition=='original' and NUMBER==1:title='Original Latin and German texts';language='latin'
        base=pathlib.PurePosixPath(basedir);body,selection=selected_body(edition,base,entry)
        common=converted_common(base);notes=selection['pre_document_notes'];context=selection['inherited_nonprinting_context']
        entries=[]
        def bookmark(m):
            target=m.group(3) if m.group(3).startswith(prefix+'-') else prefix+'-'+m.group(3)
            target=target.replace('#1',r'\pdfescapehex{\detokenize{#1}}')
            answer=r'\pdfbookmark['+m.group(1)+']{'+m.group(2)+'}{'+target+'}'
            if int(m.group(1))<=1 and '#' not in target:
                entries.append((m.group(2),target));answer+=r'\hypertarget{'+target+r'}{}\zlabel{'+target+'}'
            if edition=='original' and m.group(3)=='anzeigen':answer=r'\selectlanguage{german}'+answer
            return answer
        language_marker=r'\pdfbookmark[-1]{'+title+'}{'+prefix+r'-edition}\hypertarget{part-'+prefix+r'}{}\zlabel{part-'+prefix+'}'
        body_marker=r'\hypertarget{body-'+prefix+r'}{}\zlabel{body-'+prefix+'}'
        if NUMBER==1:
            assert r'\SourceLeaf{2}' in body
            body=body.replace(r'\SourceLeaf{2}',language_marker+body_marker+r'\SourceLeaf{2}',1)
        else:
            at=body.find(r'\clearpage')
            if 0<=at<130:body=body[:at+len(r'\clearpage')]+body_marker+body[at+len(r'\clearpage'):]
            else:body=body_marker+body
        body=BOOKMARK.sub(bookmark,body)
        # Macro templates retain bookmark destinations, but do not add Contents entries.
        def runtime_bookmark(m):
            target=m.group(3) if m.group(3).startswith(prefix+'-') else prefix+'-'+m.group(3)
            target=target.replace('#1',r'\pdfescapehex{\detokenize{#1}}')
            return r'\pdfbookmark['+m.group(1)+']{'+m.group(2)+'}{'+target+'}'
        common=BOOKMARK.sub(runtime_bookmark,common);notes=BOOKMARK.sub(runtime_bookmark,notes);context=BOOKMARK.sub(runtime_bookmark,context)
        entries=[x for x in entries if not x[1].endswith('-edition')]
        if not entries:entries=[(SCOPES[NUMBER][0],'body-'+prefix)]
        def graphic(m):
            path=active(base/pathlib.PurePosixPath(m.group(2)));name=pathlib.PurePosixPath(m.group(2)).name
            row={'path_in_upload':name,'path_in_attachments':path.relative_to(ROOT).as_posix(),'sha256':sha(path)}
            identical=next((key for key,value in assets.items() if value['sha256']==row['sha256']),None)
            if identical:return m.group(1)+'{'+identical+'}'
            if name in assets and assets[name]['sha256']!=row['sha256']:name=prefix+'_'+name;row['path_in_upload']=name
            assets[name]=row;return m.group(1)+'{'+name+'}'
        body=GRAPHIC.sub(graphic,body)
        body=engine_syntax(namespace(body,prefix));notes=engine_syntax(namespace(notes,prefix));context=engine_syntax(namespace(context,prefix))
        filename='gauss_werke_06_'+edition+'.tex';(UPLOAD/filename).write_text('% Current-overlay '+PART_ID+' selected source; layout/anchors/font implementation only.\n'+body)
        selection['generated_body']=filename;selection['generated_sha256']=sha(UPLOAD/filename);selections[edition]=selection
        opening=[]
        if NUMBER>1:
            opening=[r'\mainmatter\begin{titlepage}\centering',language_marker,r'\vspace*{1cm}{\Large Carl Friedrich Gauss\par}\bigskip',r'{\LARGE Collected Works (Werke)\par}\bigskip',r'{\Large '+title+r'\par}\medskip',r'{\large Volume VI, Part '+str(NUMBER)+r' of 16\par}\bigskip',r'{\large '+SCOPES[NUMBER][0]+r'\par}\medskip',r'{\large '+SCOPES[NUMBER][1]+r'\par}\vfill\end{titlepage}']
        contents.append((title,'part-'+prefix,entries))
        isolate=(r'\let\CeresSymbol\relax\let\PallasSymbol\relax\let\JupiterSymbol\relax' if NUMBER in (3,4) and edition!='original' else '')
        link_context=r'\let\url\nolinkurl\renewcommand{\href}[2]{#2}\renewcommand{\hyperlink}[2]{#2}'
        if NUMBER in (4,14):link_context=r'\let\url\nolinkurl\makeatletter\let\hyper@linkurl\@firstoftwo\makeatother\renewcommand{\hyperlink}[2]{#2}'
        groups += [r'\clearpage\begingroup\markboth{}{}',isolate,r'\renewcommand{\EdPrefix}{'+prefix+'-}',common,notes,r'\selectlanguage{'+language+'}',link_context,'\n'.join(opening),context,r'\typeout{C4BODYBEGIN:'+edition+'}',r'\input{'+filename[:-4]+'}',selection['boundary_suffix'],r'\typeout{C4BODYEND:'+edition+'}',r'\clearpage\endgroup']
    glyph_root=ROOT/'GAUSS_HEXAGON_FORM/pipeline/glyphs'
    for folder,names in [('latfont',['GaussBetaSymbol.pdf','GaussLatitude-OFL.txt']),('asteroids',['GaussCeres.pdf','GaussPallas.pdf','GaussJuno.pdf','DejaVu-LICENSE.txt']),('', ['wasy_tounicode.tex'])]:
        for name in names:
            path=glyph_root/folder/name;assets[name]={'path_in_upload':name,'path_in_attachments':path.relative_to(ROOT).as_posix(),'sha256':sha(path)}
    toc=[r'\clearpage\chapter*{Contents}\markboth{Contents}{Contents}\hypertarget{deposit-contents}{}\zlabel{deposit-contents}',r'\noindent The numbered entries below contain only this part. Page numbers are absolute pages of this PDF.\par\medskip',r'\DepositEntry{0}{1}{About this part}{deposit-about}']
    for n,(title,target,entries) in enumerate(contents,2):
        toc.append(r'\DepositEntry{0}{'+str(n)+'}{'+title+'}{'+target+'}')
        for k,(heading,anchor) in enumerate(entries,1):toc.append(r'\DepositEntry{1}{'+str(n)+'.'+str(k)+'}{'+heading+'}{'+anchor+'}')
    toc.append(r'\DepositEntry{0}{5}{References}{deposit-references}')
    metadata=json.loads((PART/'HEXAGON_METADATA.json').read_text())
    main=['% Current corrected Volume VI part, pdfLaTeX form only.',preamble(),r'\hypersetup{pdftitle={'+metadata['title'].replace('–','--')+r'},pdfauthor={Carl Friedrich Gauss}}',r'\begin{document}\frontmatter',deposit_title(),'\n'.join(toc),r'\clearpage\input{gauss_werke_06_about}','\n'.join(groups),r'\clearpage\selectlanguage{english}\renewcommand{\BookRunningTitle}{Gauss, Collected Works, Volume VI}',r'\input{gauss_werke_06_references}\end{document}','']
    (UPLOAD/'main.tex').write_text('\n'.join(main));(PART/'SOURCE_SELECTION.json').write_text(json.dumps({'part':PART_ID,'editions':selections},ensure_ascii=False,indent=2)+'\n')
    with (UPLOAD/'FROM_ATTACHMENTS.tsv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['path_in_upload','path_in_attachments','sha256'],delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(assets.values())
    print('Staged',PART_ID,'source files',[len(x['files']) for x in selections.values()],flush=True)


def build():
    for key in ('ROOT','NUMBER','PART_ID','PART','UPLOAD','BUILD','EDS'):setattr(previous,key,globals()[key])
    previous.build()
    import fitz
    pdf=PART/(PART_ID+'.pdf');doc=fitz.open(pdf);destinations=doc.resolve_names();result=json.loads((PART/'BUILD.json').read_text());selections=json.loads((PART/'SOURCE_SELECTION.json').read_text())['editions']
    for ed,pre,*_ in EDS:
        loc=result['review_locators'][ed];selection=selections[ed]
        for field in ('diagram_native_pages','vector_macro_native_pages','astronomy_macro_native_counts'):
            loc[field]=selection[field]
        loc['special_source_page_destinations']={str(n):destinations[pre+'-native-'+str(n)]['page']+1 for n in set(selection['diagram_native_pages'])|{s for ss in selection['vector_macro_native_pages'].values() for s in ss}|{s for ss in selection['astronomy_macro_native_counts'].values() for s in ss} if pre+'-native-'+str(n) in destinations}
    result['landscape_pages']=[i+1 for i,p in enumerate(doc) if p.rect.width>p.rect.height]
    (PART/'BUILD.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--part',required=True,choices=['VI.'+str(i) for i in range(1,17)]);p.add_argument('--stage',action='store_true');p.add_argument('--build',action='store_true');a=p.parse_args()
    PART_ID=a.part;NUMBER=int(PART_ID.split('.')[1]);PART=ROOT/'out/hexagon'/PART_ID;UPLOAD=PART/'upload';BUILD=ROOT/'_hexagon_build'/PART_ID
    if a.stage or not a.build:stage()
    if a.build or not a.stage:build()
