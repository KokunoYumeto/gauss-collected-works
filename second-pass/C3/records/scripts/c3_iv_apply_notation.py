#!/usr/bin/env python3
"""Exact IV family transactions with occurrence-specific raised-sign decisions.

All three editions are planned in memory and inverted before the first write.
Only actual source fragments change; SourceLeaf anchors and raw newline bytes
remain in unchanged gaps. A0005 is a final, separately attributed transaction.
"""
import argparse,collections,hashlib,json,re
from pathlib import Path
from c3_records import ROOT,OUT,active_path,append_tsv,append_markdown,event,add_place,places,read_tsv
from c3_i_notation import inverse_file,forward_file,record_changed,group_end
from c3_iv_notation import inventory,disjoint_replacements,EDITIONS

D=OUT/'knowledge/CHEATSHEET/cases/G028'
LEAF=re.compile(r'\\SourceLeaf\{(\d+)\}')
IDS={'p1':('P0526','P0524','P0525'),'p2':('P0580','P0578','P0579'),
     'p3':('P0632','P0630','P0631'),'p4':('P0668','P0666','P0667'),
     'zero':('P0761','P0759','P0760'),'zero-retained':('P0806','P0804','P0805')}
EXPECTED={'p1':2823,'p2':1830,'p3':152,'p4':32,'zero':844,'zero-retained':240}
ORDER=['zero-retained','p1','p2','p3','p4','zero','absent481']
SECTIONS=[(11,31,'Theoria, first part',[18]),(35,58,'Theoria, second part',[42,54,55]),
 (63,98,'Supplementum',[84]),(110,110,'Notice1826',[110]),(116,122,'Accuracy of observations',[119,121]),
 (124,193,'Widows fund',[]),(199,220,'Mapping',[199]),(225,263,'Curved surfaces',[225,242,251,253,259]),
 (268,296,'Higher geodesy I, text',[272]),(298,305,'Higher geodesy I, tables',[298]),
 (309,340,'Higher geodesy II, text',[315,326,327,328,329,330,331]),
 (342,345,'Higher geodesy II, tables',[]),(350,350,'Curved-surfaces notice',[350]),
 (352,356,'Higher-geodesy notice1843',[352,356]),(363,363,'Mollweide1808 notice',[363]),
 (366,366,'Geometry notice1814',[]),(369,372,'Parallel-lines1816 notice',[371]),
 (375,385,'Operations1830 notice',[381]),(390,397,'Ellipse1810',[390]),
 (398,409,'Carnot additions1810',[399]),(412,412,'Geometrical solution1823',[412]),
 (413,416,'Ruemker1850 solution',[413]),(451,453,'Coordinate remarks',[451]),
 (454,485,'Survey outlines',[454]),(487,494,'Reports and historical errata',[494])]
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def section(page):
    rows=[(name,witnesses) for a,b,name,witnesses in SECTIONS if a<=page<=b]
    assert len(rows)==1,page
    return rows[0]
def prime(f):return f.startswith('p')
def note_id(form):
    if form=='^{0}':return 'N001'
    if form==r'^{\circ}':return 'N002'
    n=form.count(r'\prime');return 'N004' if n==1 else 'N005' if n==2 else 'N006'
def load(name):return json.loads((D/name).read_text())

