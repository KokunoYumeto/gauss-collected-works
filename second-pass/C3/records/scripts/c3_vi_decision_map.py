#!/usr/bin/env python3
"""Bind VI physical syntax to actual article witnesses and exact counterpart cells.

This records the pages actually read separately from the article scope to which
its selected form is applied. Mixed raised forms require per-position evidence.
"""
import collections,copy,fcntl,hashlib,json,re
import c3_vi_notation as N
import c3_vi_pair_map as P
D=N.CASE
ATOM={'zero':r'^{0}','ring':r'^{\circ}',r'^{0}':r'^{0}',r'^{\circ}':r'^{\circ}'}
def key(x):return x['file'],x['start']
def source_map(data):
 historical=json.loads((D/'initial_inventory.json').read_text())['original']['occurrences']
 sections=json.loads((D/'article_scope_plan.json').read_text())['sections']
 section_of={key(x):s['section id'] for s in sections for x in s['occurrences']}
 current=data['original'][1];binding={};supp=json.loads((D/'math_emission_supplement.json').read_text())['editions']['original']['extra candidates']
 for path in data['original'][0]:
  old=[x for x in historical if x['file']==path];new=[x for x in current if x['file']==path and not x.get('math-emitting call')]
  assert [(x['old'],x['family']) for x in old]==[(x['old'],x['family']) for x in new],path
  for a,b in zip(old,new):binding[key(b)]={'historical':a,'section':section_of[key(a)],'identity map':'same ordered physical token in this unchanged-count file; exact old spelling/family checked'}
  old=[x for x in supp if x['file']==path];new=[x for x in current if x['file']==path and x.get('math-emitting call')]
  assert [(x['old'],x['family']) for x in old]==[(x['old'],x['family']) for x in new],path
  for a,b in zip(old,new):
   candidates=[x for x in historical if x['file']==path and x['start']<=a['start']]
   if candidates:sid=section_of[key(candidates[-1])]
   else:
    ids={section_of[key(x)] for x in historical if x['file']==path};assert len(ids)==1,(path,ids);sid=ids.pop()
   binding[key(b)]={'historical':a,'section':sid,'identity map':'same ordered physical argument token under the explicitly read math-emitting macro; exact old spelling/family checked'}
 assert len(binding)==len(current)
 return binding,sections

def readings():
 with (D/'native_readings.lock').open('r') as lock:
  fcntl.flock(lock,fcntl.LOCK_SH)
  rows=json.loads((D/'native_readings.json').read_text())['readings']
 rare=json.loads((D/'early_rare_prime_readings_vi_glyphs.json').read_text())
 for leaf in rare['leaves']:
  rows.append({'scope id':'rare-primary-vi_glyphs-'+str(leaf['source leaf']),'worker':'vi_glyphs','source leaf':leaf['source leaf'],'images':leaf['images'],'selected physical candidates':leaf['candidates'],'finding':'Exact per-candidate counts retained in early_rare_prime_readings_vi_glyphs.json.'})
 return rows

