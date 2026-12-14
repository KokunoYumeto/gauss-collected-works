#!/usr/bin/env python3
"""Record root's actual bounded original-III PDF comparisons, supplied by the reader."""
import hashlib
import json
from pathlib import Path
from c3_records import OUT, event

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

dest=OUT/'reviews/III/original'
receipt=dest/'original_root_review.json'
if receipt.exists(): raise FileExistsError(receipt)
names=json.loads((dest/'root_actual_view_names.json').read_text())
names.append('s0352_pdf0340_note26_root.png')
assert len(names)==len(set(names))==55
manifests=[json.loads((dest/n).read_text()) for n in ('render_manifest.json','root_supplemental_manifest.json')]
pdf=OUT/manifests[0]['PDF']
assert sha(pdf)=='dec71a035af9c21c2a8187803d45b86e8411289071601f23447a91071c10df1d'
regions={Path(r['image']).name:r for m in manifests for r in m['regions']}
opened=[]
for n in names:
    r=regions[n]
    assert sha(OUT/r['image'])==r['SHA-256']
    opened.append(r)
findings={
28:r'The raised zero in the angle \(180^{0}\) agrees with the native crop.',
29:r'The eight raised-zero angle signs retain their zero contours and adjacent terms.',
30:r'The eight selected raised zeros agree in the upper, middle and lower formulas.',
67:r'The 22 raised-zero occurrences agree in the trigonometric expressions. The overlapping and boundary bands were actually opened; an empty boundary is not a separate textual finding.',
68:r'The 14 raised zeros agree in the displayed angle formulas and surrounding argument.',
69:r'The three body zeros and four note13 zeros agree. The note actually emits in the PDF57 lower band indexed to source70; both source69 and source70 regions were opened.',
70:r'The body angle has the recorded raised zero. The same reviewed output page also contains source69 note13, cross-referenced above.',
117:r'The 19 selected raised zeros agree. The distinct principal \(45^{\mathrm a}\) remains literal and agrees with the earlier native and matched grey comparison, whose differing zero is recorded separately.',
121:r'The two selected looped beta signs, before \(B\) and \(BR\), are visibly looped in the final formula. The selected raised-zero angle signs remain legible.',
141:r'The \(F\) ladder runs through six primes, with the five- and six-prime occurrences preserved. Eleven selected beta signs have the looped shape.',
142:r'The five-prime elimination reference and six-prime VIII/IX terms agree. Five selected beta signs have the looped shape.',
208:r'The one- and two-prime differences and \(F\) arguments agree. Four beta signs in differences and three in arguments are looped.',
213:r'The polynomial rows preserve their prime counts, including the later four-prime alpha terms, and all four selected beta signs are looped. The literal \(VI\) glyphs remain.',
236:r'The four selected angle signs visibly render as raised zeros in PDF217.',
239:r'The angle renders as \(17^{0}\,16^{\prime}\,57^{\prime\prime}\), matching the native raised zero, one minute stroke and two seconds strokes.',
246:r'The three differential rows retain the native prime counts and all three selected beta coefficients visibly have the looped shape.',
352:r'The main formula bands preserve their prime counts. A separately rendered PDF340 footnote band was actually opened because the next body anchor excludes the note from standard crops. Note26 shows all 24 selected one/two-prime occurrences and six looped beta signs.',
494:r'The table begins with \(71^{0}\,33^{\prime}\,56^{\prime\prime}\); the following prose has \(360^{0}\). Both raised zeros agree with the previously opened native table and upper halves. The following quadratic form retains its one- and two-prime coefficients.'}
assert sorted({r['source leaf'] for r in opened})==sorted(findings)
case=OUT/'knowledge/CHEATSHEET/cases/G025'
prior=['root_zero_readings.json','root_prime_readings.json','root_target_census_readings.json']
native=[]
for fn in prior:
    j=json.loads((case/fn).read_text())
    image_names=j.get('actual_opened_images',[])+[x['name'] for x in j.get('additional actually opened images',[])]
    for n in image_names:
        if any(n.startswith(f'III{leaf:03}') for leaf in findings):
            p=case/n
            native.append({'image':p.relative_to(OUT).as_posix(),'SHA-256':sha(p),'actual prior reading receipt':(case/fn).relative_to(OUT).as_posix()})
unique={r['image']:r for r in native}
data={'worker':'root','volume':'III','edition':'original','PDF':pdf.relative_to(OUT).as_posix(),'PDF SHA-256':sha(pdf),'PDF pages':542,'actual PDF images':opened,'actual PDF image count':len(opened),'source leaves':sorted(findings),'findings':{str(k):v for k,v in findings.items()},'native evidence':list(unique.values()),'prior native reading receipts':[{'file':(case/n).relative_to(OUT).as_posix(),'SHA-256':sha(case/n)} for n in prior],'result':'The selected changed forms agree with their actually read native places; no new discrepancy in these bounded comparisons.','scope':'Eighteen source-leaf contexts and55 actual PDF bands, including boundaries. This does not claim whole-page reading or readings of generated but unopened bands. Source306,308,333,369,424 are assigned to iii_figures; the other12 nonfigure leaves are assigned to iii_notation.'}
receipt.write_text(json.dumps(data,indent=2)+'\n')
(dest/'root_actual_view_names.json').write_text(json.dumps(names,indent=2)+'\n')
lines=['# Volume III original: root marked-region PDF comparisons','',f'Final PDF: `{data["PDF SHA-256"]}`; 542 pages.','',data['scope'],'',data['result'],'','| Source leaf | Actual finding |','|---|---|']
lines += [f'| {k} | {v} |' for k,v in findings.items()]
lines += ['','The JSON receipt contains exact PDF/image hashes, rendered coordinates, actual viewed-image identities and the prior actual native-reading receipts. The supplementary note26 band was opened after its creation. No edition source was changed by this review.','']
(dest/'original_root_receipt.md').write_text('\n'.join(lines))
event('C3-III-ORIGINAL-PDF-ROOT','root','Actually compared55 recorded PDF bands for18 source-leaf contexts against the native crops already read by root. The final542-page PDF hash and all viewed-image hashes are in reviews/III/original/original_root_review.json. Source352 note26 was rendered separately beyond the next body anchor and its24 prime occurrences and six looped beta signs were actually read. No new discrepancy in these bounded comparisons; no whole-page credit.')
print('Recorded55 actual PDF bands across18 source leaves.')
