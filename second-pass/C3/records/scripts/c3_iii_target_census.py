#!/usr/bin/env python3
"""Settle the thirty target census rows from root's actual bounded native reads."""
import argparse
import hashlib
import json

from c3_records import OUT, active_path, add_place, places, read_tsv

D = OUT / 'knowledge/CHEATSHEET/cases/G025'
SPECS = [
 ('P0518','P0520','P0522',183,1,r'Note 19 visibly sets the three symbols \(T,T^{\prime},T^{\prime\prime}\); the middle member has one detached upper-right stroke. The single-prime note family was physically encoded under P0522.'),
 ('P0519','P0521','P0523',383,1,r'In the first row of the first Article 10 table, both factors in \(x^{\prime}x^{\prime}\) and both in \(y^{\prime}y^{\prime}\) have one raised stroke. The physical single-prime body family, including the separately inventoried explicit left primes, is recorded under P0523.'),
 ('P0572','P0574','P0576',183,2,r'The final symbol in the note 19 sequence is \(T^{\prime\prime}\), with two distinct strokes above its right edge. The note two-prime family was physically encoded under P0576.'),
 ('P0573','P0575','P0577',383,2,r'The second row of the first Article 10 table shows \(x^{\prime\prime}x^{\prime\prime}-y^{\prime\prime}y^{\prime\prime}\), with two strokes on each factor; the right member has single-prime arguments and a separate square. The two-prime body encoding is recorded under P0577.'),
 ('P0624','P0626','P0628',382,3,r'In note 30 the second quotient has \(x^{\prime\prime}-x^{\prime\prime\prime}\) above \(x^{\prime\prime\prime}\), and the corresponding numerator on the right repeats triple-primed factors. Both native halves of this note were read. The physical note three-prime family is recorded under P0628.'),
 ('P0625','P0627','P0629',383,3,r'The third row of the first Article 10 table carries three separate strokes on each factor of \(x^{\prime\prime\prime}x^{\prime\prime\prime}-y^{\prime\prime\prime}y^{\prime\prime\prime}\). The triple-prime arguments also appear in the following row, whose literal unsquared middle member is preserved and examined separately at A0004. Physical prime encoding is recorded under P0629.'),
 ('P0663','P0664','P0665',383,4,r'The fourth row of the first Article 10 table has four raised strokes on every factor of the left member multiplied by \(16\). The neighbouring middle member has triple-prime arguments and its printed closing parenthesis is followed directly by the equality sign. The four-prime physical family is recorded under P0665; A0004 records the literal formula separately.'),
 ('P0682','P0683','P0684',186,5,r'The zeta ladder ends with \(\zeta^{\prime\prime\prime\prime\prime}\) at the left of the fourth equation. Five raised strokes are separately visible. The fifteen five-prime occurrences per edition were individually counted across their native witnesses, and their physical encoding is recorded under P0684.'),
 ('P0694','P0695','P0696',204,6,r'The displayed \(a\) ladder reaches six raised strokes, and the paired \(R\) counterpart likewise has six. This native context also separately shows the five-stroke neighbours. The six six-prime occurrences per edition were individually counted, with physical encoding recorded under P0696.'),
 ('P0706','P0708','P0710',69,0,r'Note 13 shows a vertically extended raised zero after \(45\), after each of the two appearances of \(\varphi=360\), and after the final \(m\times360\). These four note signs now use the zero form established by the actual principal crops; the physical changes belong to P0710.'),
 ('P0707','P0709','P0711',30,0,r'The marked scan 30 body formulas show narrow upright zero forms after their angle numerals. All eight local signs were actually read in four bounded native crops. The wider body family includes the additionally recovered scan 239 sign in \(17^{0}16^{\prime}57^{\prime\prime}\); its fifty-three physical changes are recorded under P0711.'),
 ('P0738','P0739','P0740',494,0,r'The opening sentence of scan 494 visibly has \(360^{0}\), and the first table entry has \(71^{0}33^{\prime}\). Both raised signs have tall oval contours. The eleven braced-circle source candidates, including these two, were physically mapped to their read zero forms under P0740.'),
 ('P0756','P0757','P0758',432,0,r'The marked displayed relation reads \(Fa-\frac{a}{90^{0}}F90^{0}=Ga\); both signs above the baseline after \(90\) are vertical zero forms. The explicit braces around the body zero family were supplied under P0758, with their unchanged TeX nodes proved in G025.'),
 ('P0799','P0801','P0803',388,0,r'The right half of the scan 388 table clearly prints raised zeros after \(360\), \(180\), \(90\) and \(85\). After \(71\) the principal has a broken thin trace; that cell carries the separate documented local doubt A0003. The established zero forms are retained, and this row makes no printed-zero claim for the unresolved trace.'),
 ('P0798','P0800','P0802',268,0,r'Note 21 gives the arc \(27^{0}54^{\prime}0^{\prime\prime}\). The principal raised sign after \(27\) is rounder, while the matched grey crop shows the vertically oval zero. The existing note zero is retained with that witness qualification, and the adjacent one- and two-stroke angle marks were directly read.'),
]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args()
    p=places();done={r['id']:r for r in read_tsv('PLACES_DONE.tsv')}
    receipt=json.loads((D/'notation_applied_receipt.json').read_text())
    assert receipt['status']=='applied; exact inverse and forward certificates passed'
    assert receipt['unique changed files']==321
    rows=[]
    for en,de,original,leaf,n,evidence in SPECS:
        assert original in done,original
        for pid,edition in ((en,'English'),(de,'German')):
            path=active_path(p[pid]['file (under repo/)']);raw=path.read_bytes();text=raw.decode()
            needle=(r'\prime'*n) if n else r'^{0}'
            hits=[i for i,line in enumerate(text.splitlines(),1) if needle in line]
            assert hits,(pid,needle)
            if pid in ('P0799','P0801'):
                assert r'\SourceUncertain{71^{0}}{71}' in text
            row={'id':pid,'edition':edition,'source family':original,'leaf':leaf,'line':hits[0],
                 'file':p[pid]['file (under repo/)'],'sha256':hashlib.sha256(raw).hexdigest(),
                 'evidence':evidence+f' The current {edition} counterpart carries this reading; this target census row adds no further physical edit.'}
            rows.append(row)
    viewed=['III388-table-left-iii-pages.png','III388-table-right-iii-pages.png','III432-upper-iii-pages.png',
            'III383-article10-first-table.png','III383-article10-second-table-left.png','III383-article10-second-table-right.png',
            'III494-upper-left-iii-pages.png','III494-upper-right-iii-pages.png','III494-table-first-iii-pages.png']
    result={'worker':'root','rows':rows,'additional actually opened images':[
        {'name':name,'sha256':hashlib.sha256((D/name).read_bytes()).hexdigest()} for name in viewed],
        'earlier actual native evidence':['root_prime_readings.json','root_zero_readings.json'],
        'encoding proof':'root_prime_node_check.json',
        'scope':'Thirty target census settlements after the fifteen original-ledger physical families. No whole-page credit.'}
    (D/'root_target_census_readings.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.apply:
        assert not any(r['id'] in done for r in rows)
        for r in rows:
            add_place(r['id'],r['evidence'],'right as it stands','nothing changed','root',page=r['leaf'],line=r['line'])
    print(('Applied' if args.apply else 'Prepared')+' thirty target census rows.')

if __name__=='__main__':main()