def original_decisions(data,require_complete=False):
 binding,sections=source_map(data);rows=readings();hist_section={key(v['historical']):v['section'] for v in binding.values()};direct=collections.defaultdict(list);section_reads=collections.defaultdict(list)
 for r in rows:
  for x in r.get('selected physical candidates',[]):
   k=key(x)
   if k not in hist_section:continue
   observation={'worker':r['worker'],'scope id':r['scope id'],'leaf':r['source leaf'],'images':r['images'],'candidate':x,'finding':r['finding']}
   direct[k].append(observation);section_reads[hist_section[k]].append(observation)
 bysection={s['section id']:s for s in sections};decisions={};pending=[];section_receipt=[]
 for sid,s in bysection.items():
  members=[x for x in data['original'][1] if binding[key(x)]['section']==sid]
  if not members:continue
  views=section_reads[sid];raised_views=[v for v in views if v['candidate']['family'].startswith(('zero','ring')) and v['candidate'].get('selected atom')]
  shapes={ATOM[v['candidate']['selected atom']] for v in raised_views}
  mixed=len(shapes)>1
  view_ids=sorted({v['scope id'] for v in views})
  forms=collections.defaultdict(set)
  for v in views:
   f='raised' if v['candidate']['family'].startswith(('zero','ring')) else v['candidate']['family'];forms[f].add(v['worker'])
  issues=[]
  for x in members:
   h=binding[key(x)]['historical'];hidden=not h.get('emits its glyphs',True);f=x['family'];kind='raised' if f.startswith(('zero','ring')) else f
   observed=direct[key(h)];workers=sorted({v['worker'] for v in observed});specific=[]
   if kind=='raised':
    own=[v for v in observed if v['candidate'].get('selected atom')];atoms={ATOM[v['candidate']['selected atom']] for v in own}
    assert len(atoms)<=1,('contradictory actual raised readings',sid,key(h),atoms)
    if hidden:
     atom=x['same atoms'];basis='Exact phantom argument; same underlying atom retained, with the live wrapper proof; no native ink credit.'
    elif mixed:
     if len({v['worker'] for v in own})<2:issues.append({'file':h['file'],'range':[h['start'],h['end']],'leaf':h['page'],'reason':'mixed article needs two actual per-position raised readings','workers':sorted({v['worker'] for v in own})})
     atom=next(iter(atoms),None);basis='Occurrence-specific selection in an article whose actual witnesses contain both forms.';specific=[v['scope id'] for v in own]
    else:
     atom=next(iter(shapes),None);basis='Article-wide form from its named actual section witnesses; this physical occurrence is not thereby claimed individually read.'
     if len(forms['raised'])<2:issues.append({'leaf':h['page'],'reason':'section raised witness awaiting two workers','workers':sorted(forms['raised'])})
   else:
    atom=x['same atoms'];basis='Each active apostrophe maps to one explicit prime atom; current following superscript content stays in the same list. Actual article form witness scope is separate from application count.'
    if len(forms[kind])<2:issues.append({'leaf':h['page'],'reason':'section '+kind+' witness awaiting two workers','workers':sorted(forms[kind])})
    if (f=='p3' or x['combined superscript']) and len(set(workers))<2:issues.append({'file':h['file'],'range':[h['start'],h['end']],'leaf':h['page'],'reason':'rare/combined exact occurrence awaiting two workers','workers':workers})
   decisions[key(x)]={'desired':atom,'section':sid,'historical':h,'native map basis':basis,'source physically emits':not hidden,'actually read by':workers,'actual direct scope ids':sorted({v['scope id'] for v in observed}),'section scope ids':view_ids,'section selected shape forms':sorted(shapes),'mixed raised article':mixed,'section form workers':{k:sorted(v) for k,v in forms.items()}}
  # Repeated unsatisfied section assertions appear once in the readiness receipt.
  unique={json.dumps(i,sort_keys=True):i for i in issues}
  pending.extend({'section':sid,**v} for v in unique.values())
  section_receipt.append({'section':sid,'exact header evidence':s['exact header evidence'],'physical candidate counts':dict(collections.Counter(x['family'] for x in members)),'actual source leaves looked at':sorted({v['leaf'] for v in views}),'actual scope ids':view_ids,'forms read by':{k:sorted(v) for k,v in forms.items()},'selected raised atoms':sorted(shapes),'mixed raised article':mixed})
 if require_complete:assert not pending,pending
 return decisions,section_receipt,pending

def note_rows():
 return [x for name in ('EDITORIAL_NOTE_READINGS_vi_pages.json','EDITORIAL_NOTE_READINGS_vi_notation.json') for x in json.loads((D/name).read_text())['files']]

