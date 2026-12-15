#!/usr/bin/env python3
"""Bounded Volume-I part word checks and whole-volume coverage.

References are built from independently expanded current edition sources;
temporary PDFs and diagnostic token streams stay outside out/.  This extends
the retained I.1 comparison without changing its completed deliverable.
"""
from __future__ import annotations
import argparse, bisect, collections, csv, difflib, hashlib, json, re, sys, unicodedata, subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
import c4_hexagon_compare_words as w

LANGUAGES=w.LANGUAGES
ARTICLES={1:(1,93),2:(94,181),3:(182,222),4:(223,265),5:(266,285),6:(286,334),7:(335,366)}
INPUT=re.compile(r"\\(?:input|include)\{([^}]+)\}")
LIGATURES=str.maketrans({'ﬀ':'ff','ﬁ':'fi','ﬂ':'fl','ﬃ':'ffi','ﬄ':'ffl','ﬅ':'st','ﬆ':'st'})

def normalized(text):
    # NFC deliberately preserves beta/theta/phi symbol variants.  NFKC would
    # incorrectly equate U+03D0 and U+03B2, a checked distinction in this edition.
    return unicodedata.normalize('NFC',text).translate(LIGATURES).replace('\u00ad','')
w.normalized=normalized
CONTROL_CODES={}

def extract_lines(pdf,first,last,language):
    args=['pdftotext','-enc','UTF-8','-bbox-layout']
    if first is not None:args+=['-f',str(first),'-l',str(last)]
    raw=subprocess.check_output(args+[str(pdf),'-']).decode('utf-8')
    controls=collections.Counter(ch for ch in raw if ord(ch)<32 and ch not in '\t\n\r')
    # Poppler emits XML-illegal nonword character codes for some extensible
    # mathematical delimiters.  Visible control pictures preserve their place
    # in parsed lines, and neither representation matches the word regex.
    for ch in controls:
        substitute=chr(0x2400+ord(ch));assert not w.WORD.findall(ch+substitute)
        raw=raw.replace(ch,substitute)
    CONTROL_CODES[(str(pdf),first,last)]={f'U+{ord(k):04X}':v for k,v in controls.items()}
    xml=ET.fromstring(raw);lines=[];removed=[]
    for page_index,page in enumerate(xml.iter('{http://www.w3.org/1999/xhtml}page'),first or 1):
        height=float(page.attrib['height'])
        for line in page.iter('{http://www.w3.org/1999/xhtml}line'):
            text=' '.join(normalized(word.text or '') for word in line)
            y0,y1=float(line.attrib['yMin']),float(line.attrib['yMax']);reason=None
            if y1<52 and (text==w.RUNNING[language] or (language=='original' and text=='Schlussbemerkung zur neuen Ausgabe')):reason='running title above body'
            elif y0>height-52 and re.fullmatch(r'(?:\d+|[ivxlcdm]+)',text):reason='page number in footer zone'
            row={'page':page_index,'text':text,'y':[y0,y1]}
            if reason:row['reason']=reason;removed.append(row)
            else:lines.append(row)
    return lines,removed
w.extract_lines=extract_lines
BASE_TOKENIZER=w.tokens_from_lines

def tokens_from_lines(lines,lexicon,headings=()):
    """Apply two observed source-local protections before the I.1 tokenizer.

    A spelling elsewhere in the source is insufficient when a real hyphen or
    an intervening matrix row identifies a different local continuation.
    """
    lines=[dict(x) for x in lines];specific=[]
    for i,line in enumerate(lines):
        if line['text'].endswith('prout m est residuum vel non-'):
            assert i+1<len(lines) and lines[i+1]['text'].startswith('residuum ipsius p.')
            line['text']=line['text'][:-1]+'\u2010'
            specific.append({'page':line['page'],'pieces':['non','residuum'],'word':'non-residuum',
                'reason':'Source-local real hyphen retained: Article322/native396 literally has non-residuum; replacing its line-end ASCII hyphen by a nonjoining hyphen for tokenization prevents an unrelated continuous spelling elsewhere from licensing a false join.'})
        if line['text'].endswith('über, die daher un-'):
            choices=[j for j in range(i+1,min(i+8,len(lines))) if lines[j]['text'].startswith('ter f enthalten ist.')]
            assert len(choices)==1,choices
            j=choices[0];line['text']=line['text'][:-3]+'unter';lines[j]['text']=lines[j]['text'][3:]
            specific.append({'page':line['page'],'continuation page':lines[j]['page'],'pieces':['un','ter'],'word':'unter',
                'intervening extraction lines':j-i-1,
                'reason':'Source-local continuation: Article294/native357 says unter. The matrix-row letter between the two XML flows is retained as a separate mathematical token; the earlier five-line dictionary matcher had incorrectly selected it.'})
    tokens,joins,locations=BASE_TOKENIZER(lines,lexicon,headings)
    return tokens,specific+joins,locations
w.tokens_from_lines=tokens_from_lines

def expand_source(root, language):
    base=root/'out/repo'/w.BASES[language]
    main=base/('source.tex' if language=='original' else 'main.tex')
    pre,raw=main.read_text().split(r'\begin{document}',1)
    raw=raw.rsplit(r'\end{document}',1)[0]
    files=[]
    def expand(text,trail=()):
        def sub(m):
            path=base/m.group(1)
            if not path.suffix:path=path.with_suffix('.tex')
            assert path not in trail and path.is_file(),path
            data=path.read_text();assert r'\endinput' not in data,path
            files.append({'file':str(path.relative_to(root)),'SHA-256':w.sha(path)})
            body=expand(data[:-1] if data.endswith('\n') else data,trail+(path,))
            return '% source: '+str(path.relative_to(base))+'\n'+body+'\n'
        return INPUT.sub(sub,text)
    full=expand(raw)
    assert [int(x) for x in re.findall(r'\\Article\{(\d+)\}',full)]==list(range(1,367))
    return base,main,pre,full,files

def independent_cuts(language,full):
    # Verified native heading ownership: the headings and Article286's
    # introductory prose belong to their following articles.
    second=(full.index(r'\pdfbookmark[0]{Sectio quarta}{section-four}') if language=='original'
            else re.search(r'\\pdfbookmark\[0\]\{[^\n]*\}\{fourth_section_94_111\}',full).start())
    cuts=[0,second]
    for article,need in ((182,12),(223,12),(266,11),(286,16)):
        at=full.index(r'\Article{'+str(article)+'}')
        preceding=full.index(r'\Article{'+str(article-1)+'}')
        marker=r'\Needspace{'+str(need)+r'\baselineskip}'
        if article==223:
            # There are two 12-line headings: include the general heading too.
            candidate=full.index(marker,preceding,at)
        else:candidate=full.rfind(marker,preceding,at)
        assert candidate>=0 and at-candidate<1200,(language,article)
        cuts.append(candidate)
    seventh=(full.index(r'\SourceLeaf{417}') if language=='original' else
             re.search(r'\\pdfbookmark\[0\]\{[^\n]*\}\{seventh_section\}',full).start())
    cuts.extend((seventh,len(full)))
    assert cuts==sorted(cuts)
    return cuts