def native_map():
    candidates=load('raised_sign_candidates.json')['leaves']
    initial={(int(page),r['leaf kind ordinal']):r for page,rs in candidates.items() for r in rs}
    p={};s={};details={}
    early=load('root_early_zero_readings.json');assert len(early['leaves'])==52
    for row in early['leaves']:
        for r in row['decisions']:
            key=row['leaf'],r['ordinal'];p[key]=r['LaTeX'];details[key]={'primary':'root','primary receipt':'root_early_zero_readings.json','primary finding':r['printed sign']}
    for row in load('EARLY_RAISED_SECOND_iv_notation.json')['leaves']:
        for r in row['decisions']:
            key=row['leaf'],r['ordinal'];s[key]=r['selected LaTeX'];details[key].update({'second':'iv_notation','second receipt':'EARLY_RAISED_SECOND_iv_notation.json'})
    earlysecond=load('IV_EARLY_RAISED_SECOND_iv_pages.json');assert earlysecond['completed candidate positions']==222
    for r in earlysecond['readings']:
        key=r['leaf'],r['ordinal'];assert key not in s;s[key]=r['selected atom'];details[key].update({'second':'iv_pages','second receipt':'IV_EARLY_RAISED_SECOND_iv_pages.json'})
    late=load('IV_LATE_RAISED_PRIMARY_iv_figures.json');assert late['completed occurrences']==590
    for r in late['readings']:
        key=r['leaf'],r['ordinal'];assert key not in p
        atom={'raised zero':'^{0}','raised ring':r'^{\circ}','no printed raised sign':''}[r['glyph reading']]
        p[key]=atom;details[key]={'primary':'iv_figures','primary receipt':'IV_LATE_RAISED_PRIMARY_iv_figures.json','primary finding':r['glyph reading']}
    for r in load('IV_LATE_RAISED_SECOND_iv_pages.json')['readings']:
        key=r['leaf'],r['ordinal'];assert key not in s;s[key]=r['selected atom'];details[key].update({'second':'iv_pages','second receipt':'IV_LATE_RAISED_SECOND_iv_pages.json'})
    assert set(initial)==set(p)==set(s) and len(p)==1084
    assert p==s,[(k,p[k],s[k]) for k in p if p[k]!=s[k]]
    rows=[]
    for key in sorted(initial):
        r=initial[key];rows.append({'leaf':key[0],'ordinal':key[1],'initial file':r['file'],'initial range':[r['start'],r['end']],
          'initial form':r['old'],'selected atom':p[key],'emits source glyph':r['emits its glyphs'],
          'native ink credit':r['emits its glyphs'] and p[key]!='',**details[key]})
    assert collections.Counter(p.values())=={'^{0}':804,r'^{\circ}':279,'':1}
    assert sum(r['native ink credit'] for r in rows)==1080
    return p,rows

def validate_prime_readings():
    primary=load('primary_prime_readings.json');second=load('SECOND_PRIME_READ_iv_figures.json')
    wanted={(r['file'],r['start']) for leaf in primary['leaves'] for r in leaf['selected candidates']}
    seen={(r['file'],r['start']) for leaf in second['leaves'] for r in leaf['selected candidates']}
    root=load('root_prime_second_readings.json');rootleaves={r['leaf'] for r in root['leaves']}
    assert {54,55}.issubset(rootleaves)
    seen.update((r['file'],r['start']) for leaf in primary['leaves'] if leaf['source leaf'] in (54,55) for r in leaf['selected candidates'])
    assert wanted==seen and len(wanted)==176
    supplement=load('IV326_PRIME_SUPPLEMENT_SECOND_iv_figures.json')
    assert supplement and len(primary['section-form supplement']['additional selected candidates'])==9
    proof=load('prime_morphism_receipt.json');assert proof['pair count']==7
    rootproof=load('root_node_morphism_check.json');assert rootproof
    for name,value in proof['artifacts'].items():assert hashlib.sha256((D/name).read_bytes()).hexdigest()==value

def current_inventory(ed,overrides):
    files,items,defs=inventory(ed,overrides);assert not [d for d in defs if d.get('candidates')]
    ordinals=collections.Counter();wrapper={}
    for rel,t in files.items():
        wrapper[rel]=[]
        for m in re.finditer(r'\\(?:phantom|hphantom|vphantom)\s*\{',t):
            wrapper[rel].append((m.end(),group_end(t,m.end()-1)-1))
    for r in items:
        kind='prime' if prime(r['family']) else 'raised';ordinals[r['page'],kind]+=1
        r['ordinal']=ordinals[r['page'],kind]
        r['hidden']=any(a<=r['start']<b for a,b in wrapper[r['file']])
    return files,items