def prepare(require_complete=False):
 data,pairs=P.prepare();assert not pairs['unresolved'];original,sections,pending=original_decisions(data,require_complete)
 plans={'original':original,'english':{},'german':{}}
 for p in pairs['pairs']:
  a,b=p['original'],p['target'];d=copy.deepcopy(original[key(a)]);d['counterpart locator morphism']=p['locator morphism'];d['original physical identity']=key(a);plans[p['edition']][key(b)]=d
 notes=[]
 for file in note_rows():
  ed=file['edition'];text=data[ed][0][file['file']];items=[x for x in data[ed][1] if x['file']==file['file']];used=set()
  for span in file['spans']:
   raw=span['exact note math'];assert text.count(raw)==1,(file['file'],raw);a=text.index(raw);b=a+len(raw);selected=[x for x in items if a<=x['start']<b]
   if span['role']=='collected source quotation':
    sr=span['source file'];st=data['original'][0][sr];line=st.splitlines(keepends=True)[span['source line']-1];start=sum(len(l) for l in st.splitlines(keepends=True)[:span['source line']-1]);component=span['exact source component'];assert line.count(component)==1,(sr,span['source line'],component,line);start+=line.index(component);end=start+len(component)
    source=[x for x in data['original'][1] if x['file']==sr and start<=x['start']<end]
    canonical_note=[]
    if file['file'].endswith('/vesta1812dec24_sources.tex'):
     assert component==r"249^\circ\;38'\;31.4" and raw==r"$249^\circ\;38^{\prime}\;31.4$"
     assert len(source)==2 and len(selected)==1 and source[1]['old']=="'"
     canonical_note=[{'source candidate':source[1],'retained note atom':r'^{\prime}','literal base':'38','morphism':'The existing explicit prime atom equals the one active apostrophe expansion under the checked current binding.'}]
     source=source[:1]
    # Exact quoted atoms are paired in their recorded source component order;
    # textual separators stay in each existing span. Canonical explicit primes
    # already present in a note are handled separately, outside this census.
    if len(source)!=len(selected):
     notes.append({'file':file['file'],'span':span,'source':source,'target':selected,'issue':'candidate count requires exact special map'});continue
    for x,y in zip(source,selected):
     assert x['family'].startswith(('zero','ring'))==y['family'].startswith(('zero','ring')),(x,y)
     if x['family'].startswith('p'):assert x['family']==y['family'],(x,y)
     d=copy.deepcopy(original[key(x)]);d.update({'editorial quote role':span['role'],'editorial provenance':span,'original physical identity':key(x),'counterpart locator morphism':'selected sign ordinal in the exact attributed collected component; raw source and note spans retained','already canonical note atoms':canonical_note});plans[ed][key(y)]=d;used.add(key(y))
   else:
    for y in selected:
     plans[ed][key(y)]={'desired':y['same atoms'],'section':'editorial comparator / '+file['file'].rsplit('/',1)[1],'historical':y,'native map basis':'Quoted atom retained under the exact TeX encoding identity; no native or first-print image reading claimed and no collected SourceLeaf contour inherited.','source physically emits':True,'actually read by':[],'actual direct scope ids':[],'section scope ids':[],'section selected shape forms':[],'mixed raised article':False,'section form workers':{},'editorial quote role':span['role'],'editorial provenance':span};used.add(key(y))
  if used!={key(x) for x in items}:notes.append({'file':file['file'],'issue':'unmapped note candidate','unmapped':[x for x in items if key(x) not in used]})
 for ed,(_,items,_) in data.items():
  missing=[x for x in items if key(x) not in plans[ed]]
  if missing:notes.append({'edition':ed,'issue':'unmapped physical candidates','items':missing})
 if require_complete:assert not notes,notes
 return data,pairs,plans,sections,pending,notes

if __name__=='__main__':
 data,pairs,plans,sections,pending,notes=prepare(False)
 out={'scope':'Readiness and exact physical associations only; no edition mutation. Every section application names its actual viewed leaves separately.','sections':sections,'pending actual reading associations':pending,'note mapping issues':notes,'current decision counts':{ed:dict(collections.Counter(x['desired'] for x in ds.values())) for ed,ds in plans.items()}}
 (D/'notation_decision_readiness.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print('section pending',len(pending),'note issues',len(notes))
 for row in notes:print(row.get('file',row.get('edition')),row['issue'])
