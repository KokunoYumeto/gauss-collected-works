#!/usr/bin/env python3
"""Independent Volume-VIII selections, PDF word comparisons and whole coverage.

Source-only references are compiled from the current edition inputs, not from
converted bodies. Temporary references, tokens and actual-view inputs belong
in scratch. Published WORDS/COVERAGE records retain exact counter effects and
the concrete observations needed to explain them. No image-view credit is
created by this script; --finish consumes the reviewers' frozen observations.
"""
import argparse,importlib.util,collections,concurrent.futures,csv,datetime,difflib,fcntl,hashlib,json,os,re,subprocess,sys,unicodedata
import xml.etree.ElementTree as ET
import fitz
from pathlib import Path

BASES={'original':'original-language/volume-VIII','english':'translations/volume_VIII/english','german':'translations/volume_VIII/german'}
INPUT=re.compile(r'\\(?:input|include)\{([^}]+)\}')
LIGATURES=str.maketrans({'ﬀ':'ff','ﬁ':'fi','ﬂ':'fl','ﬃ':'ffi','ﬄ':'ffl','ﬅ':'st','ﬆ':'st'})
CUT_FILES=['01_eroeffnung_analysis/native072.tex','05_wahrscheinlichkeit','06_grundlagen/native207.tex','06_grundlagen/native227.tex','06_grundlagen/native262.tex','08_elementare_geometrie','10_krumme_flaechen','10_krumme_flaechen/native415.tex']

def normalized(text):return unicodedata.normalize('NFC',text).translate(LIGATURES).replace('\u00ad','')
import c4_hexagon_compare_words as w
w.normalized=normalized

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(text):return hashlib.sha256(text.encode()).hexdigest()
def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def source_path(root,language,relative):
    for branch in ['out/repo','repo']:
        p=root/branch/BASES[language]/relative
        if p.is_file():return p
    raise FileNotFoundError((language,relative))

def expand_driver(root,language,driver):
    entry=source_path(root,language,f'parts/{driver}/source.tex');base=entry.parent
    pre,body=entry.read_text().split(r'\begin{document}',1);body=body.rsplit(r'\end{document}',1)[0]
    pieces=[];spans=[];length=0
    def put(s):
        nonlocal length
        pieces.append(s);length+=len(s)
    def inline(text,trail=()):
        i=0
        for m in INPUT.finditer(text):
            put(text[i:m.start()]);relative=Path(m.group(1));relative=relative if relative.suffix else relative.with_suffix('.tex')
            path=source_path(root,language,Path('parts')/driver/relative)
            assert path not in trail,path
            data=path.read_text();assert r'\endinput' not in data,path
            marker='% source: '+relative.as_posix()+'\n';marker_start=length;put(marker);start=length
            inline(data[:-1] if data.endswith('\n') else data,trail+(path,));put('\n')
            spans.append({'file':str(path.relative_to(root)),'SHA256':sha(path),'relative':relative.as_posix(),'driver':driver,'marker_start':marker_start,'flat_start':start,'flat_end':length,'source_characters':len(data)})
            i=m.end()
        put(text[i:])
    inline(body)
    return base,entry,pre,''.join(pieces),spans

def inventory(root):
    folder=root/'_hexagon_VIII_words';folder.mkdir(exist_ok=True);result={}
    for language in BASES:
        catalog=source_path(root,language,'volume.json');volume=json.loads(catalog.read_text())
        drivers=[p['id'] for p in volume['parts']];assert len(drivers)==11
        alltext=[];records=[];files=[];offset=0
        for driver in drivers:
            base,entry,pre,body,spans=expand_driver(root,language,driver)
            d=folder/'drivers'/language/driver;d.mkdir(parents=True,exist_ok=True)
            (d/'expanded.tex').write_text(body);(d/'preamble.tex').write_text(pre)
            for span in spans:
                files.append({**span,'driver_start':span['flat_start'],'driver_end':span['flat_end'],'flat_start':span['flat_start']+offset,'flat_end':span['flat_end']+offset,'marker_start':span['marker_start']+offset})
            records.append({'driver':driver,'entry':str(entry.relative_to(root)),'entry_SHA256':sha(entry),'preamble_SHA256':digest(pre),'flat_SHA256':digest(body),'global_interval':[offset,offset+len(body)],'characters':len(body)})
            offset+=len(body);alltext.append(body)
        full=''.join(alltext);cuts=[0];evidence=[]
        for key in CUT_FILES:
            if '/' in key:
                driver,name=key.split('/');hits=[f for f in files if f['driver']==driver and f['relative']==name];assert len(hits)==1
                cut=hits[0]['marker_start'];locator=hits[0]['file']
            else:
                hit=next(x for x in records if x['driver']==key);cut=hit['global_interval'][0];locator=hit['entry']
            cuts.append(cut);evidence.append({'source':locator,'inferred_offset':cut,'opening':full[cut:cut+700]})
        cuts.append(len(full));assert cuts==sorted(set(cuts)) and len(cuts)==10
        (folder/f'{language}_expanded.tex').write_text(full)
        result[language]={'catalog':str(catalog.relative_to(root)),'catalog_SHA256':sha(catalog),'drivers':records,'files':files,'flat_SHA256':digest(full),'flat_characters':len(full),'source_file_count':len(files),'independent_opening_cuts':cuts,'work_opening_evidence':evidence,'curled_beta_macro_count':full.count(r'\varbeta')}
        print(language,'drivers',len(drivers),'files',len(files),'cuts',cuts,flush=True)
    dump(folder/'source_inventory.json',result)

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

