"""Enter four individually read printed findings without changing an edition."""
import collections
import csv
import datetime
import json
from pathlib import Path
import sys

import c3_records as r

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'out'
CASE = OUT/'knowledge/CHEATSHEET/cases/G034'
r.WHO = 'GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '


def main():
    for name in ['root_read.json','native339_independent.json','native426_499_independent.json',
                 'math_logarithm_independent.md','exact_checks.json','case.md']:
        assert (CASE/name).is_file(), name
    native = json.loads((CASE/'root_read.json').read_text())
    printed_log = r'\(\log(1+\mu\cos\varphi)=2\{\frac{\mu}{1+\sqrt{1-\mu\mu}}\cos\varphi-\left(\frac{\mu}{1+\sqrt{1-\mu\mu}}\right)^2\frac{\cos2\varphi}{2}+\left(\frac{\mu}{1+\sqrt{1-\mu\mu}}\right)^3\frac{\cos3\varphi}{3}\)'
    specifications = [
        dict(id='A0029',page='339',line='382',file='original-language/volume-III/sections/nachlass_interpolation_332_341.tex',
             statement='C4-III339-EXTRA-PAREN',kind='unmatched closing parenthesis',
             reading=native['readings']['339'],
             printed=r'\(\Phi(x+t)-\Phi(x+t_0)=\int_{t_0}^{t}\varphi(x+t)\,dt),\)',
             repair=r'\(\Phi(x+t)-\Phi(x+t_0)=\int_{t_0}^{t}\varphi(x+t)\,dt\).',
             evidence='All three argument parentheses already have their own closing partners; the final closing parenthesis has no opener. The neighboring second integral has the same structure without that extra delimiter. This diagnoses the punctuation only; no general integration theorem is newly certified.'),
        dict(id='A0030',page='426',line='226',file='original-language/volume-III/sections/lemn_422_431.tex',
             statement='C4-III426-OPEN-BRACE',kind='unclosed printed grouping in a posthumous fragment',
             reading=r'The Article 7 display visibly opens a brace after \(2\), before the first cosine term, and ends after the third denominator \(3\) with no closing brace and no continuation mark. The next line is a separate \(\log Q\psi\varpi\) formula. Both native readers opened the complete line in overlapping full-resolution crops; the current three editions faithfully retain this unfinished grouping.',
             printed=printed_log,
             repair=r'A closing brace would complete the grouping after the third term. It would not make the finite equality true; the separate mathematical defect and the complete bounded repair are C4-III426-LOG-EXPANSION.',
             evidence='The opening brace is clear; blank paper follows the third term before the independent next display. This is a syntactic observation about an unfinished posthumous entry, with no inference that the printed three terms form a valid identity.'),
        dict(id='A0031',page='426',line='225',file='original-language/volume-III/sections/lemn_422_431.tex',
             statement='C4-III426-LOG-EXPANSION',kind='incomplete logarithmic expansion: missing constant and continuation',
             reading=r'The complete printed line gives the left side \(\log(1+\mu\cos\varphi)\) and exactly three grouped cosine terms of orders \(1,2,3\). No term independent of \(\varphi\) and no continuation mark appears. The following line starts a different logarithm formula. Root and restore read that exact line on the native leaf; the current original and both translations preserve it.',
             printed=printed_log,
             repair=r'For real \(-1<\mu<1\), \(\varphi\in\mathbb R\), natural logarithm and \(r=\mu/(1+\sqrt{1-\mu^2})\), the complete identity is \(\log(1+\mu\cos\varphi)=-\log(1+r^2)+2\sum_{n=1}^{\infty}(-1)^{n+1}r^n\cos(n\varphi)/n\). Both the constant and continuation are needed. No later elliptic-function formula is certified.',
             evidence=r'At \(\mu=3/5\), \(\varphi=\pi/2\), one has \(r=1/3\): the printed left side is \(0\), while the finite three-term right side gives \(1/9\). Even the infinite cosine continuation without a constant gives \(\log(10/9)\). The factorization \(1+\mu\cos\varphi=(1+2r\cos\varphi+r^2)/(1+r^2)\) and the absolutely convergent logarithm series prove the stated repair. Root exact certificate and vi_english independent proof agree.'),
        dict(id='A0032',page='499',line='275',file='original-language/volume-III/sections/pentagramma_bemerkungen_492_501.tex',
             statement='C4-III499-RELATION-WORD',kind='lexical misprint in a relation-table heading',
             reading=native['readings']['499'],printed='The table heading reads “propositional” above “den Zahlen”.',
             repair='The immediate numerical-relation context indicates “proportional den Zahlen”. This is a contextual lexical repair; the individual elliptic-function relations in the table are not newly proved.',
             evidence='Both readers distinguish the printed internal sequence “siti” in the full-resolution heading. The adjoining headings describe three quantities in relation to a column of numbers and an equivalent column; the relational word is proportional. This finding records the misprint and the scope of the inference, preserving the printed word in all three texts.')
    ]
    already={row['id'] for row in r.read_tsv('PLACES_ADDED_BY_RUN.tsv')}
    assert not already.intersection(item['id'] for item in specifications), 'Already recorded'
    evidence_path='knowledge/CHEATSHEET/cases/G034/case.md; root_read.json; native339_independent.json; native426_499_independent.json; math_logarithm_independent.md; verify.py; exact_checks.json'
    for item in specifications:
        place=item['id'];statement=item['statement']
        r.append_tsv('PLACES_ADDED_BY_RUN.tsv',{'id':place,'volume':'III','scan page':item['page'],
                     'file (under repo/)':item['file'],'line':item['line'],
                     'kind':'printed source finding discovered during Hexagon review',
                     'what the note says':item['reading'],'note file':'out/knowledge/CHEATSHEET/cases/G034/case.md'})
        r.append_tsv('PLACES_DONE.tsv',{'id':place,'volume':'III','scan page':item['page'],
                     'file (under repo/)':item['file'],'line':item['line'],
                     'what the scan shows':item['reading'],'outcome':'source slip kept as printed',
                     'translations':'nothing changed','read by':'root','checked by':'restore'})
        r.append_tsv('SOURCE_SLIPS.tsv',{'volume':'III','scan page':item['page'],'line':item['line'],
                     'what is printed':item['printed'],'what the context requires':item['repair'],
                     'why':item['evidence'],'file':item['file'],'evidence':evidence_path,
                     'checked by':'restore (native); root and vi_english (mathematics)' if place=='A0031' else 'root; restore',
                     'place id':place})
        events=[statement+'-NATIVE-root',statement+'-NATIVE-restore',statement+'-CHECK-root']
        if place=='A0031':events.append(statement+'-PROOF-vi_english')
        r.append_tsv('SOURCE_FINDINGS.tsv',{'id':statement,
                     'source and version':'C. F. Gauss, Werke III, Göttingen 1866, edited by Ernst Schering; principal GDZ PPN235999628; supplied native archive SHA-256 c3c940b043387ebfc10c2346b7bd97506912f5c0947c9308eea46f59b8482adf',
                     'locator':f"Native leaf {item['page']}, printed page {int(item['page'])-9}; {item['file']}, line {item['line']}; place {place}",
                     'claim':item['printed'],'kind':item['kind'],'evidence':item['evidence'],
                     'repair and scope':item['repair'],'check events':'; '.join(events)})
        r.event(events[0],'root',item['reading'])
        r.event(events[1],'restore','Independent actual native reading confirms the printed feature; exact images, hashes and current counterparts are in G034/'+('native339_independent.json' if place=='A0029' else 'native426_499_independent.json')+'. No whole-page credit.')
        r.event(events[2],'root',item['evidence'],'computation or formal certificate' if place=='A0031' else 'targeted proof check')
        if place=='A0031':
            r.event(events[3],'vi_english','Independent proof and counterexample in G034/math_logarithm_independent.md confirm the finite failure, the missing constant in the infinite continuation, and the repair under the explicit real domain. No later source result is asserted.','independent re-proof')
    done=r.read_tsv('PLACES_DONE.tsv');iii=[row for row in done if row['volume']=='III']
    counts=collections.Counter(row['outcome'] for row in iii)
    r.update_row('PROGRESS_C3.tsv','volume','III',{'places':str(len(iii)),
                 'outcomes with their counts':'; '.join(f'{key}: {value}' for key,value in sorted(counts.items())),
                 'checkpoint':'C3 checkpoint10 contains the released three editions. C4 checkpoint04 is the next scheduled archive of four newly recorded printed findings and the eleven Hexagon parts.'})
    with (OUT/'knowledge/CHEATSHEET/CASES.tsv').open(newline='') as stream:
        cases=list(csv.DictReader(stream,delimiter='\t'))
    if not any(row['case']=='G033' for row in cases):
        r.append_tsv('knowledge/CHEATSHEET/CASES.tsv',{'case':'G033','volume':'II','scan page':'167; 398','printed page':'157; 388',
                     'kind':'two printed exponent slips and two omitted opening parentheses',
                     'files':'cases/G033/case.md; cases/G033/root_read.json; cases/G033/mathematical_findings.md; cases/G033/exact_checks.json',
                     'decision':'Retain A0025–A0028 as printed in all three editions; exact native readings and bounded algebraic checks are recorded.',
                     'checked by':'root; restore; vi_english; vi_german, with exact roles in the case','written by':'root'})
    r.append_tsv('knowledge/CHEATSHEET/CASES.tsv',{'case':'G034','volume':'III','scan page':'339; 426; 499','printed page':'330; 417; 490',
                 'kind':'unmatched delimiters; incomplete logarithm expansion; lexical table-heading slip',
                 'files':'cases/G034/case.md; cases/G034/root_read.json; cases/G034/native339_independent.json; cases/G034/native426_499_independent.json; cases/G034/math_logarithm_independent.md; cases/G034/exact_checks.json',
                 'decision':'Retain all printed forms. Separate the two syntactic findings from the mathematically checked logarithm completion and the contextual lexical repair.',
                 'checked by':'root and restore (native); root and vi_english (mathematics)','written by':'root'})
    r.append_markdown('knowledge/CHEATSHEET/INDEX.md','\n- [G034 — Volume III printed delimiters, logarithm fragment and table heading](cases/G034/case.md): A0029–A0032, three native regions independently read; exact counterexample and bounded real logarithm completion; every printed form retained.\n')
    r.append_markdown('OPEN_DECISIONS.md','\n### C4 Volume III additional printed findings, 2026-12-14\nA0029–A0032 were found during the required Hexagon review and independently read on native leaves 339, 426 and 499. The principal ink settles each feature. The logarithm display is an incomplete posthumous entry; G034 distinguishes its unmatched brace from the finite false equality and the missing constant in an infinite completion. Root and vi_english prove the repair in an explicitly bounded real domain. The printed “propositional” is a lexical finding only. All three current editions faithfully preserve these readings, so no artificial source or translation change is made. The findings, exact native evidence and mathematical checks are in the required ledgers and G034. No whole-page credit is added.\n')
    readme=OUT/'README.md';text=readme.read_text()
    text=text.replace('469 recorded decisions among 2249 provided and added places (2221 provided, 28 added)',
                      '473 recorded decisions among 2253 provided and added places (2221 provided, 32 added)')
    text=text.replace('The two inherited VI target-preservation cases',
                      'Volume III now has 63 settled places: A0029–A0032 preserve two printed delimiter defects, the incomplete logarithm expansion and a lexical table-heading slip, with independent native readings and the bounded mathematical proof in G034. The two inherited VI target-preservation cases',1)
    readme.write_text(text)
    print(json.dumps({'new_places':[item['id'] for item in specifications],'III_places':len(iii),'all_recorded':len(done),'total_places':2221+len(r.read_tsv('PLACES_ADDED_BY_RUN.tsv'))}))


if __name__=='__main__':
    main()
