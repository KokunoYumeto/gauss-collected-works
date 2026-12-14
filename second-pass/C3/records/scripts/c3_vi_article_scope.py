#!/usr/bin/env python3
"""Read-only VI article-boundary locators, preserving physical continuations."""
import collections
import json
import re
from c3_records import OUT, active_path
from c3_i_notation import group_end

D=OUT/'knowledge/CHEATSHEET/cases/G030'
initial=json.loads((D/'initial_inventory.json').read_text())
continuations={'palladis_012_021.tex','palladis_022_029.tex','poli_052_054.tex',
               'ceres_tables_242_248.tex','ceres_pallas_212_221.tex','ceres_pallas_232_241.tex'}
sections=[]; current=None
for f in initial['original']['files']:
    path=f['file'];text=active_path(path).read_bytes().decode()
    rows=[x for x in initial['original']['occurrences'] if x['file']==path and x['scope']!='deferred note']
    if '/sections/' not in path:continue
    anchors=[]
    for m in re.finditer(r'\\pdfbookmark(?:\[[^\]]+\])?\s*\{',text):
        end=group_end(text,m.end()-1);title=text[m.end():end-1]
        if '#1' not in title:anchors.append((m.start(),end,'explicit title command',title))
    for m in re.finditer(r'\\GaussVICitation\{',text):
        first=group_end(text,m.end()-1);j=first
        while j<len(text) and text[j].isspace():j+=1
        if j<len(text) and text[j]=='{':
            end=group_end(text,j);anchors.append((m.start(),end,'printed citation block',text[j+1:end-1]))
    # These are actual centered citation/title blocks, not journal names in prose.
    for m in re.finditer(r'\\begin\{center\}',text):
        end=text.find(r'\end{center}',m.end())
        if end<0:continue
        block=text[m.end():end]
        if r'\begin{center}' in block:continue
        citation=bool(re.search(r'(?:Göttingische gelehrte Anzeigen|Astronomische Nachrichten|Monatliche Correspondenz|Astronomisches Jahrbuch|Zeitschrift für Astronomie)',block))
        title=bool(re.search(r'\\(?:large|Large)(?:\s|\})',block)) and not any(z in block for z in [r'\begin{tabular}',r'\begin{array}'])
        if citation or title:anchors.append((m.start(),end+len(r'\end{center}'),'printed centered '+('citation' if citation else 'title'),block))
    anchors.sort()
    if path.endswith('/vesta_289b_293a.tex'):
        m=re.search(r'\\begin\{flushright\}([\s\S]*?)\\end\{flushright\}',text)
        assert m and 'Braunschweig, den 23. August 1807.' in m[1]
        anchors.append((m.start(),m.end(),'explicit dated letter opening',m[1]));anchors.sort()
    # Title and its adjoining citation are one header; a source candidate between
    # them forbids merging. This retains separately cited items on the same leaf.
    merged=[]
    for start,end,basis,heading in anchors:
        if merged and start-merged[-1]['end']<650 and not any(merged[-1]['end']<=x['start']<start for x in rows):
            merged[-1]['end']=max(end,merged[-1]['end']);merged[-1]['headers'].append({'basis':basis,'text':heading})
        else:merged.append({'start':start,'end':end,'headers':[{'basis':basis,'text':heading}]})
    if path.rsplit('/',1)[1] not in continuations and (rows or merged):
        if not merged or (rows and rows[0]['start']<merged[0]['start']):
            merged.insert(0,{'start':0,'end':0,'headers':[{'basis':'physical start requiring native title confirmation','text':text[:700]}]})
    for a in merged:a['id']='VI-S%03d'%(len(sections)+merged.index(a)+1)
    for a in merged:
        sections.append({'section id':a['id'],'anchor file':path,'anchor start':a['start'],
                         'header end':a['end'],'exact header evidence':a['headers'],
                         'status':'Boundary locator; native witness and form rule pending.', 'occurrences':[]})
    for x in rows:
        eligible=[a for a in merged if a['start']<=x['start']]
        if eligible:current=next(s for s in sections if s['section id']==eligible[-1]['id'])
        assert current is not None,(path,x['start'])
        current['occurrences'].append(x)
    if merged:current=next(s for s in sections if s['section id']==merged[-1]['id'])

# Deferred definitions are associated through their actual emitting call, not
# their preamble position. A boundary whose range precedes that call is used.
for x in initial['original']['occurrences']:
    if x['scope']!='deferred note':continue
    call=x['calls'][0];path=call['file'];offset=call['start']
    possible=[s for s in sections if s['anchor file']==path and s['anchor start']<=offset]
    if possible:s=possible[-1]
    else:
        possible=[s for s in sections if any(y['file']==path for y in s['occurrences'])]
        assert len(possible)==1,(x['note'],path)
        s=possible[0]
    s['occurrences'].append(x)
for s in sections:
    s['source leaves']=list(dict.fromkeys(x['page'] for x in s['occurrences']))
    s['physical files']=list(dict.fromkeys(x['file'] for x in s['occurrences']))
    s['candidate counts']=dict(collections.Counter(x['family'] for x in s['occurrences']))
    s['selected locator proposal']=[]
    for family in dict.fromkeys(x['family'] for x in s['occurrences']):
        matches=[x for x in s['occurrences'] if x['family']==family and x['emits its glyphs']]
        if matches:s['selected locator proposal'].append(min(matches,key=lambda x:(len(x['math span']),x['page'],x['start'])))
result={'volume':'VI','scope':'Explicit printed title/citation boundary locators, with mathematical article continuations retained. Physical-start placeholders remain qualified until the actual native heading is read. No native reading or global form decision is supplied by this inventory.',
        'sections':sections}
assert sum(len(s['occurrences']) for s in sections)==len(initial['original']['occurrences'])
(D/'article_scope_plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('sections',len(sections),'notation-bearing',sum(bool(s['occurrences']) for s in sections))
for s in sections:
    if s['occurrences'] and any(x['basis'].startswith('physical start') for x in s['exact header evidence']):
        print('qualified physical-start boundary',s['section id'],s['anchor file'].rsplit('/',1)[1],s['source leaves'])