def prepare_references(root):
    folder=root/'_hexagon_VIII_words';inventory=json.loads((folder/'source_inventory.json').read_text())
    for language,info in inventory.items():
        full=(folder/f'{language}_expanded.tex').read_text();assert digest(full)==info['flat_SHA256']
        cuts=info['independent_opening_cuts']
        for number in range(1,10):
            lo,hi=cuts[number-1:number+1];d=folder/f'VIII.{number}'/'reference'/language;d.mkdir(parents=True,exist_ok=True)
            components=[];bodies=[]
            for driver in info['drivers']:
                a,b=driver['global_interval'];start,end=max(lo,a),min(hi,b)
                if start>=end:continue
                identifier=driver['driver'];base=(root/driver['entry']).parent
                complete=(folder/'drivers'/language/identifier/'expanded.tex').read_text();pre=(folder/'drivers'/language/identifier/'preamble.tex').read_text()
                local_start,local_end=start-a,end-a;selected=complete[local_start:local_end]
                frames=scoped_declarations(complete[:local_start]);ending_frames=scoped_declarations(complete[:local_end])
                context='\n'.join((r'\begingroup'+'\n' if f['kind']=='explicit' else '')+'\n'.join(item[1] for item in sorted(f['items'].values())) for f in frames)+'\n'
                ending='\n'+r'\endgroup'+'\n' if len(ending_frames)>1 else '\n'
                assert len(ending_frames)<=2,(language,number,identifier,ending_frames)
                def asset(m):
                    p=source_path(root,language,Path('parts')/identifier/m.group(2))
                    return m.group(1)+'{'+str(p)+'}'
                absolute=re.sub(r'(\\includegraphics(?:\[[^]]*\])?)\{([^}]+)\}',asset,selected)
                prefix_files=[];prefix=expand_preamble(base,pre,prefix_files)
                prefix+='\n'+r'\AtBeginDocument{\pagestyle{empty}}'+'\n'
                cd=d/'components'/identifier;cd.mkdir(parents=True,exist_ok=True)
                (cd/'selected_body.tex').write_text(absolute);(cd/'nonprinting_context.tex').write_text(context)
                (cd/'reference.tex').write_text(prefix+r'\begin{document}'+'\n'+context+absolute+ending+r'\end{document}'+'\n')
                files=[{**f,'selected_start':max(start,f['flat_start'])-f['flat_start'],'selected_end':min(end,f['flat_end'])-f['flat_start']} for f in info['files'] if f['driver']==identifier and max(start,f['flat_start'])<min(end,f['flat_end'])]
                components.append({'driver':identifier,'entry':driver['entry'],'entry_SHA256':driver['entry_SHA256'],'driver_flat_SHA256':driver['flat_SHA256'],'driver_interval':[local_start,local_end],'global_interval':[start,end],'files':files,'preamble_files':prefix_files,'nonprinting_context':context,'live_scope_frames':frames,'nonprinting_ending':ending,'selected_body_SHA256':sha(cd/'selected_body.tex'),'reference_tex_SHA256':sha(cd/'reference.tex'),'directory':str(cd.relative_to(root))})
                bodies.append(absolute)
            (d/'selected_body.tex').write_text(''.join(bodies))
            rec={'part':f'VIII.{number}','language':language,'flat_SHA256':info['flat_SHA256'],'interval':[lo,hi],'all_cuts':cuts,'components':components,'selected_body_SHA256':sha(d/'selected_body.tex')}
            dump(d/'source_selection.json',rec)
        print('Prepared nine independent segmented references',language,flush=True)

def build_references(root,numbers):
    from c3_tex_env import ensure_xelatex
    env=ensure_xelatex();jobs=[]
    for n in numbers:
        for language in BASES:
            d=root/f'_hexagon_VIII_words/VIII.{n}/reference/{language}';rec=json.loads((d/'source_selection.json').read_text())
            for component in rec['components']:jobs.append((n,language,component))
    def build(job):
        n,l,component=job;d=root/component['directory'];stamp=d/'reference_build.json'
        if stamp.exists():
            old=json.loads(stamp.read_text())
            if old['tex_SHA256']==sha(d/'reference.tex') and old['PDF_SHA256']==sha(d/'reference.pdf'):return n,l,component['driver'],'reused identical input'
        for repeat in range(2):
            run=subprocess.run(['xelatex','-no-shell-escape','-interaction=nonstopmode','-halt-on-error','reference.tex'],cwd=d,env=env,capture_output=True,text=True)
            (d/f'build{repeat+1}.stdout').write_text(run.stdout+run.stderr)
            if run.returncode:raise RuntimeError(f'VIII.{n} {l} {component["driver"]}: '+(run.stdout+run.stderr)[-2300:])
            log=(d/'reference.log').read_text(errors='replace')
            if 'Rerun to get' not in log and 'Label(s) may have changed' not in log:break
        assert 'Missing character:' not in log and 'There were undefined references' not in log,(n,l,component['driver'])
        dump(stamp,{'tex_SHA256':sha(d/'reference.tex'),'PDF_SHA256':sha(d/'reference.pdf'),'engine':'XeLaTeX','missing_characters':0,'undefined_references':0})
        return n,l,component['driver'],'built'
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for future in concurrent.futures.as_completed([pool.submit(build,j) for j in jobs]):print(*future.result(),flush=True)
    for n in numbers:
        for l in BASES:
            d=root/f'_hexagon_VIII_words/VIII.{n}/reference/{l}';rec=json.loads((d/'source_selection.json').read_text());pdf=fitz.open();components=[]
            for c in rec['components']:
                cp=root/c['directory']/'reference.pdf';part=fitz.open(cp);begin=len(pdf)+1;pdf.insert_pdf(part)
                components.append({'driver':c['driver'],'PDF':str(cp.relative_to(root)),'PDF_SHA256':sha(cp),'pages':[begin,len(pdf)],'reference_tex_SHA256':c['reference_tex_SHA256']});part.close()
            output=d/'reference.pdf';oldstamp=d/'reference_build.json'
            if output.exists() and oldstamp.exists():
                prior=json.loads(oldstamp.read_text())
                if prior['PDF_SHA256']==sha(output) and [(c['PDF_SHA256'],c['pages'],c['reference_tex_SHA256']) for c in prior['components']]==[(c['PDF_SHA256'],c['pages'],c['reference_tex_SHA256']) for c in components]:
                    pdf.close();prior['components']=components;dump(oldstamp,prior);continue
            raw=d/'reference_unmapped.pdf';pdf.save(raw,garbage=4,deflate=True);pdf.close()
            mapper=None
            if l!='original':
                mp=source_path(root,l,'pdf_text_mapping.py');spec=importlib.util.spec_from_file_location('viii_source_mapper_'+l,mp);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
                if output.exists():output.unlink()
                module.main(raw,output);mapper={'file':str(mp.relative_to(root)),'SHA256':sha(mp),'purpose':'Unchanged edition text mapping, also applied by the current whole-volume assembler; no page graphic is changed.'}
            else:raw.replace(output)
            dump(d/'reference_build.json',{'PDF_SHA256':sha(output),'components':components,'edition_text_mapper':mapper,'method':'Each exact source interval was typeset independently under its own unchanged current driver preamble; component PDFs are concatenated without rewriting their text.'})

