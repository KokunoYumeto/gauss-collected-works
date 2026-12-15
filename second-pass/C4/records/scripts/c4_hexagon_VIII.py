#!/usr/bin/env python3
"""Current-source, nine-part Volume VIII Hexagon conversion and pdfLaTeX build.

Each of the eleven current drivers is expanded independently. Selections are
exhaustive and disjoint; local preambles/numbering conventions remain scoped to
their component. Only font implementation, navigation and layout are converted.
No shell escape. Unchanged illustration/mapping assets remain attachment references.
"""
import argparse,csv,functools,hashlib,importlib.util,json,pathlib,re,shutil,subprocess,sys
from c4_hexagon_I import sha,active,resource,tex_environment,INPUT,BOOKMARK,GRAPHIC
from c4_hexagon_VI import scoped_declarations,engine_syntax,namespace,argument
import c4_hexagon_II as previous
import c4_hexagon_IV as inherited
ROOT=pathlib.Path(__file__).resolve().parents[2]
_spec=importlib.util.spec_from_file_location('supplied_hexagon_volume',ROOT/'GAUSS_HEXAGON_FORM/pipeline/build_volume.py')
form=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(form)
NUMBER=1;PART_ID='VIII.1';PART=ROOT/'out/hexagon/VIII.1';UPLOAD=PART/'upload';BUILD=ROOT/'_hexagon_build/VIII.1'
EDS=[('original','orig','german','original-language/volume-VIII','source.tex','Gauss, Werke VIII','Original Latin and German texts'),('english','en','english','translations/volume_VIII/english','source.tex','Gauss, Collected Works, Volume VIII','English translation'),('german','de','ngerman','translations/volume_VIII/german','source.tex','Gauss, Werke VIII','Modern German translation')]
COMPONENTS=['01_eroeffnung_analysis','02_modulfunctionen','03_pentagramma','04_numerisches_rechnen','05_wahrscheinlichkeit','06_grundlagen','07_situs','08_elementare_geometrie','09_complexe_geometrie','10_krumme_flaechen','11_endmatter']
CUTS=[(0,None),(0,72),(4,None),(5,207),(5,227),(5,262),(7,None),(9,None),(9,415),(11,None)]
ORIGINAL_LABELS={i:('Original Latin and German texts' if i in (1,2,8) else 'Original German text') for i in range(1,10)}
SCOPES={1:('Arithmetic, algebra and differential integration','Historical title pages and supplements to Volumes I--III'),2:('Analysis and numerical calculation','Differentials, inversion, functions and numerical methods'),3:('Probability and first principles of geometry','Notes, reviews, triangles, lines and planes'),4:('Parallel-line theory and correspondence','Gauss and Bessel in 1829; notes and letters through 1831'),5:('Bolyai, parallels and congruence','Non-Euclidean geometry, symmetry and spherology'),6:('Spherical and non-Euclidean geometry','Geometria situs, polygons and topology'),7:('Elementary geometry and complex quantities','Problems, constructions and geometric applications'),8:('Early studies of curved surfaces','Notes and correspondence before the 1825 draft'),9:('Curved surfaces and endmatter','The 1825 draft, later papers, remarks and historical contents')}

def json_write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True);p=path.with_suffix(path.suffix+'.tmp');p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');p.replace(path)

@functools.lru_cache(maxsize=33)
def expanded(edition,basedir,component):
    base=pathlib.PurePosixPath(basedir)/'parts'/component
    main=active(base/'source.tex');raw=main.read_text();pre,rest=raw.split(r'\begin{document}',1);body=rest.rsplit(r'\end{document}',1)[0]
    pieces=[];spans=[];length=0
    def append(s):
        nonlocal length
        pieces.append(s);length+=len(s)
    def expand(s,relative_dir=pathlib.PurePosixPath('.'),trail=()):
        pos=0
        for m in INPUT.finditer(s):
            append(s[pos:m.start()]);rel=pathlib.PurePosixPath(m.group(1).strip());rel=rel if rel.suffix else rel.with_suffix('.tex')
            if rel.is_absolute() or '..' in rel.parts:raise RuntimeError('Unsafe source input '+str(rel))
            options=[relative_dir/rel,rel];p=None
            for resolved in options:
                try:p=active(base/resolved);break
                except FileNotFoundError:pass
            if p is None:raise FileNotFoundError(str(base/rel))
            if str(p) in trail:raise RuntimeError('Recursive source input')
            content=p.read_text();marker_start=length;append('% source: '+str(resolved)+'\n');start=length
            if r'\endinput' in content:raise RuntimeError('Explicit endinput handling required')
            expand(content[:-1] if content.endswith('\n') else content,resolved.parent,trail+(str(p),));append('\n')
            spans.append({'path':p.relative_to(ROOT).as_posix(),'driver_relative_path':str(resolved),'sha256':sha(p),'marker_start':marker_start,'flat_start':start,'flat_end':length,'source_characters':len(content)})
            pos=m.end()
        append(s[pos:])
    expand(body)
    return {'main':main.relative_to(ROOT).as_posix(),'main_sha256':sha(main),'base':str(base),'preamble':pre,'body':''.join(pieces),'files':sorted(spans,key=lambda x:x['flat_start']),'component':component}

