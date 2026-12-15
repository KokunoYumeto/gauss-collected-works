#!/usr/bin/env python3
"""Independent Volume-II selections, PDF word comparisons and whole coverage.

Source-only references are compiled from the current edition inputs, not from
converted bodies. Temporary references, tokens and actual-view inputs belong
in scratch. Published WORDS/COVERAGE records retain exact counter effects and
the concrete observations needed to explain them. No image-view credit is
created by this script; --finish consumes the reviewers' frozen observations.
"""
import argparse,collections,concurrent.futures,csv,datetime,difflib,fcntl,hashlib,json,os,re,subprocess,sys,unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

BASES={'original':'original-language/volume-II','english':'translations/volume_II/english','german':'translations/volume_II/german'}
TARGETS=['paper-four-title','notices-title','aequationes-purae','nachlass-biquadratic','nachlass-complexe-zahlen','class-count-table','cyklotechnie','circuli-quadratura-nova']
LEAVES=[75,159,253,323,396,459,487,507]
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

def infer_boundaries(full):
    cuts=[0];evidence=[]
    for leaf,target in zip(LEAVES,TARGETS):
        match=re.search(r'\\pdfbookmark\[0\]\{[^\n]*\}\{'+re.escape(target)+r'\}',full)
        assert match,target
        at=full.rfind(r'\SourceLeaf{'+str(leaf)+'}',0,match.start())
        assert at>=0 and match.start()-at<500,(target,at,match.start())
        start=full.rfind('\n',0,at)+1
        if leaf in (459,487,507):
            # Include the work's clearpage and running-title assignment.
            cursor=start
            while cursor>0:
                previous=full.rfind('\n',0,cursor-1)+1;line=full[previous:cursor].strip()
                if not line or line.startswith('%') or line==r'\clearpage' or line.startswith(r'\renewcommand{\BookRunningTitle}'):
                    start=previous;cursor=previous
                else:break
        cuts.append(start);evidence.append({'target':target,'native_leaf':leaf,'inferred_offset':start,'opening':full[start:match.end()+120]})
    cuts.append(len(full));assert cuts==sorted(cuts)
    return cuts,evidence

def inventory(root):
    d=root/'_hexagon_II_words';d.mkdir(exist_ok=True)
    result={}
    for language in BASES:
        base,entry,pre,full,spans=expand(root,language);cuts,evidence=infer_boundaries(full)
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

def runtime_context(pre,prior):
    """Only the two unscoped work-level definitions preceding this cut."""
    latest={}
    text=pre+'\n'+prior
    pattern=re.compile(r'\\(?:(?:re)?newcommand\{\\(BookRunningTitle|Article)\}(?:\[\d+\])?|def\\(BookRunningTitle))\s*\{')
    for m in pattern.finditer(text):
        _,end=argument(text,m.end()-1);latest[m.group(1) or m.group(2)]=text[m.start():end]
    return '\n'.join(latest[k] for k in ('BookRunningTitle','Article') if k in latest)+'\n'