def running_titles(root,language):
    info=json.loads((root/'_hexagon_VIII_words/source_inventory.json').read_text())[language];values=[]
    for driver in info['drivers']:
        d=root/'_hexagon_VIII_words/drivers'/language/driver['driver'];text=(d/'preamble.tex').read_text()+(d/'expanded.tex').read_text()
        for m in re.finditer(r'\\fancyhead(?:\[[^]]*\])?\s*\{',text):
            value,_=argument(text,m.end()-1);value=re.sub(r'\\(?:small|footnotesize|scriptsize|nouppercase|textsc|textbf|itshape|bfseries)\b','',value).replace('{','').replace('}','')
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
            elif line['y'][0]>height-38 and abs(sum(line['x'])/2-display_width/2)<20 and re.fullmatch(r'(?:\d+|[ivxlcdm]+)',line['text']):
                line['reason']='numeric/Roman page footer';furniture.append(line)
            else:
                lines.append(line)
                if i in top:unknown_top.append(line)
    geometry.close()
    return lines,{'furniture':furniture,'unmatched_top_lines':unknown_top,
                  'nonword_XML_control_codes':{f'U+{ord(k):04X}':v for k,v in controls.items()}}

def viii_tokens(lines,body):
    """Generic source-local extraction policy; no inherited VI-specific guards."""
    headings=[];excluded=[]
    for match in re.finditer(r'\\textls(?:\[[^]]*\])?\{',body):
        heading,_=argument(body,match.end()-1)
        heading=heading.replace(r'\ ', ' ').replace(r'\"o','ö')
        heading=re.sub(r'\\(?:textsc|textit|emph|textbf)\{([^{}]*)\}',r'\1',heading)
        assert '\\' not in heading and '{' not in heading,heading
        heading=normalized(heading)
        words=w.WORD.findall(heading)
        if words and all(x.isdigit() for x in words):excluded.append(heading)
        else:headings.append(heading)
    tokens,joins,locations=w.tokens_from_lines(lines,w.source_lexicon(body),headings)
    return tokens,joins,locations,{'source_guard_operations':[],'excluded_numeric_textls_targets':excluded,'heading_policy':'Only literal current-source textls headings; all-numeric targets excluded to preserve table-cell boundaries. No Volume-VI-specific normalization is inherited.'}

def source_tokens(root,number,language):
    d=root/f'_hexagon_VIII_words/VIII.{number}/reference/{language}';body=(d/'selected_body.tex').read_text()
    lines,normalization=extract_lines(d/'reference.pdf',None,None,running_titles(root,language))
    tokens,joins,locations,guards=viii_tokens(lines,body)
    normalization.update(guards)
    normalization['hyphen_and_heading_operations']=joins
    (d/'source_tokens.txt').write_text('\n'.join(tokens)+'\n')
    (d/'source_locations.json').write_text(json.dumps([[v['page'],*v['y']] for v in locations],separators=(',',':'))+'\n')
    (d/'source_normalization.json').write_text(json.dumps(normalization,ensure_ascii=False,separators=(',',':'))+'\n')
    return tokens,locations,normalization