def plan_one(ed,family,overrides,decisions):
    files,items=current_inventory(ed,overrides)
    if family=='absent481':
        selected=[dict(r) for r in items if not prime(r['family']) and r['page']==481 and r['ordinal']==8]
        assert len(selected)==1 and selected[0]['old']=='^{0}'
        candidate=selected[0];text=files[candidate['file']]
        assert text[candidate['math start']:candidate['math end']]==r'\(28^{0}\)'
        start=text.rfind('\n',0,candidate['start'])+1;end=text.find('\n',candidate['end'])
        assert text[start:end].startswith(r'\(301\)&\(28^{0}\)&\(3.791\)&')
    else:
        selected=[dict(r) for r in items if r['family']==family]
        assert len(selected)==EXPECTED[family],(ed,family,len(selected))
    byfile=collections.defaultdict(list);counts=collections.Counter();changed=collections.Counter();looked=collections.defaultdict(set)
    for r in selected:
        sec,witness=section(r['page']);r['section']=sec
        if prime(family):
            r['desired']=r['same atoms'];form='^{'+r'\prime'*int(family[1:])+'}'
        else:
            form=decisions[r['page'],r['ordinal']]
            if not form and family!='absent481':continue
            r['desired']=form
        key=sec,form,r['hidden'];counts[key]+=1;changed[key]+=r['old']!=r['desired']
        looked[key].update([r['page']] if not prime(family) or r['hidden'] else witness)
        byfile[r['file']].append(r)
    plans=[]
    for rel,rs in byfile.items():
        text=files[rel];changing=[r for r in rs if r['old']!=r['desired']]
        if not changing:continue
        roots=disjoint_replacements(text,changing);anchors=list(LEAF.finditer(text));blocks=collections.defaultdict(list)
        for root in roots:
            member=root['members'][0];a,b=member['math start'],member['math end']
            for marker in anchors:
                if marker.end()<=root['start'] and a<marker.start():a=marker.end()
                elif root['end']<=marker.start()<b:b=marker.start();break
                elif root['start']<marker.end() and marker.start()<root['end']:raise ValueError('Selected syntax crosses SourceLeaf')
            assert a<=root['start']<root['end']<=b
            blocks[a,b].append(root)
        edits=[];rows=[]
        for (a,b),group in sorted(blocks.items()):
            before=text[a:b];after=before;members=[r for x in group for r in x['members']]
            assert len({r['page'] for r in members})==1 and not LEAF.search(before)
            for x in reversed(group):
                aa,bb=x['start']-a,x['end']-a;assert after[aa:bb]==x['old'];after=after[:aa]+x['new']+after[bb:]
            assert before!=after
            page=members[0]['page'];hidden=sum(r['hidden'] for r in members)
            basis='C3 IV notation family '+family+'; '+members[0]['section']+': '+str(len(members))+' selected physical occurrence(s). '
            if family=='absent481':
                basis+=r'Both actual principal and matched grey witnesses show the Nebenplatz A row \(301\mid28\mid3.791\) with no raised sign after28. Primary iv_figures and second iv_pages concur. Exact map \(28^{0}\mapsto28\); every neighbouring table entry is fixed.'
            elif prime(family):
                basis+='The actual section witnesses retain each run count, base and side. One active math apostrophe maps to one explicit prime atom; a following superscript argument remains in the same list. All32 four-prime positions and all16 combined positions were individually read by two workers. Current seven-pair proof and live three-preamble binding comparison are in G028; ordinary prose punctuation and Roman numerals remain fixed. '
            else:
                basis+='Every emitting source position has a paired actual native contour reading in G028/raised_decisions.json. Narrow ovals select digit-zero atoms; broad round contours select circle atoms. This fragment applies only those exact occurrence decisions. '
            if hidden:basis+=str(hidden)+' selected atom(s) occur inside actual phantom arguments and receive no native ink credit; the three exact wrapper node/dimension pairs prove preserved spacing.'
            rows.append({'volume':'IV','scan page':str(page),'file':rel,'line':str(text.count('\n',0,a)+1),
              'before':before,'after':after,'kind':'local transcription correction' if family=='absent481' else 'notation',
              'what the scan shows' if ed=='original' else 'why':basis,'place':'A0005' if family=='absent481' else IDS[family][0]})
            edits.append((a,b,after))
        new=text
        for a,b,v in reversed(edits):new=new[:a]+v+new[b:]
        assert inverse_file(new,rows)==text and forward_file(text,rows)==new
        assert LEAF.findall(new)==LEAF.findall(text)
        assert new.count('\r\n')==text.count('\r\n') and new.count('\n')==text.count('\n')
        plans.append({'edition':ed,'family':family,'file':rel,'before':text,'after':new,'rows':rows,
          'before sha256':sha(text),'after sha256':sha(new),'changed occurrences':len(changing),'outer replacements':len(roots)})
        overrides[rel]=new
    notation=[]
    if family!='absent481':
        for (sec,form,hidden),n in sorted(counts.items()):
            sign=('phantom argument atom; no printed glyph' if hidden else
                  str(int(family[1:]))+' raised prime strokes in the exact section witness' if prime(family) else
                  'narrow vertical raised zero oval' if form=='^{0}' else 'small round raised ring')
            notation.append({'volume':'IV','edition':ed,'section':sec+(' / hidden spacing arguments' if hidden else ''),
                'printed sign':sign,'the scan pages looked at':', '.join(map(str,sorted(looked[sec,form,hidden]))),
                'the LaTeX form':form,'the row of NOTATION.tsv':note_id(form),
                'occurrences changed':str(changed[sec,form,hidden]),'place ids':' '.join(IDS[family])})
    return plans,notation

