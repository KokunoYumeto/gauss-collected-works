"""Record root's actual sixty displayed PDF bands; this script does not read images."""
import datetime
import hashlib
import json
from pathlib import Path
from c3_records import OUT, event, read_tsv

base = OUT / 'reviews/II/original'
case = OUT / 'knowledge/CHEATSHEET/cases/G021'
names = json.loads((base / 'root_viewed_names.json').read_text())
manifest = json.loads((base / 'render_manifest.json').read_text())
regions = {Path(r['image']).name: r for r in manifest['regions']}
assert len(names) == len(set(names)) == 60
viewed = [regions[n] for n in names]
assert hashlib.sha256((OUT / manifest['PDF']).read_bytes()).hexdigest() == manifest['PDF SHA-256']
for region in viewed:
    assert hashlib.sha256((OUT / region['image']).read_bytes()).hexdigest() == region['SHA-256']

findings = {
21: r'Already braced tall zero in \(360^{0}/n\) remains clearly raised and narrow.',
72: r'Eight locally corrected looped beta signs in the bracket display and its two following \(\varphi\) formulas agree with the bounded native crops. The adjacent \(a,b\) one-prime forms remain legible.',
86: r'Three complete beta signs in the first list of III have the recorded looped form; the adjacent alpha series retains its prime counts.',
91: r'Twenty looped beta signs and sixteen zero-index forms in the first Article17 paragraph, ending at solutiones diversas, agree with the native scope. The four beta signs of the next paragraph carry no new reading here.',
129: r'The \(k\) prime ladder and the \(m\) ladder are legible, with five separate strokes on the final \(m^{\prime\prime\prime\prime\prime}\) equality.',
165: r'The angular \(360^{0}\) has the tall raised zero recorded in the native and grey witnesses. The adjacent one- and two-prime \(a,b\) forms retain their counts.',
216: r'The two enumerators have the recorded small rings, \(1^{\circ}\) and \(2^{\circ}\).',
237: r'The Article355 occurrences of \(\rho^{0}\) retain the narrow raised zero.',
255: r'Four locally corrected looped beta signs, in the modulus, \(x\) exponent, last \(R\) exponent and nested \(r/g\) exponent, agree with the native crop. The surrounding prime levels remain legible.',
256: r'Five locally corrected looped beta signs agree with the native scope. The \(R\) prime and \(k\) prime levels, and the outer \(r\) prime with inner \(k\) primes inside the \(g\) exponent, preserve the separate one-, two- and three-prime levels.',
265: r'All six enumerator/reference signs have small rings: the four numbered entries and the two inline references.',
272: r'The \(A\) comparison ladder retains its six-prime, five-prime and four-prime counterparts. Raised zeros in the \(45\)-angle expression, \(b,f\) results and trigonometric table are narrow zeros; one-, two- and three-prime \(b\) signs retain their exact stroke counts.',
276: r'The first French enumerator shows \(1^{\circ}\), as in the native crop.',
277: r'The next French enumerators show \(2^{\circ}\) and \(3^{\circ}\). The six complete locally corrected beta signs have the recorded looped form; prime counts on \(A,B,C\) remain legible.',
303: r'In the product and its factors, \(p^{\prime\pi^{\prime}}\) and \(p^{\prime\prime\pi^{\prime\prime}}\) preserve both the base-prime and exponent-prime levels. The exact node equality is independently recorded in the 34-pair proof.',
315: r'All six locally corrected beta signs in the inline sum and its displayed product have the looped form. The accompanying \(\alpha,t,u\) zero-, one- and two-prime positions agree with the native context.',
353: r'Raised zeros on \(\pi,p,P,x,y,t\) and in the following table retain the recorded tall shape. The \(\pi\) classification ladder has one through four primes.',
364: r'The fourteen beta signs in the four equations and subsequent argument have the looped form. The first enumerator and \(y,Y\) forms retain raised zeros; the \(\theta\) table retains its one-prime forms.',
365: r'The six beta signs in the second case have the looped form. The second enumerator, \(x,X,p,P\) forms and the table headings retain tall raised zeros. The better column retains its two-prime \(\theta\) entries.',
404: r'The \(q\) expression and product retain the recorded four-prime sign. All four \(72,36\) angular signs in the highest-measure formula are tall raised zeros, matching the native and grey readings.'
}
assert {r['source leaf'] for r in viewed} == set(findings)
native = []
for item in json.loads((case / 'native_readings.json').read_text())['leaves']:
    if item['source leaf'] in findings and item['second reader'] == 'root':
        native.extend(dict(c, source_leaf=item['source leaf'], evidence='earlier root second reading') for c in item['opened crops'])
native.extend(json.loads((case / 'root_additional_native_views.json').read_text())['viewed'])
receipt = {
    'worker': 'root', 'date': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
    'PDF': manifest['PDF'], 'PDF SHA-256': manifest['PDF SHA-256'],
    'scope': 'Actual visual comparison of marked notation regions on twenty original-edition leaves; sixty PDF bands displayed. Context bands confer no whole-page reading credit.',
    'viewed': viewed, 'native evidence': native, 'findings by source leaf': findings,
    'verdict': 'No discrepancy found in the assigned marked regions. No edition edit resulted from this rendered review.',
    'boundary': 'Uncorrected beta signs outside the previously read native bounds received no new native-form determination from their appearance in the PDF.'
}
(base / 'root_review.json').write_text(json.dumps(receipt, indent=2, ensure_ascii=False)+'\n')
lines = ['# Volume II original: root rendered review', '',
         'PDF SHA-256: `'+manifest['PDF SHA-256']+'`.', '', receipt['scope'], '', receipt['verdict'], '',
         '| Source leaf | Actual finding |', '|---|---|']
lines += [f'| {leaf} | {finding} |' for leaf, finding in findings.items()]
lines += ['', 'The accompanying root_review.json records the sixty exact image hashes, PDF coordinates, native evidence and scope boundary. The separate figure receipt covers the seven figure leaves.', '', receipt['boundary'], '']
(base / 'root_receipt.md').write_text('\n'.join(lines))
if not any(r['statement id'] == 'C3-II-ORIGINAL-PDF-ROOT' for r in read_tsv('CHECK_EVENTS.tsv')):
    event('C3-II-ORIGINAL-PDF-ROOT', 'root', 'Actually viewed sixty PDF bands on twenty source leaves and compared the assigned notation regions with the recorded native readings. No discrepancy found; exact PDF/image hashes, per-leaf findings and evidence are in reviews/II/original/root_review.json. No whole-page credit and no source edits.')
print('Recorded 60 actual PDF views on 20 leaves; all current hashes match.')