def bridge_diagnostic(root,languages=None):
    folder=root/'_hexagon_VIII_coverage';folder.mkdir(exist_ok=True)
    prior=folder/'whole_reference_diagnostic.json'
    rows=json.loads(prior.read_text()) if languages and prior.exists() else {}
    for language in languages or BASES:
        full=(root/f'_hexagon_VIII_words/{language}_expanded.tex').read_text();whole=root/f'out/builds/VIII/{language}/VIII_{language}.pdf'
        titles=running_titles(root,language)
        whole_geometry=fitz.open(whole)
        catalog=json.loads(source_path(root,language,'volume.json').read_text())
        appendices=catalog.get('editorial_appendices',[])
        appendix_pages=[];appendix_records=[]
        for appendix in appendices:
            hits=[page for level,title,page in whole_geometry.get_toc() if level==1 and title==appendix['title']]
            assert len(hits)==1,(language,appendix,hits)
            first=hits[0];last=len(whole_geometry)
            appendix_pages.extend(range(first,last+1))
            directory=source_path(root,language,Path(appendix['directory'])/appendix['main']).parent
            alines,anorm=extract_lines(whole,first,last,[])
            atokens=[token for line in alines for token in w.WORD.findall(normalized(line['text']))]
            appendix_records.append({'title':appendix['title'],'PDF_pages':[first,last],'words':len(atokens),
              'token_SHA256':digest('\n'.join(atokens)+'\n'),
              'method':r'Case-sensitive Unicode NFC regex \w+ tokens from the separately generated appendix; Latin ligatures expanded and numeric centered page footers excluded. No body-source or scan-reading credit.',
              'source_files':[{'file':str(p.relative_to(root)),'SHA256':sha(p)} for p in sorted(directory.glob('*.tex'))],
              'furniture':anorm['furniture']})
        historical_last=min(appendix_pages)-1 if appendix_pages else len(whole_geometry)
        assert not appendix_pages or sorted(set(appendix_pages))==list(range(historical_last+1,len(whole_geometry)+1))
        whole_geometry.close()
        lines,normalization=extract_lines(whole,1,historical_last,titles)
        wt,wjoins,wloc,guards=viii_tokens(lines,full)
        normalization.update(guards)
        normalization['hyphen_and_heading_operations']=wjoins
        rt=[];rl=[];refs=[]
        for n in range(1,10):
            tokens,locations,rnorm=source_tokens(root,n,language);begin=len(rt);rt+=tokens
            rl += [[n,v['page'],*v['y']] for v in locations]
            d=root/f'_hexagon_VIII_words/VIII.{n}/reference/{language}'
            refs.append({'part':f'VIII.{n}','PDF':str((d/'reference.pdf').relative_to(root)),'PDF_SHA256':sha(d/'reference.pdf'),
              'selected_body_SHA256':sha(d/'selected_body.tex'),'words':len(tokens),'concat_span':[begin,len(rt)],
              'normalization_file':str((d/'source_normalization.json').relative_to(root))})
        wc,rc=collections.Counter(wt),collections.Counter(rt)
        rows[language]={'whole_PDF':str(whole.relative_to(root)),'whole_PDF_SHA256':sha(whole),'whole_words':len(wt),
          'reference_words':len(rt),'whole_only':dict(wc-rc),'references_only':dict(rc-wc),'references':refs,
          'declared_running_title_words':[list(t) for t in titles],'whole_normalization':normalization,
          'historical_body_PDF_pages':[1,historical_last],'separately_generated_appendices':appendix_records}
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
    d=root/f'_hexagon_VIII_words/VIII.{number}/reference/{language}'
    independent=json.loads((d/'source_selection.json').read_text())
    info=json.loads((root/'_hexagon_VIII_words/source_inventory.json').read_text())[language]
    part=root/f'out/hexagon/VIII.{number}';selection=json.loads((part/'SOURCE_SELECTION.json').read_text())['editions'][language]
    assert independent['flat_SHA256']==selection['flat_body_sha256']==info['flat_SHA256']
    assert independent['all_cuts']==selection['all_part_cuts']==info['independent_opening_cuts']
    assert independent['interval']==selection['flat_interval']==independent['all_cuts'][number-1:number+1]
    assert len(independent['components'])==len(selection['components'])
    proofs=[];source_contents=[];generated_contents=[]
    for component,converted in zip(independent['components'],selection['components']):
        driver=component['driver'];assert driver==converted['component']
        assert component['entry']==converted['main'] and component['entry_SHA256']==converted['main_sha256']==sha(root/component['entry'])
        assert component['driver_flat_SHA256']==converted['flat_body_sha256']
        assert component['driver_interval']==converted['flat_interval'] and component['global_interval']==converted['global_flat_interval']
        original=(root/'_hexagon_VIII_words/drivers'/language/driver/'expanded.tex').read_text()
        lo,hi=component['driver_interval'];assert digest(original[lo:hi])==converted['selected_body_sha256']
        assert component['nonprinting_context'].strip()==converted['inherited_nonprinting_context'].strip()
        assert component['nonprinting_ending'].strip()==converted['boundary_suffix'].strip()
        source_files=sorted((f['file'],f['SHA256'],f['driver_start'],f['driver_end'],f['selected_start'],f['selected_end']) for f in component['files'])
        converted_files=sorted((f['path'],f['sha256'],f['flat_start'],f['flat_end'],f['selected_start'],f['selected_end']) for f in converted['files'])
        assert source_files==converted_files,(number,language,driver,'source map')
        for f in component['files']:assert sha(root/f['file'])==f['SHA256']
        cd=root/component['directory'];body=(cd/'selected_body.tex').read_text();generated=part/'upload'/converted['generated_body']
        assert sha(generated)==converted['generated_sha256']
        source_engine=canonical_engine_syntax(body);generated_text=generated.read_text()
        payload_pattern=re.compile(r'\\pdfliteral( page)?\{([^{}]*)\}')
        source_payloads=payload_pattern.findall(source_engine);generated_payloads=payload_pattern.findall(generated_text)
        assert source_payloads==generated_payloads,(number,language,driver,'vector payload')
        # The supplied fit_boxes adds an outer max-width box without changing its body.
        for opening,count in converted.get('fitted_boxes',{}).items():
            assert generated_text.count(r'\begin{adjustbox}{max width=\linewidth}'+opening)==count
        generated_text=generated_text.replace(r'\begin{adjustbox}{max width=\linewidth}','').replace(r'\end{adjustbox}','')
        sc=printed_content(body);gc=printed_content(generated_text)
        if sc!=gc:
            index=next((i for i,(a,b) in enumerate(zip(sc,gc)) if a!=b),min(len(sc),len(gc)))
            raise AssertionError((number,language,driver,index,sc[max(0,index-120):index+300],gc[max(0,index-120):index+300]))
        source_contents.append(sc);generated_contents.append(gc)
        proofs.append({'driver':driver,'source_entry':component['entry'],'source_entry_SHA256':component['entry_SHA256'],'driver_interval':[lo,hi],'global_interval':component['global_interval'],'selected_body_SHA256':sha(cd/'selected_body.tex'),'generated_body':converted['generated_body'],'generated_body_SHA256':sha(generated),'equal_printed_TeX_SHA256':digest(sc),'equal_printed_TeX_characters':len(sc),'exact_vector_payloads':len(source_payloads),'vector_payload_SHA256':digest(json.dumps(source_payloads,ensure_ascii=False,separators=(',',':'))),'fitted_boxes':converted.get('fitted_boxes',{})})
    all_source=''.join(source_contents);all_generated=''.join(generated_contents);assert all_source==all_generated
    return {'source_interval':independent['interval'],'builder_interval':selection['flat_interval'],'flat_source_SHA256':independent['flat_SHA256'],'selected_body_SHA256':sha(d/'selected_body.tex'),'generated_body_SHA256':selection['generated_sha256'],'equal_printed_TeX_SHA256':digest(all_source),'equal_printed_TeX_characters':len(all_source),'source_files':sum(len(c['files']) for c in independent['components']),'components':proofs,'source_selection_SHA256':sha(d/'source_selection.json'),'engine_equivalence':'Only exact XeTeX/PDFTeX vector literal syntax, nonprinting navigation prefixes and the recorded outer max-width boxes are canonicalized. Every literal vector payload, mathematical symbol, source word and footnote remains in the ordered comparison.'}

def part_diagnostic(root,number):
    part=root/f'out/hexagon/VIII.{number}';build=json.loads((part/'BUILD.json').read_text());pdf=part/f'VIII.{number}.pdf'
    assert sha(pdf)==build['PDF_sha256']
    scratch=root/f'_hexagon_VIII_words/VIII.{number}';rows={}
    for language in BASES:
        proof=preservation(root,number,language)
        d=scratch/'reference'/language;body=(d/'selected_body.tex').read_text()
        st=(d/'source_tokens.txt').read_text().splitlines();sl=json.loads((d/'source_locations.json').read_text())
        source_norm=json.loads((d/'source_normalization.json').read_text())
        first,last=build['body_PDF_pages'][language]
        titles=running_titles(root,language)
        lines,normalization=extract_lines(pdf,first,last,titles)
        pt,joins,pl,guards=viii_tokens(lines,body)
        normalization.update(guards)
        normalization['hyphen_and_heading_operations']=joins
        pc,sc=collections.Counter(pt),collections.Counter(st)
        row={'part':f'VIII.{number}','language':language,'PDF':str(pdf.relative_to(root)),'PDF_SHA256':sha(pdf),
            'body_PDF_pages':[first,last],'language_PDF_pages':build['language_PDF_pages'][language],
            'reference_PDF':str((d/'reference.pdf').relative_to(root)),'reference_PDF_SHA256':sha(d/'reference.pdf'),
            'words_in_part_pdf':len(pt),'words_in_source':len(st),'part_only':dict(pc-sc),'source_only':dict(sc-pc),
            'printed_TeX_preservation':proof,'part_normalization':normalization,'source_normalization':source_norm}
        (scratch/f'{language}_part_tokens.txt').write_text('\n'.join(pt)+'\n')
        (scratch/f'{language}_part_locations.json').write_text(json.dumps([[v['page'],*v['y']] for v in pl],separators=(',',':'))+'\n')
        rows[language]=row
        print(f'VIII.{number}',language,len(pt),len(st),'extra types',len(pc-sc),'missing types',len(sc-pc),flush=True)
    (scratch/'part_diagnostic.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')