def compile_plan():
    decisions,maprows=native_map();validate_prime_readings();initial={};overrides={};phases=[]
    for ed in EDITIONS:
        files,items=current_inventory(ed,None)
        assert dict(collections.Counter(r['family'] for r in items))==EXPECTED,(ed,collections.Counter(r['family'] for r in items))
        initial.update(files);overrides.update(files)
    for family in ORDER:
        plans=[];notation=[]
        for ed in EDITIONS:
            p,n=plan_one(ed,family,overrides,decisions);plans+=p;notation+=n
        phases.append({'family':family,'files':plans,'notation':notation})
    residual={}
    for ed in EDITIONS:
        files,items=current_inventory(ed,overrides);residual[ed]=dict(collections.Counter(r['family'] for r in items))
        assert residual[ed]=={'zero-retained':804,'ring-retained':279},residual[ed]
    return initial,overrides,phases,residual,maprows

FINDINGS={
 'p1':r'Native199 shows nine separate single raised strokes in the selected mixed and squared coordinate products. The section mappings preserve the single-prime atom, its base and right-side placement.',
 'p2':r'Native454 first survey-table row shows two separate strokes after the seconds value2; the adjacent minutes mark is a single stroke. Every selected double run maps to two explicit prime atoms.',
 'p3':r'Native399 slope expression contains the literal three-stroke labels in its final factors; the one- and two-stroke neighbours were read in the same expression. All triple counts remain three.',
 'p4':r'Native121 equation IV has four separately visible raised strokes on S. All thirty-one further four-stroke occurrences on326–331 were individually read; every run retains four prime atoms.',
 'zero':r'Native209 has a narrow raised zero on90 in the colatitude expression. Its exact contour is confirmed by root, iv_pages, and iv_notation. The initial844 unbraced-zero tokens comprise804 zero selections, including3 hidden phantom atoms, and40 printed-ring selections; individual contours supply each map.',
 'zero-retained':r'Native454 table marks have broad round raised ring contours. Of the initial240 braced-zero source tokens,239 correspond to individually witnessed rings; scan481 ordinal8 has no printed raised sign and is handled separately as A0005. Braces alone never determine the selected glyph.'}

