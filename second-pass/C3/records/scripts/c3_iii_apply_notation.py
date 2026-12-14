#!/usr/bin/env python3
"""Volume III exact physical family transactions with note-definition provenance.

All byte changes are first planned and reversed in memory. The native contour
map and finite current TeX-node proof are prerequisites. Existing retained zeros
are settled before new braced forms are introduced. Target census settlements
are deliberately left to root after the physical transactions.
"""
import argparse,collections,hashlib,json,pathlib,re
from c3_records import ROOT,OUT,active_path,append_tsv,append_markdown,event,add_place,places,read_tsv
from c3_i_notation import record_changed,inverse_file,forward_file
from c3_iii_notation import inventory,disjoint_replacements,EDITIONS,note_definitions
CASE=OUT/'knowledge/CHEATSHEET/cases/G025'
LEAF=re.compile(r'\\SourceLeaf\{(\d+)\}')
IDS={
 'body-p1':('P0523','P0519','P0521'),'body-p2':('P0577','P0573','P0575'),
 'body-p3':('P0629','P0625','P0627'),'body-p4':('P0665','P0663','P0664'),
 'body-p5':('P0684','P0682','P0683'),'body-p6':('P0696','P0694','P0695'),
 'note-p1':('P0522','P0518','P0520'),'note-p2':('P0576','P0572','P0574'),
 'note-p3':('P0628','P0624','P0626'),
 'body-ring':('P0711','P0707','P0709'),'note-ring':('P0710','P0706','P0708'),
 'body-ring-retained':('P0740','P0738','P0739'),'body-zero':('P0758','P0756','P0757'),
 'body-zero-retained':('P0803','P0799','P0801'),'note-zero-retained':('P0802','P0798','P0800')}
EXPECTED={'body-p1':2973,'body-p2':1955,'body-p3':785,'body-p4':177,'body-p5':15,'body-p6':6,
 'note-p1':22,'note-p2':22,'note-p3':6,'body-ring':53,'note-ring':4,
 'body-ring-retained':11,'body-zero':142,'body-zero-retained':117,'note-zero-retained':1}
ORDER=['body-zero-retained','note-zero-retained','body-p1','body-p2','body-p3','body-p4','body-p5','body-p6',
 'note-p1','note-p2','note-p3','body-ring','note-ring','body-ring-retained','body-zero']
SECTIONS=[(8,35,'first_paper'),(40,63,'second_paper'),(66,71,'third_paper'),(74,77,'fourth_paper'),
 (82,109,'fifth_paper'),(116,121,'anzeige_1816'),(128,130,'anzeige_fourier'),(134,161,'sixth_paper'),
 (172,205,'seventh_paper'),(206,211,'anzeigen_differences'),(212,215,'anzeigen_polynomial'),
 (216,241,'nachlass_differentiation_angles'),(242,261,'anzeigen_differentials'),(262,273,'anzeigen_angles'),
 (274,341,'interpolation'),(342,365,'attraction'),(366,371,'attraction_review'),(372,411,'agm'),
 (412,421,'lemniscate'),(422,431,'curva_lemniscata'),(432,441,'sammlung'),(442,451,'transcendentes_I'),
 (452,454,'transcendentes_II'),(455,461,'transcendentes_III'),(462,481,'transcendentes_IV'),
 (482,491,'transcendentes_V'),(492,501,'pentagramma_bemerkungen')]
WITNESSES={'first_paper':[23,33],'second_paper':[42],'third_paper':[71],'fourth_paper':[75],
 'fifth_paper':[107,108],'anzeige_1816':[120],'anzeige_fourier':[129],'sixth_paper':[141,142],
 'seventh_paper':[185,186,187,196,203,204],'anzeigen_differences':[208],'anzeigen_polynomial':[213],
 'nachlass_differentiation_angles':[218,239],'anzeigen_differentials':[246,250],'anzeigen_angles':[268,272],
 'interpolation':[295],'attraction':[362,363],'attraction_review':[369],'agm':[372,383,385,386],
 'lemniscate':[421],'curva_lemniscata':[425],'sammlung':[436,437,438],'transcendentes_I':[442],
 'transcendentes_II':[453,454],'transcendentes_III':[457],'transcendentes_IV':[477],
 'transcendentes_V':[483],'pentagramma_bemerkungen':[498]}