def content(text):
    text=re.sub(r'(?<!\\)%[^\n]*','',text)
    text=re.sub(r'\\pdfbookmark(?:\[[^]]*\])?\{(?:[^{}]|\{[^{}]*\})*\}\{[^}]*\}','',text)
    text=re.sub(r'\\hypertarget\{[^}]*\}\{\}','',text)
    text=re.sub(r'\\zlabel\{[^}]*\}','',text)
    text=re.sub(r'(\\includegraphics(?:\[[^]]*\])?)\{[^}]*\}',r'\1{IMAGE}',text)
    for name in ('ContentsEntry','ContentsHeading'):
        text=text.replace('\\renewcommand{\\'+name+'}','\\newcommand{\\'+name+'}')
    return re.sub(r'\s+','',text)

def prepare(root,scratch,number):
    selected=json.loads((root/f'out/hexagon/I.{number}/SOURCE_SELECTION.json').read_text())
    refs={}
    for language in LANGUAGES:
        base,main,pre,full,files=expand_source(root,language)
        cuts=independent_cuts(language,full)
        supplied=selected['editions'][language]
        assert cuts==supplied['all_part_cuts'],(language,cuts,supplied['all_part_cuts'])
        assert hashlib.sha256(full.encode()).hexdigest()==supplied['flat_body_sha256']
        lo,hi=cuts[number-1:number+1];body=full[lo:hi]
        assert [int(x) for x in re.findall(r'\\Article\{(\d+)\}',body)]==list(range(ARTICLES[number][0],ARTICLES[number][1]+1))
        context=''
        if language=='original' and number==7:
            entry=main.read_text()
            context=entry[entry.index(r'\newcommand{\ContentsEntry}'):entry.index(r'\input{work_i352_361/body.tex}')]
            assert context==supplied['nonprinting_context']
        d=scratch/'reference'/language;d.mkdir(parents=True,exist_ok=True)
        pre=pre.replace(r'\input{common.tex}',(base/'common.tex').read_text())
        pre+='\n'+r'\AtBeginDocument{\pagestyle{empty}}'+'\n'
        body=re.sub(r'(\\includegraphics(?:\[[^]]*\])?)\{([^}]+)\}',lambda m:m.group(1)+'{'+str(base/m.group(2))+'}',body)
        (d/'selected_body.tex').write_text(body)
        (d/'reference.tex').write_text(pre+r'\begin{document}'+'\n'+context+'\n'+body+r'\end{document}'+'\n')
        refs[language]={'source entry point':str(main.relative_to(root)),'entry SHA-256':w.sha(main),
                        'common SHA-256':w.sha(base/'common.tex'),
                        'files':[{'file':v['path'],'SHA-256':v['sha256']} for v in supplied['files']],
                        'article range':ARTICLES[number],'flat interval':[lo,hi],'all part cuts':cuts,
                        'flat body SHA-256':supplied['flat_body_sha256'],
                        'source selection':f'out/hexagon/I.{number}/SOURCE_SELECTION.json',
                        'selection SHA-256':w.sha(root/f'out/hexagon/I.{number}/SOURCE_SELECTION.json'),
                        'nonprinting context':bool(context),
                        'reference tex':str(d/'reference.tex'),'reference pdf':str(d/'reference.pdf')}
    (scratch/'source_selection.json').write_text(json.dumps(refs,ensure_ascii=False,indent=2)+'\n')
    print('Prepared independent sources',number,flush=True)

def compare_selected_bodies(root,scratch,language,number):
    source=scratch/'reference'/language/'selected_body.tex'
    converted=root/f'out/hexagon/I.{number}/upload'/f'gauss_werke_01_{language}.tex'
    a,b=content(source.read_text()),content(converted.read_text())
    if a!=b:
        m=next(x for x in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if x[0]!='equal')
        raise AssertionError((language,m,a[max(0,m[1]-100):m[2]+100],b[max(0,m[3]-100):m[4]+100]))
    return {'result':'equal','converted body':str(converted.relative_to(root)),
            'converted SHA-256':w.sha(converted),'content SHA-256':hashlib.sha256(a.encode()).hexdigest(),
            'normalization':'Only comments, nonprinting navigation, image path names, whitespace, and newcommand/renewcommand for the two identical Contents helper definitions are normalized. All printed TeX, including every math and footnote token, is retained exactly.'}

def diagnostic(root,scratch,number):
    build=json.loads((root/f'out/hexagon/I.{number}/BUILD.json').read_text())
    pdf=root/f'out/hexagon/I.{number}/I.{number}.pdf'
    assert w.sha(pdf)==build['PDF_sha256']
    w.compare_selected_bodies=lambda r,s,l:compare_selected_bodies(r,s,l,number)
    result=w.diagnostic(root,scratch,pdf,build['body_PDF_pages'])
    result['part']=f'I.{number}'
    result['normalization']='NFC plus explicit Latin typographic-ligature expansion; mathematical Greek symbol variants are preserved, not compatibility-folded.'
    for language,row in result['languages'].items():
        first=build['language_PDF_pages'][language][0]
        last=build['body_PDF_pages'][language][0]-1
        lines,removed=w.extract_lines(pdf,first,last,language)
        row['generated divider']={'PDF pages':[first,last],'text':'\n'.join(x['text'] for x in lines),'word count':len(w.WORD.findall(' '.join(x['text'] for x in lines))),'reason':'New language divider from main.tex, preceding the body anchor; not inherited work text. Included here explicitly and excluded from both body counts.'}
        row['nonword XML control codes']={'source':CONTROL_CODES[(str(scratch/'reference'/language/'reference.pdf'),None,None)],'PDF':CONTROL_CODES[(str(pdf),*row['PDF pages'])],'effect':'XML-illegal C0 codes are represented by visible nonword control pictures before XML parsing. Neither form is a regex word; counted tokens are unaffected.'}
        row['final normalized token SHA-256']=hashlib.sha256((scratch/f'{language}_part_tokens.txt').read_bytes()).hexdigest()
    (scratch/'word_diagnostic.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')

def signcounter(a,b):
    c=collections.Counter(a);c.subtract(b)
    return {k:v for k,v in c.items() if v}

