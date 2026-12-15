#!/usr/bin/env python3
"""Persist root's actual completed IV.1 views; no rendering implies review."""
from pathlib import Path
import json,hashlib,datetime,csv,sys
R=Path('/workspace/scratch/416287173397/work');sys.path.insert(0,str(R/'out/scripts'))
import c3_records as rec
rec.WHO='GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '
WHO=rec.WHO+'root'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
part='IV.1';d=R/'out/hexagon'/part;pdf=d/(part+'.pdf')
assert sha(pdf)=='468027e8cf6466072ea911fcd0c8c1af18d991e14af8fd5bc444209a4a90f44a'
observations=[
(1,'title and disclosures','Part 1 of 9, first and second memoir dates, language navigation, model/settings credits, AI notices and CC0 fit clearly.'),
(2,'complete numbered Contents','Absolute language starts 6, 50 and 107 and References165 are visible. All long German entries have adequate separation from the page numbers.'),
(3,'About scope and work divisions','Articles1–22 and23–40, the1821/1823 presentations and1823 publication, retained whole-volume front matter and the first four part descriptions fit.'),
(6,'original language opening','Historical volume half-title is complete and centered.'),
(7,'historical title and portrait','The supplied profile portrait, society attribution and Göttingen1873 imprint are intact and fit.'),
(8,'original first-memoir title','Latin title and the15February1821 presentation/1823 publication lines fit.'),
(9,'original first body page','The memoir heading and Articles1–2 are legible, with normal paragraph and bottom-page spacing.'),
(10,'original probability and integral context','Articles3–4 and the inline integral at the bottom are legible; the integral glyph is not an ordinary letter.'),
(11,'original inline/display integrals','Articles5–6 show clear integral signs, infinites and products in both inline and display math.'),
(13,'original probability fractions','The worked probabilities, thirds, sixths, half, radicals and Gaussian integral retain distinct bars and numerator/denominator levels.'),
(15,'original dense derivatives and moment fractions','Derivative fractions, powers, the second-thirds comparison and the fifth coefficient in Article11 are clear and fit without collision.'),
(26,'original least-squares equations','Bracketed weights, derivative fractions and the large brace of equationsVII fit within the page; prime levels are distinct.'),
(37,'original curled-beta and blackletter context','The aligned weight formulas show clear curled-beta pairs and mixed alpha/beta/gamma products, blackletter denominators and prime levels.'),
(44,'original later body spread','Article38 transition, radicals, superscript zeros and the aligned error quantities are clear.'),
(47,'original dense product/glyph spread','Products of alpha and curled beta, sums, primes and powers in the fourth-moment derivation are legible without overlap.'),
(49,'original last body page','Article40 conclusion, its bounds and closing rule are complete; the page ends normally.'),
(50,'English language opening','Inherited edition title and dense whole-volume scope paragraph fit. This front matter is retained once in this first part.'),
(51,'English source-credit page','Historical and modern-source attributions continue cleanly through the bottom of the page.'),
(52,'English source-credit continuation','The continuation, lexical-source qualifications and historical image attribution fit without clipping.'),
(53,'English historical half-title','Translated volume half-title is complete and centered.'),
(56,'English first body page','Translated memoir title and Articles1–2 are complete and fit.'),
(59,'English probability prose and inline integral','The long loss-function discussion and inline integral are legible; paragraph and footer spacing are normal.'),
(66,'English multiple-integral context','Article12 transformation and Article13 transition have clear display integrals, differentials and prime levels.'),
(79,'English first-memoir close','Article22 weighted means, square roots, large fractions and the closing rule are complete and fit.'),
(92,'English curled-beta and blackletter context','Aligned weight formulas have clear curled-beta pairs, Greek products, blackletter denominators and distinct primes.'),
(104,'English later product spread','The fourth-moment expressions, powers, sums and the beginning of the mixed curled-beta products fit without collision.'),
(106,'English final body page','Article40 closing bounds and conclusion are complete; the closing rule is separate from the text.'),
(107,'German language opening','Inherited modern German edition title and dense whole-volume scope remain legible and fit wholly inside the page.'),
(108,'German source-credit page','The long attribution text and titles fit through the bottom continuation.'),
(109,'German source-credit continuation','The lexical and historical-source qualifications and portrait attribution fit without clipping.'),
(110,'German historical half-title','Historical German volume half-title is centered and complete.'),
(113,'German first body page','Translated memoir title, Article1 and Article2 opening fit; long German prose wraps normally.'),
(116,'German integral and probability prose','Inline and display integrals and the loss-function discussion are clear and fit.'),
(123,'German multiple-integral context','Article12 displays have distinct integrals, differential fractions, primes and continuation lines.'),
(137,'German first-memoir close','Article22 weighted means, radicals, large fractions and conclusion fit with a separate closing rule.'),
(150,'German curled-beta and blackletter context','The weight formulas show clear curled-beta pairs, mixed Greek products and blackletter denominators at their proper levels.'),
(162,'German later product spread','The fourth-moment formulas, prime levels and curled-beta products are legible and remain inside the margins.'),
(164,'German final body page','Article40, the closing bounds and final prose are complete, with clear inline fractions and a separate closing rule.'),
(165,'References first page','Historical witness and scholarly-source entries, their qualifications and the visible URLs wrap inside the page.'),
(166,'References final page','Remaining mathematical sources, edition source and CC0 reference are complete and fit.')]
assert len(observations)==40 and len({p for p,_,_ in observations})==40
views=[]
for p,why,seen in observations:
 png=R/f'_hexagon_review/{part}/p{p:04}.png'
 views.append({'PDF_page':p,'why':why,'what_was_seen':seen,'render_png':str(png.relative_to(R)),'render_sha256':sha(png),'dpi':130})
receipt={'part':part,'PDF_sha256':sha(pdf),'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'reviewer':WHO,'scope':'40 actual final-PDF full-page views at130dpi. Layout, glyph, formula and front/back matter checks only; no native-source reading or whole-source-page credit. There was no earlier over10pt overflow in this part.','status':'pass','views':views}
p=d/'ACTUAL_REVIEW_ROOT.json';p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
with (d/'RENDERED.tsv').open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['pdf_page','why','what_was_seen']);w.writerows((v['PDF_page'],v['why'],v['what_was_seen']) for v in views)
eventid='C4-HEXAGON-IV.1-ROOT-ACTUAL'
if not any(x['statement id']==eventid for x in rec.read_tsv('CHECK_EVENTS.tsv')):
 rec.event(eventid,'root',f'PASS: forty actual full-page views at130dpi of final PDF {sha(pdf)}. Title, complete Contents, every language opening, spread formulas and curled-beta contexts, body boundaries and References are legible. No source-page credit. Receipt {p.relative_to(R)} SHA256 {sha(p)}; RENDERED.tsv SHA256 {sha(d/"RENDERED.tsv")}.')
print(p.relative_to(R),sha(p),'40 views')