def candidates(root,number):
    scratch=root/f'_hexagon_VIII_words/VIII.{number}';rows={}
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
    if first==body:return {'pages':[],'reason':'Part VIII.1 keeps all inherited historical and current edition title/source matter inside the compared body; there is no new language divider.'}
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
    inventory=json.loads((root/'_hexagon_VIII_words/source_inventory.json').read_text())[language]
    lo,hi=inventory['independent_opening_cuts'][number-1:number+1];examples={};seen=set()
    # Each cut is at a complete native-file boundary. Read the actual files for
    # exact line numbers: expanded parent text can contain nested figure inputs.
    for file in inventory['files']:
        if max(lo,file['flat_start'])>=min(hi,file['flat_end']) or file['file'] in seen:continue
        assert lo<=file['flat_start'] and file['flat_end']<=hi,(number,language,file['file'])
        seen.add(file['file']);body=(root/file['file']).read_text()
        for m in re.finditer(r'\\(?:tfrac|dfrac|frac)(?![A-Za-z])',body):
            numerator,p=tex_atom(body,m.end());denominator,end=tex_atom(body,p)
            if len(numerator)!=1 or len(denominator)!=1 or not (numerator+denominator).isdigit():continue
            token=numerator+denominator
            row={'source':file['file'],'source_SHA256':file['SHA256'],'line':body[:m.start()].count('\n')+1,'TeX':body[m.start():end]}
            if row not in examples.setdefault(token,[]):examples[token].append(row)
    return examples

def compact_view(case):
    return {'id':case['id'],'actual_view_image_SHA256':case['actual_view_image_SHA256'],
            'reading':case['reading'],'view_scope':case['view_scope'],'regions':case['regions'],
            'source_formula_locators':[{k:v for k,v in x.items() if k!='context'} for x in case['source_formula_locators']]}


def clean(counter):return {k:v for k,v in counter.items() if v}

def glyph_census(root):
    """Record exact final extension-font word aliases without image-read credit."""
    result={}
    for number in range(1,10):
        part=root/f'out/hexagon/VIII.{number}';build=json.loads((part/'BUILD.json').read_text())
        pdf=part/f'VIII.{number}.pdf';identity=sha(pdf);assert identity==build['PDF_sha256']
        document=fitz.open(pdf);entry={'PDF_SHA256':identity,'editions':{}}
        for language,(lo,hi) in build['body_PDF_pages'].items():
            counts=collections.Counter();locations=[]
            for index in range(lo-1,hi):
                for block in document[index].get_text('dict')['blocks']:
                    for line in block.get('lines',[]):
                        for span in line['spans']:
                            if re.search(r'(?:MathExtension|CMEX)',span['font']):
                                words=re.findall(r'\w+',span['text']);counts.update(words)
                                if words:locations.append({'PDF_page':index+1,'bbox':list(span['bbox']),'text':span['text'],'font':span['font']})
            entry['editions'][language]={'word_alias_counts':dict(counts),'locations':locations}
        document.close();result[f'VIII.{number}']=entry
    dump(root/'_hexagon_VIII_words/glyph_census.json',result)
    print('Recorded exact extension-font alias locations for nine current PDFs; no automatic view credit.',flush=True)

