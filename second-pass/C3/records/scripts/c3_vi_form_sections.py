#!/usr/bin/env python3
"""Bind VI notation candidates to physical input groups and explicit title commands."""
import collections
import json
import re
from c3_records import OUT, active_path
from c3_i_notation import group_end

D=OUT/'knowledge/CHEATSHEET/cases/G030'
initial=json.loads((D/'initial_inventory.json').read_text())
groups=[]
for path in [x['file'] for x in initial['original']['files']]:
    rows=[x for x in initial['original']['occurrences'] if x['file']==path]
    if not rows:continue
    text=active_path(path).read_bytes().decode()
    headings=[]
    for m in re.finditer(r'\\pdfbookmark(?:\[[^\]]+\])?\s*\{',text):
        end=group_end(text,m.end()-1)
        title=text[m.end():end-1]
        if '#1' in title:continue
        headings.append({'start':m.start(),'line':text.count('\n',0,m.start())+1,'title':title})
    raised=[x for x in rows if x['family'].startswith(('zero','ring'))]
    prime=[x for x in rows if x['family'].startswith('p')]
    form_examples=[]
    for family in dict.fromkeys(x['family'] for x in rows):
        members=[x for x in rows if x['family']==family and x['emits its glyphs']]
        if not members:continue
        # This is a locator proposal, not a native reading or a contour rule.
        example=min(members,key=lambda x:(len(x['math span']),x['start']))
        form_examples.append({k:example[k] for k in ['family','page','scope','leaf kind ordinal','start','end','old','math span','calls']})
    groups.append({'file':path,'physical input group':path.rsplit('/',1)[1].removesuffix('.tex'),
        'qualification':'A physical input group; explicit printed-title commands are supplied separately. A file boundary alone is not claimed to be a printed section boundary.',
        'source leaves':list(dict.fromkeys(x['page'] for x in rows)),
        'explicit title commands':headings,
        'raised counts':dict(collections.Counter(x['family'] for x in raised)),
        'prime counts':dict(collections.Counter(x['family'] for x in prime)),
        'candidate form examples':form_examples,
        'all physical candidate offsets':[x['start'] for x in rows],
        'deferred note numbers':sorted(set(x['note'] for x in rows if x['scope']=='deferred note'))})
editorial=[]
for ed in ['english','german']:
    paths=sorted(set(x['file'] for x in initial[ed]['occurrences'] if x['file'].endswith(('_sources.tex','_note.tex','edition_note.tex'))))
    for path in paths:
        rows=[x for x in initial[ed]['occurrences'] if x['file']==path]
        text=active_path(path).read_bytes().decode()
        editorial.append({'edition':ed,'file':path,
            'scope':'Editorial source note; the inherited preceding SourceLeaf is an emission-position marker, not a native-page reading or the page cited by this prose.',
            'inherited source leaf at emission':sorted(set(x['page'] for x in rows)),
            'counts':dict(collections.Counter(x['family'] for x in rows)),
            'exact candidate math spans':list(dict.fromkeys(x['math span'] for x in rows)),
            'source URLs':re.findall(r'\\href\{([^{}]+)\}',text),
            'physical candidates':rows})
result={'volume':'VI','source physical groups':groups,'editorial candidate files':editorial,
        'status':'Read-only location map. Native contour rules and counterpart-specific assignments are still pending actual readings.'}
(D/'form_sections.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
md=['# Volume VI input groups and exact notation forms','',result['status'],'',
    '| Physical input group | Candidate leaves | Raised forms | Prime forms | Explicit title |',
    '|---|---|---|---|---|']
for g in groups:
    md.append('| '+g['physical input group']+' | '+','.join(map(str,g['source leaves']))+' | '+str(g['raised counts'])+' | '+str(g['prime counts'])+' | '+'; '.join(h['title'].replace('|','\\|') for h in g['explicit title commands'])+' |')
(D/'FORM_SECTIONS.md').write_text('\n'.join(md)+'\n')
print(len(groups),'physical groups;',len(editorial),'editorial files across both targets')