def settle(family):
    for k,ed in enumerate(EDITIONS):
        pid=IDS[family][k];p=places()[pid];rel=p['file (under repo/)'];page=int(p['scan page'] or 199)
        line=int(p['line']);text=active_path(rel).read_bytes().decode();current=text.splitlines()[line-1]
        form=('^{'+r'\prime'*int(family[1:])+'}' if prime(family) else r'^{\circ}' if family=='zero-retained' else '^{0}')
        assert form in current,(pid,line,current,form)
        detail=FINDINGS[family]+' Current '+ed+' counterpart '+rel+', line'+str(line)+' carries '+form+'. '
        if k==0:
            detail+='This original-family transaction records the actual source plus matching English/German physical edits once. Exact source preimages, atom maps and paired native scopes are in G028.'
            outcome,translations='notation applied','carried into English and German'
        else:
            detail+='The earlier completed physical transaction '+IDS[family][0]+' already applied this exact '+ed+' counterpart. This subsequent census settlement inspects the resulting form and makes no additional physical edit.'
            outcome,translations='right as it stands','nothing changed'
        add_place(pid,detail,outcome,translations,'iv_notation',checked='iv_figures' if prime(family) else 'iv_pages',page=page,line=line)

def summary(initial,final,phases,residual):
    changed=[rel for rel in initial if initial[rel]!=final[rel]]
    return {'status':'complete dry-run; no notation edition write','unique changed files':len(changed),
      'actual residual candidates':residual,
      'families':[{'family':p['family'],'changed occurrences':{ed:sum(x['changed occurrences'] for x in p['files'] if x['edition']==ed) for ed in EDITIONS},
                  'exact fragments':{ed:sum(len(x['rows']) for x in p['files'] if x['edition']==ed) for ed in EDITIONS}} for p in phases],
      'files':[{'file':rel,'before sha256':sha(initial[rel]),'after sha256':sha(final[rel])} for rel in changed]}

