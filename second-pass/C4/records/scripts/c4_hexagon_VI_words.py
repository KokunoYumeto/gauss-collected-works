#!/usr/bin/env python3
"""Independent Volume-VI selections, PDF word comparisons and whole coverage.

Source-only references are compiled from the current edition inputs, not from
converted bodies. Temporary references, tokens and actual-view inputs belong
in scratch. Published WORDS/COVERAGE records retain exact counter effects and
the concrete observations needed to explain them. No image-view credit is
created by this script; --finish consumes the reviewers' frozen observations.
"""
import argparse,collections,concurrent.futures,csv,datetime,difflib,fcntl,hashlib,json,os,re,subprocess,sys,unicodedata
import xml.etree.ElementTree as ET
import fitz
from pathlib import Path

BASES={'original':'original-language/volume-VI/edition-20261114','english':'translations/volume_VI/english','german':'translations/volume_VI/german'}
NOTE_FILES=['osterfest1807_note.tex','mittags1811_note.tex','ceres180210_note.tex','juno180505_note.tex','ceres1808xii_sources.tex','pallas1811letters_sources.tex','instruments1813may_sources.tex','comet1818zaa_sources.tex','moonapril1822_sources.tex','cometaug18_sources.tex','reviews_title_486.tex','lindenausolar1809_sources.tex','burckhardt1813_sources.tex','mueller1816_sources.tex','brambilla1823_sources.tex']
ORIGINAL_CUTS=[('osterfest_087_091.tex',None),('mittags_171_176.tex','after-opening-endgroup'),('ceres_pallas_222_231.tex','ceres180210'),('juno_comets_268b_271.tex',None),('ceres_comet_304b_306a.tex',None),('juno_pallas1811_335b_338a.tex','native-336-lower'),('instrumente_may10_1813_370b_372.tex',None),('sternbedeckungen_cometen1818_407b_409a.tex','native-407-part-lower'),('gauss_mondsbeobachtungen1822_446.tex','native-446-part-lower'),('comet1844_472b_474a.tex',None),('reviews_rohde_486_490a.tex',None),('lindenau_524b_519a.tex',None),('review_burckhardt_558_559a.tex',None),('reviews_piazzi_mueller_595b_596.tex','native-596-lower'),('review_brambilla1823_634_635a.tex',None)]
LEAVES=[87,171,229,268,304,336,370,407,446,472,486,524,558,596,634]
INPUT=re.compile(r'\\(?:input|include)\{([^}]+)\}')
LIGATURES=str.maketrans({'ﬀ':'ff','ﬁ':'fi','ﬂ':'fl','ﬃ':'ffi','ﬄ':'ffl','ﬅ':'st','ﬆ':'st'})

def normalized(text):return unicodedata.normalize('NFC',text).translate(LIGATURES).replace('\u00ad','')

import c4_hexagon_compare_words as w
w.normalized=normalized

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def expand(root,language):
    base=root/'out/repo'/BASES[language];entry=base/('source.tex' if language=='original' else 'main.tex')
    pre,body=entry.read_text().split(r'\begin{document}',1);body=body.rsplit(r'\end{document}',1)[0]
    pieces=[];spans=[];length=0
    def put(s):
        nonlocal length
        pieces.append(s);length+=len(s)
    def inline(text,trail=()):
        i=0
        for m in INPUT.finditer(text):
            put(text[i:m.start()]);relative=Path(m.group(1))
            if not relative.suffix:relative=relative.with_suffix('.tex')
            path=base/relative;assert path.is_file() and path not in trail,path
            data=path.read_text();assert r'\endinput' not in data,path
            put('% source: '+relative.as_posix()+'\n');start=length
            inline(data[:-1] if data.endswith('\n') else data,trail+(path,));put('\n')
            spans.append({'file':str(path.relative_to(root)),'SHA256':sha(path),'flat_start':start,'flat_end':length,'source_characters':len(data)})
            i=m.end()
        put(text[i:])
    inline(body)
    return base,entry,pre,''.join(pieces),spans

def infer_boundaries(full,spans,language):
    cuts=[0];evidence=[]
    for i,leaf in enumerate(LEAVES):
        name,target=ORIGINAL_CUTS[i] if language=='original' else (NOTE_FILES[i],None)
        candidates=[s for s in spans if s['file'].endswith('/sections/'+name)]
        assert len(candidates)==1,(language,name)
        s=candidates[0];opening=full[s['flat_start']:s['flat_end']]
        if target=='after-opening-endgroup':
            assert opening.startswith(r'\par\clearpage'+'\n'+r'\endgroup')
            start=s['flat_start']+opening.index(r'\endgroup')+len(r'\endgroup')
        elif target:
            if target=='ceres180210':pattern=r'\pdfbookmark[1]{Ceres Ferdinandea. 1802 October}{ceres180210}'
            else:pattern=r'\hypertarget{'+target+'}{}'
            j=opening.index(pattern);begin=opening.rfind(r'\par',0,j)
            assert begin>=0 and j-begin<100,(name,target)
            start=s['flat_start']+begin
        else:
            marker='% source: sections/'+name+'\n'
            start=s['flat_start']-len(marker)
            assert full[start:s['flat_start']]==marker,(language,name)
        cuts.append(start);evidence.append({'native_leaf':leaf,'current_source_file':s['file'],'inferred_offset':start,'opening':full[start:start+650],'work_identity':target or name})
    cuts.append(len(full));assert cuts==sorted(cuts)
    return cuts,evidence

def inventory(root):
    d=root/'_hexagon_VI_words';d.mkdir(exist_ok=True)
    result={}
    for language in BASES:
        base,entry,pre,full,spans=expand(root,language);cuts,evidence=infer_boundaries(full,spans,language)
        (d/f'{language}_expanded.tex').write_text(full)
        (d/f'{language}_preamble.tex').write_text(pre)
        result[language]={'entry':str(entry.relative_to(root)),'entry_SHA256':sha(entry),'common_SHA256':sha(base/'common.tex'),
            'flat_SHA256':hashlib.sha256(full.encode()).hexdigest(),'flat_characters':len(full),'source_file_count':len(spans),
            'files':spans,'independent_opening_cuts':cuts,'work_opening_evidence':evidence,
            'article_macro_sequence':[int(x) for x in re.findall(r'\\Article\{(\d+)\}',full)],
            'curled_beta_macro_count':full.count(r'\varbeta')}
        print(language,len(spans),len(full),cuts,flush=True)
    (d/'source_inventory.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')

def argument(text,start):
    assert text[start]=='{';depth=1;end=start+1
    while depth:
        if text[end]=='{' and text[end-1]!='\\':depth+=1
        elif text[end]=='}' and text[end-1]!='\\':depth-=1
        end+=1
    return text[start+1:end-1],end

def expand_preamble(base,text,files,trail=()):
    def replace(m):
        relative=Path(m.group(1));relative=relative if relative.suffix else relative.with_suffix('.tex')
        path=base/relative;assert path.is_file() and path not in trail,path
        files.append({'file':str(path),'SHA256':sha(path)})
        return '% preamble source: '+relative.as_posix()+'\n'+expand_preamble(base,path.read_text(),files,trail+(path,))+'\n'
    return INPUT.sub(replace,text)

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