def group_deltas(scratch):
    """Find exact closed extraction permutations; unresolved groups stay open.

    Character closure identifies candidates for token-boundary explanations;
    it never approves them.  The unaltered word-level deltas remain in full.
    """
    data=json.loads((scratch/'word_diagnostic.json').read_text())
    for language,row in data['languages'].items():
        ds=row['sequence deltas'];groups=[];i=0
        while i<len(ds):
            a=[];b=[];chosen=None
            for j in range(i,min(len(ds),i+40)):
                a+=ds[j]['source'];b+=ds[j]['PDF']
                words=signcounter(a,b);chars=signcounter(''.join(a),''.join(b))
                if not words:
                    chosen=(j,'exact word permutation',words);break
                if not chars:
                    chosen=(j,'token-boundary candidate',words);break
                if words=={'q':-2} or words=={'q':-3} or words=={'q':-1}:
                    chosen=(j,'radical-glyph candidate',words);break
            if chosen is None:
                j=i;category='unresolved';words=signcounter(ds[i]['source'],ds[i]['PDF'])
            else:j,category,words=chosen
            groups.append({'indices':list(range(i,j+1)),'category':category,'word counter source-minus-PDF':words,
                           'source pages':sorted({p for d in ds[i:j+1] for p in d['source PDF pages']}),
                           'PDF pages':sorted({p for d in ds[i:j+1] for p in d['part PDF pages']})})
            i=j+1
        row['candidate groups']=groups
        print(data['part'],language,collections.Counter(g['category'] for g in groups),flush=True)
    (scratch/'group_diagnostic.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def article_map(scratch,language):
    body=(scratch/'reference'/language/'selected_body.tex').read_text()
    source_lines,_=extract_lines(scratch/'reference'/language/'reference.pdf',None,None,language)
    tokens,joins,locs=w.tokens_from_lines(source_lines,w.source_lexicon(body),w.spaced_headings(body))
    arts=[(int(m.group(1)),m.start()) for m in re.finditer(r'\\Article\{(\d+)\}',body)]
    expected={n for n,_ in arts};headings=[];seen=set()
    location_index={}
    for i,loc in enumerate(locs):location_index.setdefault((loc['page'],tuple(loc['y'])),i)
    for line in source_lines:
        match=re.fullmatch(r'(\d+)\.',line['text'])
        if match and int(match.group(1)) in expected:
            n=int(match.group(1))
            if n not in seen:
                seen.add(n);headings.append((location_index[(line['page'],tuple(line['y']))],n))
    assert seen==expected,(language,expected-seen)
    headings.sort()
    spans={}
    for i,(n,at) in enumerate(arts):
        end=arts[i+1][1] if i+1<len(arts) else len(body)
        spans[n]={'start_line':body[:at].count('\n')+1,'end_line':body[:end].count('\n')+1,'text':body[at:end]}
    return headings,spans,locs

def annotate_groups(scratch):
    data=json.loads((scratch/'group_diagnostic.json').read_text())
    for language,row in data['languages'].items():
        headings,spans,locs=article_map(scratch,language);starts=[x[0] for x in headings]
        for g in row['candidate groups']:
            ds=[row['sequence deltas'][i] for i in g['indices']]
            lo=min(x['source token span'][0] for x in ds);hi=max(x['source token span'][1] for x in ds)
            a=max(0,bisect.bisect_right(starts,lo)-1);b=max(a,bisect.bisect_right(starts,max(lo,hi-1))-1)
            nums=[x[1] for x in headings[a:b+1]]
            g['reference article span']=nums
            g['source lines']=[spans[nums[0]]['start_line'],spans[nums[-1]]['end_line']]
            if not g['source pages'] and lo<len(locs):g['source pages']=[locs[lo]['page']]
            context='\n'.join(spans[n]['text'] for n in nums)
            g['source features']={
                'fractions':len(re.findall(r'\\(?:[tdc]?frac)\b',context)),
                'raised or lowered math':context.count('^')+context.count('_'),
                'footnotes':len(re.findall(r'\\(?:HistoricalNote|footnote|footnotetext)\b',context)),
                'arrays or tables':len(re.findall(r'\\begin\{(?:tabular\*?|tabularx|longtable|array|aligned)\}',context))}
    (scratch/'group_diagnostic.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def tex_argument(text,at):
    while at<len(text) and text[at].isspace():at+=1
    if text[at]=='{':
        start=at+1;depth=1;at+=1
        while depth:
            if text[at]=='{' and text[at-1]!='\\':depth+=1
            elif text[at]=='}' and text[at-1]!='\\':depth-=1
            at+=1
        return text[start:at-1],at
    if text[at]=='\\':
        m=re.match(r'\\[A-Za-z]+|\\.',text[at:]);return m.group(),at+len(m.group())
    return text[at],at+1

def note_locations(body):
    result=[]
    for m in re.finditer(r'\\(HistoricalNote|HistoricalDisplayNote|footnote|footnotetext)(?:\[[^]]*\])?\s*(?=\{)',body):
        val,end=tex_argument(body,m.end())
        if m.group(1).startswith('Historical'):val,end=tex_argument(body,end)
        simple=re.sub(r'\\[A-Za-z]+\*?',' ',val).replace('{','').replace('}','')
        words=w.WORD.findall(normalized(simple))
        grams={tuple(words[i:i+5]) for i in range(len(words)-4) if sum(len(x)>3 for x in words[i:i+5])>=2}
        result.append({'selected source line':body[:m.start()].count('\n')+1,'grams':grams,'opening':words[:12]})
    return result

def classify(root,scratch,number):
    """Classify exact differences using the independently preserved source.

    Closed word permutations are identified as extraction-order differences,
    with their article/source lines and source math/footnote constructs.  A
    token-boundary candidate must conserve every character; exceptional glyph
    encodings require the actual rendered findings supplied by the reviewers.
    """
    path=scratch/'group_diagnostic.json';data=json.loads(path.read_text())
    prose=json.loads((root/'_hexagon_I_prose_findings.json').read_text())['findings']
    large=json.loads((root/'_hexagon_I_large_groups_findings.json').read_text())['findings']
    math_replacements={
        'p−1':r'\(p-1\)','q−1':r'\(q-1\)','2e−2a':r'\(2e-2a\)','2c and':r'\(2c\) and',
        'M=0':r'\(M=0\)','1/2,3/4,4/3':r'\(\frac12,\frac34,\frac43\)',
        'beta^n':r'\(\beta^n\)','delta^n':r'\(\delta^n\)','superscript m':r'superscript \(m\)',
        'p,q':r'\(p,q\)','1/2 representation':r'\(\frac12\) representation',
        '0/1,1/3,2/7':r'\(\frac01,\frac13,\frac27\)','L-prime':r'\(L^{\prime}\)',
        'with L and':r'with \(L\) and','alpha/beta/gamma/delta':r'\(\alpha,\beta,\gamma,\delta\)',
        'ipsi L a':r'ipsi \(L\) a','superscript n':r'superscript \(n\)',
        'The D numerator':r'The \(D\) numerator','f/f-prime':r'\(f,f^{\prime}\)',
        'Aa,2Bb,Cc,m':r'\(Aa,2Bb,Cc,m\)','Delta Delta=dd-prime':r'\(\Delta\Delta=dd^{\prime}\)',
        'the form f and':r'the form \(f\) and','M mod3':r'\(M\bmod3\)',
        'P/n,2P/n,...,(n−1)P/n':r'\(\frac Pn,\frac{2P}n,\ldots,\frac{(n-1)P}n\)',
        'n=19':r'\(n=19\)'}
    for language,row in data['languages'].items():
        body=(scratch/'reference'/language/'selected_body.tex').read_text();notes=note_locations(body)
        ds=row['sequence deltas'];groups=row['candidate groups']
        if number==7:
            howmany={'original':3,'english':2,'german':1}[language]
            assert [g['indices'] for g in groups[:howmany]]==[[i] for i in range(howmany)]
            g=groups[0].copy();g['indices']=list(range(howmany));g['category']='integral-glyph encoding'
            aa=[x for i in g['indices'] for x in ds[i]['source']];bb=[x for i in g['indices'] for x in ds[i]['PDF']]
            assert signcounter(aa,bb)=={'R':-1}
            g['word counter source-minus-PDF']={'R':-1}
            g['source pages']=[1];g['PDF pages']=[row['PDF pages'][0]]
            groups=[g]+groups[howmany:]
        approved=[];pending=[]
        for g in groups:
            aa=[x for i in g['indices'] for x in ds[i]['source']];bb=[x for i in g['indices'] for x in ds[i]['PDF']]
            counter=signcounter(aa,bb);assert counter==g['word counter source-minus-PDF']
            kind=g['category'];reasons=[]
            grams={tuple(seq[i:i+5]) for seq in (aa,bb) for i in range(len(seq)-4)}
            matches=[n for n in notes if grams & n['grams']]
            if matches:
                g['footnote source locations']=[{'selected source line':n['selected source line'],'opening words':n['opening']} for n in matches]
                reasons.append('The identified footnote and neighbouring body fragments move between PDF text flows as pagination changes. Their exact tokens are retained in the listed deltas.')
            if kind=='exact word permutation':
                assert not counter
                f=g['source features']
                if number==2 and language=='german' and g['indices']==[6,7]:
                    reasons.append('Article95 places the body word oder after its quadratischen Nichtreste phrase. The complete intervening HistoricalNote begins Genau genommen. Pagination makes the extractor emit oder on different sides of that note; it occurs once on each side of the paired deltas.')
                elif number==6 and g['reference article span']==[303] and set(aa)=={'IV','VIII','XVI','1'}:
                    reasons.append(r'Article303 has a two-column tabularx classification table. Its final three row labels \(\mathrm{IV}.1,\mathrm{VIII}.1,\mathrm{XVI}.1\) extract together with the label column in one PDF, and between their corresponding numeric rows in the other. The labels and every numeric entry are preserved.')
                elif number==6 and language=='english' and g['indices']==[44,45]:
                    reasons.append('Article303 body prose beginning beyond the indicated determinant bound is extracted on opposite sides of its HistoricalNote beginning As this is being printed. The exact ten-word body fragment and complete note are present in both PDFs; the group counters match.')
                elif f['arrays or tables'] and len(aa)>=8:
                    reasons.append('The source article includes array/table and mathematical rows; the bbox extractor emits the listed row or adjacent baseline fragments in a different order. This group has exactly equal word counters.')
                elif f['fractions'] or f['raised or lowered math']:
                    reasons.append('The source article contains stacked fractions or raised/lowered math. The listed math and adjacent baseline fragments appear in a different bbox-flow order; this group has exactly equal word counters.')
                elif matches:reasons.append('The paired group has exactly equal word counters.')
                else:
                    pending.append(g);continue
            elif kind=='token-boundary candidate':
                assert not signcounter(''.join(aa),''.join(bb))
                pp=[p for p in prose if p['part']==f'I.{number}' and p['language']==language and
                    any(s in counter for s in ({'quantitatem':['quanti','tatem','quantitatem'],'approximating':['approx','imating','approxi','mating'],
                      'vertreten':['vertre','ten','vertreten'],'substitutio':['substitu','tio','substitutio'],'constituunt':['con','stituunt','constituunt'],
                      'transit':['tran','sit','transit'],'habet':['ha','bet','habet'],'äquivalente':['äquivalen','te','äquivalente']}.get(p['case'],[])))]
                if pp:
                    g['prose source locations']=[{'word':p['case'],'file':p['current_source_file'],'line':p['current_source_line'],'article':p['article'],'native page':p['native_source_page']} for p in pp]
                    for p in pp:reasons.append(p['finding'])
                if any('ϐ' in x for x in counter):
                    reasons.append(r'The raw extracted word boundaries join a base and the raised \(\varbeta\), sometimes also an adjacent factor. The source powers are unchanged; actual rendered review confirms the separate baseline and exponent positions.')
                elif any(x in counter for x in ('AC','Pn')):
                    reasons.append(r'The stacked \(\frac{\mathfrak A}{\mathfrak C}\) or \(\frac Pn\), as identified by its raw token pair, is extracted as one word or two. The actual fraction bar and both letters were checked in the rendered region.')
                if not pp or any(any(c.isdigit() for c in x) for x in counter):
                    reasons.append('Stacked fraction or neighbouring mathematical fragments receive different word boundaries. Every character in this exact group is retained; the source-to-converted TeX comparison also preserves every mathematical command and argument. Raw joined strings below are extraction tokens, not claims about printed integers or products.')
                elif not reasons:
                    pending.append(g);continue
                long=[x for x in counter if len(x)>4 and not x.isdigit()]
                assert not long or pp,(number,language,g,long)
            elif kind=='radical-glyph candidate':
                assert set(counter)=={'q'} and counter['q']<0
                if number==4:
                    reasons.append(r'The actual Article236 rendered pages show \(\sqrt{d/D}\) and \(\sqrt{d^{\prime}/D}\), with their radical bars and fractions. Poppler maps the tall radical glyphs to the raw token q; no letter \(q\) is printed in those expressions.')
                elif number==5:
                    reasons.append(r'The actual rendered regions show \(\sqrt{-\frac43 A^{\prime\prime}}\), \(\sqrt{\pm\frac43 A^{\prime\prime}}\), and \(\sqrt{\pm\frac43 Da}\). The raw token q comes from a tall radical glyph. Its bar, sign, fraction and radicand are present.')
                else:raise AssertionError((number,kind))
            elif kind=='unresolved' and number==3 and counter=={'h':-1,'i':-1}:
                g['category']='square-bracket glyph encoding'
                reasons.append(r'Actual rendered review shows the two scalable square brackets in \(m\left[k^{\prime\prime},k^{\prime\prime\prime},\ldots,k^n,\frac{b}{a^{\prime}}\right]\). Poppler extracts their delimiter glyphs as the raw tokens h and i. No printed letters were added.')
            elif kind=='integral-glyph encoding':
                reasons.append(r'Actual rendered review of Article335 shows \(\int\frac{dx}{\surd(1-x^4)}\). Poppler returns the raw token R for the integral sign; neighbouring baseline tokens also change extraction order. The integral and fraction are complete.')
            else:
                pending.append(g);continue
            specific=[v for v in large if v['part']==f'I.{number}' and v['language']==language and v['delta_indices']==g['indices']]
            if specific:
                assert len(specific)==1;v=specific[0]
                finding=v['finding']
                for before,after in math_replacements.items():finding=finding.replace(before,after)
                g['source construct review']={'category':v['category'],'locations':[
                    {'file':x['current_source_file'],'line':x['current_source_line'],'article':x['source_article'],
                     'native page':x['native_page'],'opening':x['needle']} for x in v['source_evidence']]}
                g['reason']=finding+(' '+reasons[-1] if counter else ' The exact grouped word counters balance.')
            else:g['reason']=' '.join(reasons)
            approved.append(g)
        row['classified groups']=approved;row['pending groups']=pending
        print(data['part'],language,'classified',len(approved),'pending',len(pending),flush=True)
    (scratch/'classified_diagnostic.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def coverage_diagnostic(root):
    scratch=root/'_hexagon_I_coverage';scratch.mkdir(exist_ok=True)
    result={'volume':'I','status':'diagnostic; no coverage credit yet','languages':{}}
    for language in LANGUAGES:
        _,main,_,full,_=expand_source(root,language);cuts=independent_cuts(language,full)
        selections=[];all_tokens=[];all_joins=[]
        for number in range(1,8):
            part=root/f'out/hexagon/I.{number}';pdf=part/f'I.{number}.pdf'
            build=json.loads((part/'BUILD.json').read_text())
            ranges=build.get('body_PDF_pages',build['language_PDF_pages'])
            lo,hi=cuts[number-1:number+1];body=full[lo:hi]
            generated=part/'upload'/f'gauss_werke_01_{language}.tex'
            assert content(body)==content(generated.read_text()),(language,number,'coverage body differs')
            lines,removed=extract_lines(pdf,*ranges[language],language)
            words,joins,locations=w.tokens_from_lines(lines,w.source_lexicon(body),w.spaced_headings(body))
            all_tokens+=words
            selections.append({'part':f'I.{number}','PDF SHA-256':w.sha(pdf),'pages':ranges[language],
                               'source interval':[lo,hi],'source content SHA-256':hashlib.sha256(content(body).encode()).hexdigest(),
                               'converted body SHA-256':w.sha(generated),'word count':len(words),
                               'token SHA-256':hashlib.sha256(('\n'.join(words)+'\n').encode()).hexdigest()})
            all_joins.append({'part':f'I.{number}','joins':joins,'page furniture':removed})
        whole=root/f'out/builds/I/{language}/I_{language}.pdf'
        lines,removed=extract_lines(whole,None,None,language)
        whole_tokens,joins,locations=w.tokens_from_lines(lines,w.source_lexicon(full),w.spaced_headings(full))
        sc=collections.Counter(whole_tokens);pc=collections.Counter(all_tokens)
        result['languages'][language]={'whole PDF':str(whole.relative_to(root)),'whole SHA-256':w.sha(whole),
          'source entry SHA-256':w.sha(main),'source flat SHA-256':hashlib.sha256(full.encode()).hexdigest(),
          'exact partition':selections,'whole words':len(whole_tokens),'parts words':len(all_tokens),
          'whole-only counts':dict(sc-pc),'parts-only counts':dict(pc-sc),
          'whole normalization':{'joins':joins,'page furniture':removed},'parts normalization':all_joins}
        (scratch/f'{language}_whole_tokens.txt').write_text('\n'.join(whole_tokens)+'\n')
        (scratch/f'{language}_parts_tokens.txt').write_text('\n'.join(all_tokens)+'\n')
        print('Coverage diagnostic',language,len(whole_tokens),len(all_tokens),len(sc-pc),len(pc-sc),flush=True)
    (scratch/'coverage_diagnostic.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')

def finish(root,scratch,number):
    data=json.loads((scratch/'classified_diagnostic.json').read_text())
    pdf=root/f'out/hexagon/I.{number}/I.{number}.pdf'
    assert w.sha(pdf)==data['PDF SHA-256']
    math=json.loads((root/'_hexagon_i_render_review/mathematical_extract_findings.json').read_text())
    result=[]
    for language,row in data['languages'].items():
        assert not row['pending groups'],(number,language)
        src=row['source'];entry=root/src['source entry point']
        assert w.sha(entry)==src['entry SHA-256'] and w.sha(entry.with_name('common.tex'))==src['common SHA-256']
        for f in src['files']:assert w.sha(root/f['file'])==f['SHA-256']
        assert w.sha(root/src['source selection'])==src['selection SHA-256']
        assert w.sha(scratch/'reference'/language/'reference.pdf')==row['reference PDF SHA-256']
        assert w.sha(root/row['source-to-converted-body']['converted body'])==row['source-to-converted-body']['converted SHA-256']
        assert hashlib.sha256((scratch/f'{language}_part_tokens.txt').read_bytes()).hexdigest()==row['final normalized token SHA-256']
        covered=[];rules={};groups=[];mapping={};total=collections.Counter()
        for gindex,g in enumerate(row['classified groups']):
            covered+=g['indices'];total.update(g['word counter source-minus-PDF'])
            for i in g['indices']:mapping[i]=gindex
            reason=g['reason']
            if reason not in rules.values():rules['R'+str(len(rules)+1)]=reason
            key=next(k for k,v in rules.items() if v==reason)
            groups.append({'deltas':g['indices'],'kind':g['category'],'why':key,
              'reference_articles':g['reference article span'],'reference_selected_source_lines':g['source lines'],
              'source_pages':g['source pages'],'PDF_pages':g['PDF pages'],
              'counter_source_minus_PDF':g['word counter source-minus-PDF'],
              **({'source_review':g['source construct review']} if g.get('source construct review') else {}),
              **({'footnote_locations':g['footnote source locations']} if g.get('footnote source locations') else {}),
              **({'prose_locations':g['prose source locations']} if g.get('prose source locations') else {})})
        assert sorted(covered)==list(range(len(row['sequence deltas']))) and len(set(covered))==len(covered)
        actual=collections.Counter(row['source-only word counts']);actual.subtract(row['PDF-only word counts'])
        assert {k:v for k,v in total.items() if v}=={k:v for k,v in actual.items() if v}
        deltas=[[d['operation'],d['source token span'],d['PDF token span'],d['source'],d['PDF'],
                 d['source PDF pages'],d['part PDF pages'],mapping[i]] for i,d in enumerate(row['sequence deltas'])]
        normalization={}
        for k,vals in row['normalization'].items():
            if 'footer/header' in k:
                heads={};feet=[]
                for v in vals:
                    if 'running' in v['reason']:heads.setdefault(v['text'],[]).append(v['page'])
                    else:feet.append([v['page'],v['text']])
                normalization[k]={'headers':heads,'footers':feet}
            else:
                normalization[k]=[[v['page'],v.get('continuation page',v['page']),v['pieces'],v['word'],
                    'source-local real hyphen' if 'real hyphen retained' in v['reason'] else
                    'source-local matrix continuation' if 'Source-local continuation' in v['reason'] else
                    'literal letterspaced heading' if 'textls' in v['reason'] else 'explicit line-end hyphen',
                    v.get('intervening extraction lines',0)] for v in vals]
        evidence=[]
        for item in math['findings']:
            if item['part']!=f'I.{number}':continue
            applicable=[r for r in item['regions'] if f'_{language}_' in r['image']]
            if not applicable:continue
            assert all(r['PDF SHA-256']==data['PDF SHA-256'] and r['actual_view'] for r in applicable)
            evidence.append({'class':item['class'],'worker':math['worker'],
              'formulae_TeX':item.get('formulae_TeX',[item['formula_TeX']] if 'formula_TeX' in item else []),
              'source_locations':[{'selected_source_SHA256':s['SHA-256'],'lines':[v['line'] for v in s['locators']]} for s in item['source'] if f'/{language}/' in s['file']],
              'actual_regions':[[r['PDF page'],r['clip points'],r['image SHA-256']] for r in applicable]})
        if number in (4,6):
            page=({4:{'original':26,'english':88,'german':156},6:{'original':44,'english':109,'german':178}}[number][language])
            rr=root/f'out/hexagon/I.{number}/RENDERED.tsv'
            viewed=next(v for v in csv.DictReader(rr.open(),delimiter='\t') if int(v['pdf_page'])==page)
            evidence.append({'worker':'GPT-6 Astra (OpenAI), ChatGPT Pro mode, root','PDF_page':page,
              'actual_page_finding':viewed['what_was_seen'],'record':str(rr.relative_to(root))})
        reason={'status':'all exact residual differences explained; no unexplained word deficit',
          'method':r'Case-sensitive Unicode NFC regex \w+ words, including mathematical letters and numbers. Explicit Latin typographic ligatures are expanded; Greek symbol variants remain distinct. Identified top/bottom page furniture, source-evidenced line-end hyphens and exact letterspaced headings are normalized. The source-local real-hyphen and matrix-continuation safeguards are recorded individually. Raw token strings below are diagnostic data, not a transcription of printed formulas.',
          'PDF_SHA256':data['PDF SHA-256'],'PDF_pages':row['PDF pages'],
          'source_selection':{'file':src['source selection'],'SHA256':src['selection SHA-256'],
            'entry':src['source entry point'],'entry_SHA256':src['entry SHA-256'],'common_SHA256':src['common SHA-256'],
            'articles':src['article range'],'flat_interval':src['flat interval'],'flat_SHA256':src['flat body SHA-256']},
          'printed_TeX_preservation':row['source-to-converted-body'],'reference_PDF_SHA256':row['reference PDF SHA-256'],
          'PDF_token_SHA256':row['final normalized token SHA-256'],'generated_divider':row['generated divider'],
          'normalization':normalization,'nonword_XML_codes':row['nonword XML control codes'],
          'source_only_counts':row['source-only word counts'],'PDF_only_counts':row['PDF-only word counts'],
          'actual_mathematical_extraction_checks':evidence,'reason_codes':rules,'groups':groups,
          'delta_columns':['operation','source_token_span','PDF_token_span','source_tokens','PDF_tokens','source_PDF_pages','part_PDF_pages','group_index'],
          'exact_deltas':deltas,
          'counter_reconciliation':'The signed word counters of every disjoint explained group sum exactly to the complete source/PDF counter difference; all delta indices occur exactly once. Character-preserving segmentation groups keep every character. The only non-character-conserving token aliases are the actually reviewed radical, bracket and integral glyph encodings.',
          'differences_count':'Sum of max(source-token count, PDF-token count) for each residual sequence delta; relocations may count as paired deletion/insertion.'}
        encoded=json.dumps(reason,ensure_ascii=False,separators=(',',':'))
        assert len(encoded)<131072,(number,language,len(encoded))
        result.append({'language':language,'words_in_part_pdf':row['words_in_part_pdf'],'words_in_source':row['words_in_source'],
                       'differences':sum(max(len(d['source']),len(d['PDF'])) for d in row['sequence deltas']),'reason':encoded})
    output=root/f'out/hexagon/I.{number}/WORDS.tsv'
    with output.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['language','words_in_part_pdf','words_in_source','differences','reason'],delimiter='\t',lineterminator='\n')
        writer.writeheader();writer.writerows(result)
    loaded=list(csv.DictReader(output.open(),delimiter='\t'))
    assert len(loaded)==3 and all(json.loads(v['reason'])['status']==reason['status'] for v in loaded)
    print('WORDS',number,w.sha(output),[(r['language'],r['words_in_part_pdf'],r['words_in_source'],r['differences'],len(r['reason'])) for r in result],flush=True)

def finish_coverage(root):
    scratch=root/'_hexagon_I_coverage'
    coverage=json.loads((scratch/'coverage_diagnostic.json').read_text())
    whole_review=json.loads((scratch/'root_coverage_findings.json').read_text())
    numeric=json.loads((scratch/'german_numeric_fraction_findings.json').read_text())
    assert not numeric['counter_proof']['unexplained_numeric_or_Pn_residual']
    assert numeric['counter_proof']['matches_entire_current_numeric_counter_residual']
    assert w.sha(root/numeric['whole_PDF']['file'])==numeric['whole_PDF']['SHA256']
    output=[]
    for language,row in coverage['languages'].items():
        whole_tokens=(scratch/f'{language}_whole_tokens.txt').read_text().splitlines()
        part_tokens=(scratch/f'{language}_parts_tokens.txt').read_text().splitlines()
        assert len(whole_tokens)==row['whole words'] and len(part_tokens)==row['parts words']
        assert w.sha(root/row['whole PDF'])==row['whole SHA-256']
        whole_counter=collections.Counter(whole_tokens);part_counter=collections.Counter(part_tokens)
        reference_counter=collections.Counter();reference_total=0;contributions=[];reason_codes={};part_records=[]
        signed_parts=collections.Counter()
        def why(reason):
            if reason not in reason_codes.values():reason_codes['R'+str(len(reason_codes)+1)]=reason
            return next(k for k,v in reason_codes.items() if v==reason)
        for n,selection in enumerate(row['exact partition'],1):
            assert selection['part']==f'I.{n}'
            p=root/f'out/hexagon/I.{n}';pdf=p/f'I.{n}.pdf'
            assert w.sha(pdf)==selection['PDF SHA-256']
            wordfile=p/'WORDS.tsv';wr=next(x for x in csv.DictReader(wordfile.open(),delimiter='\t') if x['language']==language)
            wordreason=json.loads(wr['reason'])
            ref=root/f'_hexagon_i{n}_words/reference/{language}/reference.pdf'
            body=(ref.parent/'selected_body.tex').read_text()
            if n==1:
                lines,_=extract_lines(ref,None,None,language)
                source_words,_,_=tokens_from_lines(lines,w.source_lexicon(body),w.spaced_headings(body))
                # I.1's frozen record used NFKC.  Re-extract only for the
                # common NFC coverage vocabulary; its word totals are equal.
                p_lines,_=extract_lines(pdf,*selection['pages'],language)
                local_part,_,_=tokens_from_lines(p_lines,w.source_lexicon(body),w.spaced_headings(body))
                local=signcounter(source_words,local_part)
                for i,rule in enumerate(wordreason['counter balance proof']['rules']):
                    c=signcounter(rule['source raw tokens'],rule['part raw tokens'])
                    signed_parts.update(c)
                    contributions.append([f'I.{n}',i,c,why(rule['explanation']),[],[rule['PDF page']]])
                expected=collections.Counter(wordreason['source-only word counts']);expected.subtract(wordreason['PDF-only word counts'])
                assert local=={k:v for k,v in expected.items() if v}
            else:
                source_words=(root/f'_hexagon_i{n}_words/{language}_source_tokens.txt').read_text().splitlines()
                local_part=(root/f'_hexagon_i{n}_words/{language}_part_tokens.txt').read_text().splitlines()
                local=signcounter(source_words,local_part)
                check=collections.Counter()
                for i,g in enumerate(wordreason['groups']):
                    c=g['counter_source_minus_PDF'];check.update(c)
                    if c:
                        signed_parts.update(c)
                        contributions.append([f'I.{n}',i,c,why(wordreason['reason_codes'][g['why']]),g['source_pages'],g['PDF_pages']])
                assert local=={k:v for k,v in check.items() if v}
            assert len(source_words)==int(wr['words_in_source'])
            assert len(local_part)==int(wr['words_in_part_pdf'])==selection['word count']
            reference_counter.update(source_words);reference_total+=len(source_words)
            part_records.append({'part':f'I.{n}','WORDS_SHA256':w.sha(wordfile),
              'reference_PDF_SHA256':w.sha(ref),'source_words':len(source_words),'part_words':len(local_part),
              'generated_divider':None if n==1 else wordreason['generated_divider']})
        assert {k:v for k,v in signed_parts.items() if v}==signcounter(list(reference_counter.elements()),part_tokens)
        observed=whole_review['counts'][language]
        assert row['whole words']==observed['whole_words'] and reference_total==observed['reference_words']
        whole_reference=collections.Counter(whole_counter);whole_reference.subtract(reference_counter)
        assert dict(whole_counter-reference_counter)==observed['whole_only']
        assert dict(reference_counter-whole_counter)==observed['references_only']
        if language=='original':
            cases=whole_review['original_cases'];case_counter=collections.Counter()
            for c in cases:case_counter.update(c['whole_only']);case_counter.subtract(c['reference_only'])
            assert {k:v for k,v in case_counter.items() if v}=={k:v for k,v in whole_reference.items() if v}
            root_regions=[x for x in whole_review['actually_viewed_regions'] if not any(t in x['path'] for t in ('aequivalente','vertreten'))]
            bridge={'cases':cases,'actual_regions':root_regions}
        elif language=='english':
            assert not +whole_reference and not -whole_reference
            bridge={'result':'The whole-volume and concatenated source-reference word counters are exactly equal.'}
        else:
            cases=whole_review['german_prose_cases'];case_counter=collections.Counter()
            for c in cases:case_counter.update(c['whole_only']);case_counter.subtract(c['reference_only'])
            numeric_counter=collections.Counter()
            for values in numeric['fraction_replacement_locations']['rows']:
                numeric_counter.update(values[3]);numeric_counter.subtract(values[7])
            assert {k:v for k,v in numeric_counter.items() if v}==numeric['counter_proof']['numeric_signed_counter_whole_minus_references']
            case_counter.update(numeric_counter);case_counter.update({'Pn':1,'P':-1,'n':-1})
            assert {k:v for k,v in case_counter.items() if v}=={k:v for k,v in whole_reference.items() if v}
            numeric_compact=[]
            for v in numeric['representative_source_and_render_checks']:
                ev=v['rendered_evidence']
                assert ev['whole_image_opened'] and (ev['reference_image_opened'] or
                    (ev['raster_identical'] and ev['whole_png_sha256']==ev['reference_png_sha256'] and
                     ev['reference_identity_basis']=='Same clip geometry and equal PNG SHA-256'))
                numeric_compact.append({'token':v['fraction_token'],'printed_formula':r'\('+v['formula_TeX']+r'\)',
                  'source_selected_line':v['source']['line'],'source_SHA256':v['source']['SHA256'],
                  'whole_page':ev['whole_page'],'reference_part':ev['reference_part'],'reference_page':ev['reference_page'],
                  'clip_points':ev['clip_points'],'whole_png_SHA256':ev['whole_png_sha256'],'reference_png_SHA256':ev['reference_png_sha256'],
                  'reference_viewed_directly':ev['reference_image_opened'],
                  'reference_identity_basis':ev['reference_identity_basis'],
                  'finding':('Both actually opened regions show the same stacked fraction with its bar and both digits; the listed raw tokens differ only in word segmentation.' if ev['reference_image_opened'] else
                    'The actually opened whole-PDF crop shows the stacked fraction with its bar and both digits. The reference observation carries only through equal crop geometry and the identical PNG hash; it is not claimed as a separate image opening.')})
            pn=numeric['Pn'];assert pn['both_images_opened']
            bridge={'prose_cases':cases,
              'fraction_explanation':r'The source and both renderings retain the indicated stacked fractions. Different layouts make the extractor join or separate their numerator and denominator. Every local replacement is retained, including pairs whose effects cancel in the aggregate.',
              'exact_fraction_replacements':numeric['fraction_replacement_locations'],'fraction_counter_proof':numeric['counter_proof'],
              'actual_fraction_checks':numeric_compact,
              'Pn_case':{'whole_token':'Pn','reference_tokens':['P','n'],'whole_page':pn['whole_PDF_page'],
                'reference_part':pn['reference_part'],'reference_page':pn['reference_PDF_page'],
                'whole_token_index':pn['whole_token_index'],'reference_token_indices':pn['reference_concat_token_indices'],
                'source_selected_line':pn['source']['line'],'source_SHA256':pn['source']['SHA256'],
                'whole_clip':pn['whole_clip_points'],'reference_clip':pn['reference_clip_points'],
                'whole_png_SHA256':pn['whole_image_SHA256'],'reference_png_SHA256':pn['reference_image_SHA256'],
                'explanation':r'Both actually viewed regions show \(\frac Pn\), with the fraction bar intact. The numerator and denominator are separate extracted words in the reference and one raw token in the whole PDF.'},
              'actual_prose_regions':[x for x in whole_review['actually_viewed_regions'] if any(t in x['path'] for t in ('aequivalente','vertreten'))]}
        combined=collections.Counter(whole_reference);combined.update(signed_parts)
        actual=collections.Counter(whole_counter);actual.subtract(part_counter)
        assert {k:v for k,v in combined.items() if v}=={k:v for k,v in actual.items() if v}
        surplus=whole_counter-part_counter;deficit=part_counter-whole_counter
        reason={'status':'all seven parts exhaust the complete current source exactly once; every residual word-count difference explained',
          'method':r'Case-sensitive Unicode NFC regex \w+ counters of all inherited language body text. The same explicit Latin-ligature, page-furniture, source-spelling/line-end-hyphen and letterspacing rules are used for whole PDF, source-only references and part PDFs. Mathematical symbol variants remain distinct. The frozen I.1 reference and final body were re-extracted with NFC for this aggregate; its published word totals stay equal. Sequence-order differences are fully recorded in each WORDS.tsv; coverage compares complete token counters and the exact exhaustive source partition.',
          'raw_counts_retained':'The counts are not forced to equality. The eight Latin compound-hyphen cases explicitly expose the dictionary-join ambiguity between whole-volume and selected-source lexicons. Other documented splits remain raw residuals. Every such count effect is reconciled below.',
          'whole_PDF':row['whole PDF'],'whole_PDF_SHA256':row['whole SHA-256'],
          'whole_token_SHA256':hashlib.sha256(('\n'.join(whole_tokens)+'\n').encode()).hexdigest(),
          'all_part_token_SHA256':hashlib.sha256(('\n'.join(part_tokens)+'\n').encode()).hexdigest(),
          'current_source_entry_SHA256':row['source entry SHA-256'],'current_flat_source_SHA256':row['source flat SHA-256'],
          'partition':row['exact partition'],
          'partition_proof':'Independently expand the current entry point; verify Articles1–366 appear exactly once. The seven adjacent half-open intervals start at0, end at the full expanded-source length and have no gap or overlap. Their printed TeX equals the seven converted bodies after only declared nonprinting navigation/image-path/whitespace and Contents-helper declaration normalization. Headings and introductory prose accompany their following articles; the full post-Article366 additions, tables, historical contents and editorial closing remain in I.7. Reused original runtime macro definitions in the I.7 prelude print no additional body words.',
          'parts':part_records,'reference_words':reference_total,
          'whole_to_references':bridge,'whole_only_counts':dict(surplus),'parts_only_counts':dict(deficit),
          'source_reference_to_part_rule_codes':reason_codes,
          'source_reference_to_part_rule_columns':['part','WORDS_group_or_I1_rule_index','source_minus_part_counter','reason_code','reference_pages','part_PDF_pages'],
          'source_reference_to_part_rules':contributions,
          'reconciliation':'The whole-minus-reference counters equal the sum of all documented whole/reference cases. Adding every explained source-reference-minus-part group gives exactly the complete whole-minus-all-parts counter. No unassigned token-count difference remains.',
          'page_furniture':'Only the exact edition running titles in the top52pt zone and numeric/Roman footer lines in the bottom52pt zone are removed; the original mixed-case closing running head is also excluded in that top zone. Its all-caps body heading remains. All18 new language-divider pages are recorded in the part rows and excluded; I.1 inherited title/source-notice matter remains included exactly once. Deposit title, Contents, About and References are outside the inherited-body ranges.',
          'differences_count':'Total unmatched token occurrences on both sides after equal counts cancel; extraction-order permutations do not affect this aggregate count.'}
        encoded=json.dumps(reason,ensure_ascii=False,separators=(',',':'))
        assert len(encoded)<131072 and len(encoded.encode())<131072,(language,len(encoded),len(encoded.encode()))
        output.append({'language':language,'words_whole_volume':len(whole_tokens),'words_all_parts':len(part_tokens),
                       'differences':sum(surplus.values())+sum(deficit.values()),'reason':encoded})
    destination=root/'out/hexagon/COVERAGE_I.tsv'
    with destination.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['language','words_whole_volume','words_all_parts','differences','reason'],delimiter='\t',lineterminator='\n')
        writer.writeheader();writer.writerows(output)
    reread=list(csv.DictReader(destination.open(),delimiter='\t'));assert len(reread)==3
    assert all(json.loads(r['reason'])['status']==reason['status'] for r in reread)
    print('COVERAGE',w.sha(destination),[(r['language'],r['words_whole_volume'],r['words_all_parts'],r['differences'],len(r['reason'])) for r in output],flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True);p.add_argument('--part',type=int,required=True,choices=range(2,8))
    p.add_argument('--prepare',action='store_true');p.add_argument('--build-references',action='store_true');p.add_argument('--diagnostic',action='store_true')
    p.add_argument('--group',action='store_true')
    p.add_argument('--annotate',action='store_true');p.add_argument('--coverage-diagnostic',action='store_true')
    p.add_argument('--classify',action='store_true')
    p.add_argument('--finish',action='store_true')
    p.add_argument('--finish-coverage',action='store_true')
    args=p.parse_args();scratch=args.root/f'_hexagon_i{args.part}_words';scratch.mkdir(exist_ok=True)
    if args.prepare:prepare(args.root,scratch,args.part)
    if args.build_references:w.build_references(scratch)
    if args.diagnostic:diagnostic(args.root,scratch,args.part)
    if args.group:group_deltas(scratch)
    if args.annotate:annotate_groups(scratch)
    if args.classify:classify(args.root,scratch,args.part)
    if args.finish:finish(args.root,scratch,args.part)
    if args.coverage_diagnostic:coverage_diagnostic(args.root)
    if args.finish_coverage:finish_coverage(args.root)

if __name__=='__main__':main()