def frames_context(text):
    frames=scoped_declarations(text);out=[]
    for i,frame in enumerate(frames):
        if i:out.append(r'\begingroup')
        out.extend(v[1] for v in sorted(frame['items'].values()))
    return '\n'.join(out)+'\n',len(frames)-1

@functools.lru_cache(maxsize=3)
def volume_inventory(edition,basedir):
    rows=[expanded(edition,basedir,c) for c in COMPONENTS];offsets=[0]
    for row in rows:offsets.append(offsets[-1]+len(row['body']))
    cuts=[]
    for ci,native in CUTS:
        if native is None:cuts.append(offsets[ci]);continue
        marker='% source: native'+str(native).zfill(3)+'.tex\n'
        if rows[ci]['body'].count(marker)!=1:raise RuntimeError('Ambiguous native-file cut')
        cuts.append(offsets[ci]+rows[ci]['body'].index(marker))
    flat=''.join(row['body'] for row in rows)
    return rows,offsets,cuts,hashlib.sha256(flat.encode()).hexdigest()

def selected(edition,basedir):
    rows,offsets,cuts,fullsha=volume_inventory(edition,basedir);lo,hi=cuts[NUMBER-1:NUMBER+1];components=[];files=[];natives=[];diagrams=[];cyr=[]
    for i,row in enumerate(rows):
        a=max(lo,offsets[i])-offsets[i];b=min(hi,offsets[i+1])-offsets[i]
        if a>=b:continue
        body=row['body'][a:b];context,depth=frames_context(row['body'][:a]);_,enddepth=frames_context(row['body'][:b])
        selection=[]
        for f in row['files']:
            x=max(a,f['flat_start']);y=min(b,f['flat_end'])
            if x<y:
                v={**f,'selected_start':x-f['flat_start'],'selected_end':y-f['flat_start'],'selected_characters':y-x};selection.append(v);files.append(v)
        native=None;ds=[];cs=[]
        for m in re.finditer(r'\\SourceLeaf\{(\d+)\}|\\begin\{(?:tikzpicture|picture)\}|\\gausscyr\b|[\u0400-\u052f]',body):
            if m.group(1):native=int(m.group(1));natives.append(native)
            elif m.group().startswith(r'\begin'):ds.append(native)
            else:cs.append(native)
        diagrams.extend(ds);cyr.extend(cs)
        components.append({'component':row['component'],'main':row['main'],'main_sha256':row['main_sha256'],'base':row['base'],'preamble_sha256':hashlib.sha256(row['preamble'].encode()).hexdigest(),'flat_body_sha256':hashlib.sha256(row['body'].encode()).hexdigest(),'flat_body_characters':len(row['body']),'flat_interval':[a,b],'global_flat_interval':[a+offsets[i],b+offsets[i]],'selected_body_sha256':hashlib.sha256(body.encode()).hexdigest(),'files':selection,'inherited_nonprinting_context':context,'inherited_group_depth':depth,'boundary_suffix':r'\endgroup'*enddepth,'equation_tags':'left' if 'leqno' in row['preamble'] else 'right','native_pages':[int(x) for x in re.findall(r'\\SourceLeaf\{(\d+)\}',body)],'diagram_native_pages':sorted(set(ds)),'cyrillic_native_pages':sorted(set(cs)),'source_start':body[:180],'source_end':body[-180:]})
    return {'volume':'VIII','part':PART_ID,'edition':edition,'flat_body_sha256':fullsha,'flat_interval':[lo,hi],'all_part_cuts':cuts,'component_global_offsets':offsets,'components':components,'files':files,'native_pages':natives,'beta_native_page_counts':{},'diagram_native_pages':sorted(set(diagrams)),'cyrillic_native_pages':sorted(set(cyr))}