def finish_parts(root,numbers,resolutions):
    resolved=json.loads(resolutions.read_text())
    for number in numbers:
        scratch=root/f'_hexagon_VIII_words/VIII.{number}';rows=json.loads((scratch/'part_diagnostic.json').read_text());result=[]
        part_dir=root/f'out/hexagon/VIII.{number}';build=json.loads((part_dir/'BUILD.json').read_text())
        first_language=min(v[0] for v in build['language_PDF_pages'].values())
        references_first=build['navigation_starts']['deposit-references']
        paratext=[]
        for label,first,last in [('title_contents_about',1,first_language-1),('references',references_first,build['pages'])]:
            plines,pnorm=extract_lines(part_dir/f'VIII.{number}.pdf',first,last,[])
            ptokens=[t for line in plines for t in w.WORD.findall(normalized(line['text']))]
            paratext.append({'kind':label,'PDF_pages':[first,last],'words':len(ptokens),'token_SHA256':digest('\n'.join(ptokens)+'\n'),
                'method':r'Case-sensitive Unicode NFC regex \w+ token count, with Latin ligatures expanded and numeric centered page footers excluded; generated paratext is counted separately from selected source bodies.',
                'source_files':[{'file':str(p.relative_to(root)),'SHA256':sha(p)} for p in sorted((part_dir/'upload').glob('*_about.tex' if label=='title_contents_about' else '*_references.tex'))]})
        for language,row in rows.items():
            assert sha(root/row['PDF'])==row['PDF_SHA256']
            assert preservation(root,number,language)==row['printed_TeX_preservation']
            resolution=resolved[f'VIII.{number}'][language]
            assert resolution['PDF_SHA256']==row['PDF_SHA256']
            groups=resolution['groups'];expected=collections.Counter()
            for group in groups:
                assert group['reason'];expected.update(group['part_minus_source_tokens'])
            actual=collections.Counter(row['part_only']);actual.subtract(row['source_only'])
            assert clean(expected)==clean(actual),(number,language,clean(expected),clean(actual))
            assert not resolution.get('unexplained_residuals',[])
            assert resolution.get('findings') and not resolution.get('review_pending',False),(number,language,'actual representative review is still pending')
            inventory=json.loads((root/'_hexagon_VIII_words/source_inventory.json').read_text())[language]
            selection=root/f'out/hexagon/VIII.{number}/SOURCE_SELECTION.json'
            reference_selection=json.loads((scratch/f'reference/{language}/source_selection.json').read_text())
            reason={'status':'all actual word-counter residuals explained; no unexplained omission or duplication',
                'method':r'Case-sensitive Unicode NFC regex \w+ token counters, including mathematical letters and numbers. Explicit Latin typographic ligatures are expanded, soft hyphens removed, and Greek variant distinctions retained. Declared source running titles in the top52-point zone and numeric/Roman centered footers in the bottom38-point zone (the current 0.6-inch source body margin extends into the older52-point zone) are excluded. For observed Rotate90 landscape pages, actual displayed dimensions identify the right52-point strip for a declared running title and the left52-point strip for a numeric footer centered within20points; every removed rotated region is recorded. Explicit line-end hyphens are joined only when their concatenated spelling occurs in the selected current source; literal letterspaced headings are rejoined. Every operation is recorded below. Raw residual counts are retained.',
                'differences_definition':'Sum of unmatched token occurrences in both directions after normalization (the L1 counter distance); balanced PDF extraction-order permutations do not change this count. Exact source-to-converted printed-TeX order is verified independently.',
                'PDF_SHA256':row['PDF_SHA256'],'body_PDF_pages':row['body_PDF_pages'],'reference_PDF_SHA256':row['reference_PDF_SHA256'],
                'source_selection':{'record':str(selection.relative_to(root)),'SHA256':sha(selection),
                    'drivers':[{k:v for k,v in d.items() if k in ['driver','entry','entry_SHA256','preamble_SHA256']} for d in inventory['drivers']]},
                'printed_TeX_preservation':row['printed_TeX_preservation'],
                'reference_context':{'components':[{k:v for k,v in c.items() if k in ['driver','entry','entry_SHA256','preamble_files','live_scope_frames','nonprinting_ending','reference_tex_SHA256']} for c in reference_selection['components']],
                    'independent_selection_catalog':'out/hexagon/VIII_evidence/independent_source_selections.json',
                    'reason':'Each selected driver segment retains the complete current preamble and actual live nonprinting context. All five internal cuts occur at closed scopes. Components are compiled separately under XeLaTeX and concatenated without rewriting text; the current translated edition CMEX text mapper is retained unchanged.'},
                'TeX_normalization':'Only declared outer max-width boxes, comments, whitespace, image path names and nonprinting navigation/language commands are excluded. The declared exact PDF-engine vector/ActualText and letterspacing equivalents are canonicalized, with every literal payload separately asserted identical; native reference targets acquire edition prefixes only. Every remaining ordered TeX token is identical, including all math, tables, historical contents and footnotes.',
                'generated_divider':divider(root,row),
                'separately_generated_part_paratext':paratext,
                'part_token_SHA256':sha(scratch/f'{language}_part_tokens.txt'),'source_token_SHA256':sha(scratch/f'reference/{language}/source_tokens.txt'),
                'part_normalization':compact_normalization(row['part_normalization'],short=True),
                'source_normalization':compact_normalization(row['source_normalization'],short=True),
                'raw_part_only':row['part_only'],'raw_source_only':row['source_only'],
                'net_part_minus_source':row['words_in_part_pdf']-row['words_in_source'],
                'exact_counter_reconciliation':groups,'concrete_findings':resolution.get('findings',[]),'unexplained_residuals':[]}
            text=json.dumps(reason,ensure_ascii=False,separators=(',',':'));assert len(text)<131072 and len(text.encode())<131072,(number,language,len(text.encode()))
            result.append({'language':language,'words_in_part_pdf':row['words_in_part_pdf'],'words_in_source':row['words_in_source'],
                'differences':sum(row['part_only'].values())+sum(row['source_only'].values()),'reason':text})
        path=root/f'out/hexagon/VIII.{number}/WORDS.tsv'
        with path.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=['language','words_in_part_pdf','words_in_source','differences','reason'],delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(result)
        with path.open() as f:
            read=list(csv.DictReader(f,delimiter='\t'));assert len(read)==3
            for row in read:assert not json.loads(row['reason'])['unexplained_residuals']
        print('Published',path.relative_to(root),sha(path),'maximum reason bytes',max(len(r['reason'].encode()) for r in result),flush=True)


