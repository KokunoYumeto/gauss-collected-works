#!/usr/bin/env python3
"""Finite section/form witness proposal; preparation grants no native credit."""
import collections
import json
from c3_records import OUT

D=OUT/'knowledge/CHEATSHEET/cases/G030'
sections=json.loads((D/'article_scope_plan.json').read_text())['sections']
actual=json.loads((D/'native_readings.json').read_text())['readings']
opened={(x['file'],x['start']) for r in actual if r['worker']=='vi_notation' for x in r['selected physical candidates']}
selection={};scopes=[]
for s in sections:
    rows=[x for x in s['occurrences'] if x['emits its glyphs']]
    if not rows:continue
    families=set(x['family'] for x in rows)
    spans=collections.defaultdict(list)
    for x in rows:spans[x['file'],x['math start'],x['math end']].append(x)
    chosen=[]
    while families:
        candidate=max(spans.values(),key=lambda z:(
            len(families&set(x['family'] for x in z)),
            sum((x['file'],x['start']) in opened for x in z),
            -len(z[0]['math span']),-z[0]['page'],-z[0]['start']))
        assert families&set(x['family'] for x in candidate)
        chosen.extend(candidate);families-=set(x['family'] for x in candidate)
    # The complete set of three-stroke and combined-power forms is a finite
    # additional scope, separate from the ordinary section representatives.
    chosen.extend(x for x in rows if x['family']=='p3' or x.get('combined superscript'))
    unique={ (x['file'],x['start']):x for x in chosen }
    for key,x in unique.items():
        selection[key]=dict(x,**{'section id':s['section id'],
            'selection basis': 'all three-prime forms' if x['family']=='p3' else
                               'all combined prime/power forms' if x.get('combined superscript') else
                               'representative of this lexical form in the printed article scope'})
    scopes.append({'section id':s['section id'],'header evidence':s['exact header evidence'],
                   'source leaves':s['source leaves'],'candidate counts':s['candidate counts'],
                   'selected candidate keys':[[x['file'],x['start']] for x in unique.values()]})
result={'volume':'VI','scope':'Proposed section/form witnesses and all actual three-prime/combined-power forms. Exact printed article boundaries are retained. Nothing in this file claims a native reading.',
        'sections':scopes,'selected occurrences':list(selection.values())}
(D/'witness_plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
by_leaf=collections.defaultdict(list)
for x in selection.values():by_leaf[x['page']].append(x)
print('selected',len(selection),'leaves',len(by_leaf),'sections',len(scopes))
print('by family',dict(collections.Counter(x['family'] for x in selection.values())))
print('late leaves',sorted(k for k in by_leaf if k>=312))