def runtime_context(base,prior,spans,lo,number):
    frames=scoped_declarations(prior);pieces=[]
    for i,frame in enumerate(frames):
        if i:pieces.append(r'\begingroup')
        pieces.extend(value for _,value in sorted(frame['items'].values()))
    return '\n'.join(pieces),[{'kind':f['kind'],'source_flat_start':f['start'],'declaration_keys':list(f['items'])} for f in frames]

def prepare_references(root):
    folder=root/'_hexagon_VI_words';source=json.loads((folder/'source_inventory.json').read_text())
    for language,info in source.items():
        base=root/'out/repo'/BASES[language];entry=root/info['entry']
        assert sha(entry)==info['entry_SHA256'] and sha(base/'common.tex')==info['common_SHA256']
        for f in info['files']:assert sha(root/f['file'])==f['SHA256']
        full=(folder/f'{language}_expanded.tex').read_text();pre=(folder/f'{language}_preamble.tex').read_text()
        assert hashlib.sha256(full.encode()).hexdigest()==info['flat_SHA256']
        cuts=info['independent_opening_cuts']
        for number in range(1,17):
            lo,hi=cuts[number-1:number+1];body=full[lo:hi]
            context,context_files=runtime_context(base,full[:lo],info['files'],lo,number) if number>1 else ('',[])
            ending='\n'+r'\endgroup'+'\n' if len(scoped_declarations(full[:hi]))>1 else ''
            d=folder/f'VI.{number}'/'reference'/language;d.mkdir(parents=True,exist_ok=True)
            absolute=re.sub(r'(\\includegraphics(?:\[[^]]*\])?)\{([^}]+)\}',lambda m:m.group(1)+'{'+str(base/m.group(2))+'}',body)
            preamble_files=[];prefix=expand_preamble(base,pre,preamble_files)
            prefix+='\n'+r'\AtBeginDocument{\pagestyle{empty}}'+'\n'
            (d/'selected_body.tex').write_text(absolute)
            (d/'nonprinting_context.tex').write_text(context)
            (d/'reference.tex').write_text(prefix+r'\begin{document}'+'\n'+context+absolute+ending+r'\end{document}'+'\n')
            selected=[{**f,'selected_start':max(lo,f['flat_start'])-f['flat_start'],'selected_end':min(hi,f['flat_end'])-f['flat_start']} for f in info['files'] if max(lo,f['flat_start'])<min(hi,f['flat_end'])]
            rec={'part':f'VI.{number}','language':language,'entry':info['entry'],'entry_SHA256':info['entry_SHA256'],
                 'common_SHA256':info['common_SHA256'],'flat_SHA256':info['flat_SHA256'],'interval':[lo,hi],
                 'all_cuts':cuts,'files':selected,'selected_body_SHA256':sha(d/'selected_body.tex'),
                 'nonprinting_context':context,'nonprinting_context_files':context_files,'nonprinting_ending':ending,'preamble_files':preamble_files,'reference_tex_SHA256':sha(d/'reference.tex')}
            (d/'source_selection.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
        print('Prepared independent sixteen source references',language,flush=True)

def build_references(root,numbers):
    from c3_tex_env import ensure_xelatex
    env=ensure_xelatex();jobs=[(n,l) for n in numbers for l in BASES]
    def build(job):
        n,l=job;d=root/f'_hexagon_VI_words/VI.{n}/reference/{l}'
        stamp=d/'reference_build.json'
        if stamp.exists():
            old=json.loads(stamp.read_text())
            if old['tex_SHA256']==sha(d/'reference.tex') and old['PDF_SHA256']==sha(d/'reference.pdf'):return n,l,old['PDF_SHA256'],'reused identical input'
        run=subprocess.run(['xelatex','-no-shell-escape','-interaction=nonstopmode','-halt-on-error','reference.tex'],cwd=d,env=env,capture_output=True,text=True)
        (d/'build.stdout').write_text(run.stdout+run.stderr)
        if run.returncode:raise RuntimeError(f'VI.{n} {l}: '+(run.stdout+run.stderr)[-2000:])
        log=(d/'reference.log').read_text(errors='replace')
        assert 'Missing character:' not in log and 'There were undefined references' not in log,(n,l)
        rec={'tex_SHA256':sha(d/'reference.tex'),'PDF_SHA256':sha(d/'reference.pdf'),'engine':'XeLaTeX','missing_characters':0,'undefined_references':0}
        stamp.write_text(json.dumps(rec,indent=2)+'\n')
        return n,l,rec['PDF_SHA256'],'built'
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for future in concurrent.futures.as_completed([pool.submit(build,j) for j in jobs]):print(*future.result(),flush=True)

def running_titles(root,language):
    d=root/'_hexagon_VI_words';base=root/'out/repo'/BASES[language]
    text=expand_preamble(base,(d/f'{language}_preamble.tex').read_text(),[])+(d/f'{language}_expanded.tex').read_text()
    values=[]
    for m in re.finditer(r'\\fancyhead(?:\[[^]]*\])?\s*\{',text):
        value,_=argument(text,m.end()-1)
        value=re.sub(r'\\(?:small|footnotesize|scriptsize|nouppercase|textsc|textbf|itshape|bfseries)\b','',value)
        value=value.replace('{','').replace('}','')
        assert '\\' not in value,value
        words=tuple(w.WORD.findall(normalized(value)))
        if words and words not in values:values.append(words)
    return values

def extract_lines(pdf,first,last,titles):
    args=['pdftotext','-enc','UTF-8','-bbox-layout']
    if first is not None:args+=['-f',str(first),'-l',str(last)]
    raw=subprocess.check_output(args+[str(pdf),'-']).decode('utf-8')
    controls=collections.Counter(ch for ch in raw if ord(ch)<32 and ch not in '\t\n\r')
    for ch in controls:
        replacement=chr(0x2400+ord(ch));assert not w.WORD.findall(ch+replacement);raw=raw.replace(ch,replacement)
    xml=ET.fromstring(raw);lines=[];furniture=[];unknown_top=[]
    geometry=fitz.open(pdf)
    for n,page in enumerate(xml.iter('{http://www.w3.org/1999/xhtml}page'),first or 1):
        height=float(page.attrib['height']);page_lines=[]
        actual_page=geometry[n-1];rotation=actual_page.rotation
        display_width,display_height=actual_page.rect.width,actual_page.rect.height
        for line in page.iter('{http://www.w3.org/1999/xhtml}line'):
            text=' '.join(normalized(word.text or '') for word in line)
            page_lines.append({'page':n,'text':text,'y':[float(line.attrib['yMin']),float(line.attrib['yMax'])],
                               'x':[float(line.attrib['xMin']),float(line.attrib['xMax'])]})
        top=[i for i,line in enumerate(page_lines) if line['y'][1]<52]
        removed=set();rotated_removed=set();rotated_footer=set()
        if rotation==90:
            for i,line in enumerate(page_lines):
                if line['x'][0]>display_width-52 and tuple(w.WORD.findall(line['text'])) in titles:
                    rotated_removed.add(i)
                if line['x'][1]<52 and abs(sum(line['y'])/2-display_height/2)<20 and re.fullmatch(r'(?:\d+|[ivxlcdm]+)',line['text']):
                    rotated_footer.add(i)
        for i in top:
            if tuple(w.WORD.findall(page_lines[i]['text'])) in titles:removed.add(i)
        if top and tuple(w.WORD.findall(' '.join(page_lines[i]['text'] for i in top))) in titles:removed.update(top)
        for i,line in enumerate(page_lines):
            if i in rotated_removed or i in rotated_footer:
                line['reason']='numeric/Roman page footer' if i in rotated_footer else 'declared source running title in rotated right margin'
                line['rotated_geometry']={'PDF_rotate':rotation,'display_size':[display_width,display_height],'rule':'header entirely in right52pt strip; numeric footer entirely in left52pt strip and centered within20pt'}
                furniture.append(line)
            elif i in removed:line['reason']='declared source running title above body';furniture.append(line)
            elif line['y'][0]>height-52 and re.fullmatch(r'(?:\d+|[ivxlcdm]+)',line['text']):
                line['reason']='numeric/Roman page footer';furniture.append(line)
            else:
                lines.append(line)
                if i in top:unknown_top.append(line)
    geometry.close()
    return lines,{'furniture':furniture,'unmatched_top_lines':unknown_top,
                  'nonword_XML_control_codes':{f'U+{ord(k):04X}':v for k,v in controls.items()}}

def vi_heading_targets(body):
    targets=[];excluded=[]
    for value in w.spaced_headings(body):
        words=w.WORD.findall(value)
        if words and all(x.isdigit() for x in words):excluded.append(value)
        else:targets.append(value)
    if r'{\Large S C H R I F T E N.\par}' in body and 'SCHRIFTEN' not in targets:
        targets.append('SCHRIFTEN')
    return targets,excluded

def vi_tokens(lines,body):
    """VI-local source guards for actually observed false numeric/hyphen joins."""
    lines=[dict(v) for v in lines];guards=[];explicit=[]
    if '% source: sections/lindenau_524b_519a.tex' in body or ('Beobach-' in body and 'Anzahl' in body and 'Sonnendurchmesser' in body):
        rows={}
        for i,line in enumerate(lines):
            if 'Beobach-' in line['text']:rows.setdefault((line['page'],round(line['y'][0],1)),[]).append(i)
        for (page,y),indices in rows.items():
            if sum(lines[i]['text'].count('Beobach-') for i in indices)!=4:continue
            tails=[j for j in range(min(indices)+1,min(max(indices)+13,len(lines))) if lines[j]['page']==page and 0<lines[j]['y'][0]-y<16 and lines[j]['text'] in ['tung','tungen']]
            if collections.Counter(lines[j]['text'] for j in tails)!={'tung':2,'tungen':2}:continue
            guards.append({'kind':'keep exact multi-column source heading fragments','page':page,'y':y,'prefix_lines':[lines[i]['text'] for i in indices],'continuations':[{'text':lines[j]['text'],'x':lines[j]['x'],'y':lines[j]['y']} for j in tails],
                'source_table':'lindenau_524b_519a.tex solar-diameter table: two Jahr der Beobach-/tung headings and two Anzahl der Beobach-/tungen headings',
                'effect':'Preserve four Beobach fragments plus two tung and two tungen; no five-line cross-column word creation.'})
            for i in indices:lines[i]['text']=lines[i]['text'].replace('Beobach-','Beobach‐')
    if 'Breiten- und Zeitbestimmung' in body:
        for i,line in enumerate(lines[:-1]):
            if line['text'].endswith('bei der Breiten-') and lines[i+1]['text'].startswith('und Zeitbestimmung'):
                guards.append({'kind':'preserve source elliptical hyphen','page':line['page'],'y':line['y'],
                    'observed_line':line['text'],'next_line':lines[i+1]['text'],
                    'source_phrase':'Breiten- und Zeitbestimmung','effect':'Breiten remains a separate regex word; the distant fehler continuation remains available to its actual Teilungs- prefix.'})
                line['text']=line['text'][:-1]+'‐'
    if r'bereits an-\par' in body and r'\noindent gekommen sind.' in body:
        for i,line in enumerate(lines):
            if not line['text'].endswith('bereits an-'):continue
            candidates=[j for j in range(i+1,min(i+9,len(lines))) if lines[j]['text'].startswith('gekommen sind.')]
            assert len(candidates)==1,('Source-local angekommen continuation',line,candidates)
            j=candidates[0]
            guards.append({'kind':'source-local cross-page hyphen continuation','page':line['page'],'y':line['y'],
                'observed_line':line['text'],'continuation_page':lines[j]['page'],'continuation_y':lines[j]['y'],'continuation_line':lines[j]['text'],
                'source_phrase':'angekommen sind.','effect':'Join an-/gekommen at the observed paragraph continuation; keep the later schliessen token.'})
            line['text']=line['text'][:-3]+'angekommen';lines[j]['text']=lines[j]['text'][len('gekommen'):]
            explicit.append({'page':line['page'],'continuation page':lines[j]['page'],'pieces':['an','gekommen'],'word':'angekommen','intervening extraction lines':j-i-1,
                'reason':'Exact current source phrase and observed next-page paragraph continuation; source-local join prevents taking schliessen from a later line.'})
    headings,excluded=vi_heading_targets(body)
    tokens,joins,locations=w.tokens_from_lines(lines,w.source_lexicon(body),headings)
    return tokens,explicit+joins,locations,{'source_guard_operations':guards,'excluded_numeric_textls_targets':excluded,
       'heading_policy':'All-numeric textls targets do not join table-cell number tokens. The exact literal source heading S C H R I F T E N is recognized when present.'}

def source_tokens(root,number,language):
    d=root/f'_hexagon_VI_words/VI.{number}/reference/{language}';body=(d/'selected_body.tex').read_text()
    lines,normalization=extract_lines(d/'reference.pdf',None,None,running_titles(root,language))
    tokens,joins,locations,guards=vi_tokens(lines,body)
    normalization.update(guards)
    normalization['hyphen_and_heading_operations']=joins
    (d/'source_tokens.txt').write_text('\n'.join(tokens)+'\n')
    (d/'source_locations.json').write_text(json.dumps([[v['page'],*v['y']] for v in locations],separators=(',',':'))+'\n')
    (d/'source_normalization.json').write_text(json.dumps(normalization,ensure_ascii=False,separators=(',',':'))+'\n')
    return tokens,locations,normalization

def bridge_diagnostic(root,languages=None):
    folder=root/'_hexagon_VI_coverage';folder.mkdir(exist_ok=True)
    prior=folder/'whole_reference_diagnostic.json'
    rows=json.loads(prior.read_text()) if languages and prior.exists() else {}
    for language in languages or BASES:
        full=(root/f'_hexagon_VI_words/{language}_expanded.tex').read_text();whole=root/f'out/builds/VI/{language}/VI_{language}.pdf'
        titles=running_titles(root,language)
        lines,normalization=extract_lines(whole,None,None,titles)
        wt,wjoins,wloc,guards=vi_tokens(lines,full)
        normalization.update(guards)
        normalization['hyphen_and_heading_operations']=wjoins
        rt=[];rl=[];refs=[]
        for n in range(1,17):
            tokens,locations,rnorm=source_tokens(root,n,language);begin=len(rt);rt+=tokens
            rl += [[n,v['page'],*v['y']] for v in locations]
            d=root/f'_hexagon_VI_words/VI.{n}/reference/{language}'
            refs.append({'part':f'VI.{n}','PDF':str((d/'reference.pdf').relative_to(root)),'PDF_SHA256':sha(d/'reference.pdf'),
              'selected_body_SHA256':sha(d/'selected_body.tex'),'words':len(tokens),'concat_span':[begin,len(rt)],
              'normalization_file':str((d/'source_normalization.json').relative_to(root))})
        wc,rc=collections.Counter(wt),collections.Counter(rt)
        rows[language]={'whole_PDF':str(whole.relative_to(root)),'whole_PDF_SHA256':sha(whole),'whole_words':len(wt),
          'reference_words':len(rt),'whole_only':dict(wc-rc),'references_only':dict(rc-wc),'references':refs,
          'declared_running_title_words':[list(t) for t in titles],'whole_normalization':normalization}
        (folder/f'{language}_whole_tokens.txt').write_text('\n'.join(wt)+'\n')
        (folder/f'{language}_reference_tokens.txt').write_text('\n'.join(rt)+'\n')
        (folder/f'{language}_whole_locations.json').write_text(json.dumps([[v['page'],*v['y']] for v in wloc],separators=(',',':'))+'\n')
        (folder/f'{language}_reference_locations.json').write_text(json.dumps(rl,separators=(',',':'))+'\n')
        print('Whole/reference',language,len(wt),len(rt),'unmatched token types',len(wc-rc),len(rc-wc),flush=True)
    (folder/'whole_reference_diagnostic.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')

def canonical_engine_syntax(text):
    """Only the declared exact XeTeX/pdfTeX drawing and letterspacing equivalents."""
    text=re.sub(r'\\special\{pdf:bcontent\}\s*\\special\{pdf:code ([^{}]*)\}\s*\\special\{pdf:econtent\}',
                lambda m:r'\pdfliteral{'+m.group(1)+'}',text)
    text=re.sub(r'\\special\{pdf:literal direct ([^{}]*)\}',lambda m:r'\pdfliteral page{'+m.group(1)+'}',text)
    text=text.replace(r'\addfontfeatures{LetterSpace=10}',r'\lsstyle{}')
    return text

def printed_content(text):
    """Retain every printed source token; remove only known nonprinting wrappers."""
    text=canonical_engine_syntax(comment_mask(text))
    text=re.sub(r'\\(hyperlink|ref|pageref)\{(?:orig|en|de)-(native-[^}]+)\}',lambda m:'\\'+m.group(1)+'{'+m.group(2)+'}',text)
    pattern=re.compile(r'\\(pdfbookmark|hypertarget|zlabel|label|SourceLeaf|selectlanguage)(?![A-Za-z])(?:\[[^]]*\])?\s*\{')
    pieces=[];position=0
    for m in pattern.finditer(text):
        if m.start()<position:continue
        _,end=argument(text,m.end()-1)
        if m.group(1) in ('pdfbookmark','hypertarget'):
            while text[end].isspace():end+=1
            content,end=argument(text,end)
            if m.group(1)=='hypertarget':assert not content.strip(),content
        pieces.append(text[position:m.start()]);position=end
    pieces.append(text[position:]);text=''.join(pieces)
    text=re.sub(r'(\\includegraphics(?:\[[^]]*\])?)\{[^}]*\}',r'\1{IMAGE}',text)
    return re.sub(r'\s+','',text)

def preservation(root,number,language):
    d=root/f'_hexagon_VI_words/VI.{number}/reference/{language}'
    independent=json.loads((d/'source_selection.json').read_text())
    for source in independent['preamble_files']:assert sha(Path(source['file']))==source['SHA256']
    part=root/f'out/hexagon/VI.{number}';selection=json.loads((part/'SOURCE_SELECTION.json').read_text())['editions'][language]
    assert independent['flat_SHA256']==selection['flat_body_sha256']
    assert sha(root/selection['main'])==selection['main_sha256']==independent['entry_SHA256']
    for source in independent['files']:assert sha(root/source['file'])==source['SHA256']
    full=(root/f'_hexagon_VI_words/{language}_expanded.tex').read_text()
    lo,hi=independent['interval'];blo,bhi=selection['flat_interval']
    assert full[lo:hi].strip()==full[blo:bhi].strip(),(number,language,independent['interval'],selection['flat_interval'])
    cuts=selection['all_part_cuts'];assert cuts[0]==0 and cuts[-1]==len(full) and cuts==sorted(cuts)
    assert cuts[number-1:number+1]==[blo,bhi]
    body=(d/'selected_body.tex').read_text();generated=part/'upload'/selection['generated_body']
    assert sha(generated)==selection['generated_sha256']
    source_engine=canonical_engine_syntax(body);generated_text=generated.read_text()
    payload_pattern=re.compile(r'\\pdfliteral( page)?\{([^{}]*)\}')
    source_payloads=payload_pattern.findall(source_engine);generated_payloads=payload_pattern.findall(generated_text)
    assert source_payloads==generated_payloads,(number,language,'PDF drawing/ActualText payloads differ')
    source_content=printed_content(body);converted_content=printed_content(generated_text)
    if source_content!=converted_content:
        for i,(left,right) in enumerate(zip(source_content,converted_content)):
            if left!=right:break
        raise AssertionError((number,language,i,source_content[max(0,i-100):i+300],converted_content[max(0,i-100):i+300]))
    return {'source_interval':independent['interval'],'builder_interval':[blo,bhi],
        'flat_source_SHA256':independent['flat_SHA256'],'selected_body_SHA256':sha(d/'selected_body.tex'),
        'generated_body_SHA256':sha(generated),'equal_printed_TeX_SHA256':hashlib.sha256(source_content.encode()).hexdigest(),
        'equal_printed_TeX_characters':len(source_content),'source_files':len(independent['files']),
        'curled_beta_macro_count':body.count(r'\varbeta'),'engine_equivalence':{'exact_payloads':len(source_payloads),'payload_SHA256':hashlib.sha256(json.dumps(source_payloads,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),'rule':'XeTeX bcontent/code/econtent to positioned pdfliteral; pdf:literal direct to pdfliteral page; every payload string and hbox dimension preserved; LetterSpace=10 to lsstyle with empty delimiter group. Only edition prefixes of existing native navigation references are canonicalized.'},'source_selection_SHA256':sha(d/'source_selection.json')}

def part_diagnostic(root,number):
    part=root/f'out/hexagon/VI.{number}';build=json.loads((part/'BUILD.json').read_text());pdf=part/f'VI.{number}.pdf'
    assert sha(pdf)==build['PDF_sha256']
    scratch=root/f'_hexagon_VI_words/VI.{number}';rows={}
    for language in BASES:
        proof=preservation(root,number,language)
        d=scratch/'reference'/language;body=(d/'selected_body.tex').read_text()
        st=(d/'source_tokens.txt').read_text().splitlines();sl=json.loads((d/'source_locations.json').read_text())
        source_norm=json.loads((d/'source_normalization.json').read_text())
        first,last=build['body_PDF_pages'][language]
        titles=running_titles(root,language)
        lines,normalization=extract_lines(pdf,first,last,titles)
        pt,joins,pl,guards=vi_tokens(lines,body)
        normalization.update(guards)
        normalization['hyphen_and_heading_operations']=joins
        pc,sc=collections.Counter(pt),collections.Counter(st)
        row={'part':f'VI.{number}','language':language,'PDF':str(pdf.relative_to(root)),'PDF_SHA256':sha(pdf),
            'body_PDF_pages':[first,last],'language_PDF_pages':build['language_PDF_pages'][language],
            'reference_PDF':str((d/'reference.pdf').relative_to(root)),'reference_PDF_SHA256':sha(d/'reference.pdf'),
            'words_in_part_pdf':len(pt),'words_in_source':len(st),'part_only':dict(pc-sc),'source_only':dict(sc-pc),
            'printed_TeX_preservation':proof,'part_normalization':normalization,'source_normalization':source_norm}
        (scratch/f'{language}_part_tokens.txt').write_text('\n'.join(pt)+'\n')
        (scratch/f'{language}_part_locations.json').write_text(json.dumps([[v['page'],*v['y']] for v in pl],separators=(',',':'))+'\n')
        rows[language]=row
        print(f'VI.{number}',language,len(pt),len(st),'extra types',len(pc-sc),'missing types',len(sc-pc),flush=True)
    (scratch/'part_diagnostic.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')

def candidates(root,number):
    scratch=root/f'_hexagon_VI_words/VI.{number}';rows={}
    diag=json.loads((scratch/'part_diagnostic.json').read_text())
    for language,row in diag.items():
        if not row['part_only'] and not row['source_only']:continue
        d=scratch/'reference'/language
        st=(d/'source_tokens.txt').read_text().splitlines();pt=(scratch/f'{language}_part_tokens.txt').read_text().splitlines()
        sl=json.loads((d/'source_locations.json').read_text());pl=json.loads((scratch/f'{language}_part_locations.json').read_text())
        matcher=difflib.SequenceMatcher(None,st,pt,autojunk=False);changes=[]
        for opcode,i,j,k,l in matcher.get_opcodes():
            if opcode=='equal':continue
            changes.append({'source_range':[i,j],'part_range':[k,l],'source':st[i:j],'part':pt[k:l],
                'source_locations':sl[i:j] or sl[i:i+1],'part_locations':pl[k:l] or pl[k:k+1],
                'source_context':st[max(0,i-12):j+12],'part_context':pt[max(0,k-12):l+12]})
        rows[language]=changes
        print('Candidate spans',number,language,len(changes),flush=True)
    (scratch/'location_candidates.json').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n')

def compact_normalization(value,short=False,reconstruct_spelling=False):
    # Unmatched top text is retained. Only declared source furniture is removed.
    headers={};footers=[];rotated=[]
    for line in value['furniture']:
        if 'rotated_geometry' in line:rotated.append(line)
        if line['reason']=='numeric/Roman page footer':footers.append([line['page'],line['text']])
        else:headers.setdefault(line['text'],[]).append(line['page'])
    joins=[];headings=[]
    for item in value['hyphen_and_heading_operations']:
        if 'continuation page' in item:joins.append(item)
        else:
            assert set(item)=={'page','pieces','word','reason'}
            headings.append(item)
    result={'running_titles_and_pages':headers,'page_footer_tokens':footers,
            'retained_top_regions':[dict(v,reason='Unmatched top-region text retained in body word counts; no generic header deletion') for v in value['unmatched_top_lines']],
            'hyphen_and_heading_operations':joins,'letterspaced_heading_operations':headings,'source_guard_operations':value.get('source_guard_operations',[]),'excluded_numeric_textls_targets':value.get('excluded_numeric_textls_targets',[]),'heading_policy':value.get('heading_policy',''),'nonword_XML_control_codes':value['nonword_XML_control_codes'],'rotated_furniture_regions':rotated}
    if short:
        reasons=list(dict.fromkeys(x['reason'] for x in joins))
        for item in joins:assert set(item)=={'page','continuation page','pieces','word','intervening extraction lines','reason'}
        result['operation_columns']=['page','continuation_page','pieces','joined_spelling','intervening_extraction_lines','reason_index']
        result['operation_reasons']=reasons
        result['hyphen_and_heading_operations']=[[x['page'],x['continuation page'],x['pieces'],x['word'],x['intervening extraction lines'],reasons.index(x['reason'])] for x in joins]
        if reconstruct_spelling:
            assert all(x['word']==''.join(x['pieces']) for x in joins)
            result['operation_columns']=['page','continuation_page_delta','pieces','intervening_extraction_lines','reason_index']
            result['exact_reconstruction']='continuation_page = page + continuation_page_delta; joined_spelling = concatenation of pieces without separators. Every reconstructed value was asserted equal to the full normalization record.'
            result['hyphen_and_heading_operations']=[[x['page'],x['continuation page']-x['page'],x['pieces'],x['intervening extraction lines'],reasons.index(x['reason'])] for x in joins]
    return result

def divider(root,row):
    first=row['language_PDF_pages'][0];body=row['body_PDF_pages'][0]
    if first==body:return {'pages':[],'reason':'Part VI.1 keeps all inherited historical and current edition title/source matter inside the compared body; there is no new language divider.'}
    assert body==first+1
    text=normalized(subprocess.check_output(['pdftotext','-enc','UTF-8','-f',str(first),'-l',str(first),str(root/row['PDF']),'-']).decode()).strip()
    return {'pages':[first],'text':text,'words':len(w.WORD.findall(text)),
            'reason':'This generated language divider precedes the body anchor. Its words are accounted for here and excluded from both inherited-body counts.'}

def tex_atom(text,position):
    while text[position].isspace():position+=1
    if text[position]=='{':return argument(text,position)
    if text[position]=='\\':
        m=re.match(r'\\[A-Za-z]+',text[position:])
        if m:return m.group(0),position+len(m.group(0))
        return text[position:position+2],position+2
    return text[position],position+1

def fraction_examples(root,number,language):
    inventory=json.loads((root/'_hexagon_VI_words/source_inventory.json').read_text())[language]
    full=(root/f'_hexagon_VI_words/{language}_expanded.tex').read_text();lo,hi=inventory['independent_opening_cuts'][number-1:number+1]
    body=full[lo:hi];examples={}
    for m in re.finditer(r'\\(?:tfrac|dfrac|frac)(?![A-Za-z])',body):
        numerator,p=tex_atom(body,m.end());denominator,end=tex_atom(body,p)
        if len(numerator)!=1 or len(denominator)!=1 or not (numerator+denominator).isdigit():continue
        token=numerator+denominator;at=lo+m.start()
        files=[f for f in inventory['files'] if f['flat_start']<=at<f['flat_end']]
        assert files,(number,language,at)
        file=min(files,key=lambda f:f['flat_end']-f['flat_start'])
        row={'source':file['file'],'line':full[file['flat_start']:at].count('\n')+1,'TeX':body[m.start():end]}
        if row not in examples.setdefault(token,[]):examples[token].append(row)
    return examples

def compact_view(case):
    return {'id':case['id'],'actual_view_image_SHA256':case['actual_view_image_SHA256'],
            'reading':case['reading'],'view_scope':case['view_scope'],'regions':case['regions'],
            'source_formula_locators':[{k:v for k,v in x.items() if k!='context'} for x in case['source_formula_locators']]}


def clean(counter):return {k:v for k,v in counter.items() if v}

def finish_parts(root,numbers,resolutions):
    resolved=json.loads(resolutions.read_text())
    for number in numbers:
        scratch=root/f'_hexagon_VI_words/VI.{number}';rows=json.loads((scratch/'part_diagnostic.json').read_text());result=[]
        for language,row in rows.items():
            assert sha(root/row['PDF'])==row['PDF_SHA256']
            assert preservation(root,number,language)==row['printed_TeX_preservation']
            resolution=resolved[f'VI.{number}'][language]
            assert resolution['PDF_SHA256']==row['PDF_SHA256']
            groups=resolution['groups'];expected=collections.Counter()
            for group in groups:
                assert group['reason'];expected.update(group['part_minus_source_tokens'])
            actual=collections.Counter(row['part_only']);actual.subtract(row['source_only'])
            assert clean(expected)==clean(actual),(number,language,clean(expected),clean(actual))
            assert not resolution.get('unexplained_residuals',[])
            inventory=json.loads((root/'_hexagon_VI_words/source_inventory.json').read_text())[language]
            selection=root/f'out/hexagon/VI.{number}/SOURCE_SELECTION.json'
            reference_selection=json.loads((scratch/f'reference/{language}/source_selection.json').read_text())
            reason={'status':'all actual word-counter residuals explained; no unexplained omission or duplication',
                'method':r'Case-sensitive Unicode NFC regex \w+ token counters, including mathematical letters and numbers. Explicit Latin typographic ligatures are expanded, soft hyphens removed, and Greek variant distinctions retained. Declared source running titles in the top52-point zone and numeric/Roman footers in the bottom52-point zone are excluded. For observed Rotate90 landscape pages, actual displayed dimensions identify the right52-point strip for a declared running title and the left52-point strip for a numeric footer centered within20points; every removed rotated region is recorded. Explicit line-end hyphens are joined only when their concatenated spelling occurs in the selected current source; literal letterspaced headings are rejoined. Every operation is recorded below. Raw residual counts are retained.',
                'differences_definition':'Sum of unmatched token occurrences in both directions after normalization (the L1 counter distance); balanced PDF extraction-order permutations do not change this count. Exact source-to-converted printed-TeX order is verified independently.',
                'PDF_SHA256':row['PDF_SHA256'],'body_PDF_pages':row['body_PDF_pages'],'reference_PDF_SHA256':row['reference_PDF_SHA256'],
                'source_selection':{'record':str(selection.relative_to(root)),'SHA256':sha(selection),
                    'entry':inventory['entry'],'entry_SHA256':inventory['entry_SHA256'],'common_SHA256':inventory['common_SHA256']},
                'printed_TeX_preservation':row['printed_TeX_preservation'],
                'reference_context':{'preamble_files':reference_selection['preamble_files'],
                    'live_scope_frames':reference_selection['nonprinting_context_files'],
                    'context_SHA256':sha(scratch/f'reference/{language}/nonprinting_context.tex'),
                    'independent_selection_catalog':'out/hexagon/VI_evidence/independent_source_selections.json',
                    'reason':'The complete current common and pre-document inputs are preserved. Live source definitions and settings are inherited with their original explicit-group scopes; closed brace, environment and math groups contribute no declarations. Original VI.4–VI.15 require one balancing group outside the exact body; all translated cuts start at explicit depth zero. Inherited declarations add no body text.'},
                'TeX_normalization':'Only comments, whitespace, image path names and nonprinting navigation/language commands are excluded. The declared exact PDF-engine vector/ActualText and letterspacing equivalents are canonicalized, with every literal payload separately asserted identical; native reference targets acquire edition prefixes only. Every remaining ordered TeX token is identical, including all math, tables, historical contents and footnotes.',
                'generated_divider':divider(root,row),
                'part_token_SHA256':sha(scratch/f'{language}_part_tokens.txt'),'source_token_SHA256':sha(scratch/f'reference/{language}/source_tokens.txt'),
                'part_normalization':compact_normalization(row['part_normalization'],short=True),
                'source_normalization':compact_normalization(row['source_normalization'],short=True),
                'raw_part_only':row['part_only'],'raw_source_only':row['source_only'],
                'net_part_minus_source':row['words_in_part_pdf']-row['words_in_source'],
                'exact_counter_reconciliation':groups,'concrete_findings':resolution.get('findings',[]),'unexplained_residuals':[]}
            text=json.dumps(reason,ensure_ascii=False,separators=(',',':'));assert len(text)<131072 and len(text.encode())<131072,(number,language,len(text.encode()))
            result.append({'language':language,'words_in_part_pdf':row['words_in_part_pdf'],'words_in_source':row['words_in_source'],
                'differences':sum(row['part_only'].values())+sum(row['source_only'].values()),'reason':text})
        path=root/f'out/hexagon/VI.{number}/WORDS.tsv'
        with path.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=['language','words_in_part_pdf','words_in_source','differences','reason'],delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(result)
        with path.open() as f:
            read=list(csv.DictReader(f,delimiter='\t'));assert len(read)==3
            for row in read:assert not json.loads(row['reason'])['unexplained_residuals']
        print('Published',path.relative_to(root),sha(path),'maximum reason bytes',max(len(r['reason'].encode()) for r in result),flush=True)


def finish_coverage(root,resolutions):
    resolved=json.loads(resolutions.read_text())['whole_reference']
    bridge=json.loads((root/'_hexagon_VI_coverage/whole_reference_diagnostic.json').read_text())
    inventory=json.loads((root/'_hexagon_VI_words/source_inventory.json').read_text());result=[]
    normalization_path=root/'out/hexagon/VI_evidence/whole_pdf_word_normalization.json'
    normalization_record={language:{'PDF':whole['whole_PDF'],'PDF_SHA256':whole['whole_PDF_SHA256'],
        'whole_token_SHA256':sha(root/f'_hexagon_VI_coverage/{language}_whole_tokens.txt'),
        'complete_normalization':compact_normalization(whole['whole_normalization'],short=True,reconstruct_spelling=True)} for language,whole in bridge.items()}
    normalization_path.write_text(json.dumps(normalization_record,ensure_ascii=False,separators=(',',':'))+'\n')
    for language,whole in bridge.items():
        assert sha(root/whole['whole_PDF'])==whole['whole_PDF_SHA256']
        wt=(root/f'_hexagon_VI_coverage/{language}_whole_tokens.txt').read_text().splitlines()
        rt=(root/f'_hexagon_VI_coverage/{language}_reference_tokens.txt').read_text().splitlines()
        assert len(wt)==whole['whole_words'] and len(rt)==whole['reference_words']
        wc,rc=collections.Counter(wt),collections.Counter(rt)
        assert dict(wc-rc)==whole['whole_only'] and dict(rc-wc)==whole['references_only']
        resolution=resolved[language];assert resolution['whole_PDF_SHA256']==whole['whole_PDF_SHA256']
        reference_minus_whole=rc.copy();reference_minus_whole.subtract(wc)
        expected=collections.Counter()
        for group in resolution['groups']:expected.update(group['reference_minus_whole_tokens'])
        assert clean(expected)==clean(reference_minus_whole),(language,clean(expected),clean(reference_minus_whole))
        assert not resolution.get('unexplained_residuals',[])
        parts=[];all_tokens=[];aggregate=collections.Counter();dividers=[];cuts=None;reason_catalog=[]
        for number in range(1,17):
            path=root/f'out/hexagon/VI.{number}/WORDS.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
            row=next(x for x in rows if x['language']==language);reason=json.loads(row['reason']);assert not reason['unexplained_residuals']
            diag=json.loads((root/f'_hexagon_VI_words/VI.{number}/part_diagnostic.json').read_text())[language]
            assert reason['PDF_SHA256']==diag['PDF_SHA256']==sha(root/diag['PDF'])
            assert preservation(root,number,language)==diag['printed_TeX_preservation']
            source=json.loads((root/f'out/hexagon/VI.{number}/SOURCE_SELECTION.json').read_text())['editions'][language]
            assert source['flat_body_sha256']==inventory[language]['flat_SHA256']
            if cuts is None:cuts=source['all_part_cuts']
            assert cuts==source['all_part_cuts'] and source['flat_interval']==cuts[number-1:number+1]
            tokens=(root/f'_hexagon_VI_words/VI.{number}/{language}_part_tokens.txt').read_text().splitlines()
            assert len(tokens)==int(row['words_in_part_pdf']);all_tokens+=tokens
            groups=reason['exact_counter_reconciliation']
            for group in groups:aggregate.update(group['part_minus_source_tokens'])
            compact_groups=[]
            for group in groups:
                if group['reason'] not in reason_catalog:reason_catalog.append(group['reason'])
                compact_groups.append([reason_catalog.index(group['reason']),group['part_minus_source_tokens']])
            parts.append({'part':f'VI.{number}','PDF_SHA256':diag['PDF_SHA256'],'body_PDF_pages':diag['body_PDF_pages'],
                'source_interval':source['flat_interval'],'independent_reference_interval':diag['printed_TeX_preservation']['source_interval'],
                'equal_printed_TeX_SHA256':diag['printed_TeX_preservation']['equal_printed_TeX_SHA256'],
                'generated_body_SHA256':diag['printed_TeX_preservation']['generated_body_SHA256'],
                'WORDS_SHA256':sha(path),'body_words':len(tokens),'reference_words':int(row['words_in_source']),
                'reference_PDF_SHA256':diag['reference_PDF_SHA256'],'body_token_SHA256':reason['part_token_SHA256'],
                'raw_part_only':reason['raw_part_only'],'raw_reference_only':reason['raw_source_only'],
                'exact_residual_reasons':compact_groups})
            dividers.append({'part':f'VI.{number}',**reason['generated_divider']})
        assert cuts[0]==0 and cuts[-1]==inventory[language]['flat_characters'] and len(cuts)==17 and cuts==sorted(cuts)
        assert cuts==inventory[language]['independent_opening_cuts']
        ac=collections.Counter(all_tokens);actual=ac.copy();actual.subtract(rc);assert clean(actual)==clean(aggregate)
        chain=aggregate.copy();chain.update(reference_minus_whole)
        net=ac.copy();net.subtract(wc);assert clean(chain)==clean(net)
        whole_only=dict(wc-ac);part_only=dict(ac-wc)
        reason={'status':'all sixteen parts exhaust the complete current Volume VI source exactly once; every residual count difference explained',
            'method':r'Case-sensitive Unicode NFC regex \w+ counters with explicit Latin-ligature, page-furniture, source-spelling/line-end-hyphen and letterspacing rules. Greek mathematical variants remain distinct. The same rules are used for the released whole PDF, independently built source-only references and final part body PDFs. Ordered printed-TeX equality establishes source preservation; this coverage record compares complete token counters.',
            'differences_definition':'Sum of unmatched token occurrences between the whole-volume and all-part counters (L1 distance). Counts are retained rather than made artificially equal.',
            'whole_PDF':whole['whole_PDF'],'whole_PDF_SHA256':whole['whole_PDF_SHA256'],
            'whole_token_SHA256':sha(root/f'_hexagon_VI_coverage/{language}_whole_tokens.txt'),
            'all_part_token_SHA256':hashlib.sha256(('\n'.join(all_tokens)+'\n').encode()).hexdigest(),
            'current_source_entry':inventory[language]['entry'],'current_source_entry_SHA256':inventory[language]['entry_SHA256'],
            'common_SHA256':inventory[language]['common_SHA256'],'flat_source_SHA256':inventory[language]['flat_SHA256'],
            'source_file_count':inventory[language]['source_file_count'],'curled_beta_macro_count':inventory[language]['curled_beta_macro_count'],
            'partition_proof':'All current source inputs are independently expanded. Sixteen adjacent half-open intervals start at0, end at the full expanded-source length, and have no gap or overlap; independently inferred cuts and builder cuts agree exactly. Every printed TeX token equals the converted bodies after only declared nonprinting navigation/language commands, image path names, comments and whitespace are excluded, with any exact PDF-engine vector/ActualText syntax equivalence recorded separately. Each complete work opening and translated source notice travels with its work; inherited front matter remains in VI.1, and complete closing historical/editorial matter remains in VI.16. Current source16 ends in49 in all three editions. Live nonprinting definitions/settings and required original group balancing are inherited outside exact body slices, preserving source scope without adding work text.',
            'work_boundaries':[{k:v for k,v in x.items() if k!='opening'} for x in inventory[language]['work_opening_evidence']],'parts':parts,'generated_dividers':dividers,
            'part_residual_reason_columns':['reason_index','part_minus_source_tokens'],'part_residual_reason_catalog':reason_catalog,
            'detailed_part_evidence':'Complete source locations, exact PDF word boxes and actual-view mappings are retained in each hashed WORDS record. The compact arrays here retain every exact part counter vector and its complete reason through the shared catalog.',
            'other_generated_matter':'Deposit title, numbered deposit Contents, About and References lie outside the three inherited language bodies in each part. Their new deposit text is excluded from whole-work coverage. The generated language divider text and word counts are listed explicitly above.',
            'whole_normalization':{'record':str(normalization_path.relative_to(root)),'SHA256':sha(normalization_path),'language':language,
                'scope':'Every exact recorded page-furniture exclusion, line-end join, letterspaced heading operation and source-local guard is retained under this language key. This external complete operation list keeps the required TSV cell below the standard CSV field limit; no operation is omitted.',
                'hyphen_and_heading_operations':len(whole['whole_normalization']['hyphen_and_heading_operations']),
                'source_local_guards':whole['whole_normalization'].get('source_guard_operations',[]),
                'heading_policy':whole['whole_normalization'].get('heading_policy','')},
            'reference_total_words':len(rt),'raw_whole_only_against_references':whole['whole_only'],'raw_reference_only_against_whole':whole['references_only'],
            'whole_to_reference_reconciliation':resolution['groups'],'concrete_bridge_findings':resolution.get('findings',[]),
            'raw_whole_only_against_all_parts':whole_only,'raw_all_parts_only_against_whole':part_only,
            'net_all_parts_minus_whole':len(all_tokens)-len(wt),
            'chain_check':'The sum of the sixteen exact part-minus-reference counter balances plus the reference-minus-whole balance equals every all-parts-minus-whole token occurrence exactly.',
            'unexplained_residuals':[]}
        text=json.dumps(reason,ensure_ascii=False,separators=(',',':'));assert len(text)<131072 and len(text.encode())<131072,(language,len(text),len(text.encode()))
        result.append({'language':language,'words_whole_volume':len(wt),'words_all_parts':len(all_tokens),
            'differences':sum(whole_only.values())+sum(part_only.values()),'reason':text})
    path=root/'out/hexagon/COVERAGE_VI.tsv'
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['language','words_whole_volume','words_all_parts','differences','reason'],delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(result)
    with path.open() as f:
        read=list(csv.DictReader(f,delimiter='\t'));assert len(read)==3
        for row in read:assert not json.loads(row['reason'])['unexplained_residuals']
    print('Published',path.relative_to(root),sha(path),'maximum reason bytes',max(len(r['reason'].encode()) for r in result),flush=True)


def retain_selections(root):
    info=json.loads((root/'_hexagon_VI_words/source_inventory.json').read_text())
    result={'purpose':'Independent current-source selections for all sixteen Volume VI parts. No converted body is used as the source reference. Full source files remain in out/repo; bulky compiled references and source copies remain scratch.',
            'source_inventory':info,'parts':{},'method_script':'out/scripts/c4_hexagon_VI_words.py'}
    for n in range(1,17):
        parts={}
        for l in BASES:
            d=root/f'_hexagon_VI_words/VI.{n}/reference/{l}'
            rec=json.loads((d/'source_selection.json').read_text())
            context=rec.pop('nonprinting_context')
            files=rec['files'];inventory=info[l]['files']
            rec['files']=[{'source_inventory_index':next(i for i,v in enumerate(inventory) if all(v[k]==f[k] for k in ('file','SHA256','flat_start','flat_end'))),'selected_start':f['selected_start'],'selected_end':f['selected_end']} for f in files]
            rec['preamble_files']=[dict(f,file=str(Path(f['file']).relative_to(root))) for f in rec['preamble_files']]
            rec['nonprinting_context_SHA256']=hashlib.sha256(context.encode()).hexdigest()
            rec['source_selection_record_SHA256']=sha(d/'source_selection.json')
            rec['reference_PDF_SHA256']=sha(d/'reference.pdf')
            stamp=json.loads((d/'reference_build.json').read_text())
            assert stamp['tex_SHA256']==rec['reference_tex_SHA256']==sha(d/'reference.tex') and stamp['PDF_SHA256']==rec['reference_PDF_SHA256']
            parts[l]=rec
        result['parts'][f'VI.{n}']=parts
    path=root/'out/hexagon/VI_evidence/independent_source_selections.json'
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('Retained current source selections',sha(path),flush=True)


def record_events(root,numbers,include_coverage=False):
    who='GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker vi_english'
    events=[]
    for number in numbers:
        path=root/f'out/hexagon/VI.{number}/WORDS.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
        assert len(rows)==3
        for row in rows:assert not json.loads(row['reason'])['unexplained_residuals']
        counts=', '.join(f"{row['language']} {row['words_in_part_pdf']}/{row['words_in_source']}" for row in rows)
        final=json.loads(rows[0]['reason'])['PDF_SHA256']
        outcome=f'Independent current-source selections and exact ordered printed-TeX preservation pass in all three languages. Final-body/source-reference word counts: {counts}. Every raw counter residual is concretely explained; none remains unexplained. Required WORDS.tsv SHA-256 {sha(path)}; final PDF SHA-256 {final}. Default csv field-limit readback passed.'
        events.append((f'VI.{number}',outcome))
    if include_coverage:
        path=root/'out/hexagon/COVERAGE_VI.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
        assert len(rows)==3
        for row in rows:assert not json.loads(row['reason'])['unexplained_residuals']
        counts=', '.join(f"{row['language']} {row['words_whole_volume']}/{row['words_all_parts']}" for row in rows)
        events.append(('VI',f'All sixteen source intervals exhaust the current whole volume exactly once, with exact printed-TeX preservation and generated dividers accounted separately. Whole/all-part word counts: {counts}. Every raw residual is reconciled through the source-reference bridge and the sixteen WORDS records. COVERAGE_VI.tsv SHA-256 {sha(path)}. Default csv field-limit readback passed.'))
    fieldnames=['statement id','date','who','type','outcome'];added=0
    with (root/'out/CHECK_EVENTS.tsv').open('a+',newline='') as f:
        fcntl.flock(f,fcntl.LOCK_EX);f.seek(0);reader=csv.DictReader(f,delimiter='\t');assert reader.fieldnames==fieldnames
        prior={(r['statement id'],r['who'],r['outcome']) for r in reader};f.seek(0,2)
        writer=csv.DictWriter(f,fieldnames=fieldnames,delimiter='\t',lineterminator='\n')
        for statement,outcome in events:
            if (statement,who,outcome) in prior:continue
            writer.writerow({'statement id':statement,'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'who':who,'type':'computation or formal certificate','outcome':outcome});added+=1
        f.flush();os.fsync(f.fileno());fcntl.flock(f,fcntl.LOCK_UN)
    print('Appended own word/coverage CHECK_EVENTS',added,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True)
    p.add_argument('--inventory',action='store_true');p.add_argument('--prepare',action='store_true')
    p.add_argument('--build',nargs='*',type=int);p.add_argument('--bridge',action='store_true')
    p.add_argument('--diagnostic',nargs='*',type=int);p.add_argument('--candidates',nargs='*',type=int)
    p.add_argument('--finish',nargs='*',type=int);p.add_argument('--resolutions',type=Path)
    p.add_argument('--finish-coverage',action='store_true')
    p.add_argument('--record-events',nargs='*',type=int);p.add_argument('--record-coverage',action='store_true');p.add_argument('--retain-selections',action='store_true')
    args=p.parse_args();root=args.root.resolve()
    if args.retain_selections:retain_selections(root)
    if args.inventory:inventory(root)
    if args.prepare:prepare_references(root)
    if args.build is not None:build_references(root,args.build or range(1,17))
    if args.bridge:bridge_diagnostic(root)
    if args.diagnostic is not None:
        for n in args.diagnostic or range(1,17):part_diagnostic(root,n)
    if args.candidates is not None:
        for n in args.candidates or range(1,17):candidates(root,n)

    if args.finish is not None:
        assert args.resolutions;finish_parts(root,args.finish or range(1,17),args.resolutions)

    if args.finish_coverage:
        assert args.resolutions;finish_coverage(root,args.resolutions)

    if args.record_events is not None or args.record_coverage:record_events(root,args.record_events or [],args.record_coverage)