def finish_coverage(root,resolutions):
    resolved=json.loads(resolutions.read_text())['whole_reference']
    bridge=json.loads((root/'_hexagon_VIII_coverage/whole_reference_diagnostic.json').read_text())
    inventory=json.loads((root/'_hexagon_VIII_words/source_inventory.json').read_text());result=[]
    normalization_path=root/'out/hexagon/VIII_evidence/whole_pdf_word_normalization.json'
    normalization_record={language:{'PDF':whole['whole_PDF'],'PDF_SHA256':whole['whole_PDF_SHA256'],
        'whole_token_SHA256':sha(root/f'_hexagon_VIII_coverage/{language}_whole_tokens.txt'),
        'complete_normalization':compact_normalization(whole['whole_normalization'],short=True,reconstruct_spelling=True)} for language,whole in bridge.items()}
    normalization_path.write_text(json.dumps(normalization_record,ensure_ascii=False,separators=(',',':'))+'\n')
    for language,whole in bridge.items():
        assert sha(root/whole['whole_PDF'])==whole['whole_PDF_SHA256']
        wt=(root/f'_hexagon_VIII_coverage/{language}_whole_tokens.txt').read_text().splitlines()
        rt=(root/f'_hexagon_VIII_coverage/{language}_reference_tokens.txt').read_text().splitlines()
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
        for number in range(1,10):
            path=root/f'out/hexagon/VIII.{number}/WORDS.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
            row=next(x for x in rows if x['language']==language);reason=json.loads(row['reason']);assert not reason['unexplained_residuals']
            diag=json.loads((root/f'_hexagon_VIII_words/VIII.{number}/part_diagnostic.json').read_text())[language]
            assert reason['PDF_SHA256']==diag['PDF_SHA256']==sha(root/diag['PDF'])
            assert preservation(root,number,language)==diag['printed_TeX_preservation']
            source=json.loads((root/f'out/hexagon/VIII.{number}/SOURCE_SELECTION.json').read_text())['editions'][language]
            assert source['flat_body_sha256']==inventory[language]['flat_SHA256']
            if cuts is None:cuts=source['all_part_cuts']
            assert cuts==source['all_part_cuts'] and source['flat_interval']==cuts[number-1:number+1]
            tokens=(root/f'_hexagon_VIII_words/VIII.{number}/{language}_part_tokens.txt').read_text().splitlines()
            assert len(tokens)==int(row['words_in_part_pdf']);all_tokens+=tokens
            groups=reason['exact_counter_reconciliation']
            for group in groups:aggregate.update(group['part_minus_source_tokens'])
            compact_groups=[]
            for group in groups:
                if group['reason'] not in reason_catalog:reason_catalog.append(group['reason'])
                compact_groups.append([reason_catalog.index(group['reason']),group['part_minus_source_tokens']])
            parts.append({'part':f'VIII.{number}','PDF_SHA256':diag['PDF_SHA256'],'body_PDF_pages':diag['body_PDF_pages'],
                'source_interval':source['flat_interval'],'independent_reference_interval':diag['printed_TeX_preservation']['source_interval'],
                'equal_printed_TeX_SHA256':diag['printed_TeX_preservation']['equal_printed_TeX_SHA256'],
                'generated_body_SHA256':diag['printed_TeX_preservation']['generated_body_SHA256'],
                'WORDS_SHA256':sha(path),'body_words':len(tokens),'reference_words':int(row['words_in_source']),
                'reference_PDF_SHA256':diag['reference_PDF_SHA256'],'body_token_SHA256':reason['part_token_SHA256'],
                'raw_part_only':reason['raw_part_only'],'raw_reference_only':reason['raw_source_only'],
                'exact_residual_reasons':compact_groups})
            dividers.append({'part':f'VIII.{number}',**reason['generated_divider']})
        assert cuts[0]==0 and cuts[-1]==inventory[language]['flat_characters'] and len(cuts)==10 and cuts==sorted(cuts)
        assert cuts==inventory[language]['independent_opening_cuts']
        ac=collections.Counter(all_tokens);actual=ac.copy();actual.subtract(rc);assert clean(actual)==clean(aggregate)
        chain=aggregate.copy();chain.update(reference_minus_whole)
        net=ac.copy();net.subtract(wc);assert clean(chain)==clean(net)
        whole_only=dict(wc-ac);part_only=dict(ac-wc)
        reason={'status':'all nine parts exhaust the complete current Volume VIII source exactly once; every residual count difference explained',
            'method':r'Case-sensitive Unicode NFC regex \w+ counters with explicit Latin-ligature, page-furniture, source-spelling/line-end-hyphen and letterspacing rules. Greek mathematical variants remain distinct. The same rules are used for the released whole PDF, independently built source-only references and final part body PDFs. Ordered printed-TeX equality establishes source preservation; this coverage record compares complete token counters.',
            'differences_definition':'Sum of unmatched token occurrences between the whole-volume and all-part counters (L1 distance). Counts are retained rather than made artificially equal.',
            'whole_PDF':whole['whole_PDF'],'whole_PDF_SHA256':whole['whole_PDF_SHA256'],
            'historical_body_PDF_pages':whole.get('historical_body_PDF_pages'),
            'separately_generated_whole_appendices':whole.get('separately_generated_appendices',[]),
            'whole_token_SHA256':sha(root/f'_hexagon_VIII_coverage/{language}_whole_tokens.txt'),
            'all_part_token_SHA256':hashlib.sha256(('\n'.join(all_tokens)+'\n').encode()).hexdigest(),
            'current_source_drivers':inventory[language]['drivers'],'flat_source_SHA256':inventory[language]['flat_SHA256'],
            'source_file_count':inventory[language]['source_file_count'],'curled_beta_macro_count':inventory[language]['curled_beta_macro_count'],
            'partition_proof':'All current source inputs are independently expanded. Nine adjacent half-open intervals start at0, end at the full expanded-source length, and have no gap or overlap; independently inferred cuts and builder cuts agree exactly. Every printed TeX token equals the converted bodies after only declared nonprinting navigation/language commands, image path names, comments and whitespace are excluded, with any exact PDF-engine vector/ActualText syntax equivalence recorded separately. Each complete work opening and translated source notice travels with its work; inherited front matter remains in VIII.1, and complete closing historical/editorial matter remains in VIII.9. Each of the eleven current drivers is compiled under its own preamble; the five internal cuts are at closed scopes. Generated language headings and component wrappers lie outside exact selected bodies.',
            'work_boundaries':[{k:v for k,v in x.items() if k!='opening'} for x in inventory[language]['work_opening_evidence']],'parts':parts,'generated_dividers':dividers,
            'part_residual_reason_columns':['reason_index','part_minus_source_tokens'],'part_residual_reason_catalog':reason_catalog,
            'detailed_part_evidence':'Complete source locations, exact PDF word boxes and actual-view mappings are retained in each hashed WORDS record. The compact arrays here retain every exact part counter vector and its complete reason through the shared catalog.',
            'other_generated_matter':'Deposit title, numbered deposit Contents, About and References lie outside the three inherited language bodies in each part. Their new deposit text is excluded from historical-body coverage and is separately counted in each WORDS record. Whole-edition generated References are likewise outside the eleven historical drivers and are separately counted above. The generated language divider text and word counts are listed explicitly above.',
            'whole_normalization':{'record':str(normalization_path.relative_to(root)),'SHA256':sha(normalization_path),'language':language,
                'scope':'Every exact recorded page-furniture exclusion, line-end join, letterspaced heading operation and source-local guard is retained under this language key. This external complete operation list keeps the required TSV cell below the standard CSV field limit; no operation is omitted.',
                'hyphen_and_heading_operations':len(whole['whole_normalization']['hyphen_and_heading_operations']),
                'source_local_guards':whole['whole_normalization'].get('source_guard_operations',[]),
                'heading_policy':whole['whole_normalization'].get('heading_policy','')},
            'reference_total_words':len(rt),'raw_whole_only_against_references':whole['whole_only'],'raw_reference_only_against_whole':whole['references_only'],
            'whole_to_reference_reconciliation':resolution['groups'],'concrete_bridge_findings':resolution.get('findings',[]),
            'raw_whole_only_against_all_parts':whole_only,'raw_all_parts_only_against_whole':part_only,
            'net_all_parts_minus_whole':len(all_tokens)-len(wt),
            'chain_check':'The sum of the nine exact part-minus-reference counter balances plus the reference-minus-whole balance equals every all-parts-minus-whole token occurrence exactly.',
            'unexplained_residuals':[]}
        text=json.dumps(reason,ensure_ascii=False,separators=(',',':'));assert len(text)<131072 and len(text.encode())<131072,(language,len(text),len(text.encode()))
        result.append({'language':language,'words_whole_volume':len(wt),'words_all_parts':len(all_tokens),
            'differences':sum(whole_only.values())+sum(part_only.values()),'reason':text})
    path=root/'out/hexagon/COVERAGE_VIII.tsv'
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['language','words_whole_volume','words_all_parts','differences','reason'],delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(result)
    with path.open() as f:
        read=list(csv.DictReader(f,delimiter='\t'));assert len(read)==3
        for row in read:assert not json.loads(row['reason'])['unexplained_residuals']
    print('Published',path.relative_to(root),sha(path),'maximum reason bytes',max(len(r['reason'].encode()) for r in result),flush=True)


