#!/usr/bin/env python3
"""Independent Volume-III selections, PDF word comparisons and whole coverage.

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

BASES={'original':'original-language/volume-III','english':'translations/volume_III/english','german':'translations/volume_III/german'}
TARGETS=['third-paper','sixth-paper','anzeigen206','interpolation-nachlass','interpolation-art-21','attraction-title','work-native370','lemniscatic-i','transscendentes-iii','pentagramma']
LEAVES=[64,132,206,274,305,340,370,413,455,490]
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
            if relative.as_posix() == 'editorial_references/references.tex':
                assert not text[m.end():].strip(), 'Editorial appendix is not final'
                i=m.end()
                if text[i:i+1]=='\n':i+=1
                continue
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
    for leaf,target in zip(LEAVES,TARGETS):
        if leaf==305:
            match=re.search(r'\\InterpolationArticle\{21\}',full);assert match
            start=match.start()
        else:
            match=re.search(r'\}\{'+re.escape(target)+r'\}',full);assert match,target
            at=full.rfind(r'\clearpage',0,match.start());assert at>=0 and match.start()-at<500,(target,at)
            owners=[v for v in spans if v['flat_start']<=at<v['flat_end']]
            owner=min(owners,key=lambda v:v['flat_end']-v['flat_start'])
            before=full[owner['flat_start']:at]
            # Preserve the complete work opening, including a source-local group.
            if not before.strip() or re.fullmatch(r'\s*\\begingroup\s*\\renewcommand\{\\arraystretch\}\{1\.45\}\s*',before):
                start=owner['flat_start']
            else:start=at
        cuts.append(start);evidence.append({'target':target,'native_leaf':leaf,'inferred_offset':start,'opening':full[start:start+600]})
    cuts.append(len(full));assert cuts==sorted(cuts)
    return cuts,evidence

def inventory(root):
    d=root/'_hexagon_III_words';d.mkdir(exist_ok=True)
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

def runtime_context(base,prior,spans,lo,number):
    """Only prior note definitions and the split interpolation group's setup."""
    definitions=[];files=[]
    for v in spans:
        name=Path(v['file']).name
        if v['flat_end']<=lo and re.fullmatch(r'notes?_[^/]+\.tex',name):
            path=base/'sections'/name;data=path.read_text();position=0
            for m in re.finditer(r'\\expandafter\\def\\csname\s+HistoricalNoteText\w+\\endcsname\s*\{',data):
                assert not re.sub(r'(?<!\\)%[^\n]*','',data[position:m.start()]).strip(),name
                _,position=argument(data,m.end()-1)
            assert not re.sub(r'(?<!\\)%[^\n]*','',data[position:]).strip(),name
            definitions.append(data);files.append(v)
    if number==6:
        # All three selected source files contain exactly this active setup.
        opener=prior.rfind(r'\begingroup')
        assert re.match(r'\\begingroup\s*\\renewcommand\{\\arraystretch\}\{1\.45\}',prior[opener:])
        definitions.append('\\begingroup\n\\renewcommand{\\arraystretch}{1.45}\n')
    return '\n'.join(definitions),files

