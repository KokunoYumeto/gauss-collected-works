#!/usr/bin/env python3
"""Record the independently read, finite Article10 finding without changing its text."""
import hashlib
import json

from c3_records import OUT, active_path, add_place, append_markdown, append_tsv, event

D=OUT/'knowledge/CHEATSHEET/cases/G027';D.mkdir(exist_ok=True)
native=[
 'G025/III383-article10-first-table.png','G025/III383-article10-second-table-left.png',
 'G025/III383-article10-second-table-right.png','G027/III383-article9-identities-left.png',
 'G027/III383-article9-identities-right.png','G027/III383-article10-initial-values.png',
 'G027/III370-iii_figures-recurrence-left.png','G027/III370-iii_figures-recurrence-right.png']
reads={'worker':'root','actually opened':[{'file':n,'sha256':hashlib.sha256((D.parent/n).read_bytes()).hexdigest()} for n in native],
 'readings':[
 r'The first Article10 table fourth middle member is \(4(x^{\prime\prime\prime}-y^{\prime\prime\prime})\); the closing parenthesis is followed by the equality sign, with no raised square.',
 r'The second table first right member is \(xx-y^{\prime}y^{\prime}=59\). Its paired columns explicitly print \(x=7.9868500\) and \(y^{\prime}=4.395207\).',
 r'The same-page opening gives the squared-difference identities with coefficient \(1/4\), and the first example starts at \(x=\sqrt2,y=1\).',
 r'The two scan370 crops show the successive arithmetic means and square roots of products, with positive real inputs and positive square-root values.'],
 'scope':'Eight bounded native crops; no whole-page reading credit.'}
(D/'root_native_read.json').write_text(json.dumps(reads,indent=2)+'\n')
body=r'''# G027 — Two literal Article 10 expressions on Volume III scan 383

## Witness and decision

The principal witness is the supplied 1866 Volume III native scan 383, printed page 374. The local recurrence context is read on scan 370. Root and iii_figures each actually opened the same eight bounded native crops, listed with their exact hashes in `root_native_read.json` and `independent_iii_figures.json`.

At the required one-through-four-prime census locator, the fourth row of the first Article 10 table prints

\[
16(x^{\prime\prime\prime\prime}x^{\prime\prime\prime\prime}
-y^{\prime\prime\prime\prime}y^{\prime\prime\prime\prime})
=4(x^{\prime\prime\prime}-y^{\prime\prime\prime}).
\]

The middle member has no square after its closing parenthesis. The second table prints \(xx-y^{\prime}y^{\prime}=59\), alongside \(x=7.9868500\) and \(y^{\prime}=4.395207\). Both expressions are retained in the original, English and German editions. The adjacent notation operation changes only the exact prime encoding, with the equality of its TeX nodes recorded in G025.

## Exact finite evaluation of the first expression

The same native page sets \(x=\sqrt2,y=1\). Scan 370 specifies positive square roots in the arithmetic-geometric iteration. Construct the five actual pairs

\[
(a_0,b_0)=(\sqrt2,1),\qquad
a_{j+1}=(a_j+b_j)/2,\quad b_{j+1}=\sqrt{a_jb_j},
\qquad j=0,1,2,3.
\]

The evaluation homomorphism from \(\mathbb Q[U,V,W,Z]\) to the real algebraic numbers sends \((U,V,W,Z)\) to \((a_3,b_3,a_4,b_4)\). For a finite polynomial it sends each coefficient to itself and each monomial to the indicated product of these four actual numbers. Coefficientwise addition and finite coefficient convolution prove preservation of addition, multiplication and the unit.

The independent coefficient calculation verifies the exact identity

\[
\begin{aligned}
16(W^2-Z^2)-4(U-V)
={}&4(U-V)(U-V-1)\\
&+4(2W-U-V)(2W+U+V)-16(Z^2-UV).
\end{aligned}
\]

The last two terms have zero image under the displayed evaluation. For these three actual successive pairs, direct substitution gives \(a_j^2-b_j^2=(a_{j-1}-b_{j-1})^2/4>0\), and the positive averages and roots lie between \(1\) and \(\sqrt2<3/2\). Consequently \(0<a_3-b_3<1/2\), and the image of the first remaining term is strictly negative. This proves the discrepancy at the explicitly printed input.

Root's separate certificate encloses every square root using exact rational endpoints, checked by integer squaring. Four steps produce strictly disjoint rational intervals for the printed left and middle members. Their decimal displays begin, respectively, \(5.4354262662988775783\times10^{-20}\) and \(4.6628001313798032355\times10^{-10}\). These decimal displays summarize the exact endpoint comparisons in `root_finite_values.json`.

## Exact finite evaluation of the second expression

Use the homomorphism

\[
\epsilon:\mathbb Q[X,Y]\longrightarrow\mathbb Q,
\quad X\longmapsto159737/20000,
\quad Y\longmapsto4395207/1000000.
\]

On each polynomial, the finite sum of its evaluated monomials defines \(\epsilon\); coefficientwise addition and coefficient convolution again establish the homomorphism identities. The actual displayed decimals then give

\[
\epsilon(X^2-Y^2)=\frac{44471928349651}{10^{12}}
=44.471928349651,
\]

with difference from \(59\) equal to \(-14528071650349/10^{12}\). Both workers obtained these exact ratios separately. The independent certificate also evaluates the explicit boxes with half a last printed unit around each displayed decimal; the entire resulting interval lies between \(44.4719231557587525\) and \(44.4719335435427525\). Root used the wider full-last-unit box and verified its upper endpoint is below \(45\). Neither interval reaches the literal \(59\).

## Recorded scope

This finding is A0004. Its two bounded comparisons concern the expressions encountered during the marked prime reading. The terminating comma and grouped digits in the first table receive no exact-zero assertion. No general repaired statement is introduced. No edition text is changed for A0004.

The scripts `c3_iii383_finite_values.py` and `c3_iii383_independent.py` retain the two independent calculations. The first root run stopped at a mistyped expected-value assertion before writing a certificate; the exact Fraction calculation and the independent result identified the expected digits, and the completed certificate contains the verified ratio above.
'''
(D/'case.md').write_text(body)
rel='original-language/volume-III/sections/agm_382_383.tex'
lines=active_path(rel).read_text().splitlines();line=next(i for i,s in enumerate(lines,1) if s.startswith('16('))
append_tsv('PLACES_ADDED_BY_RUN.tsv',{'id':'A0004','volume':'III','scan page':'383','file (under repo/)':'repo/'+rel,'line':str(line),
 'kind':'two printed formula discrepancies encountered at the required prime census locator',
 'what the note says':r'The first table fourth middle member has \(4(x^{\prime\prime\prime}-y^{\prime\prime\prime})\) without a square; the second first right member prints \(xx-y^{\prime}y^{\prime}=59\). Exact finite evaluations and separate native reads preserve both literals.',
 'note file':'knowledge/CHEATSHEET/cases/G027/case.md'})