def retain_selections(root):
    info=json.loads((root/'_hexagon_VIII_words/source_inventory.json').read_text())
    result={'purpose':'Independent current-source selections for all nine Volume VIII parts. The eleven source drivers retain their own preambles. Source-only component PDFs are independently compiled before concatenation. No converted body is used as reference and no actual image-reading credit is created.','source_inventory':info,'parts':{},'method_script':'out/scripts/c4_hexagon_VIII_words.py'}
    for n in range(1,10):
        parts={}
        for l in BASES:
            d=root/f'_hexagon_VIII_words/VIII.{n}/reference/{l}';rec=json.loads((d/'source_selection.json').read_text());build=json.loads((d/'reference_build.json').read_text())
            assert build['PDF_SHA256']==sha(d/'reference.pdf')
            builder=json.loads((root/f'out/hexagon/VIII.{n}/SOURCE_SELECTION.json').read_text())['editions'][l]
            assert rec['all_cuts']==builder['all_part_cuts'] and rec['interval']==builder['flat_interval'] and rec['flat_SHA256']==builder['flat_body_sha256']
            components=[]
            for c,b in zip(rec['components'],builder['components']):
                assert c['driver']==b['component'] and c['driver_interval']==b['flat_interval'] and c['entry_SHA256']==b['main_sha256']
                cd=root/c['directory'];stamp=json.loads((cd/'reference_build.json').read_text());assert stamp['tex_SHA256']==c['reference_tex_SHA256']==sha(cd/'reference.tex')
                components.append({k:v for k,v in c.items() if k not in ['files','nonprinting_context']})
                components[-1].update({'source_file_uses':len(c['files']),'nonprinting_context_SHA256':digest(c['nonprinting_context']),'reference_PDF_SHA256':stamp['PDF_SHA256'],'source_record_file_indices':[next(i for i,f in enumerate(info[l]['files']) if f['file']==x['file'] and f['flat_start']==x['flat_start']) for x in c['files']]})
            parts[l]={'interval':rec['interval'],'selected_body_SHA256':rec['selected_body_SHA256'],'source_selection_record_SHA256':sha(d/'source_selection.json'),'reference_PDF_SHA256':build['PDF_SHA256'],'reference_build':build,'components':components}
        result['parts'][f'VIII.{n}']=parts
    path=root/'out/hexagon/VIII_evidence/independent_source_selections.json';dump(path,result)
    print('Retained independent source selections',sha(path),flush=True)

def record_events(root,numbers,include_coverage=False):
    who='GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker vi_german'
    events=[]
    for number in numbers:
        path=root/f'out/hexagon/VIII.{number}/WORDS.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
        assert len(rows)==3
        for row in rows:assert not json.loads(row['reason'])['unexplained_residuals']
        counts=', '.join(f"{row['language']} {row['words_in_part_pdf']}/{row['words_in_source']}" for row in rows)
        final=json.loads(rows[0]['reason'])['PDF_SHA256']
        outcome=f'Independent current-source selections and exact ordered printed-TeX preservation pass in all three languages. Final-body/source-reference word counts: {counts}. Every raw counter residual is concretely explained; none remains unexplained. Required WORDS.tsv SHA-256 {sha(path)}; final PDF SHA-256 {final}. Default csv field-limit readback passed.'
        events.append((f'VIII.{number}',outcome))
    if include_coverage:
        path=root/'out/hexagon/COVERAGE_VIII.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
        assert len(rows)==3
        for row in rows:assert not json.loads(row['reason'])['unexplained_residuals']
        counts=', '.join(f"{row['language']} {row['words_whole_volume']}/{row['words_all_parts']}" for row in rows)
        events.append(('VIII',f'All nine source intervals exhaust the current whole volume exactly once, with exact printed-TeX preservation and generated dividers accounted separately. Whole/all-part word counts: {counts}. Every raw residual is reconciled through the source-reference bridge and the nine WORDS records. COVERAGE_VIII.tsv SHA-256 {sha(path)}. Default csv field-limit readback passed.'))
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
    p.add_argument('--glyph-census',action='store_true')
    p.add_argument('--finish',nargs='*',type=int);p.add_argument('--resolutions',type=Path)
    p.add_argument('--finish-coverage',action='store_true')
    p.add_argument('--record-events',nargs='*',type=int);p.add_argument('--record-coverage',action='store_true');p.add_argument('--retain-selections',action='store_true')
    args=p.parse_args();root=args.root.resolve()
    if args.retain_selections:retain_selections(root)
    if args.inventory:inventory(root)
    if args.prepare:prepare_references(root)
    if args.build is not None:build_references(root,args.build or range(1,10))
    if args.bridge:bridge_diagnostic(root)
    if args.diagnostic is not None:
        for n in args.diagnostic or range(1,10):part_diagnostic(root,n)
    if args.candidates is not None:
        for n in args.candidates or range(1,10):candidates(root,n)
    if args.glyph_census:glyph_census(root)

    if args.finish is not None:
        assert args.resolutions;finish_parts(root,args.finish or range(1,10),args.resolutions)

    if args.finish_coverage:
        assert args.resolutions;finish_coverage(root,args.resolutions)

    if args.record_events is not None or args.record_coverage:record_events(root,args.record_events or [],args.record_coverage)