def source_selection():
    return {'part':PART_ID,'cut_rule':'Current-source complete work starts: native72,138,207,227 (1832),262,294,370,415 (1825 draft). Eleven local drivers; exhaustive/disjoint intervals.','editions':{ed:selected(ed,base) for ed,_,_,base,*_ in EDS}}

def preamble():
    inherited.USES_BETA=False
    text=inherited.preamble().replace('Volume IV','Volume VIII').replace(r'\usepackage[T1]{fontenc}',r'\usepackage[OT2,X2,LGR,T1]{fontenc}').replace(r'\usepackage{lmodern,textcomp}',r'\usepackage{lmodern,textcomp,textalpha}').replace(r'\usepackage[latin,german,ngerman,english]{babel}',r'\usepackage[latin,french,german,ngerman,english]{babel}').replace(r'\setlength{\emergencystretch}{3em}',r'\setlength{\emergencystretch}{6em}\tolerance=2000')
    text+=r'''
\usepackage{multirow,booktabs,calc,adjustbox}
\input{glyphtounicode}\input{ot2_tounicode}\pdfgentounicode=1
\makeatletter
\renewcommand{\@pnumwidth}{3em}\renewcommand{\@tocrmarg}{4.2em}
\newcommand{\GaussNewcommand}{\@ifstar{\Gauss@nc{*}}{\Gauss@nc{}}}
\def\Gauss@nc#1#2{\let#2\@undefined\newcommand#1{#2}}
\makeatother
\providecommand{\addfontfeatures}[1]{\lsstyle}\providecommand{\addfontfeature}[1]{\lsstyle}
'''
    return text

def deposit_title():
    inherited.NUMBER=NUMBER;inherited.SCOPES=SCOPES;inherited.ORIGINAL_LABELS=ORIGINAL_LABELS
    return inherited.deposit_title().replace('Volume IV','Volume VIII').replace('1873','1900').replace(' of 9',' of 9').replace('Original transcription:','Original transcription and editable figures:')

def original_bookmarks():
    return form.VIII_ORIG_BOOKMARKS

