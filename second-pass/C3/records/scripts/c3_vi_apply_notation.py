#!/usr/bin/env python3
"""Exact VI physical-family transaction with native and quotation provenance.

Every token receives one phase from its pre-transaction physical identity.
Offsets are transported only by prior disjoint selected-token replacements;
whole mathematical ledger fragments do not redefine a later token's identity.
No file is written until all three edition plans invert to the actual bytes.
"""
import argparse,collections,copy,hashlib,json,re
import c3_vi_notation as N
import c3_vi_decision_map as M
from c3_ii_notation import disjoint_replacements
from c3_i_notation import inverse_file,forward_file,record_changed
from c3_records import OUT,active_path,append_tsv,append_markdown,add_place,places,read_tsv,event
D=N.CASE
LEAF=re.compile(r'\\SourceLeaf\{(\d+)\}')
IDS={
 'zero-retained':('P0813','P0811','P0812'),
 'ring-retained':('P0746','P0744','P0745'),
 'p1-note':('P0544','P0538','P0541'),
 'p1-body':('P0545','P0540','P0543','P0539','P0542'),
 'p2-note':('P0596','P0590','P0593'),
 'p2-body':('P0597','P0592','P0595','P0591','P0594'),
 'p3-body':('P0641','P0639','P0640'),
 'zero-note':('P0775','P0771','P0773'),
 'zero-body':('P0776','P0772','P0774'),
 'ring-note':('P0723','P0717','P0720'),
 'ring-body':('P0724','P0719','P0722','P0718','P0721')}
ORDER=list(IDS)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def phase_of(x):
 f=x['family']
 if f.endswith('-retained'):return f
 return f+('-note' if x['scope']=='deferred note' else '-body')
def note_id(form):
 if form==r'^{0}':return 'N001'
 if form==r'^{\circ}':return 'N002'
 n=form.count(r'\prime');return 'N004' if n==1 else 'N005' if n==2 else 'N006'
def point(offset,prior):
 for a,b,new in prior:
  assert not a<offset<b,('later coordinate inside an earlier selected token',offset,a,b)
 return offset+sum(len(v)-(b-a) for a,b,v in prior if b<=offset)
def transport(x,prior):
 y=copy.deepcopy(x)
 for field in ('start','end','prime end','argument start','argument end','math start','math end'):
  if y.get(field) is not None:y[field]=point(y[field],prior)
 if y.get('math-emitting call'):
  for field in ('call start','call end','argument start','argument end'):
   y['math-emitting call'][field]=point(y['math-emitting call'][field],prior)
 return y