def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def family_for(x):
 f=x['family'];f='p1' if f=='prime-brace' else f
 return ('note-' if x['scope']=='deferred note' else 'body-')+f

def section(x):
 if x['scope']=='deferred note':return 'HistoricalNoteText'+str(x['note'])+' emitted on '+str(x['page'])
 found=[n for a,b,n in SECTIONS if a<=x['page']<=b]
 assert len(found)==1,(x['file'],x['page']);return found[0]

def prime_family(f):return f.split('-',1)[1] in {'p1','p2','p3','p4','p5','p6'}
def plain_form(f):return '^{' + r'\prime'*int(f.split('-',1)[1][1:])+'}'
def note_id(form):
 if form=='^{0}':return 'N001'
 n=form.count(r'\prime');return 'N004' if n==1 else 'N005' if n==2 else 'N006'

def plan_one(edition,family,overrides,readings):
 files,occurrences,defs=inventory(edition,overrides)
 selected=[dict(x) for x in occurrences if family_for(x)==family]
 assert len(selected)==EXPECTED[family],(edition,family,len(selected),EXPECTED[family])
 byfile=collections.defaultdict(list);stats=collections.Counter();looked=collections.defaultdict(set);allseen=collections.Counter()
 for x in selected:
  x['desired']=x['same atoms'] if prime_family(family) else '^{0}'
  if not prime_family(family):assert x['page'] in readings,(edition,x)
  sec=section(x)
  # The fifth sign on388 is retained under a separate explicit doubt, not certified as a printed zero.
  doubt=not prime_family(family) and x['page']==388 and files[x['file']][max(0,x['start']-2):x['start']]=='71'
  if doubt:sec+=' / unresolved71 (A0003)'
  x['record section']=sec;x['unresolved']=doubt
  form=plain_form(family) if prime_family(family) else '^{0}'
  key=(sec,form,doubt);allseen[key]+=1
  if x['old']!=x['desired']:stats[key]+=1
  if prime_family(family):looked[key].update([x['page']] if x['scope']=='deferred note' else WITNESSES[section(x)])
  else:looked[key].add(x['page'])
  byfile[x['file']].append(x)
 plans=[]
 for relative,items in byfile.items():
  text=files[relative];changing=[x for x in items if x['old']!=x['desired']]
  if not changing:continue
  roots=disjoint_replacements(text,changing);anchors=list(LEAF.finditer(text));blocks=collections.defaultdict(list)
  for root in roots:
   x=root['members'][0];a,b=x['math start'],x['math end']
   for mark in anchors:
    if mark.end()<=root['start'] and a<mark.start():a=mark.end()
    elif root['end']<=mark.start()<b:b=mark.start();break
    elif root['start']<mark.end() and mark.start()<root['end']:raise ValueError('Selected syntax crosses SourceLeaf')
   assert a<=root['start']<root['end']<=b
   blocks[a,b].append(root)
  changes=[];rows=[]
  for (a,b),group in sorted(blocks.items()):
   before=text[a:b];after=before;members=[x for r in group for x in r['members']]
   assert len({x['page'] for x in members})==1 and not LEAF.search(before)
   for r in reversed(group):
    ra,rb=r['start']-a,r['end']-a;assert after[ra:rb]==r['old'];after=after[:ra]+r['new']+after[rb:]
   assert before!=after
   scopes=sorted({x['record section'] for x in members});page=members[0]['page']
   evidence='C3 III notation family '+family+'; '+', '.join(scopes)+': '+str(len(members))+' selected physical occurrence(s). '
   if prime_family(family):
    evidence+='Native section witnesses in G025 preserve each run count, base and left/right placement. Each active apostrophe maps to one explicit prime atom; a following superscript argument remains in the same superscript, including all current combined forms proven in22 actual node/dimension pairs. Explicit prime bracing preserves its one math atom. No unselected punctuation or Roman numeral changes.'
   else:
    evidence+='All selected printed signs were individually inspected in the per-occurrence native/grey map. Circle tokens here map to digit-zero atoms according to those actual contours; existing zeros retain the same atom with explicit braces. The witness qualifications on268/271/302/320/498 are retained. The unresolved388 fifth sign is handled separately under A0003.'
   if members[0]['scope']=='deferred note':
    evidence+=' Physical definition '+relative+'; exact emitting call provenance: '+json.dumps(members[0]['calls'],ensure_ascii=False)+'.'
   rows.append({'volume':'III','scan page':str(page),'file':relative,'line':str(text.count('\n',0,a)+1),'before':before,'after':after,'kind':'notation','what the scan shows' if edition=='original' else 'why':evidence,'place':IDS[family][0]})
   changes.append((a,b,after))
  parts=[];cursor=0
  for a,b,after in changes:parts.extend((text[cursor:a],after));cursor=b
  parts.append(text[cursor:]);new=''.join(parts)
  assert inverse_file(new,rows)==text and forward_file(text,rows)==new
  assert LEAF.findall(new)==LEAF.findall(text)
  assert new.count('\r\n')==text.count('\r\n') and new.count('\n')==text.count('\n')
  plans.append({'edition':edition,'family':family,'file':relative,'before':text,'after':new,'rows':rows,'before sha256':sha(text),'after sha256':sha(new),'selected occurrences':len(changing),'outer replacements':len(roots)})
  overrides[relative]=new
 notation=[]
 for key,count in sorted(allseen.items()):
  sec,form,doubt=key
  sign=('existing71 reading under unresolved native trace/grey absence; A0003, not print-confirmed' if doubt else
   str(int(family.split('-',1)[1][1:]))+' raised prime strokes; base and side retained' if prime_family(family) else
   'raised zero; individual native/grey contour qualification retained in G025')
  notation.append({'volume':'III','edition':edition,'section':sec,'printed sign':sign,
   'the scan pages looked at':', '.join(map(str,sorted(looked[key]))),'the LaTeX form':form,
   'the row of NOTATION.tsv':'N404' if doubt else note_id(form),'occurrences changed':str(stats[key]),'place ids':' '.join(IDS[family])})
 assert sum(allseen.values())==EXPECTED[family]
 return plans,notation