def apply(initial,final,phases,residual,maprows):
    assert not (D/'notation_applied_receipt.json').exists()
    assert not {p[0] for p in IDS.values()}.intersection(r['id'] for r in read_tsv('PLACES_DONE.tsv'))
    for rel,text in initial.items():assert active_path(rel).read_bytes().decode()==text
    append_markdown('OPEN_DECISIONS.md','\n\n## Volume IV physical notation order\n\nThe74 bounded beta glyph repairs per edition precede this snapshot. Exact physical family order is P0806 (initial braced zeros), P0526/P0580/P0632/P0668 (prime1–4), P0761 (initial unbraced zeros), then A0005 (the absent481 raised sign). Each original-family phase writes the three actual editions and their exact ledgers before the corresponding target census rows are inspected and settled. The1084 physical raised-sign tokens represent801 printed zeros,279 printed rings,3 hidden phantom zeros, and1 erroneous source superscript absent in both witnesses. The actual late-primary and late-secondary scope, plus the split early second readings, covers all150 source leaves. The prepared prime witness label calling352 a1830 notice is corrected here from the active heading:352 and356 belong to the same1843 notice. Native glyph associations remain unchanged.\n')
    phase_receipts=[]
    for phase in phases:
        family=phase['family'];ledger=collections.defaultdict(list)
        if family=='absent481':
            rel='repo/original-language/volume-IV/sections/abrisse_481.tex'
            original=next(p for p in phase['files'] if p['edition']=='original');line=original['rows'][0]['line']
            append_tsv('PLACES_ADDED_BY_RUN.tsv',{'id':'A0005','volume':'IV','scan page':'481','file (under repo/)':rel,'line':line,
                'kind':'local transcription: unprinted raised sign','what the note says':r'Principal and matched grey both show \(28\) without any raised sign in the exact Nebenplatz A row \(301\mid28\mid3.791\). The source and both translations supplied \(28^{0}\).',
                'note file':'out/knowledge/CHEATSHEET/cases/G028/case.md'})
        for p in phase['files']:
            assert active_path(p['file']).read_bytes().decode()==p['before']
            target=OUT/'repo'/p['file'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p['after'].encode())
            record_changed(p['file'],'C3 IV exact prime mappings and per-occurrence zero/ring/native-absence corrections')
            ledger[EDITIONS[p['edition']][2]].extend(p['rows'])
            phase_receipts.append({k:p[k] for k in ('edition','family','file','before sha256','after sha256','changed occurrences','outer replacements')})
        for name,rows in ledger.items():append_tsv(name,rows)
        if phase['notation']:append_tsv('NOTATION_APPLIED.tsv',phase['notation'])
        if family!='absent481':settle(family)
        else:add_place('A0005',r'Both principal and matched grey show the exact Nebenplatz A row \(301\mid28\mid3.791\) with blank space after28. iv_figures and iv_pages independently opened the two witnesses. The unsupported source superscript is removed by the exact three-edition map \(28^{0}\mapsto28\); every neighbouring entry is retained.','corrected','carried into English and German','iv_figures',checked='iv_pages')
        event('C3-IV-'+family,'iv_notation','Completed exact physical phase '+family+' in source/English/German. SourceLeaf tokens and all unselected bytes remain in fixed gaps; exact before/after fragments and hashes are bound by G028/notation_applied_receipt.json.','computation or formal certificate')
        print('APPLIED',family,flush=True)
    certificates=[];totals={};actual={}
    for ed,(_,_,ledger) in EDITIONS.items():
        files,items=current_inventory(ed,None);actual[ed]=dict(collections.Counter(r['family'] for r in items));assert actual[ed]==residual[ed]
        rows=[r for r in read_tsv(ledger) if r['volume']=='IV' and (r.get('what the scan shows') or r.get('why','')).startswith('C3 IV notation family ')]
        byfile=collections.defaultdict(list)
        for r in rows:byfile[r['file']].append(r)
        for rel,rs in byfile.items():
            now=files[rel];assert now==final[rel]
            previous=inverse_file(now,rs);assert previous==initial[rel] and forward_file(previous,rs)==now
            certificates.append({'edition':ed,'file':rel,'before sha256':sha(previous),'after sha256':sha(now),'exact ledger fragments':len(rs),
              'inverse recovered actual preimage':True,'forward recovered current bytes':True,'SourceLeaf sequence unchanged':LEAF.findall(previous)==LEAF.findall(now),
              'CRLF count':now.count('\r\n'),'bare LF count':now.count('\n')-now.count('\r\n')})
        apos=sum(initial[p].count("'")-files[p].count("'") for p in files)
        atoms=sum(files[p].count(r'\prime')-initial[p].count(r'\prime') for p in files)
        assert apos==atoms==7067,(ed,apos,atoms)
        totals[ed]={'changed occurrences':sum(x['changed occurrences'] for phase in phases for x in phase['files'] if x['edition']==ed),
            'exact fragments':len(rows),'removed math apostrophes':apos,'added explicit prime atoms':atoms,
            'physical raised zeros':804,'printed zero positions':801,'hidden zero spacing atoms':3,'printed rings':279,'removed unprinted superscript':1}
    receipt=summary(initial,final,phases,actual);receipt.update({'status':'applied; exact whole-file inverse and forward certificates passed','phases':phase_receipts,'file certificates':certificates,'actual edition totals':totals})
    (D/'notation_applied_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    event('C3-IV-NOTATION-INVERSE','iv_notation','All'+str(len(certificates))+' changed file paths passed exact inverse and forward reconstruction to their actual post-beta preimages. Each edition now has804 lexical raised zeros (801 printed plus3 phantom),279 actual rings, and no short-prime syntax; A0005 removed exactly one unprinted superscript. Current totals and hashes are in G028/notation_applied_receipt.json.','computation or formal certificate')
    print('IV SOURCE STABLE',totals,flush=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args()
    initial,final,phases,residual,maprows=compile_plan()
    (D/'raised_decisions.json').write_text(json.dumps({'volume':'IV','unique physical source tokens':1084,'source leaves':150,'printed zeros':801,'printed rings':279,'phantom zero tokens':3,'absent sign':1,'occurrences':maprows},ensure_ascii=False,indent=2)+'\n')
    preview=summary(initial,final,phases,residual);(D/'notation_dry_run.json').write_text(json.dumps(preview,indent=2)+'\n')
    print(json.dumps({k:v for k,v in preview.items() if k!='files'},indent=2),flush=True)
    if args.apply:apply(initial,final,phases,residual,maprows)

if __name__=='__main__':main()