def prepare_references(root):
    folder=root/'_hexagon_III_words';source=json.loads((folder/'source_inventory.json').read_text())
    for language,info in source.items():
        base=root/'out/repo'/BASES[language];entry=root/info['entry']
        assert sha(entry)==info['entry_SHA256'] and sha(base/'common.tex')==info['common_SHA256']
        for f in info['files']:assert sha(root/f['file'])==f['SHA256']
        full=(folder/f'{language}_expanded.tex').read_text();pre=(folder/f'{language}_preamble.tex').read_text()
        assert hashlib.sha256(full.encode()).hexdigest()==info['flat_SHA256']
        cuts=info['independent_opening_cuts']
        for number in range(1,12):
            lo,hi=cuts[number-1:number+1];body=full[lo:hi]
            context,context_files=runtime_context(base,full[:lo],info['files'],lo,number) if number>1 else ('',[])
            ending='\\endgroup\n' if number==5 else ''
            d=folder/f'III.{number}'/'reference'/language;d.mkdir(parents=True,exist_ok=True)
            absolute=re.sub(r'(\\includegraphics(?:\[[^]]*\])?)\{([^}]+)\}',lambda m:m.group(1)+'{'+str(base/m.group(2))+'}',body)
            preamble_files=[];prefix=expand_preamble(base,pre,preamble_files)
            prefix+='\n'+r'\AtBeginDocument{\pagestyle{empty}}'+'\n'
            (d/'selected_body.tex').write_text(absolute)
            (d/'nonprinting_context.tex').write_text(context)
            (d/'reference.tex').write_text(prefix+r'\begin{document}'+'\n'+context+absolute+ending+r'\end{document}'+'\n')
            selected=[{**f,'selected_start':max(lo,f['flat_start'])-f['flat_start'],'selected_end':min(hi,f['flat_end'])-f['flat_start']} for f in info['files'] if max(lo,f['flat_start'])<min(hi,f['flat_end'])]
            rec={'part':f'III.{number}','language':language,'entry':info['entry'],'entry_SHA256':info['entry_SHA256'],
                 'common_SHA256':info['common_SHA256'],'flat_SHA256':info['flat_SHA256'],'interval':[lo,hi],
                 'all_cuts':cuts,'files':selected,'selected_body_SHA256':sha(d/'selected_body.tex'),
                 'nonprinting_context':context,'nonprinting_context_files':context_files,'nonprinting_ending':ending,'preamble_files':preamble_files,'reference_tex_SHA256':sha(d/'reference.tex')}
            (d/'source_selection.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
        print('Prepared independent eleven source references',language,flush=True)

def build_references(root,numbers):
    from c3_tex_env import ensure_xelatex
    env=ensure_xelatex();jobs=[(n,l) for n in numbers for l in BASES]
    def build(job):
        n,l=job;d=root/f'_hexagon_III_words/III.{n}/reference/{l}'
        stamp=d/'reference_build.json'
        if stamp.exists():
            old=json.loads(stamp.read_text())
            if old['tex_SHA256']==sha(d/'reference.tex') and old['PDF_SHA256']==sha(d/'reference.pdf'):return n,l,old['PDF_SHA256'],'reused identical input'
        run=subprocess.run(['xelatex','-no-shell-escape','-interaction=nonstopmode','-halt-on-error','reference.tex'],cwd=d,env=env,capture_output=True,text=True)
        (d/'build.stdout').write_text(run.stdout+run.stderr)
        if run.returncode:raise RuntimeError(f'III.{n} {l}: '+(run.stdout+run.stderr)[-2000:])
        log=(d/'reference.log').read_text(errors='replace')
        assert 'Missing character:' not in log and 'There were undefined references' not in log,(n,l)
        rec={'tex_SHA256':sha(d/'reference.tex'),'PDF_SHA256':sha(d/'reference.pdf'),'engine':'XeLaTeX','missing_characters':0,'undefined_references':0}
        stamp.write_text(json.dumps(rec,indent=2)+'\n')
        return n,l,rec['PDF_SHA256'],'built'
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for future in concurrent.futures.as_completed([pool.submit(build,j) for j in jobs]):print(*future.result(),flush=True)

def running_titles(root,language):
    d=root/'_hexagon_III_words';base=root/'out/repo'/BASES[language]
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

def source_tokens(root,number,language):
    d=root/f'_hexagon_III_words/III.{number}/reference/{language}';body=(d/'selected_body.tex').read_text()
    lines,normalization=extract_lines(d/'reference.pdf',None,None,running_titles(root,language))
    tokens,joins,locations=w.tokens_from_lines(lines,w.source_lexicon(body),w.spaced_headings(body))
    normalization['hyphen_and_heading_operations']=joins
    (d/'source_tokens.txt').write_text('\n'.join(tokens)+'\n')
    (d/'source_locations.json').write_text(json.dumps([[v['page'],*v['y']] for v in locations],separators=(',',':'))+'\n')
    (d/'source_normalization.json').write_text(json.dumps(normalization,ensure_ascii=False,separators=(',',':'))+'\n')
    return tokens,locations,normalization

def bridge_diagnostic(root):
    folder=root/'_hexagon_III_coverage';folder.mkdir(exist_ok=True)
    rows={}
    for language in BASES:
        full=(root/f'_hexagon_III_words/{language}_expanded.tex').read_text();whole=root/f'out/builds/III/{language}/III_{language}.pdf'
        titles=running_titles(root,language)
        lines,normalization=extract_lines(whole,None,None,titles)
        wt,wjoins,wloc=w.tokens_from_lines(lines,w.source_lexicon(full),w.spaced_headings(full))
        normalization['hyphen_and_heading_operations']=wjoins
        rt=[];rl=[];refs=[]
        for n in range(1,12):
            tokens,locations,rnorm=source_tokens(root,n,language);begin=len(rt);rt+=tokens
            rl += [[n,v['page'],*v['y']] for v in locations]
            d=root/f'_hexagon_III_words/III.{n}/reference/{language}'
            refs.append({'part':f'III.{n}','PDF':str((d/'reference.pdf').relative_to(root)),'PDF_SHA256':sha(d/'reference.pdf'),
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

def printed_content(text):
    """Retain every printed source token; remove only known nonprinting wrappers."""
    text=re.sub(r'(?<!\\)%[^\n]*','',text)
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
    d=root/f'_hexagon_III_words/III.{number}/reference/{language}'
    independent=json.loads((d/'source_selection.json').read_text())
    for source in independent['preamble_files']:assert sha(Path(source['file']))==source['SHA256']
    part=root/f'out/hexagon/III.{number}';selection=json.loads((part/'SOURCE_SELECTION.json').read_text())['editions'][language]
    assert independent['flat_SHA256']==selection['flat_body_sha256']
    assert sha(root/selection['main'])==selection['main_sha256']==independent['entry_SHA256']
    for source in independent['files']:assert sha(root/source['file'])==source['SHA256']
    full=(root/f'_hexagon_III_words/{language}_expanded.tex').read_text()
    lo,hi=independent['interval'];blo,bhi=selection['flat_interval']
    assert full[lo:hi].strip()==full[blo:bhi].strip(),(number,language,independent['interval'],selection['flat_interval'])
    cuts=selection['all_part_cuts'];assert cuts[0]==0 and cuts[-1]==len(full) and cuts==sorted(cuts)
    assert cuts[number-1:number+1]==[blo,bhi]
    body=(d/'selected_body.tex').read_text();generated=part/'upload'/selection['generated_body']
    assert sha(generated)==selection['generated_sha256']
    source_content=printed_content(body);converted_content=printed_content(generated.read_text())
    if source_content!=converted_content:
        for i,(left,right) in enumerate(zip(source_content,converted_content)):
            if left!=right:break
        raise AssertionError((number,language,i,source_content[max(0,i-100):i+300],converted_content[max(0,i-100):i+300]))
    return {'source_interval':independent['interval'],'builder_interval':[blo,bhi],
        'flat_source_SHA256':independent['flat_SHA256'],'selected_body_SHA256':sha(d/'selected_body.tex'),
        'generated_body_SHA256':sha(generated),'equal_printed_TeX_SHA256':hashlib.sha256(source_content.encode()).hexdigest(),
        'equal_printed_TeX_characters':len(source_content),'source_files':len(independent['files']),
        'curled_beta_macro_count':body.count(r'\varbeta'),'source_selection_SHA256':sha(d/'source_selection.json')}

def part_diagnostic(root,number):
    part=root/f'out/hexagon/III.{number}';build=json.loads((part/'BUILD.json').read_text());pdf=part/f'III.{number}.pdf'
    assert sha(pdf)==build['PDF_sha256']
    scratch=root/f'_hexagon_III_words/III.{number}';rows={}
    for language in BASES:
        proof=preservation(root,number,language)
        d=scratch/'reference'/language;body=(d/'selected_body.tex').read_text()
        st=(d/'source_tokens.txt').read_text().splitlines();sl=json.loads((d/'source_locations.json').read_text())
        source_norm=json.loads((d/'source_normalization.json').read_text())
        first,last=build['body_PDF_pages'][language]
        titles=running_titles(root,language)
        lines,normalization=extract_lines(pdf,first,last,titles)
        pt,joins,pl=w.tokens_from_lines(lines,w.source_lexicon(body),w.spaced_headings(body))
        normalization['hyphen_and_heading_operations']=joins
        pc,sc=collections.Counter(pt),collections.Counter(st)
        row={'part':f'III.{number}','language':language,'PDF':str(pdf.relative_to(root)),'PDF_SHA256':sha(pdf),
            'body_PDF_pages':[first,last],'language_PDF_pages':build['language_PDF_pages'][language],
            'reference_PDF':str((d/'reference.pdf').relative_to(root)),'reference_PDF_SHA256':sha(d/'reference.pdf'),
            'words_in_part_pdf':len(pt),'words_in_source':len(st),'part_only':dict(pc-sc),'source_only':dict(sc-pc),
            'printed_TeX_preservation':proof,'part_normalization':normalization,'source_normalization':source_norm}
        (scratch/f'{language}_part_tokens.txt').write_text('\n'.join(pt)+'\n')
        (scratch/f'{language}_part_locations.json').write_text(json.dumps([[v['page'],*v['y']] for v in pl],separators=(',',':'))+'\n')
        rows[language]=row
        print(f'III.{number}',language,len(pt),len(st),'extra types',len(pc-sc),'missing types',len(sc-pc),flush=True)
    (scratch/'part_diagnostic.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')

def candidates(root,number):
    scratch=root/f'_hexagon_III_words/III.{number}';rows={}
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

def compact_normalization(value,short=False):
    assert not value['unmatched_top_lines']
    headers={};footers=[];rotated=[]
    for line in value['furniture']:
        if 'rotated_geometry' in line:rotated.append(line)
        if line['reason']=='numeric/Roman page footer':footers.append([line['page'],line['text']])
        else:headers.setdefault(line['text'],[]).append(line['page'])
    joins=[]
    for item in value['hyphen_and_heading_operations']:
        joins.append(item)
    result={'running_titles_and_pages':headers,'page_footer_tokens':footers,
            'hyphen_and_heading_operations':joins,'nonword_XML_control_codes':value['nonword_XML_control_codes'],'rotated_furniture_regions':rotated}
    if short:
        reasons=list(dict.fromkeys(x['reason'] for x in joins))
        for item in joins:assert set(item)=={'page','continuation page','pieces','word','intervening extraction lines','reason'}
        result['operation_columns']=['page','continuation_page','pieces','joined_spelling','intervening_extraction_lines','reason_index']
        result['operation_reasons']=reasons
        result['hyphen_and_heading_operations']=[[x['page'],x['continuation page'],x['pieces'],x['word'],x['intervening extraction lines'],reasons.index(x['reason'])] for x in joins]
    return result

def divider(root,row):
    first=row['language_PDF_pages'][0];body=row['body_PDF_pages'][0]
    if first==body:return {'pages':[],'reason':'Part III.1 keeps all inherited historical and current edition title/source matter inside the compared body; there is no new language divider.'}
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
    inventory=json.loads((root/'_hexagon_III_words/source_inventory.json').read_text())[language]
    full=(root/f'_hexagon_III_words/{language}_expanded.tex').read_text();lo,hi=inventory['independent_opening_cuts'][number-1:number+1]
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
        scratch=root/f'_hexagon_III_words/III.{number}';rows=json.loads((scratch/'part_diagnostic.json').read_text());result=[]
        for language,row in rows.items():
            assert sha(root/row['PDF'])==row['PDF_SHA256']
            assert preservation(root,number,language)==row['printed_TeX_preservation']
            resolution=resolved[f'III.{number}'][language]
            assert resolution['PDF_SHA256']==row['PDF_SHA256']
            groups=resolution['groups'];expected=collections.Counter()
            for group in groups:
                assert group['reason'];expected.update(group['part_minus_source_tokens'])
            actual=collections.Counter(row['part_only']);actual.subtract(row['source_only'])
            assert clean(expected)==clean(actual),(number,language,clean(expected),clean(actual))
            assert not resolution.get('unexplained_residuals',[])
            inventory=json.loads((root/'_hexagon_III_words/source_inventory.json').read_text())[language]
            selection=root/f'out/hexagon/III.{number}/SOURCE_SELECTION.json'
            reference_selection=json.loads((scratch/f'reference/{language}/source_selection.json').read_text())
            reason={'status':'all actual word-counter residuals explained; no unexplained omission or duplication',
                'method':r'Case-sensitive Unicode NFC regex \w+ token counters, including mathematical letters and numbers. Explicit Latin typographic ligatures are expanded, soft hyphens removed, and Greek variant distinctions retained. Declared source running titles in the top52-point zone and numeric/Roman footers in the bottom52-point zone are excluded. For observed Rotate90 landscape pages, actual displayed dimensions identify the right52-point strip for a declared running title and the left52-point strip for a numeric footer centered within20points; every removed rotated region is recorded. Explicit line-end hyphens are joined only when their concatenated spelling occurs in the selected current source; literal letterspaced headings are rejoined. Every operation is recorded below. Raw residual counts are retained.',
                'differences_definition':'Sum of unmatched token occurrences in both directions after normalization (the L1 counter distance); balanced PDF extraction-order permutations do not change this count. Exact source-to-converted printed-TeX order is verified independently.',
                'PDF_SHA256':row['PDF_SHA256'],'body_PDF_pages':row['body_PDF_pages'],'reference_PDF_SHA256':row['reference_PDF_SHA256'],
                'source_selection':{'record':str(selection.relative_to(root)),'SHA256':sha(selection),
                    'entry':inventory['entry'],'entry_SHA256':inventory['entry_SHA256'],'common_SHA256':inventory['common_SHA256']},
                'printed_TeX_preservation':row['printed_TeX_preservation'],
                'reference_context':{'preamble_files':reference_selection['preamble_files'],
                    'prior_note_files':[{'file':v['file'],'SHA256':v['SHA256']} for v in reference_selection['nonprinting_context_files']],
                    'context_SHA256':sha(scratch/f'reference/{language}/nonprinting_context.tex'),
                    'reason':'The complete current common and pre-document note inputs are preserved. Only preceding nonprinting HistoricalNoteText definitions are inherited; the split interpolation group is closed after III.5 and opened with its exact active arraystretch1.45 before III.6.'},
                'TeX_normalization':'Only comments, whitespace, image path names, nonprinting bookmarks/targets/labels/SourceLeaf calls and selectlanguage commands are excluded. Every remaining ordered TeX token, including all math, tables, historical contents and footnotes, is identical.',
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
        path=root/f'out/hexagon/III.{number}/WORDS.tsv'
        with path.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=['language','words_in_part_pdf','words_in_source','differences','reason'],delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(result)
        with path.open() as f:
            read=list(csv.DictReader(f,delimiter='\t'));assert len(read)==3
            for row in read:assert not json.loads(row['reason'])['unexplained_residuals']
        print('Published',path.relative_to(root),sha(path),'maximum reason bytes',max(len(r['reason'].encode()) for r in result),flush=True)


def finish_coverage(root,resolutions):
    resolved=json.loads(resolutions.read_text())['whole_reference']
    bridge=json.loads((root/'_hexagon_III_coverage/whole_reference_diagnostic.json').read_text())
    inventory=json.loads((root/'_hexagon_III_words/source_inventory.json').read_text());result=[]
    for language,whole in bridge.items():
        assert sha(root/whole['whole_PDF'])==whole['whole_PDF_SHA256']
        wt=(root/f'_hexagon_III_coverage/{language}_whole_tokens.txt').read_text().splitlines()
        rt=(root/f'_hexagon_III_coverage/{language}_reference_tokens.txt').read_text().splitlines()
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
        for number in range(1,12):
            path=root/f'out/hexagon/III.{number}/WORDS.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
            row=next(x for x in rows if x['language']==language);reason=json.loads(row['reason']);assert not reason['unexplained_residuals']
            diag=json.loads((root/f'_hexagon_III_words/III.{number}/part_diagnostic.json').read_text())[language]
            assert reason['PDF_SHA256']==diag['PDF_SHA256']==sha(root/diag['PDF'])
            assert preservation(root,number,language)==diag['printed_TeX_preservation']
            source=json.loads((root/f'out/hexagon/III.{number}/SOURCE_SELECTION.json').read_text())['editions'][language]
            assert source['flat_body_sha256']==inventory[language]['flat_SHA256']
            if cuts is None:cuts=source['all_part_cuts']
            assert cuts==source['all_part_cuts'] and source['flat_interval']==cuts[number-1:number+1]
            tokens=(root/f'_hexagon_III_words/III.{number}/{language}_part_tokens.txt').read_text().splitlines()
            assert len(tokens)==int(row['words_in_part_pdf']);all_tokens+=tokens
            groups=reason['exact_counter_reconciliation']
            for group in groups:aggregate.update(group['part_minus_source_tokens'])
            compact_groups=[]
            for group in groups:
                if group['reason'] not in reason_catalog:reason_catalog.append(group['reason'])
                compact_groups.append([reason_catalog.index(group['reason']),group['part_minus_source_tokens']])
            parts.append({'part':f'III.{number}','PDF_SHA256':diag['PDF_SHA256'],'body_PDF_pages':diag['body_PDF_pages'],
                'source_interval':source['flat_interval'],'independent_reference_interval':diag['printed_TeX_preservation']['source_interval'],
                'equal_printed_TeX_SHA256':diag['printed_TeX_preservation']['equal_printed_TeX_SHA256'],
                'generated_body_SHA256':diag['printed_TeX_preservation']['generated_body_SHA256'],
                'WORDS_SHA256':sha(path),'body_words':len(tokens),'reference_words':int(row['words_in_source']),
                'reference_PDF_SHA256':diag['reference_PDF_SHA256'],'body_token_SHA256':reason['part_token_SHA256'],
                'raw_part_only':reason['raw_part_only'],'raw_reference_only':reason['raw_source_only'],
                'exact_residual_reasons':compact_groups})
            dividers.append({'part':f'III.{number}',**reason['generated_divider']})
        assert cuts[0]==0 and cuts[-1]==inventory[language]['flat_characters'] and len(cuts)==12 and cuts==sorted(cuts)
        assert cuts==inventory[language]['independent_opening_cuts']
        ac=collections.Counter(all_tokens);actual=ac.copy();actual.subtract(rc);assert clean(actual)==clean(aggregate)
        chain=aggregate.copy();chain.update(reference_minus_whole)
        net=ac.copy();net.subtract(wc);assert clean(chain)==clean(net)
        whole_only=dict(wc-ac);part_only=dict(ac-wc)
        reason={'status':'all eleven parts exhaust the complete current Volume III source exactly once; every residual count difference explained',
            'method':r'Case-sensitive Unicode NFC regex \w+ counters with explicit Latin-ligature, page-furniture, source-spelling/line-end-hyphen and letterspacing rules. Greek mathematical variants remain distinct. The same rules are used for the released whole PDF, independently built source-only references and final part body PDFs. Ordered printed-TeX equality establishes source preservation; this coverage record compares complete token counters.',
            'differences_definition':'Sum of unmatched token occurrences between the whole-volume and all-part counters (L1 distance). Counts are retained rather than made artificially equal.',
            'whole_PDF':whole['whole_PDF'],'whole_PDF_SHA256':whole['whole_PDF_SHA256'],
            'whole_token_SHA256':sha(root/f'_hexagon_III_coverage/{language}_whole_tokens.txt'),
            'all_part_token_SHA256':hashlib.sha256(('\n'.join(all_tokens)+'\n').encode()).hexdigest(),
            'current_source_entry':inventory[language]['entry'],'current_source_entry_SHA256':inventory[language]['entry_SHA256'],
            'common_SHA256':inventory[language]['common_SHA256'],'flat_source_SHA256':inventory[language]['flat_SHA256'],
            'source_file_count':inventory[language]['source_file_count'],'curled_beta_macro_count':inventory[language]['curled_beta_macro_count'],
            'partition_proof':'All current source inputs are independently expanded. The eleven adjacent half-open intervals start at0, end at the full expanded-source length, and have no gap or overlap; independently inferred cuts and builder cuts agree exactly. Every printed TeX token equals the converted bodies after only declared nonprinting navigation/language commands, image path names, comments and whitespace are excluded. Each complete work opening travels with its work, all inherited front matter remains in III.1, and all closing historical/editorial matter remains in III.11. III.4 begins with the entire Anzeigen opening/native206, as the supplied plan outline specifies. III.5 ends after interpolation Article20; III.6 begins with Article21. The common and pre-document note inputs are preserved; preceding HistoricalNoteText definitions add no printed text until called. The active interpolation group is closed after III.5 and opened before III.6 with its exact arraystretch1.45.',
            'work_boundaries':[{k:v for k,v in x.items() if k!='opening'} for x in inventory[language]['work_opening_evidence']],'parts':parts,'generated_dividers':dividers,
            'part_residual_reason_columns':['reason_index','part_minus_source_tokens'],'part_residual_reason_catalog':reason_catalog,
            'detailed_part_evidence':'Complete source locations, exact PDF word boxes and actual-view mappings are retained in each hashed WORDS record. The compact arrays here retain every exact part counter vector and its complete reason through the shared catalog.',
            'other_generated_matter':'Deposit title, numbered deposit Contents, About and References lie outside the three inherited language bodies in each part. Their new deposit text is excluded from whole-work coverage. The generated language divider text and word counts are listed explicitly above.',
            'whole_normalization':compact_normalization(whole['whole_normalization'],short=True),
            'reference_total_words':len(rt),'raw_whole_only_against_references':whole['whole_only'],'raw_reference_only_against_whole':whole['references_only'],
            'whole_to_reference_reconciliation':resolution['groups'],'concrete_bridge_findings':resolution.get('findings',[]),
            'raw_whole_only_against_all_parts':whole_only,'raw_all_parts_only_against_whole':part_only,
            'net_all_parts_minus_whole':len(all_tokens)-len(wt),
            'chain_check':'The sum of the eleven exact part-minus-reference counter balances plus the reference-minus-whole balance equals every all-parts-minus-whole token occurrence exactly.',
            'unexplained_residuals':[]}
        text=json.dumps(reason,ensure_ascii=False,separators=(',',':'));assert len(text)<131072 and len(text.encode())<131072,(language,len(text),len(text.encode()))
        result.append({'language':language,'words_whole_volume':len(wt),'words_all_parts':len(all_tokens),
            'differences':sum(whole_only.values())+sum(part_only.values()),'reason':text})
    path=root/'out/hexagon/COVERAGE_III.tsv'
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['language','words_whole_volume','words_all_parts','differences','reason'],delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(result)
    with path.open() as f:
        read=list(csv.DictReader(f,delimiter='\t'));assert len(read)==3
        for row in read:assert not json.loads(row['reason'])['unexplained_residuals']
    print('Published',path.relative_to(root),sha(path),'maximum reason bytes',max(len(r['reason'].encode()) for r in result),flush=True)


def record_events(root,numbers,include_coverage=False):
    who='GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker vi_english'
    events=[]
    for number in numbers:
        path=root/f'out/hexagon/III.{number}/WORDS.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
        assert len(rows)==3
        for row in rows:assert not json.loads(row['reason'])['unexplained_residuals']
        counts=', '.join(f"{row['language']} {row['words_in_part_pdf']}/{row['words_in_source']}" for row in rows)
        final=json.loads(rows[0]['reason'])['PDF_SHA256']
        outcome=f'Independent current-source selections and exact ordered printed-TeX preservation pass in all three languages. Final-body/source-reference word counts: {counts}. Every raw counter residual is concretely explained; none remains unexplained. Required WORDS.tsv SHA-256 {sha(path)}; final PDF SHA-256 {final}. Default csv field-limit readback passed.'
        events.append((f'III.{number}',outcome))
    if include_coverage:
        path=root/'out/hexagon/COVERAGE_III.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
        assert len(rows)==3
        for row in rows:assert not json.loads(row['reason'])['unexplained_residuals']
        counts=', '.join(f"{row['language']} {row['words_whole_volume']}/{row['words_all_parts']}" for row in rows)
        events.append(('III',f'All eleven source intervals exhaust the current whole volume exactly once, with exact printed-TeX preservation and generated dividers accounted separately. Whole/all-part word counts: {counts}. Every raw residual is reconciled through the source-reference bridge and the eleven WORDS records. COVERAGE_III.tsv SHA-256 {sha(path)}. Default csv field-limit readback passed.'))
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
    p.add_argument('--record-events',nargs='*',type=int);p.add_argument('--record-coverage',action='store_true')
    args=p.parse_args();root=args.root.resolve()
    if args.inventory:inventory(root)
    if args.prepare:prepare_references(root)
    if args.build is not None:build_references(root,args.build or range(1,12))
    if args.bridge:bridge_diagnostic(root)
    if args.diagnostic is not None:
        for n in args.diagnostic or range(1,12):part_diagnostic(root,n)
    if args.candidates is not None:
        for n in args.candidates or range(1,12):candidates(root,n)

    if args.finish is not None:
        assert args.resolutions;finish_parts(root,args.finish or range(1,12),args.resolutions)

    if args.finish_coverage:
        assert args.resolutions;finish_coverage(root,args.resolutions)

    if args.record_events is not None or args.record_coverage:record_events(root,args.record_events or [],args.record_coverage)