def compile_plan(seed=None):
 readings={r['leaf']:r for r in json.loads((CASE/'primary_zero_readings.json').read_text())['leaves']}
 assert len(readings)==74
 proof=json.loads((CASE/'prime_morphism_receipt.json').read_text());assert proof['pair count']==22
 overrides={};initial={};phases=[]
 for ed in EDITIONS:
  files,items,defs=inventory(ed,seed);assert dict(collections.Counter(family_for(x) for x in items))==EXPECTED
  initial.update(files);overrides.update(files)
 for family in ORDER:
  plans=[];notation=[]
  for ed in EDITIONS:
   p,n=plan_one(ed,family,overrides,readings);plans+=p;notation+=n
  phases.append({'family':family,'files':plans,'notation':notation})
 residual={}
 for ed in EDITIONS:
  _,items,_=inventory(ed,overrides);residual[ed]=dict(collections.Counter(x['family'] for x in items));assert residual[ed]=={'zero-retained':328}
 return initial,overrides,phases,residual

def settle_primary(family):
 pid=IDS[family][0];p=places()[pid];path=p['file (under repo/)'];current=active_path(path).read_bytes().decode()
 form=plain_form(family) if prime_family(family) else '^{0}'
 actual_line=int(p['line'])
 if family.startswith('note-'):
  note=30 if prime_family(family) else 13 if family=='note-ring' else 21
  definition=next(d for d in note_definitions(current,path) if d['note']==note)
  pos=current.index(form,definition['body start'],definition['body end'])
  actual_line=current.count('\n',0,pos)+1
 line=current.splitlines()[actual_line-1];assert form in line,(pid,line,form)
 deferred=family.startswith('note-');page=382 if deferred and prime_family(family) else 69 if family=='note-ring' else 268 if deferred else int(p['scan page'])
 detail=('Native scopes: ' + ('note19 on183, note21 on268, note26 on352 and note30 on382; each physical definition and emitting call inspected' if deferred and prime_family(family) else
  'explicit note13 on69, all four raised contours narrow zero ovals' if family=='note-ring' else
  'note21 on268; principal small rounder contour and grey vertical oval, existing zero retained' if deferred else
  'original marked leaf'+str(page)+', with all section witnesses and rare/combined counts listed in G025' if prime_family(family) else
  'all328 zero/circle candidates on74 actual emitting leaves;327 witness-supported zero selections and388 fifth sign retained under A0003'))
 retained=family.endswith('zero-retained')
 detail+='; exact current original line inspected in '+path+'. '
 detail+=('This already-braced family receives zero physical notation edits; the later N404 record stores its one unresolved alternative.' if retained else
  'One completed original-family transaction records the actual source plus matching English/German physical changes. Root settles target census items only after this transaction, with no second physical edit.')
 checker='iii_pages' if family=='body-zero-retained' else 'root'
 add_place(pid,detail,'right as it stands' if retained else 'notation applied','nothing changed' if retained else 'carried into English and German','iii_notation',checked=checker,page=page,line=actual_line)

