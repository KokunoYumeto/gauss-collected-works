#!/usr/bin/env python3
"""Exact Volume II family transactions, with a complete dry-run before writes.

The glyph decisions are the individually read G021 map. Prime source tokens use
the finite current-form node proof. Unselected gaps and SourceLeaf tokens retain
their actual input bytes. No source before/after copies are created.
"""
import argparse
import collections
import hashlib
import json
import pathlib
import re

from c3_records import ROOT, OUT, active_path, append_tsv, append_markdown, event, add_place, places, read_tsv
from c3_i_notation import record_changed, inverse_file, forward_file
from c3_ii_notation import inventory, disjoint_replacements, EDITIONS, IDS

CASE = OUT / 'knowledge/CHEATSHEET/cases/G021'
LEAF = re.compile(r'\\SourceLeaf\{(\d+)\}')
FAMILIES = ['p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'zero', 'ring']
EXPECTED = {'p1': 1859, 'p2': 774, 'p3': 328, 'p4': 16, 'p5': 5,
            'p6': 3, 'zero': 345, 'ring': 7, 'zero-retained': 1}
SECTIONS = [
    (14, 15, 'first_paper'), (21, 55, 'second_paper'),
    (61, 64, 'third_paper'), (71, 74, 'third_algorithm'),
    (79, 95, 'fourth_paper'), (117, 154, 'fifth_paper'),
    (158, 158, 'fifth_close_notices'), (165, 174, 'notices'),
    (198, 205, 'other_notices'), (212, 220, 'analysis_residuorum'),
    (221, 250, 'analysis_congruentiae'), (251, 255, 'analysis_remarks_and_purae'),
    (256, 274, 'purae'), (276, 280, 'periodes_nexus'),
    (283, 305, 'nexus'), (315, 315, 'nexus_ternary'),
    (316, 319, 'ternary'), (323, 325, 'ternary_biquadratic'),
    (326, 395, 'biquadratic'), (398, 405, 'complexe'),
    (523, 523, 'sectio_octava'),
]
PRIME_WITNESSES = {
    'first_paper': [14], 'second_paper': [52], 'third_paper': [61],
    'third_algorithm': [72], 'fourth_paper': [86], 'fifth_paper': [129],
    'fifth_close_notices': [158], 'notices': [165], 'other_notices': [203],
    'analysis_residuorum': [212], 'analysis_congruentiae': [240],
    'analysis_remarks_and_purae': [255], 'purae': [256, 272],
    'periodes_nexus': [277, 280], 'nexus': [289, 303], 'nexus_ternary': [315],
    'ternary': [318], 'ternary_biquadratic': [324], 'biquadratic': [353],
    'native327_classes': [327], 'native328_classes': [328],
    'native369_lattice': [369], 'complexe': [404], 'sectio_octava': [523],
}
PLACE_PAGES = {'p1': [327,327,327], 'p2': [327,327,327], 'p3': [327,327,327],
               'p4': [353,404,404], 'p5': [129,129,129], 'p6': [272,272,272],
               'zero': [237,91,91], 'ring': [216,404,404], 'zero-retained': [21,21,21]}


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def section(item):
    if '/diagrams/' in item['file']:
        name = pathlib.PurePosixPath(item['file']).stem
        if name not in PRIME_WITNESSES:
            raise ValueError('Unmapped diagram section: ' + name)
        return name
    found = [name for first,last,name in SECTIONS if first <= item['page'] <= last]
    if len(found) != 1:
        raise ValueError('Unmapped section: ' + repr(item))
    return found[0]


def source_page(edition, item):
    # These two opening formulas are physically on printed391 while the target
    # retains its inherited390 marker. No anchor is shifted by this operation.
    return 391 if edition == 'english' and item['page'] == 390 else item['page']


def desired(edition, item, readings):
    family = item['family']
    if family.startswith('p'):
        return item['same atoms']
    leaf = source_page(edition, item)
    if leaf not in readings:
        raise ValueError('A zero/ring occurrence lacks an actual scan reading')
    return readings[leaf]['TeX']


def notation_id(form):
    if form == '^{0}': return 'N001'
    if form == r'^{\circ}': return 'N002'
    count = form.count(r'\prime')
    return 'N004' if count == 1 else 'N005' if count == 2 else 'N006'


def plain_form(family):
    return '^{' + r'\prime' * int(family[1:]) + '}'


def plan_one(edition, family, overrides, readings):
    files, occurrences = inventory(edition, overrides)
    chosen = [dict(x) for x in occurrences if x['family'] == family]
    if len(chosen) != EXPECTED[family]:
        raise ValueError((edition, family, len(chosen), EXPECTED[family]))
    byfile = collections.defaultdict(list)
    for item in chosen:
        item['desired'] = desired(edition, item, readings)
        byfile[item['file']].append(item)
    plans, stats = [], collections.Counter()
    looked = collections.defaultdict(set)
    for relative, selected in byfile.items():
        text = files[relative]
        anchors = list(LEAF.finditer(text))
        blocks = collections.defaultdict(list)
        file_roots = disjoint_replacements(text, selected)
        for root in file_roots:
            item = root['members'][0]
            a, b = item['math start'], item['math end']
            for mark in anchors:
                if mark.end() <= root['start'] and a < mark.start():
                    a = mark.end()
                elif root['end'] <= mark.start() < b:
                    b = mark.start()
                    break
                elif root['start'] < mark.end() and mark.start() < root['end']:
                    raise ValueError('Selected syntax crosses a SourceLeaf token')
            assert a <= root['start'] < root['end'] <= b
            blocks[a,b].append(root)
        changed, rows = [], []
        for (a,b), roots in sorted(blocks.items()):
            before = text[a:b]
            after = before
            members = [x for root in roots for x in root['members']]
            if len({x['page'] for x in members}) != 1:
                raise ValueError('A ledger fragment crosses source-leaf assignments')
            for root in reversed(roots):
                ra, rb = root['start']-a, root['end']-a
                assert after[ra:rb] == root['old']
                after = after[:ra] + root['new'] + after[rb:]
            assert before != after
            assert not LEAF.search(before)
            page = members[0]['page']
            sec = section(members[0])
            for item in members:
                form = plain_form(family) if family.startswith('p') else item['desired']
                key = (sec, form)
                stats[key] += 1
                if family.startswith('p'):
                    looked[key].update(PRIME_WITNESSES[sec])
                else:
                    looked[key].add(source_page(edition, item))
            evidence = (
                f'{sec}: exact printed form read in the bounded native/grey witnesses of G021. '
                f'This exact fragment changes {len(members)} selected occurrence(s). ')
            if family.startswith('p'):
                evidence += (
                    f'Each run of {int(family[1:])} math apostrophes maps to that many explicit '
                    'prime atoms on the unchanged base and side. The current finite TeX-node proof '
                    'covers all actual combined forms. Nested selected runs are rewritten within '
                    'the same consumed superscript argument; an ignored space delimits a control '
                    'word before an ordinary letter. All unselected argument bytes remain in order.')
            else:
                evidence += ('The per-occurrence contour map is in native_readings.json. '
                             'Braced digit0 represents the narrow vertical oval; braced circ '
                             'represents the actually read short round ring. Uses and positions remain.')
            rows.append({'volume':'II', 'scan page':str(page), 'file':relative,
                         'line':str(text.count('\n',0,a)+1), 'before':before, 'after':after,
                         'kind':'notation', 'what the scan shows' if edition=='original' else 'why':evidence,
                         'place':IDS[family][0]})
            changed.append((a,b,after))
        result, cursor = [], 0
        for a,b,after in changed:
            result.extend((text[cursor:a],after)); cursor=b
        result.append(text[cursor:]); result=''.join(result)
        recovered, cursor, delta = [], 0, 0
        for a,b,after in changed:
            na=a+delta
            assert result[na:na+len(after)]==after
            recovered.extend((result[cursor:na],text[a:b]));cursor=na+len(after)
            delta += len(after)-(b-a)
        recovered.append(result[cursor:])
        assert ''.join(recovered)==text
        assert LEAF.findall(result)==LEAF.findall(text)
        assert result.count('\r\n')==text.count('\r\n') and result.count('\n')==text.count('\n')
        plans.append({'edition':edition,'family':family,'file':relative,
                      'before':text,'after':result,'rows':rows,
                      'before sha256':sha(text),'after sha256':sha(result),
                      'selected occurrences':len(selected),'outer replacements':len(file_roots)})
        overrides[relative]=result
    assert sum(stats.values())==EXPECTED[family]
    notation=[]
    for (sec,form), count in sorted(stats.items()):
        notation.append({'volume':'II','edition':edition,'section':sec,
                         'printed sign':str(int(family[1:]))+' raised prime strokes' if family.startswith('p')
                            else 'narrow vertical raised zero' if form=='^{0}' else 'short round raised ring',
                         'the scan pages looked at':', '.join(map(str,sorted(looked[sec,form]))),
                         'the LaTeX form':form,'the row of NOTATION.tsv':notation_id(form),
                         'occurrences changed':str(count),'place ids':' '.join(IDS[family])})
    return plans, notation


def compile_plan():
    readings={r['source leaf']:r for r in json.loads((CASE/'native_readings.json').read_text())['leaves']}
    assert len(readings)==45 and sum(r['candidate count'] for r in readings.values())==353
    overrides, initial, phases = {}, {}, []
    for edition in EDITIONS:
        files, occurrences=inventory(edition)
        assert dict(collections.Counter(r['family'] for r in occurrences))==EXPECTED
        overrides.update(files);initial.update(files)
    for family in FAMILIES:
        files, notation=[],[]
        for edition in EDITIONS:
            f,n=plan_one(edition,family,overrides,readings);files+=f;notation+=n
        phases.append({'family':family,'files':files,'notation':notation})
    residual={}
    for edition in EDITIONS:
        _, occurrences=inventory(edition,overrides)
        residual[edition]=dict(collections.Counter(r['family'] for r in occurrences))
        assert residual[edition]=={'zero-retained':342,'ring-retained':11},residual
    marker_old="n'+2n''+3n''"
    marker_new=r'n^{\prime}+2n^{\prime\prime}+3n^{\prime\prime}'
    for edition,(base,_,_) in EDITIONS.items():
        before=sum(t.count(marker_old) for p,t in initial.items() if p.startswith(base+'/'))
        after=sum(t.count(marker_new) for p,t in overrides.items() if p.startswith(base+'/'))
        assert before==after==1,(edition,before,after)
    return initial,overrides,phases,residual


def preview(initial,final,phases,residual):
    changed=[p for p in initial if initial[p]!=final[p]]
    result={'status':'dry run; no notation edition write',
            'unique changed files':len(changed),'residual after planned operations':residual,
            'families':[{'family':phase['family'],
                         'occurrences by edition':dict(collections.Counter({ed:sum(p['selected occurrences']
                             for p in phase['files'] if p['edition']==ed) for ed in EDITIONS})),
                         'fragments by edition':{ed:sum(len(p['rows']) for p in phase['files']
                             if p['edition']==ed) for ed in EDITIONS}}
                        for phase in phases],
            'files':[{'file':p,'before sha256':sha(initial[p]),'after sha256':sha(final[p])}
                     for p in changed]}
    return result


def settle_family(family):
    primary = IDS[family][0]
    evidence = {
        'p1': 'The left F label in the native327 diamond has one separately raised oblique stroke.',
        'p2': 'The upper F label in the native327 diamond has two separately raised oblique strokes.',
        'p3': ('The right F label in the native327 diamond is locally fused in the principal and same-copy grey. '
               'The personally opened1863 comparator shows two descending feet separated by an internal white '
               'channel under the joined left part, plus a separate third right stroke. G019 records the witness.'),
        'p4': 'The pi ladder on native353 ends in four separate raised strokes; both q runs on native404 also have four, confirmed in grey.',
        'p5': 'The native129 ladder and its terminal expression show five separately raised oblique strokes.',
        'p6': 'Each of the three selected native272 runs has six separately raised oblique strokes, with the smaller counts visible alongside.',
        'zero': ('Native237 rho-zero has a narrow vertical closed contour. The sixteen native91 initial-index '
                 'signs have the same narrow zero contour. The complete353-sign map follows every actual '
                 'candidate contour, including the nine short rings that previously used zero tokens.'),
        'ring': ('Both native216 enumerators have short round closed rings in principal and grey. The four '
                 'native404 angle signs and the native165 angular sign have narrow vertical zero contours; '
                 'their circle tokens therefore change to digit-zero atoms.'),
        'zero-retained': ('The raised sign after360 in the native21 fraction is a narrow vertical closed zero. '
                          'The actual current braced zero is retained at this census location.'),
    }[family]
    for index,(edition,_) in enumerate(EDITIONS.items()):
        pid=IDS[family][index]
        p=places()[pid]
        current=active_path(p['file (under repo/)']).read_bytes().decode('utf-8')
        line=current.splitlines()[int(p['line'])-1]
        expected=(plain_form(family) if family.startswith('p')
                  else r'^{\circ}' if family=='ring' and index==0 else '^{0}')
        assert expected in line,(pid,p['line'],expected,line)
        if family=='zero-retained':
            outcome,translation='right as it stands','nothing changed'
            detail=' The marked current source line was inspected after the earlier family operations; this already-canonical occurrence receives no physical edit.'
        elif index==0:
            outcome,translation='notation applied','carried into English and German'
            detail=(' One actual original-family transaction has now applied the recorded section mapping '
                    'to all three editions. The exact fragments and counts belong to '+primary+'.')
        else:
            outcome,translation='right as it stands','nothing changed'
            detail=(' This target census line was inspected in its actual current form after the completed '
                    +primary+' family transaction, which already records its physical target changes. '
                    'This later census settlement makes no additional edit.')
        add_place(pid,evidence+detail,outcome,translation,'ii_notation',page=PLACE_PAGES[family][index])


def certify_initial_and_final(initial, final, phases):
    receipts=[]
    for edition,(_,_,ledger) in EDITIONS.items():
        rows=[r for r in read_tsv(ledger) if r['volume']=='II' and r['kind']=='notation'
              and r['place'] in {IDS[f][0] for f in FAMILIES}]
        byfile=collections.defaultdict(list)
        for row in rows:byfile[row['file']].append(row)
        for relative,changes in byfile.items():
            current=active_path(relative).read_bytes().decode('utf-8')
            assert current==final[relative]
            prior=inverse_file(current,changes)
            assert prior==initial[relative]
            assert forward_file(prior,changes)==current
            assert LEAF.findall(prior)==LEAF.findall(current)
            receipts.append({'edition':edition,'file':relative,'before sha256':sha(prior),
                             'after sha256':sha(current),'exact ledger fragments':len(changes),
                             'inverse recovered actual preimage':True,'forward recovered current bytes':True,
                             'SourceLeaf sequence unchanged':True,'CRLF count':current.count('\r\n'),
                             'LF count':current.count('\n')-current.count('\r\n')})
    return receipts


def apply(initial,final,phases,residual):
    ids={pid for family in IDS.values() for pid in family}
    assert not ids.intersection(r['id'] for r in read_tsv('PLACES_DONE.tsv'))
    for relative,text in initial.items():
        assert active_path(relative).read_bytes().decode('utf-8')==text
    append_markdown('OPEN_DECISIONS.md',
        '\n\n## Volume II notation transaction order\n\n'
        'After the bounded beta patches and their independent exact-fragment checks, the final current '
        'prime proof covered39 combined occurrences in18 distinct forms,34 node/dimension pairs. '
        'The sequential physical transactions below use each original-edition census id and record '
        'matching English/German changes before settling the corresponding target census rows. '
        'The later target outcomes mean no additional edit after that named physical transaction. '
        'Order: P0517, P0571, P0623, P0662, P0681, P0693, P0755, P0705, then the retained '
        'native21 occurrence P0797/P0795/P0796. The candidate grouping is section-specific; '
        'zero/ring decisions come from353 individually read signs on45 distinct printed leaves.\n')
    phase_receipts=[]
    for phase in phases:
        family=phase['family']
        ledger_rows=collections.defaultdict(list)
        for plan in phase['files']:
            relative=plan['file'];edition=plan['edition']
            assert active_path(relative).read_bytes().decode('utf-8')==plan['before']
            target=OUT/'repo'/relative;target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(plan['after'].encode('utf-8'))
            ledger_rows[EDITIONS[edition][2]].extend(plan['rows'])
            record_changed(relative,'C3 II notation: native-read section prime mapping and occurrence-specific zero/ring shapes')
            phase_receipts.append({k:plan[k] for k in ('edition','family','file','before sha256','after sha256','selected occurrences','outer replacements')})
        for ledger,rows in ledger_rows.items():
            append_tsv(ledger,rows)
        append_tsv('NOTATION_APPLIED.tsv',phase['notation'])
        settle_family(family)
        event(IDS[family][0],'ii_notation',
              'Completed one actual family transaction in all three editions with exact math/per-leaf '
              'fragments, unchanged gaps, raw newline bytes and SourceLeaf tokens. Family '+family+
              '; changed occurrences per edition '+str(EXPECTED[family])+'. Target census items '
              'were settled only after this physical transaction. G021 records the native witnesses '
              'and current34-pair finite morphism proof.','computation or formal certificate')
        print('APPLIED',family,EXPECTED[family],flush=True)
    settle_family('zero-retained')
    for edition in EDITIONS:
        append_tsv('NOTATION_APPLIED.tsv',{'volume':'II','edition':edition,'section':'second_paper',
          'printed sign':'narrow vertical raised zero already in the selected form on native21',
          'the scan pages looked at':'21','the LaTeX form':'^{0}','the row of NOTATION.tsv':'N001',
          'occurrences changed':'0','place ids':' '.join(IDS['zero-retained'])})
    actual={}
    for edition in EDITIONS:
        files, occurrences=inventory(edition)
        actual[edition]=dict(collections.Counter(r['family'] for r in occurrences))
        assert actual[edition]==residual[edition]
        base=EDITIONS[edition][0]+'/'
        old_apostrophes=sum(t.count("'") for p,t in initial.items() if p.startswith(base))
        new_apostrophes=sum(t.count("'") for p,t in files.items() if p.startswith(base))
        old_atoms=sum(t.count(r'\prime') for p,t in initial.items() if p.startswith(base))
        new_atoms=sum(t.count(r'\prime') for p,t in files.items() if p.startswith(base))
        assert old_apostrophes-new_apostrophes==new_atoms-old_atoms==4498
    certificate=certify_initial_and_final(initial,final,phases)
    receipt=preview(initial,final,phases,actual)
    receipt['status']='applied; current sources verified by exact inverse and forward reconstruction'
    receipt['phases']=phase_receipts
    receipt['file certificates']=certificate
    receipt['added explicit prime atoms per edition']=4498
    receipt['changed notation occurrences per edition']=3337
    receipt['exact notation ledger fragments per edition']=1854
    (CASE/'notation_applied_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    event('C3-II-NOTATION-INVERSE','ii_notation',
          f'All{len(certificate)} changed files passed exact inverse and forward reconstruction against '
          'their actual current pre-transaction hashes. SourceLeaf sequences and newline bytes agree. '
          'Each edition has3337 changed notation occurrences in1854 exact ledger fragments and adds4498 '
          'explicit prime atoms for4498 removed active apostrophes. Actual residual is342 braced zeros '
          'and11 braced rings per edition, with no remaining candidate shorthand. Receipt G021/notation_applied_receipt.json.',
          'computation or formal certificate')
    print('SOURCE MUTATIONS COMPLETE',len(certificate),'unique files',actual,flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    initial,final,phases,residual=compile_plan()
    result=preview(initial,final,phases,residual)
    (CASE/'notation_dry_run.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='files'},indent=2))
    if args.apply:
        apply(initial,final,phases,residual)


if __name__=='__main__':
    main()