evidence=r'The fourth row of the first Article10 table visibly lacks a raised square after \(4(x^{\prime\prime\prime}-y^{\prime\prime\prime})\). The second table visibly prints \(xx-y^{\prime}y^{\prime}=59\), with \(x=7.9868500\) and \(y^{\prime}=4.395207\) in the paired columns. Two actual native reads and separate exact evaluations give the second value \(44.471928349651\) and prove distinct fourth-row members at the printed first input \((\sqrt2,1)\). Both literals remain in all three editions; G027 records the exact maps and bounded scope.'
append_tsv('SOURCE_SLIPS.tsv',{'volume':'III','scan page':'383','line':str(line),
 'what is printed':r'First table fourth middle member \(4(x^{\prime\prime\prime}-y^{\prime\prime\prime})\); second table first right member \(xx-y^{\prime}y^{\prime}=59\).',
 'what the context requires':r'The explicitly constructed fourth AGM pair has \(16(a_4^2-b_4^2)=4(a_3-b_3)^2\). Evaluation of the literal second expression at its printed finite decimals gives \(44471928349651/10^{12}\).',
 'why':r'The exact polynomial evaluation and rational square-root interval calculations in G027 independently prove the first discrepancy. The two rational decimal evaluations agree on \(44.471928349651\); both explicit last-digit boxes lie below \(45\). Eight native crops were actually read by each worker.',
 'file':rel,'evidence':'knowledge/CHEATSHEET/cases/G027/case.md; root_native_read.json; root_finite_values.json; independent_iii_figures.json',
 'checked by':'iii_figures','place id':'A0004'})
append_tsv('SOURCE_FINDINGS.tsv',{'id':'C3-III383-AGM','source and version':'C. F. Gauss, Werke III, principal1866 native scan; read2026-12-13',
 'locator':'Article10, printed374, native383; recurrence native370; original sections/agm_382_383.tex',
 'claim':r'The displayed first-table fourth equality uses \(4(x^{\prime\prime\prime}-y^{\prime\prime\prime})\), and the second first right member asserts \(xx-y^{\prime}y^{\prime}=59\).',
 'kind':'literal expressions fail two exact finite evaluations',
 'evidence':r'The explicit polynomial evaluation at \((a_3,b_3,a_4,b_4)\), starting at \((\sqrt2,1)\), sends the difference of the first two printed members to a strictly negative value. Root independently obtains disjoint exact rational intervals. The separate map \(X\mapsto159737/20000,Y\mapsto4395207/1000000\) sends \(X^2-Y^2\) to \(44471928349651/10^{12}\), with exact residual \(-14528071650349/10^{12}\) from59.',
 'repair and scope':'Both printed expressions retained in the original and both targets. Two bounded evaluations only; no general repair theorem or exact-zero claim for the table truncation.',
 'check events':'A0004; C3-III383-FINITE; independent_iii_figures.json; root_native_read.json'})
append_tsv('knowledge/CHEATSHEET/CASES.tsv',{'case':'G027','volume':'III','scan page':'383;370 context','printed page':'374;361 context',
 'kind':'two literal Article10 formulas; exact finite algebraic and rational evaluation',
 'files':'cases/G027/case.md; cases/G027/root_native_read.json; cases/G027/root_finite_values.json; cases/G027/independent_iii_figures.json',
 'decision':'A0004 retains both printed expressions in all three editions; eight bounded native crops per worker and two separately computed finite certificates.',
 'checked by':'iii_figures','written by':'GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C3, worker root'})
append_markdown('knowledge/CHEATSHEET/INDEX.md','\n- [G027 — Two literal Article 10 expressions](cases/G027/case.md): native383 formulas retained; separate exact polynomial and rational interval evaluations at the displayed inputs.\n')
add_place('A0004',evidence,'source slip kept as printed','nothing changed','root','iii_figures')
event('C3-III383-NATIVE-ROOT','root','Actually opened the eight bounded native crops identified in G027/root_native_read.json; literal prime counts, missing square, displayed decimals, same-page input and positive-root recurrence read directly. No whole-page credit.')
print('Recorded A0004/G027; no edition changes.')