def compile_plan(require_complete=False):
 data,pairmap,decisions,sections,pending,note_issues=M.prepare(require_complete)
 assert not note_issues,note_issues
 assert all(d['desired'] is not None for ds in decisions.values() for d in ds.values()),'A native article form is still unassigned'
 proof=json.loads((D/'root_vi_binding_receipt.json').read_text())
 for ed,receipt in proof['live current preambles'].items():
  p=OUT.parent/receipt['common path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==receipt['common SHA-256']
 initial={p:t for files,_,_ in data.values() for p,t in files.items()};current=dict(initial)
 assigned=[]
 for ed,(files,items,_) in data.items():
  for x in items:
   assert phase_of(x) in IDS
   d=decisions[ed][M.key(x)];assigned.append({'edition':ed,'item':x,'decision':d,'phase':phase_of(x)})
 # The actual VI combined structures contain only a following digit2/3;
 # thus no selected lexical intervals are nested or partially overlapping.
 for rel in initial:
  rows=sorted((x['item'] for x in assigned if x['item']['file']==rel),key=lambda x:x['start'])
  assert all(a['end']<=b['start'] for a,b in zip(rows,rows[1:])),rel
 prior=collections.defaultdict(list);phases=[];aggregate_rows=collections.defaultdict(list)
 section_by={x['section']:x for x in sections}
 for family in ORDER:
  physical=[x for x in assigned if x['phase']==family];byfile=collections.defaultdict(list);counts=collections.Counter();changed=collections.Counter();scope_meta={}
  for a in physical:
   x,d,ed=a['item'],a['decision'],a['edition'];y=transport(x,prior[x['file']]);y.update({'desired':d['desired'],'source original item':x,'decision':d,'edition':ed})
   assert current[x['file']][y['start']:y['end']]==x['old'],(family,x)
   byfile[x['file']].append(y)
   form=d['desired'];hidden=not d['source physically emits'];editorial=d.get('editorial quote role','')
   k=(ed,d['section'],form,hidden,editorial);counts[k]+=1;changed[k]+=x['old']!=form;scope_meta[k]=d
  fileplans=[]
  for rel,rs in byfile.items():
   text=current[rel];selected=[r for r in rs if r['old']!=r['desired']]
   if not selected:continue
   roots=disjoint_replacements(text,selected);anchors=list(LEAF.finditer(text));blocks=collections.defaultdict(list)
   for root in roots:
    assert root['new']==root['members'][0]['desired'] and len(root['members'])==1
    r=root['members'][0];a,b=r['math start'],r['math end']
    if r.get('math-emitting call'):
     a,b=r['math-emitting call']['call start'],r['math-emitting call']['call end']
    for marker in anchors:
     if marker.end()<=root['start'] and a<marker.start():a=marker.end()
     elif root['end']<=marker.start()<b:b=marker.start();break
     elif root['start']<marker.end() and marker.start()<root['end']:raise ValueError('Selected syntax crosses a SourceLeaf token')
    assert a<=root['start']<root['end']<=b;blocks[a,b].append(root)
   ledger=[];ed=rs[0]['edition'];edits=[]
   for (a,b),group in sorted(blocks.items()):
    before=text[a:b];after=before;members=[r for root in group for r in root['members']];assert not LEAF.search(before)
    pages={r['page'] for r in members};assert len(pages)==1,(rel,pages)
    for root in reversed(group):
     aa,bb=root['start']-a,root['end']-a;assert after[aa:bb]==root['old'];after=after[:aa]+root['new']+after[bb:]
    assert before!=after
    sec=sorted({r['decision']['section'] for r in members});hidden=sum(not r['decision']['source physically emits'] for r in members)
    basis='C3 VI notation phase '+family+'. Exact selected physical occurrences: '+str(len(members))+'. Article/quotation associations: '+', '.join(sec)+'. '
    if family.startswith('p'):
     basis+='Every selected active math apostrophe maps to one explicit prime atom under the checked current bindings; its base, side and count stay fixed. A following explicit superscript2/3 is retained in the same list. G030/root_vi_binding_receipt.json records the actual node-list/dimension identity and historical-kernel binding. '
    else:
     basis+='Raised atoms follow G030/notation_source_decisions.json: actual named section witnesses determine uniform article forms; mixed articles use exact individual candidate readings. Braces preserve the selected one-token superscript. '
    if any(r['decision'].get('editorial quote role') for r in members):basis+='Editorial quotations retain exact numeral/provenance mapping. A separately attributed first-print/comparator quote preserves its current glyph atom under encoding identity; no first-print image reading or preceding SourceLeaf contour is claimed. '
    if hidden:basis+=str(hidden)+' selected phantom argument atom(s) have no printed-ink credit; their exact dimensions and hidden output are covered by the actual wrapper proof. '
    basis+='Raw spacing, prose, command definitions, SourceLeaf anchors and every unselected byte remain in the recorded unchanged gaps.'
    ledger.append({'volume':'VI','scan page':str(next(iter(pages))),'file':rel,'line':str(text.count('\n',0,a)+1),'before':before,'after':after,'kind':'notation','what the scan shows' if ed=='original' else 'why':basis,'place':IDS[family][0]})
    edits.append((a,b,after))
   new=text
   for a,b,v in reversed(edits):new=new[:a]+v+new[b:]
   inverse=inverse_file(new,ledger);forward=forward_file(text,ledger)
   if inverse!=text or forward!=new:
    import difflib
    raise ValueError((family,rel,'inverse',list(difflib.unified_diff(text.splitlines(),inverse.splitlines()))[:12],'forward',list(difflib.unified_diff(new.splitlines(),forward.splitlines()))[:12]))
   assert LEAF.findall(new)==LEAF.findall(text)
   assert new.count('\r\n')==text.count('\r\n') and new.count('\n')==text.count('\n')
   roots_receipt=[]
   for r in selected:
    original=r['source original item'];prior[rel].append((original['start'],original['end'],r['desired']))
    roots_receipt.append({'original range':[original['start'],original['end']],'phase range':[r['start'],r['end']],'before':r['old'],'after':r['desired'],'source leaf':r['page'],'section':r['decision']['section']})
   current[rel]=new;aggregate_rows[rel].extend(ledger)
   fileplans.append({'edition':ed,'family':family,'file':rel,'before':text,'after':new,'before sha256':sha(text),'after sha256':sha(new),'changed occurrences':len(selected),'rows':ledger,'selected token maps':roots_receipt})
  notation=[]
  for k,n in sorted(counts.items()):
   ed,sid,form,hidden,editorial=k;d=scope_meta[k]
   if sid.startswith('editorial comparator / '):
    viewed='No first-print image reading claimed; quoted atom retained by proved TeX encoding identity.';sign='Independently attributed quoted glyph atom; literal identity retained'
   else:
    s=section_by[sid];viewed=', '.join(map(str,s['actual source leaves looked at']))
    sign=('Hidden phantom argument atom; no printed glyph' if hidden else 'Narrow vertical raised zero oval in the named native witnesses' if form==r'^{0}' else 'Small round raised ring in the named native witnesses' if form==r'^{\circ}' else str(form.count(r'\prime'))+' raised oblique prime strokes; following superscript numeral retained when present')
   notation.append({'volume':'VI','edition':ed,'section':sid+(' / deferred notes' if family.endswith('-note') else '')+(' / editorial collected quotation' if editorial=='collected source quotation' else '')+(' / hidden spacing arguments' if hidden else ''),'printed sign':sign,'the scan pages looked at':viewed,'the LaTeX form':form,'the row of NOTATION.tsv':note_id(form),'occurrences changed':str(changed[k]),'place ids':' '.join(IDS[family])})
  phases.append({'family':family,'files':fileplans,'notation':notation,'physical occurrences':dict(collections.Counter(x['edition'] for x in physical))})
 for rel,rows in aggregate_rows.items():assert inverse_file(current[rel],rows)==initial[rel] and forward_file(initial[rel],rows)==current[rel]
 residual={}
 for ed in N.EDITIONS:
  files,items,notes=N.inventory(ed,current);residual[ed]=dict(collections.Counter(x['family'] for x in items))
  assert all(x['family'] in ('zero-retained','ring-retained') for x in items)
  for rel,t in files.items():assert t==current[rel]
 return {'data':data,'initial':initial,'final':current,'phases':phases,'residual':residual,'source decisions':decisions['original'],'sections':sections,'pending':pending,'paired map':pairmap,'all assigned':assigned}

def summary(plan):
 initial,final=plan['initial'],plan['final'];changed=[p for p in initial if initial[p]!=final[p]]
 totals={}
 for ed,(files,items,_) in plan['data'].items():
  removed=sum(files[p].count("'")-final[p].count("'") for p in files)
  added=sum(final[p].count(r'\prime')-files[p].count(r'\prime') for p in files)
  expected=sum(int(x['family'][1:]) for x in items if x['family'].startswith('p'))
  assert removed==added==expected,(ed,removed,added,expected)
  totals[ed]={'initial physical candidates':len(items),'removed selected apostrophe characters':removed,'added explicit prime atoms':added,'combined superscript occurrences':sum(x['combined superscript'] for x in items),'current residual raised atoms':plan['residual'][ed]}
 return {'status':'exact preview; no edition mutation','unique changed files':len(changed),'pending actual reading associations':len(plan['pending']),'actual edition totals':totals,'phases':[{'family':p['family'],'physical occurrences':p['physical occurrences'],'changed occurrences':{ed:sum(x['changed occurrences'] for x in p['files'] if x['edition']==ed) for ed in N.EDITIONS},'exact fragments':{ed:sum(len(x['rows']) for x in p['files'] if x['edition']==ed) for ed in N.EDITIONS}} for p in plan['phases']],'files':[{'file':p,'before sha256':sha(initial[p]),'after sha256':sha(final[p])} for p in changed]}

FINDINGS={
 'zero-retained':'Native88 enumerators1–5 have tall narrow raised zero contours. The other actual section witnesses retain their explicitly recorded shapes; the initial braced spelling alone supplies no contour decision.',
 'ring-retained':'Native456/457 notice values have small round raised rings. Initial braced-circle tokens are inspected within their named article witnesses and retained as the same circle atoms.',
 'p1-note':'Deferred-note emission is tracked through the exact HistoricalNoteText call: source207 note17 has one minute stroke after28; source228 note21 has single strokes after13,32,and2. The physical definition count is separate from call placement.',
 'p1-body':'Native129 first-table minute marks are single detached oblique strokes. Every article map records its actual representative pages, and all combined forms retain the exact following2/3 in the same superscript list.',
 'p2-note':'Source207 note17 has paired strokes after10 and1. The eight deferred mathematical-note definitions retain exact call-site provenance, including native53,148,152,163,207,224,228,and642.',
 'p2-body':'Native130 first table row has two detached strokes in each selected seconds value. The exact two-stroke source302 motion is additionally settled by the grey witness under A0018; this phase preserves its already-canonical target atom.',
 'p3-body':'Native460/461 chronometric forms have three separately counted strokes, with all118 original triple occurrences covered by exact rare-position readings. The separate theta-prime-cube remains one prime followed by3.',
 'zero-note':'Source53 note1 and source152 note7 use tall narrow raised zeros; source207 note17 has a round ring after23. The three initial unbraced-zero note atoms therefore receive their individually emitted contour decisions.',
 'zero-body':'Native129 table signs are round rings while native132/133 prose/formula signs are tall narrow zeros. Mixed articles retain exact per-position readings; uniform article rules name only the actual pages looked at.',
 'ring-note':'Source642 note36 prints round rings in both quoted angular values, with its exact deferred emission retained.',
 'ring-body':'Native419/421 and the other named article witnesses show round raised rings. Collected editorial quotations use exact source components; separately attributed comparator quotations preserve the currently quoted atom under encoding identity.'}

def settle(phase,plan):
 family=phase['family'];allplaces=places();ids=IDS[family];kinds={ed:[x for x in plan['all assigned'] if x['edition']==ed and x['phase']==family] for ed in N.EDITIONS}
 for i,pid in enumerate(ids):
  p=allplaces[pid];rel=p['file (under repo/)'].removeprefix('repo/');ed='original' if i==0 else 'english' if '/english/' in rel else 'german';text=active_path(rel).read_bytes().decode()
  candidates=[a for a in kinds[ed] if a['item']['file']==rel];assert candidates,(pid,rel,family)
  # The census line locates an example, while its count refers to the family.
  line=int(p['line']);a=min(candidates,key=lambda x:abs(x['item']['line']-line));actual_line=a['item']['line'];d=a['decision'];form=d['desired'];assert form in text.splitlines()[actual_line-1],(pid,actual_line,form)
  page=d['historical']['page'];section=d['section'];workers=sorted({w for ws in d['section form workers'].values() for w in ws if w!='vi_notation'})
  if d.get('editorial quote role')=='separate first-print or comparator quotation':workers=['root']
  evidence=FINDINGS[family]+' Exact current '+ed+' representative: '+rel+', line'+str(actual_line)+', mapped source'+str(page)+', form '+form+', section '+section+'. '
  if d.get('editorial quote role'):evidence+='This note was read in full; its separately stated provenance and exact quoted component are retained in the two EDITORIAL_NOTE_READINGS receipts. '
  if i==0:
   changed=any(x['changed occurrences'] for x in phase['files']);outcome='notation applied' if changed else 'right as it stands';translation='carried into English and German' if changed else 'nothing changed'
   evidence+='This physical family operation owns the source and both matching target edits once. Exact token-offset transport, fixed SourceLeaf gaps and whole-file inverse/forward reconstruction are recorded in G030.'
  else:
   outcome='right as it stands';translation='nothing changed';evidence+='The earlier completed physical family operation '+ids[0]+' already applied this exact '+ed+' counterpart; this subsequent census inspection performs no additional physical edit.'
  evidence+=' Actual independent native readers for the linked section scope: '+', '.join(workers)+'. Final checker credit follows independent comparison of actual post-transaction bytes.'
  add_place(pid,evidence,outcome,translation,'vi_notation',checked='',page=page,line=actual_line)


def apply(plan,resume=False):
 assert not plan['pending'];assert not (D/'notation_applied_receipt.json').exists()
 allids={x for ids in IDS.values() for x in ids};assert len(allids)==39
 completed_ids=allids.intersection(x['id'] for x in read_tsv('PLACES_DONE.tsv'))
 complete_families={f for f,ids in IDS.items() if set(ids)<=completed_ids}
 assert all(not set(ids).intersection(completed_ids) or set(ids)<=completed_ids for ids in IDS.values())
 if not resume:
  assert not completed_ids
  for p,t in plan['initial'].items():assert active_path(p).read_bytes().decode()==t
 else:
  allowed=collections.defaultdict(set)
  for p,t in plan['initial'].items():allowed[p].add(sha(t))
  for phase in plan['phases']:
   for p in phase['files']:allowed[p['file']].add(p['after sha256'])
  for p,hashes in allowed.items():assert sha(active_path(p).read_bytes().decode()) in hashes,p
 append_markdown('OPEN_DECISIONS.md','\n\n## Volume VI physical notation order\n\nThe qualified-mark, glyph/font, A0017 and A0018 transactions precede this exact source snapshot. The notation phases are '+', '.join(IDS[f][0]+' ('+f+')' for f in ORDER)+'. Each original-family phase writes the actual three-edition fragments once before its corresponding target census rows are inspected. The body counterpart proof retains table233/234 cell permutations, custom math-emitting arguments, and all deferred-note call sites. Editorial quotations use their explicit provenance; separately attributed first-print/comparator quotes retain their own glyph atoms under the proved encoding identity and receive no new native-reading claim. Actual pages viewed remain separate from article-wide application counts.\n')
 receipts=[]
 for phase in plan['phases']:
  if phase['family'] in complete_families:
   receipts.extend({k:p[k] for k in ('edition','family','file','before sha256','after sha256','changed occurrences','selected token maps')} for p in phase['files'])
   continue
  ledgers=collections.defaultdict(list)
  for p in phase['files']:
   live=active_path(p['file']).read_bytes().decode()
   assert live==p['before'] or resume and live==p['after'],p['file']
   if live!=p['after']:
    target=OUT/'repo'/p['file'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p['after'].encode())
   record_changed(p['file'],'C3 VI exact prime and raised-sign mappings with article and quoted-source provenance')
   ledgers[N.EDITIONS[p['edition']][2]].extend(p['rows'])
   receipts.append({k:p[k] for k in ('edition','family','file','before sha256','after sha256','changed occurrences','selected token maps')})
  for ledger,rows in ledgers.items():append_tsv(ledger,rows)
  append_tsv('NOTATION_APPLIED.tsv',phase['notation']);settle(phase,plan)
  event('C3-VI-NOTATION-'+phase['family'],'vi_notation','Actual physical family applied once in the three editions, then matching target census outcomes inspected. The exact preimages, selected-token maps and inverse fragments are bound by G030/notation_applied_receipt.json.','computation or formal certificate')
  print('APPLIED',phase['family'],flush=True)
 certificates=[]
 for ed,(_,_,ledger) in N.EDITIONS.items():
  rows=[r for r in read_tsv(ledger) if r['volume']=='VI' and (r.get('what the scan shows') or r.get('why','')).startswith('C3 VI notation phase ')]
  byfile=collections.defaultdict(list)
  for row in rows:byfile[row['file']].append(row)
  for p,rs in byfile.items():
   now=active_path(p).read_bytes().decode();before=inverse_file(now,rs);assert before==plan['initial'][p] and forward_file(before,rs)==now==plan['final'][p]
   certificates.append({'edition':ed,'file':p,'preimage SHA-256':sha(before),'current SHA-256':sha(now),'exact ledger fragments':len(rs),'inverse recovers actual preimage':True,'forward recovers current bytes':True,'SourceLeaf sequence unchanged':LEAF.findall(before)==LEAF.findall(now),'CRLF count unchanged':before.count('\r\n')==now.count('\r\n'),'bare LF count unchanged':before.count('\n')-before.count('\r\n')==now.count('\n')-now.count('\r\n')})
 result=summary(plan);result.update({'status':'applied; exact whole-file inverse and forward certificates passed','phases':receipts,'file certificates':certificates})
 (D/'notation_applied_receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 current={}
 for ed in N.EDITIONS:
  files,items,notes=N.inventory(ed);current[ed]=dict(collections.Counter(x['family'] for x in items));assert current[ed]==plan['residual'][ed]
  for p,t in files.items():assert t==plan['final'][p]
 event('C3-VI-NOTATION-INVERSE','vi_notation','All'+str(len(certificates))+' changed file paths recover their actual pre-notation bytes exactly and replay to current bytes. SourceLeaf/newline guards pass. Current residual candidates and prime-atom counts are in G030/notation_applied_receipt.json.','computation or formal certificate')
 print('VI SOURCE STABLE',current,flush=True)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args();plan=compile_plan(args.apply)
 receipt=summary(plan);(D/'notation_dry_run.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
 rows=[]
 for a in plan['all assigned']:
  if a['edition']=='original':rows.append({'current physical candidate':a['item'],'physical phase':a['phase'],**a['decision']})
 (D/'notation_source_decisions.json').write_text(json.dumps({'volume':'VI','scope':'Physical source candidates with actual direct-view receipts separated from article-wide applications. No unviewed occurrence receives individual native-reading credit.','sections':plan['sections'],'decisions':rows,'pending actual reading associations':plan['pending']},ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in receipt.items() if k!='files'},ensure_ascii=False,indent=2),flush=True)
 if args.apply:apply(plan)
if __name__=='__main__':main()