def stage():
    UPLOAD.mkdir(parents=True,exist_ok=True)
    for kind in ('about','references'):
        if not (UPLOAD/('gauss_werke_08_'+kind+'.tex')).exists():raise RuntimeError('VIII metadata inputs missing: '+kind)
    for stale in UPLOAD.glob('gauss_werke_08_*_c[0-9][0-9]*.tex'):stale.unlink()
    manifest=source_selection();assets={};contents=[];groups=[]
    mapping=ROOT/'GAUSS_HEXAGON_FORM/pipeline/glyphs/ot2_tounicode.tex';assets[mapping.name]={'path_in_upload':mapping.name,'path_in_attachments':mapping.relative_to(ROOT).as_posix(),'sha256':sha(mapping)}
    for ed,prefix,language,basedir,_,running,title in EDS:
        if ed=='original':title=ORIGINAL_LABELS[NUMBER]
        selection=manifest['editions'][ed];volume=json.loads(active(pathlib.PurePosixPath(basedir)/'volume.json').read_text());bookmarks=original_bookmarks() if ed=='original' else volume['bookmarks']
        pending={}
        for level,heading,native in bookmarks:
            if int(native) in selection['native_pages']:pending.setdefault(int(native),[]).append((int(level),heading))
        entries=[];chunks=[];placed=set();first=True
        language_marker=r'\pdfbookmark[-1]{'+title+'}{'+prefix+r'-edition}\hypertarget{part-'+prefix+r'}{}\zlabel{part-'+prefix+'}'
        body_marker=r'\hypertarget{body-'+prefix+r'}{}\zlabel{body-'+prefix+'}'
        for ci,component in enumerate(selection['components']):
            row=expanded(ed,basedir,component['component']);a,b=component['flat_interval'];body=row['body'][a:b];pre=form.macros_file(row['preamble']);context=component['inherited_nonprinting_context']
            if NUMBER==4 and ci==0:
                body=body.replace(r'\SourceLeaf{207}\clearpage',r'\clearpage\SourceLeaf{207}',1)
                component['opening_anchor_layout']='SourceLeaf207 moved after its existing clearpage; no printed token changed.'
            # Current translation driver bookmark macros are nonprinting; all selected
            # navigation is reinserted explicitly at its unchanged source anchor.
            pre=re.sub(r'\\expandafter\\def\\csname GaussBookmark\d+\\endcsname\{\\pdfbookmark\[[^]]+\]\{[^}]*\}\{[^}]*\}\}', '',pre)
            def bookmark(m):
                nonlocal first
                n=int(m.group(1));out=''
                if first:
                    out+=(language_marker if NUMBER==1 else '')+body_marker;first=False
                if n not in placed:
                    for j,(level,heading) in enumerate(pending.get(n,[])):
                        target=prefix+'-work-'+str(n)+'-'+str(j);escaped=form.tex_text(re.sub(r'([&%#$])',r'\\\1',heading))
                        # Hierarchy is flattened one level within each language in
                        # this deposit; no content from another part is listed.
                        out+=r'\pdfbookmark[0]{'+escaped+'}{'+target+r'}\hypertarget{'+target+r'}{}\zlabel{'+target+'}'
                        entries.append((escaped,target))
                    placed.add(n)
                return out+m.group()
            body=re.sub(r'\\SourceLeaf\{(\d+)\}',bookmark,body)
            def graphic(m):
                rel=pathlib.PurePosixPath(m.group(2));path=active(pathlib.PurePosixPath(row['base'])/rel);digest=sha(path);same=next((k for k,v in assets.items() if v['sha256']==digest),None)
                name=same or prefix+'_'+rel.name
                if not same:assets[name]={'path_in_upload':name,'path_in_attachments':path.relative_to(ROOT).as_posix(),'sha256':digest}
                return m.group(1)+'{'+name+'}'
            body=GRAPHIC.sub(graphic,body)
            fitted={};body=form.fit_boxes(body,form.VOLS['VIII']['fit'],fitted)
            body=engine_syntax(namespace(body,prefix));pre=engine_syntax(namespace(pre,prefix));context=engine_syntax(namespace(context,prefix))
            filename='gauss_werke_08_'+ed+'_c'+component['component'][:2]+'.tex';macrofile=filename[:-4]+'_macros.tex'
            (UPLOAD/filename).write_text('% Current-source selected component; only navigation, font engine and layout adapted.\n'+body)
            (UPLOAD/macrofile).write_text('% This component retains its own current preamble definitions.\n'+pre+'\n')
            component['generated_body']=filename;component['generated_sha256']=sha(UPLOAD/filename);component['generated_macros']=macrofile;component['generated_macros_sha256']=sha(UPLOAD/macrofile);component['fitted_boxes']=fitted
            tags=r'\tagsleft@true' if component['equation_tags']=='left' else r'\tagsleft@false'
            chunks += [r'\clearpage\begingroup',r'\input{'+macrofile[:-4]+'}',r'\renewcommand{\SourceLeaf}[1]{\hypertarget{\EdPrefix native-#1}{}\label{\EdPrefix native-#1}}',r'\makeatletter'+tags+r'\makeatother',r'\setcounter{equation}{0}\setcounter{footnote}{0}\setcounter{section}{0}',r'\setlength{\emergencystretch}{6em}\tolerance=2000\relax',context,r'\input{'+filename[:-4]+'}',component['boundary_suffix'],r'\clearpage\endgroup']
        filename='gauss_werke_08_'+ed+'.tex';(UPLOAD/filename).write_text('% Selected current VIII components in source order.\n'+'\n'.join(chunks)+'\n');selection['generated_body']=filename;selection['generated_sha256']=sha(UPLOAD/filename)
        opening=[]
        if NUMBER>1:opening=[r'\mainmatter\begin{titlepage}\centering',language_marker,r'\vspace*{1cm}{\Large Carl Friedrich Gauss\par}\bigskip',r'{\LARGE Collected Works (Werke)\par}\bigskip',r'{\Large '+title+r'\par}\medskip',r'{\large Volume VIII, Part '+str(NUMBER)+r' of 9\par}\bigskip',r'{\large '+SCOPES[NUMBER][0]+r'\par}\medskip',r'{\large '+SCOPES[NUMBER][1]+r'\par}\vfill\end{titlepage}']
        else:opening=[r'\mainmatter']
        contents.append((title,'part-'+prefix,entries))
        groups += [r'\clearpage\begingroup\markboth{}{}\pagestyle{plain}',r'\renewcommand{\EdPrefix}{'+prefix+'-}',r'\selectlanguage{'+language+'}',r'\let\url\nolinkurl\renewcommand{\href}[2]{#2}\renewcommand{\hyperlink}[2]{#2}','\n'.join(opening),r'\typeout{C4BODYBEGIN:'+ed+'}',r'\input{'+filename[:-4]+'}',r'\typeout{C4BODYEND:'+ed+'}',r'\clearpage\endgroup']
    toc=[r'\clearpage\chapter*{Contents}\markboth{Contents}{Contents}\hypertarget{deposit-contents}{}\zlabel{deposit-contents}',r'\noindent The numbered entries below contain only this part. Page numbers are absolute pages of this PDF.\par\medskip',r'\DepositEntry{0}{1}{About this part}{deposit-about}']
    for n,(title,target,entries) in enumerate(contents,2):
        toc.append(r'\DepositEntry{0}{'+str(n)+'}{'+title+'}{'+target+'}')
        for k,(heading,anchor) in enumerate(entries,1):toc.append(r'\DepositEntry{1}{'+str(n)+'.'+str(k)+'}{'+heading+'}{'+anchor+'}')
    toc.append(r'\DepositEntry{0}{5}{References}{deposit-references}')
    metadata=json.loads((PART/'HEXAGON_METADATA.json').read_text())
    main=['% Current corrected Volume VIII, selected complete works; pdfLaTeX form only.',preamble(),r'\hypersetup{pdftitle={'+metadata['title'].replace('–','--')+r'},pdfauthor={Carl Friedrich Gauss}}',r'\begin{document}\frontmatter',deposit_title(),'\n'.join(toc),r'\clearpage\input{gauss_werke_08_about}','\n'.join(groups),r'\clearpage\selectlanguage{english}\renewcommand{\BookRunningTitle}{Gauss, Collected Works, Volume VIII}',r'\input{gauss_werke_08_references}\end{document}','']
    (UPLOAD/'main.tex').write_text('\n'.join(main));json_write(PART/'SOURCE_SELECTION.json',manifest)
    with (UPLOAD/'FROM_ATTACHMENTS.tsv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['path_in_upload','path_in_attachments','sha256'],delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(assets.values())
    print('Staged',PART_ID,'components',[len(x['components']) for x in manifest['editions'].values()],'source files',[len(x['files']) for x in manifest['editions'].values()],flush=True)

def build():
    for key in ('ROOT','NUMBER','PART_ID','PART','UPLOAD','BUILD','EDS'):setattr(previous,key,globals()[key])
    try:previous.build()
    finally:
        if (PART/'BUILD.json').exists():
            import fitz
            result=json.loads((PART/'BUILD.json').read_text());selection=json.loads((PART/'SOURCE_SELECTION.json').read_text());pdf=PART/(PART_ID+'.pdf');doc=fitz.open(pdf);destinations=doc.resolve_names()
            for ed,pre,*_ in EDS:
                loc=result['review_locators'][ed];s=selection['editions'][ed]
                for field in ('diagram_native_pages','cyrillic_native_pages'):
                    loc[field]=s[field]
                    loc[field.replace('native_pages','PDF_pages')]={str(n):destinations[pre+'-native-'+str(n)]['page']+1 for n in s[field] if pre+'-native-'+str(n) in destinations}
            result['landscape_pages']=[i+1 for i,p in enumerate(doc) if p.rect.width>p.rect.height]
            # Preserve a first-build locator for any earlier substantial overflow.
            if result['maximum_overfull_pt']>10 and not result.get('earlier_overflow_over_10pt',{}).get('count'):
                log=(BUILD/'main.log').read_text(errors='replace');hits=[]
                for m in re.finditer(r'Overfull \\[hv]box \(([-.\d]+)pt too (?:wide|high)\)',log):
                    if float(m.group(1))<=10:continue
                    hits.append({'pt':float(m.group(1)),'log_context':log[max(0,m.start()-250):m.end()+300]})
                result['earlier_overflow_over_10pt']={'count':len(hits),'initial_PDF_sha256':result['PDF_sha256'],'issues':hits}
            json_write(PART/'BUILD.json',result)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--part',required=True,choices=['VIII.'+str(i) for i in range(1,10)]);p.add_argument('--stage',action='store_true');p.add_argument('--build',action='store_true');p.add_argument('--selection-only',action='store_true');a=p.parse_args()
    PART_ID=a.part;NUMBER=int(PART_ID.split('.')[1]);PART=ROOT/'out/hexagon'/PART_ID;UPLOAD=PART/'upload';BUILD=ROOT/'_hexagon_build'/PART_ID
    if a.selection_only:json_write(PART/'SOURCE_SELECTION.json',source_selection())
    else:
        if a.stage or not a.build:stage()
        if a.build or not a.stage:build()