def preview(initial,final,phases,residual):
 changed=[p for p in initial if initial[p]!=final[p]]
 return {'status':'complete dry-run; no notation edition write','unique changed files':len(changed),
  'residual after planned operations':residual,'families':[{'family':p['family'],'selected per edition':EXPECTED[p['family']],
    'changed per edition':{ed:sum(x['selected occurrences'] for x in p['files'] if x['edition']==ed) for ed in EDITIONS},
    'fragments per edition':{ed:sum(len(x['rows']) for x in p['files'] if x['edition']==ed) for ed in EDITIONS}} for p in phases],
  'files':[{'file':p,'before sha256':sha(initial[p]),'after sha256':sha(final[p])} for p in changed]}

def apply(initial,final,phases,residual,resume=False):
 done={r['id'] for r in read_tsv('PLACES_DONE.tsv')}
 completed=set()
 if resume:
  current_expected=dict(initial)
  for phase in phases:
   fam=phase['family'];prefix='C3 III notation family '+fam+'; '
   expected=[r for p in phase['files'] for r in p['rows']]
   got=[]
   for ed,(_,_,ledger) in EDITIONS.items():
    actual_rows=[r for r in read_tsv(ledger) if r['volume']=='III' and r['kind']=='notation' and (r.get('what the scan shows') or r.get('why','')).startswith(prefix)]
    planned=[r for p in phase['files'] if p['edition']==ed for r in p['rows']]
    if actual_rows:
     assert actual_rows==planned,(fam,ed,'partial or different recorded phase')
    got+=actual_rows
   if got or (not expected and IDS[fam][0] in done):
    assert len(got)==len(expected);completed.add(fam)
    for plan in phase['files']:current_expected[plan['file']]=plan['after']
  for rel,t in current_expected.items():assert active_path(rel).read_bytes().decode()==t,(rel,'current prefix reconstruction mismatch')
 else:
  assert not {p[0] for p in IDS.values()}.intersection(done)
  for rel,t in initial.items():assert active_path(rel).read_bytes().decode()==t
 append_markdown('OPEN_DECISIONS.md','\n\n## Volume III physical notation order\n\nThe54 bounded beta changes per edition precede this notation snapshot. All33 files and99 fragments were independently reversed and replayed. The current finite proof covers29 combined occurrences in5 forms and22 actual node/dimension pairs. Existing retained-zero families are settled first, before new braced zeros are introduced. Physical order: '+', '.join(IDS[f][0] for f in ORDER)+'. Each original family writes all3 actual editions and their exact ledgers before root settles the English/German duplicate census records. Deferred note definitions remain physical single occurrences and carry their observed source-leaf call provenance. The unique zero/circle census is328 on74 leaves;327 have the specified witness support, while71 on388 is reserved for the following N404/A0003 step.\n')
 phase_receipts=[]
 for phase in phases:
  family=phase['family'];ledger_rows=collections.defaultdict(list)
  for plan in phase['files']:
   rel=plan['file']
   if family not in completed:
    assert active_path(rel).read_bytes().decode()==plan['before']
    target=OUT/'repo'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(plan['after'].encode())
    ledger_rows[EDITIONS[plan['edition']][2]].extend(plan['rows'])
    record_changed(rel,'C3 III notation: actual section prime mappings, individual zero contours and deferred-note call provenance')
   phase_receipts.append({k:plan[k] for k in ('edition','family','file','before sha256','after sha256','selected occurrences','outer replacements')})
  for ledger,rows in ledger_rows.items():append_tsv(ledger,rows)
  if family not in completed:append_tsv('NOTATION_APPLIED.tsv',phase['notation'])
  if IDS[family][0] not in done:settle_primary(family)
  event(IDS[family][0],'iii_notation','Completed exact physical family '+family+' in source/English/German, with retained gaps, SourceLeaf anchors and raw newline bytes. Counts and exact inverse hashes are in G025/notation_applied_receipt.json. Original census settled now; target duplicate census settlement follows this named transaction.','computation or formal certificate')
  print('APPLIED',family,flush=True)
 certificates=[];actual={};totals={}
 for ed,(_,_,ledger) in EDITIONS.items():
  files,items,_=inventory(ed);actual[ed]=dict(collections.Counter(x['family'] for x in items));assert actual[ed]==residual[ed]
  rows=[r for r in read_tsv(ledger) if r['volume']=='III' and r['kind']=='notation' and (r.get('what the scan shows') or r.get('why','')).startswith('C3 III notation family ')]
  byfile=collections.defaultdict(list)
  for r in rows:byfile[r['file']].append(r)
  for rel,rs in byfile.items():
   now=active_path(rel).read_bytes().decode();assert now==final[rel]
   prev=inverse_file(now,rs);assert prev==initial[rel] and forward_file(prev,rs)==now
   certificates.append({'edition':ed,'file':rel,'before sha256':sha(prev),'after sha256':sha(now),'exact ledger fragments':len(rs),'inverse recovered actual preimage':True,'forward recovered current bytes':True,'SourceLeaf sequence unchanged':LEAF.findall(prev)==LEAF.findall(now),'CRLF count':now.count('\r\n'),'bare LF count':now.count('\n')-now.count('\r\n')})
  base=EDITIONS[ed][0]+'/'
  apostrophes=sum(initial[p].count("'")-files[p].count("'") for p in files if p.startswith(base))
  atoms=sum(files[p].count(r'\prime')-initial[p].count(r'\prime') for p in files if p.startswith(base))
  assert apostrophes==atoms
  totals[ed]={'changed occurrences':sum(x['selected occurrences'] for p in phases for x in p['files'] if x['edition']==ed),'exact fragments':len(rows),'removed math apostrophes':apostrophes,'added explicit prime atoms':atoms}
 receipt=preview(initial,final,phases,actual);receipt.update({'status':'applied; exact inverse and forward certificates passed','phases':phase_receipts,'file certificates':certificates,'actual edition totals':totals})
 (CASE/'notation_applied_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
 event('C3-III-NOTATION-INVERSE','iii_notation','All'+str(len(certificates))+' changed files passed exact inverse and forward reconstruction against actual preimages. Actual totals '+json.dumps(totals)+'. Residual328 braced zeros per edition includes one unresolved388 sign reserved for A0003; no other lexical shorthand remains.','computation or formal certificate')
 print('GLOBAL NOTATION COMPLETE',totals,flush=True)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');ap.add_argument('--resume',action='store_true');args=ap.parse_args()
 seed=None
 if args.resume:
  previous=json.loads((CASE/'notation_dry_run.json').read_text());hashes={r['file']:r['before sha256'] for r in previous['files']};seed={}
  for ed,(_,_,ledger) in EDITIONS.items():
   files,_,_=inventory(ed);seed.update(files);byfile=collections.defaultdict(list)
   for r in read_tsv(ledger):
    if r['volume']=='III' and r['kind']=='notation' and (r.get('what the scan shows') or r.get('why','')).startswith('C3 III notation family '):byfile[r['file']].append(r)
   for rel,rs in byfile.items():seed[rel]=inverse_file(files[rel],rs);assert sha(seed[rel])==hashes[rel]
  event('C3-III-NOTE-LOCATOR-REPAIR','iii_notation','The completed prefix through note single primes stopped only during census settlement at an inherited common.tex line number that now points to a blank line. The note30 definition and its actual emission on382 identify the current line. Exact recorded prefix fragments reverse to every original dry-run preimage hash. Completed physical edits and notation rows are retained; continuation skips them and uses the actual definition line.','computation or formal certificate')
 initial,final,phases,residual=compile_plan(seed);p=preview(initial,final,phases,residual)
 (CASE/'notation_dry_run.json').write_text(json.dumps(p,indent=2)+'\n');print(json.dumps({k:v for k,v in p.items() if k!='files'},indent=2),flush=True)
 if args.apply:apply(initial,final,phases,residual,args.resume)
if __name__=='__main__':main()