def prepare_references(root):
    folder=root/'_hexagon_II_words';source=json.loads((folder/'source_inventory.json').read_text())
    for language,info in source.items():
        base=root/'out/repo'/BASES[language];entry=root/info['entry']
        assert sha(entry)==info['entry_SHA256'] and sha(base/'common.tex')==info['common_SHA256']
        for f in info['files']:assert sha(root/f['file'])==f['SHA256']
        full=(folder/f'{language}_expanded.tex').read_text();pre=(folder/f'{language}_preamble.tex').read_text()
        assert hashlib.sha256(full.encode()).hexdigest()==info['flat_SHA256']
        cuts=info['independent_opening_cuts']
        for number in range(1,10):
            lo,hi=cuts[number-1:number+1];body=full[lo:hi]
            context=runtime_context(pre,full[:lo]) if number>1 else ''
            d=folder/f'II.{number}'/'reference'/language;d.mkdir(parents=True,exist_ok=True)
            absolute=re.sub(r'(\\includegraphics(?:\[[^]]*\])?)\{([^}]+)\}',lambda m:m.group(1)+'{'+str(base/m.group(2))+'}',body)
            prefix=pre.replace(r'\input{common.tex}',(base/'common.tex').read_text())
            prefix+='\n'+r'\AtBeginDocument{\pagestyle{empty}}'+'\n'
            (d/'selected_body.tex').write_text(absolute)
            (d/'nonprinting_context.tex').write_text(context)
            (d/'reference.tex').write_text(prefix+r'\begin{document}'+'\n'+context+absolute+r'\end{document}'+'\n')
            selected=[{**f,'selected_start':max(lo,f['flat_start'])-f['flat_start'],'selected_end':min(hi,f['flat_end'])-f['flat_start']} for f in info['files'] if max(lo,f['flat_start'])<min(hi,f['flat_end'])]
            rec={'part':f'II.{number}','language':language,'entry':info['entry'],'entry_SHA256':info['entry_SHA256'],
                 'common_SHA256':info['common_SHA256'],'flat_SHA256':info['flat_SHA256'],'interval':[lo,hi],
                 'all_cuts':cuts,'files':selected,'selected_body_SHA256':sha(d/'selected_body.tex'),
                 'nonprinting_context':context,'reference_tex_SHA256':sha(d/'reference.tex')}
            (d/'source_selection.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
        print('Prepared independent nine source references',language,flush=True)

def build_references(root,numbers):
    from c3_tex_env import ensure_xelatex
    env=ensure_xelatex();jobs=[(n,l) for n in numbers for l in BASES]
    def build(job):
        n,l=job;d=root/f'_hexagon_II_words/II.{n}/reference/{l}'
        stamp=d/'reference_build.json'
        if stamp.exists():
            old=json.loads(stamp.read_text())
            if old['tex_SHA256']==sha(d/'reference.tex') and old['PDF_SHA256']==sha(d/'reference.pdf'):return n,l,old['PDF_SHA256'],'reused identical input'
        run=subprocess.run(['xelatex','-no-shell-escape','-interaction=nonstopmode','-halt-on-error','reference.tex'],cwd=d,env=env,capture_output=True,text=True)
        (d/'build.stdout').write_text(run.stdout+run.stderr)
        if run.returncode:raise RuntimeError(f'II.{n} {l}: '+(run.stdout+run.stderr)[-2000:])
        log=(d/'reference.log').read_text(errors='replace')
        assert 'Missing character:' not in log and 'There were undefined references' not in log,(n,l)
        rec={'tex_SHA256':sha(d/'reference.tex'),'PDF_SHA256':sha(d/'reference.pdf'),'engine':'XeLaTeX','missing_characters':0,'undefined_references':0}
        stamp.write_text(json.dumps(rec,indent=2)+'\n')
        return n,l,rec['PDF_SHA256'],'built'
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for future in concurrent.futures.as_completed([pool.submit(build,j) for j in jobs]):print(*future.result(),flush=True)

def running_titles(root,language):
    d=root/'_hexagon_II_words';text=(d/f'{language}_preamble.tex').read_text()+(d/f'{language}_expanded.tex').read_text()
    values=[]
    for m in re.finditer(r'\\(?:(?:re)?newcommand\{\\BookRunningTitle\}|def\\BookRunningTitle)\s*\{',text):
        value,_=argument(text,m.end()-1)
        assert '\\' not in value and '{' not in value,value
        words=tuple(w.WORD.findall(normalized(value)))
        if words not in values:values.append(words)
    return values

def extract_lines(pdf,first,last,titles):
    args=['pdftotext','-enc','UTF-8','-bbox-layout']
    if first is not None:args+=['-f',str(first),'-l',str(last)]
    raw=subprocess.check_output(args+[str(pdf),'-']).decode('utf-8')
    controls=collections.Counter(ch for ch in raw if ord(ch)<32 and ch not in '\t\n\r')
    for ch in controls:
        replacement=chr(0x2400+ord(ch));assert not w.WORD.findall(ch+replacement);raw=raw.replace(ch,replacement)
    xml=ET.fromstring(raw);lines=[];furniture=[];unknown_top=[]
    for n,page in enumerate(xml.iter('{http://www.w3.org/1999/xhtml}page'),first or 1):
        height=float(page.attrib['height']);page_lines=[]
        for line in page.iter('{http://www.w3.org/1999/xhtml}line'):
            text=' '.join(normalized(word.text or '') for word in line)
            page_lines.append({'page':n,'text':text,'y':[float(line.attrib['yMin']),float(line.attrib['yMax'])],
                               'x':[float(line.attrib['xMin']),float(line.attrib['xMax'])]})
        top=[i for i,line in enumerate(page_lines) if line['y'][1]<52]
        removed=set()
        for i in top:
            if tuple(w.WORD.findall(page_lines[i]['text'])) in titles:removed.add(i)
        if top and tuple(w.WORD.findall(' '.join(page_lines[i]['text'] for i in top))) in titles:removed.update(top)
        for i,line in enumerate(page_lines):
            if i in removed:line['reason']='declared source running title above body';furniture.append(line)
            elif line['y'][0]>height-52 and re.fullmatch(r'(?:\d+|[ivxlcdm]+)',line['text']):
                line['reason']='numeric/Roman page footer';furniture.append(line)
            else:
                lines.append(line)
                if i in top:unknown_top.append(line)
    return lines,{'furniture':furniture,'unmatched_top_lines':unknown_top,
                  'nonword_XML_control_codes':{f'U+{ord(k):04X}':v for k,v in controls.items()}}

def source_tokens(root,number,language):
    d=root/f'_hexagon_II_words/II.{number}/reference/{language}';body=(d/'selected_body.tex').read_text()
    lines,normalization=extract_lines(d/'reference.pdf',None,None,running_titles(root,language))
    tokens,joins,locations=w.tokens_from_lines(lines,w.source_lexicon(body),w.spaced_headings(body))
    normalization['hyphen_and_heading_operations']=joins
    (d/'source_tokens.txt').write_text('\n'.join(tokens)+'\n')
    (d/'source_locations.json').write_text(json.dumps([[v['page'],*v['y']] for v in locations],separators=(',',':'))+'\n')
    (d/'source_normalization.json').write_text(json.dumps(normalization,ensure_ascii=False,separators=(',',':'))+'\n')
    return tokens,locations,normalization

def bridge_diagnostic(root):
    folder=root/'_hexagon_II_coverage';folder.mkdir(exist_ok=True)
    rows={}
    for language in BASES:
        full=(root/f'_hexagon_II_words/{language}_expanded.tex').read_text();whole=root/f'out/builds/II/{language}/II_{language}.pdf'
        titles=running_titles(root,language)
        lines,normalization=extract_lines(whole,None,None,titles)
        wt,wjoins,wloc=w.tokens_from_lines(lines,w.source_lexicon(full),w.spaced_headings(full))
        normalization['hyphen_and_heading_operations']=wjoins
        rt=[];rl=[];refs=[]
        for n in range(1,10):
            tokens,locations,rnorm=source_tokens(root,n,language);begin=len(rt);rt+=tokens
            rl += [[n,v['page'],*v['y']] for v in locations]
            d=root/f'_hexagon_II_words/II.{n}/reference/{language}'
            refs.append({'part':f'II.{n}','PDF':str((d/'reference.pdf').relative_to(root)),'PDF_SHA256':sha(d/'reference.pdf'),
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
    d=root/f'_hexagon_II_words/II.{number}/reference/{language}'
    independent=json.loads((d/'source_selection.json').read_text())
    part=root/f'out/hexagon/II.{number}';selection=json.loads((part/'SOURCE_SELECTION.json').read_text())['editions'][language]
    assert independent['flat_SHA256']==selection['flat_body_sha256']
    assert sha(root/selection['main'])==selection['main_sha256']==independent['entry_SHA256']
    for source in independent['files']:assert sha(root/source['file'])==source['SHA256']
    full=(root/f'_hexagon_II_words/{language}_expanded.tex').read_text()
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
    part=root/f'out/hexagon/II.{number}';build=json.loads((part/'BUILD.json').read_text());pdf=part/f'II.{number}.pdf'
    assert sha(pdf)==build['PDF_sha256']
    scratch=root/f'_hexagon_II_words/II.{number}';rows={}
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
        row={'part':f'II.{number}','language':language,'PDF':str(pdf.relative_to(root)),'PDF_SHA256':sha(pdf),
            'body_PDF_pages':[first,last],'language_PDF_pages':build['language_PDF_pages'][language],
            'reference_PDF':str((d/'reference.pdf').relative_to(root)),'reference_PDF_SHA256':sha(d/'reference.pdf'),
            'words_in_part_pdf':len(pt),'words_in_source':len(st),'part_only':dict(pc-sc),'source_only':dict(sc-pc),
            'printed_TeX_preservation':proof,'part_normalization':normalization,'source_normalization':source_norm}
        (scratch/f'{language}_part_tokens.txt').write_text('\n'.join(pt)+'\n')
        (scratch/f'{language}_part_locations.json').write_text(json.dumps([[v['page'],*v['y']] for v in pl],separators=(',',':'))+'\n')
        rows[language]=row
        print(f'II.{number}',language,len(pt),len(st),'extra types',len(pc-sc),'missing types',len(sc-pc),flush=True)
    (scratch/'part_diagnostic.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')

def candidates(root,number):
    scratch=root/f'_hexagon_II_words/II.{number}';rows={}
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

def reconcile(row):
    """Explain exactly the observed counter balance, without forcing equal totals."""
    number=int(row['part'].split('.')[1]);language=row['language']
    delta=collections.Counter(row['part_only']);delta.subtract(row['source_only']);groups=[]
    def effect(ident,vector,reason,formula=None):
        vector={k:v for k,v in vector.items() if v}
        groups.append({'id':ident,'part_minus_source_tokens':vector,'reason':reason,**({'formula':formula} if formula else {})})
    def joined(ident,token,pieces,net,reason,formula):
        vector=collections.Counter({token:net})
        for piece in pieces:vector[piece]-=net
        effect(ident,vector,reason,formula)
    for token,count in list(delta.items()):
        if token.isdigit() and len(token)==2 and count:
            assert token in ('12','13','14','15','16','17','18','23','29','32','34','43','45','52','54','65','87','89')
            joined('numeric_fraction_'+token,token,list(token),count,
                'Stacked numerator and denominator receive one joined extraction token or two separate tokens. This signed balance is the net number of joined tokens in the final part minus the source reference; numerator/denominator order in the PDF text stream can also reverse.',
                r'\(\frac{'+token[0]+'}{'+token[1]+r'}\)')
    def glyph(ident,left,right,count,reason):effect(ident,{left:count,right:count},reason)
    def letter_fraction(token,count):
        numerator=r'\lambda' if token[0]=='λ' else token[0]
        joined('letter_fraction_'+token,token,list(token),count,
            'The same printed stacked letter fraction is extracted with joined or separated numerator and denominator. The signed token balance retains the raw count difference.',
            r'\(\frac{'+numerator+'}{'+token[1]+r'}\)')
    if number==1:
        glyph('square_brackets','h','i',7,r'Actual rendered review shows scalable square brackets. Their PDF character mapping contributes the raw letter tokens h and i; the source formula retains the brackets.')
        for token,count in {'original':[('hp',-1),('hx',1)],'english':[('na',1),('nc',1)],'german':[('kp',1),('na',6),('nq',-1)]}[language]:letter_fraction(token,count)
    elif number==2:
        glyph('square_brackets','h','i',3,r'Actual rendered review identifies three scalable-square-bracket pairs whose PDF glyph mapping contributes the raw letter tokens h and i.')
        for token,base,exponent in [('aα','a',r'\alpha'),('bβ','b',r'\beta')]:
            joined('raised_'+base,token,list(token),2 if language=='original' else 1,
                'The denominator of a raised fraction contains a base with its own raised exponent. Its two letter tokens join during extraction; both glyphs and their positions are preserved.',r'\('+base+'^{'+exponent+r'}\)')
    elif number==3:
        if language=='english':letter_fraction('λe',1)
        elif language=='german':
            for token in ('na','nb','nc','nd'):letter_fraction(token,-1)
    elif number==4:
        glyph('curly_braces','n','o',4,r'Actual rendered review identifies four brace-delimited forms in the ternary-geometry notes. The tall brace glyphs map to the raw extraction tokens n and o.')
        for token,count in [('xϐ',2),('pϐ',1),('bϐ',2)]:
            joined('curled_beta_'+token[0],token,list(token),count,
                r'A base and its raised curled-beta exponent share a word box. NFC retains the distinct \(\varbeta\) token; the visible exponent and base agree with the source.',r'\('+token[0]+r'^{\varbeta}\)')
        effect('curled_beta_gamma',{'Rϐ':1,'γ':1,'R':-1,'ϐγ':-1},
            r'The source extraction joins the adjacent exponent letters; the part extraction joins the base to the curled-beta exponent and separates the gamma. All three printed glyphs retain their roles in the raised exponent.',r'\(R^{\varbeta\gamma-1}\)')
        joined('letter_fraction_Gg','Gg',['G','g'],-2,
            'Two stacked letter fractions are extracted as a joined token in the reference and separate numerator/denominator tokens in the final part.',r'\(\frac{G}{g}\)')
        joined('baseline_fA','fA',['f','A'],-1 if language=='german' else 1,
            'The adjacent baseline letters of the source function notation receive one word box or two. Both letters retain their positions.',r'\(fA\)')
        if language=='original':joined('prose_duplicatis','duplicatis',['dupli','catis'],1,'The reference splits the source word at a discretionary line-end hyphen; the final part keeps it on one line.',None)
        if language=='german':joined('prose_abgeleitete','abgeleitete',['ab','geleitete'],1,'The reference splits the source word across lines separated in XML order by the neighboring matrices; the final part keeps it on one line.',None)
    elif number==5:
        glyph('square_brackets','h','i',13,r'Actual rendered review identifies the thirteen scalable-square-bracket pairs around the opening determinant expressions. Their PDF character mapping contributes raw h and i tokens.')
    elif number==6:
        effect('integrals',{'Z':24},r'The twenty-four integral signs in the prime-frequency table map to the raw token Z in the final PDF text. The actual integral signs and their limits/integrands are present in the rendered table.')
    elif number==9 and language=='original':
        effect('prose_Arithmetique',{'Arithméti':1,'que':1,'Arith':-1,'métique':-1},'The historical contents breaks the same accented word Arithmétique at different positions: Arithméti-/que in the final part and Arith-/métique in the reference. Both source-local joins preserve its exact spelling.')
        joined('prose_Eigenschaften','Eigenschaften',['Eigenschaf','ten'],-1,'The final historical contents splits Eigenschaften after a discretionary line-end hyphen; the reference retains the one source word.',None)
    explained=collections.Counter()
    for group in groups:explained.update(group['part_minus_source_tokens'])
    assert {k:v for k,v in explained.items() if v}=={k:v for k,v in delta.items() if v},(row['part'],language,delta-explained,explained-delta)
    return groups

def compact_normalization(value,short=False):
    assert not value['unmatched_top_lines']
    headers={};footers=[]
    for line in value['furniture']:
        if line['reason']=='numeric/Roman page footer':footers.append([line['page'],line['text']])
        else:headers.setdefault(line['text'],[]).append(line['page'])
    joins=[]
    for item in value['hyphen_and_heading_operations']:
        joins.append(item)
    result={'running_titles_and_pages':headers,'page_footer_tokens':footers,
            'hyphen_and_heading_operations':joins,'nonword_XML_control_codes':value['nonword_XML_control_codes']}
    if short:
        reasons=list(dict.fromkeys(x['reason'] for x in joins))
        for item in joins:assert set(item)=={'page','continuation page','pieces','word','intervening extraction lines','reason'}
        result['operation_columns']=['page','continuation_page','pieces','joined_spelling','intervening_extraction_lines','reason_index']
        result['operation_reasons']=reasons
        result['hyphen_and_heading_operations']=[[x['page'],x['continuation page'],x['pieces'],x['word'],x['intervening extraction lines'],reasons.index(x['reason'])] for x in joins]
    return result

def divider(root,row):
    first=row['language_PDF_pages'][0];body=row['body_PDF_pages'][0]
    if first==body:return {'pages':[],'reason':'Part II.1 keeps all inherited historical and current edition title/source matter inside the compared body; there is no new language divider.'}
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
    inventory=json.loads((root/'_hexagon_II_words/source_inventory.json').read_text())[language]
    full=(root/f'_hexagon_II_words/{language}_expanded.tex').read_text();lo,hi=inventory['independent_opening_cuts'][number-1:number+1]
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

def evidence(root,row,groups):
    number=int(row['part'].split('.')[1]);language=row['language'];records=[]
    own=json.loads((root/'_hexagon_II_words/mathematical_extract_findings.json').read_text())
    classes={g['id'].removeprefix('numeric_fraction_') for g in groups if g['id'].startswith('numeric_fraction_')}
    classes|={g['id'].removeprefix('letter_fraction_') for g in groups if g['id'].startswith('letter_fraction_') and g['id'].removeprefix('letter_fraction_') in ('hp','hx','na','nc','kp','nq')}
    for case in own['cases']:
        if classes.intersection(case['classes']):
            assert case['actual_viewed']
            for region in case['regions']:assert sha(root/region['PDF'])==region['PDF_SHA256']
            records.append(compact_view(case))
    local=fraction_examples(root,number,language)
    for group in groups:
        if group['id'].startswith('numeric_fraction_'):
            token=group['id'].removeprefix('numeric_fraction_');assert token in local
            group['source_examples_in_this_part']=local[token][:2]
    if number in (1,3):
        path=root/f'out/hexagon/II.{number}/RENDERED.tsv';assert path.exists(),f'Pending actual rendered notes: {path}'
        rendered=list(csv.DictReader(path.open(),delimiter='\t'))
        required={1:{'58','123','193'},3:{'118','161'}}[number]
        selected=[x for x in rendered if x['pdf_page'] in required]
        assert selected,(number,'No pertinent actual rendered findings')
        if required:assert required<={x['pdf_page'] for x in selected}
        records.append({'record':str(path.relative_to(root)),'record_SHA256':sha(path),'PDF_SHA256':row['PDF_SHA256'],'actual_readings_by_root':selected})
        if number==3:
            path=root/'_hexagon_II3_actual_findings.json';data=json.loads(path.read_text())
            assert data['final_pdf_sha256']==row['PDF_SHA256']
            records.append({'record_SHA256':sha(path),'actual_source_reference_and_final_formula_readings':data['formula_findings']})
    if number==5:
        path=root/'_hexagon_II_words_math/II5/findings.json';data=json.loads(path.read_text())
        assert data['PDF_sha256']==row['PDF_SHA256'] and data['pending'].startswith('None for the 13-pair-per-language bracket class.')
        item=next(x for x in data['languages'] if x['language']==language)
        assert item['source_pairs']==item['final_pairs']==13 and sha(root/item['source_tex'])==item['source_tex_sha256']
        records.append({'record_SHA256':sha(path),'actual_finding':data['actual_finding'],'language_reading':item})
    if number in (2,4,6):
        path=root/'_hexagon_II_words_math/findings.json'
        assert path.exists(),f'Pending bounded mathematical findings: {path}'
        data=json.loads(path.read_text())
        # The integration section is intentionally supplied by the actual-view
        # reviewer, rather than inferred from a glyph name or count alone.
        matches=[x for x in data['findings'] if x['part']==f'II.{number}']
        assert matches and str(data.get('pending','')).startswith('None for these extraction classes.'),(number,'Pending bounded actual-view findings')
        for item in matches:
            ev=item['rendered_evidence'];assert ev['actually_viewed'] and ev['PDF_sha256']==row['PDF_SHA256']
            for source in item['source_tex']:assert sha(root/source['path'])==source['sha256']
        records.append({'record_SHA256':sha(path),'scope':data['scope'],'actual_readings_by_vi_german':matches,
                        'font_evidence':data['font_evidence'][f'II.{number}'],
                        **({'integral_census':data['integral_census'][language]} if number==6 else {})})
    if number==4 and language!='english' or number==9 and language=='original':
        path=root/'_hexagon_II_prose_findings.json';data=json.loads(path.read_text())
        matches=[x for x in data['findings'] if x['part']==f'II.{number}' and x['language']==language]
        assert matches
        for item in matches:
            assert item['final']['PDF_SHA256']==row['PDF_SHA256'] and item['reference']['PDF_SHA256']==row['reference_PDF_SHA256']
        records.append({'record_SHA256':sha(path),'source_local_prose_findings':matches})
    return records

def finish_parts(root,numbers):
    for number in numbers:
        scratch=root/f'_hexagon_II_words/II.{number}';rows=json.loads((scratch/'part_diagnostic.json').read_text());result=[]
        for language,row in rows.items():
            assert sha(root/row['PDF'])==row['PDF_SHA256']
            assert preservation(root,number,language)==row['printed_TeX_preservation']
            groups=reconcile(row);views=evidence(root,row,groups)
            inventory=json.loads((root/'_hexagon_II_words/source_inventory.json').read_text())[language]
            selection=root/f'out/hexagon/II.{number}/SOURCE_SELECTION.json'
            reason={'status':'all actual word-counter residuals explained; no unexplained omission or duplication',
                'method':r'Case-sensitive Unicode NFC regex \w+ token counters, including mathematical letters and numbers. Explicit Latin typographic ligatures are expanded, soft hyphens removed, and Greek variant distinctions retained. Declared source running titles in the top52-point zone and numeric/Roman footers in the bottom52-point zone are excluded. Explicit line-end hyphens are joined only when their concatenated spelling occurs in the selected current source; literal letterspaced headings are rejoined. All such operations are recorded. Raw residual counts below are retained.',
                'differences_definition':'Sum of unmatched token occurrences in both directions after normalization (the L1 counter distance); balanced PDF extraction-order permutations do not change this count. Exact source-to-converted printed-TeX order is verified independently.',
                'PDF_SHA256':row['PDF_SHA256'],'body_PDF_pages':row['body_PDF_pages'],'reference_PDF_SHA256':row['reference_PDF_SHA256'],
                'source_selection':{'record':str(selection.relative_to(root)),'SHA256':sha(selection),
                    'entry':inventory['entry'],'entry_SHA256':inventory['entry_SHA256'],'common_SHA256':inventory['common_SHA256']},
                'printed_TeX_preservation':row['printed_TeX_preservation'],
                'TeX_normalization':'Only comments, whitespace, image path names, nonprinting bookmarks/targets/labels/SourceLeaf calls and selectlanguage commands are excluded. Every remaining ordered TeX token, including all math, tables, historical contents and footnotes, is identical.',
                'generated_divider':divider(root,row),
                'part_token_SHA256':sha(scratch/f'{language}_part_tokens.txt'),'source_token_SHA256':sha(scratch/f'reference/{language}/source_tokens.txt'),
                'part_normalization':compact_normalization(row['part_normalization']),'source_normalization':compact_normalization(row['source_normalization']),
                'raw_part_only':row['part_only'],'raw_source_only':row['source_only'],
                'net_part_minus_source':row['words_in_part_pdf']-row['words_in_source'],
                'exact_counter_reconciliation':groups,'concrete_findings':views,'unexplained_residuals':[]}
            text=json.dumps(reason,ensure_ascii=False,separators=(',',':'));assert len(text)<131072 and len(text.encode())<131072
            result.append({'language':language,'words_in_part_pdf':row['words_in_part_pdf'],'words_in_source':row['words_in_source'],
                'differences':sum(row['part_only'].values())+sum(row['source_only'].values()),'reason':text})
        path=root/f'out/hexagon/II.{number}/WORDS.tsv'
        with path.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=['language','words_in_part_pdf','words_in_source','differences','reason'],delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(result)
        with path.open() as f:
            read=list(csv.DictReader(f,delimiter='\t'));assert len(read)==3
            for row in read:assert not json.loads(row['reason'])['unexplained_residuals']
        print('Published',path.relative_to(root),sha(path),'maximum reason bytes',max(len(r['reason'].encode()) for r in result),flush=True)

def finish_coverage(root,bridge_findings):
    bridge=json.loads((root/'_hexagon_II_coverage/whole_reference_diagnostic.json').read_text())
    findings=json.loads(bridge_findings.read_text());inventory=json.loads((root/'_hexagon_II_words/source_inventory.json').read_text())
    result=[]
    for language,whole in bridge.items():
        assert sha(root/whole['whole_PDF'])==whole['whole_PDF_SHA256']
        wt=(root/f'_hexagon_II_coverage/{language}_whole_tokens.txt').read_text().splitlines()
        rt=(root/f'_hexagon_II_coverage/{language}_reference_tokens.txt').read_text().splitlines()
        assert len(wt)==whole['whole_words'] and len(rt)==whole['reference_words']
        wc,rc=collections.Counter(wt),collections.Counter(rt)
        assert dict(wc-rc)==whole['whole_only'] and dict(rc-wc)==whole['references_only']
        parts=[];all_tokens=[];aggregate=collections.Counter();dividers=[];cuts=None
        for number in range(1,10):
            path=root/f'out/hexagon/II.{number}/WORDS.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
            row=next(x for x in rows if x['language']==language);reason=json.loads(row['reason'])
            assert not reason['unexplained_residuals']
            diag=json.loads((root/f'_hexagon_II_words/II.{number}/part_diagnostic.json').read_text())[language]
            assert reason['PDF_SHA256']==diag['PDF_SHA256']==sha(root/diag['PDF'])
            assert preservation(root,number,language)==diag['printed_TeX_preservation']
            source=json.loads((root/f'out/hexagon/II.{number}/SOURCE_SELECTION.json').read_text())['editions'][language]
            assert source['flat_body_sha256']==inventory[language]['flat_SHA256']
            if cuts is None:cuts=source['all_part_cuts']
            assert cuts==source['all_part_cuts'] and source['flat_interval']==cuts[number-1:number+1]
            tokens=(root/f'_hexagon_II_words/II.{number}/{language}_part_tokens.txt').read_text().splitlines()
            assert len(tokens)==int(row['words_in_part_pdf'])
            all_tokens+=tokens
            groups=reason['exact_counter_reconciliation']
            for group in groups:aggregate.update(group['part_minus_source_tokens'])
            parts.append({'part':f'II.{number}','PDF_SHA256':diag['PDF_SHA256'],'body_PDF_pages':diag['body_PDF_pages'],
                'source_interval':source['flat_interval'],'independent_reference_interval':diag['printed_TeX_preservation']['source_interval'],
                'equal_printed_TeX_SHA256':diag['printed_TeX_preservation']['equal_printed_TeX_SHA256'],
                'generated_body_SHA256':diag['printed_TeX_preservation']['generated_body_SHA256'],
                'WORDS_SHA256':sha(path),'body_words':len(tokens),'reference_words':int(row['words_in_source']),
                'reference_PDF_SHA256':diag['reference_PDF_SHA256'],'body_token_SHA256':reason['part_token_SHA256'],
                'raw_part_only':reason['raw_part_only'],'raw_reference_only':reason['raw_source_only'],
                'exact_residual_reasons':groups})
            dividers.append({'part':f'II.{number}',**reason['generated_divider']})
        assert cuts[0]==0 and cuts[-1]==inventory[language]['flat_characters'] and len(cuts)==10 and cuts==sorted(cuts)
        ac=collections.Counter(all_tokens);actual=ac.copy();actual.subtract(rc)
        clean=lambda counter:{k:v for k,v in counter.items() if v}
        assert clean(actual)==clean(aggregate)
        reference_minus_whole=rc.copy();reference_minus_whole.subtract(wc)
        chain=aggregate.copy();chain.update(reference_minus_whole)
        net=ac.copy();net.subtract(wc);assert clean(chain)==clean(net)
        whole_only=dict(wc-ac);part_only=dict(ac-wc)
        bridge_balance=[]
        if language=='original':
            # The root's bounded source/PDF findings establish these concrete
            # cases; this equation verifies their complete raw counter effect.
            expected=collections.Counter({'non':3,'residuum':3,'nonresiduum':-3})
            bridge_balance.append({'reason':'Three source-local real compound hyphens receive different dictionary-join treatment in whole-volume and selected-source extraction; raw counts are retained. The root findings give the exact current-source and PDF locations.',
                                   'reference_minus_whole':dict(expected)})
            for token,count in [('13',-1),('16',-1),('15',1),('65',1),('87',1)]:
                vector=collections.Counter({token:count})
                for digit in token:vector[digit]-=count
                expected.update(vector)
                bridge_balance.append({'formula':r'\(\frac{'+token[0]+'}{'+token[1]+r'}\)',
                    'reference_minus_whole':dict(vector),'reason':'The same stacked fraction is joined in one PDF text stream and separated in the other; all digits are retained.'})
            assert clean(expected)==clean(reference_minus_whole)
        else:assert not clean(reference_minus_whole)
        reason={'status':'all nine parts exhaust the complete current Volume II source exactly once; every residual count difference explained',
            'method':r'Case-sensitive Unicode NFC regex \w+ counters with explicit Latin-ligature, page-furniture, source-spelling/line-end-hyphen and letterspacing rules. Greek mathematical variants remain distinct. The same rules are used for the released whole PDF, independently built source-only references and final part body PDFs. Ordered printed-TeX equality establishes source preservation; this coverage record compares complete token counters.',
            'differences_definition':'Sum of unmatched token occurrences between the whole-volume and all-part counters (L1 distance). Counts are retained rather than made artificially equal.',
            'whole_PDF':whole['whole_PDF'],'whole_PDF_SHA256':whole['whole_PDF_SHA256'],
            'whole_token_SHA256':sha(root/f'_hexagon_II_coverage/{language}_whole_tokens.txt'),
            'all_part_token_SHA256':hashlib.sha256(('\n'.join(all_tokens)+'\n').encode()).hexdigest(),
            'current_source_entry':inventory[language]['entry'],'current_source_entry_SHA256':inventory[language]['entry_SHA256'],
            'common_SHA256':inventory[language]['common_SHA256'],'flat_source_SHA256':inventory[language]['flat_SHA256'],
            'source_file_count':inventory[language]['source_file_count'],'curled_beta_macro_count':inventory[language]['curled_beta_macro_count'],
            'partition_proof':'All current source inputs are independently expanded. The nine adjacent half-open intervals start at0, end at the full expanded-source length, and have no gap or overlap. Their printed TeX equals the nine converted bodies after only declared nonprinting navigation/language commands, image path names, comments and whitespace are excluded. The independent II.7–9 cuts differ from the builder only in ownership of one leading blank newline. Each complete work opening travels with its work, all inherited front matter remains in II.1, and all closing historical/editorial matter remains in II.9. Only prior nonprinting running-title/Article definitions are carried into references; they add no work text.',
            'work_boundaries':inventory[language]['work_opening_evidence'],'parts':parts,'generated_dividers':dividers,
            'other_generated_matter':'Deposit title, numbered deposit Contents, About and References lie outside the three inherited language bodies in each part. Their new deposit text is excluded from whole-work coverage. The generated language divider text and word counts are listed explicitly above.',
            'whole_normalization':compact_normalization(whole['whole_normalization'],short=True),
            'reference_total_words':len(rt),'raw_whole_only_against_references':whole['whole_only'],'raw_reference_only_against_whole':whole['references_only'],
            'whole_to_reference_reconciliation':bridge_balance,'root_bridge_findings_SHA256':sha(bridge_findings),
            'root_bridge_findings':findings if language=='original' else 'The complete whole/reference token counters are exactly equal; no bridge residual.',
            'raw_whole_only_against_all_parts':whole_only,'raw_all_parts_only_against_whole':part_only,
            'net_all_parts_minus_whole':len(all_tokens)-len(wt),
            'chain_check':'The sum of the nine exact part-minus-reference counter balances plus the reference-minus-whole balance equals every all-parts-minus-whole token occurrence exactly.',
            'unexplained_residuals':[]}
        text=json.dumps(reason,ensure_ascii=False,separators=(',',':'));assert len(text)<131072 and len(text.encode())<131072,(language,len(text),len(text.encode()))
        result.append({'language':language,'words_whole_volume':len(wt),'words_all_parts':len(all_tokens),
            'differences':sum(whole_only.values())+sum(part_only.values()),'reason':text})
    path=root/'out/hexagon/COVERAGE_II.tsv'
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
        path=root/f'out/hexagon/II.{number}/WORDS.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
        assert len(rows)==3
        for row in rows:assert not json.loads(row['reason'])['unexplained_residuals']
        counts=', '.join(f"{row['language']} {row['words_in_part_pdf']}/{row['words_in_source']}" for row in rows)
        final=json.loads(rows[0]['reason'])['PDF_SHA256']
        outcome=f'Independent current-source selections and exact ordered printed-TeX preservation pass in all three languages. Final-body/source-reference word counts: {counts}. Every raw counter residual is concretely explained; none remains unexplained. Required WORDS.tsv SHA-256 {sha(path)}; final PDF SHA-256 {final}. Default csv field-limit readback passed.'
        events.append((f'II.{number}',outcome))
    if include_coverage:
        path=root/'out/hexagon/COVERAGE_II.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'))
        assert len(rows)==3
        for row in rows:assert not json.loads(row['reason'])['unexplained_residuals']
        counts=', '.join(f"{row['language']} {row['words_whole_volume']}/{row['words_all_parts']}" for row in rows)
        events.append(('II',f'All nine source intervals exhaust the current whole volume exactly once, with exact printed-TeX preservation and generated dividers accounted separately. Whole/all-part word counts: {counts}. Every raw residual is reconciled through the source-reference bridge and the nine WORDS records. COVERAGE_II.tsv SHA-256 {sha(path)}. Default csv field-limit readback passed.'))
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
    p.add_argument('--inventory',action='store_true');p.add_argument('--prepare',action='store_true');p.add_argument('--build-references',action='store_true')
    p.add_argument('--bridge-diagnostic',action='store_true')
    p.add_argument('--part-diagnostic',action='store_true')
    p.add_argument('--candidates',action='store_true')
    p.add_argument('--finish',action='store_true')
    p.add_argument('--finish-coverage',action='store_true');p.add_argument('--bridge-findings',type=Path)
    p.add_argument('--record-events',action='store_true');p.add_argument('--coverage-event',action='store_true')
    p.add_argument('--parts',type=int,nargs='+',default=list(range(1,10)));a=p.parse_args()
    if a.inventory:inventory(a.root)
    if a.prepare:prepare_references(a.root)
    if a.build_references:build_references(a.root,a.parts)
    if a.bridge_diagnostic:bridge_diagnostic(a.root)
    if a.part_diagnostic:
        for n in a.parts:part_diagnostic(a.root,n)
    if a.candidates:
        for n in a.parts:candidates(a.root,n)
    if a.finish:finish_parts(a.root,a.parts)
    if a.finish_coverage:
        assert a.bridge_findings
        finish_coverage(a.root,a.bridge_findings)
    if a.record_events:record_events(a.root,a.parts,a.coverage_event)
