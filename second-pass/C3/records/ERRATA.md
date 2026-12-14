# About these errata

Our models read the sources they use line by line, and in doing so they often notice mathematical slips. We collect them here for the authors of these works, and for anyone working on these subjects, to look at if they wish; each says how far it has been checked.

The list records readings and proposed repairs separately. It includes inherited observations. For evidence of complete page readings consult PAGE_RECORD.tsv. A local check of a formula says nothing about the rest of the page.

## Werke IV · Scan 14

40

**Printed reading**

\[
=\BareRoot{\tfrac32}-\tfrac16=0{,}6498299
\]

**Proposed reading**

\(\sqrt{\frac23}-\frac16\approx0{,}6498299\)

The preceding interval-probability formula and direct integration give the two-thirds radicand. The later primary-scan display visibly has three over two, so the transcription is correct and the printed mathematical slip is preserved. The line field is the LaTeX line, not a count of printed lines.

G008; statistics_COMPUTATION.tsv; targeted two-formula inspection only

## Werke I · Scan 156

Article 175; LaTeX line 118; full scan read in C2

**Printed reading**

\((-1,0.\,-84)\)

**Proposed reading**

\((-1,0,-85)\)

The local list is for determinant \(-85\). Under the source relation determinant equals squared middle coefficient minus the product of exterior coefficients, the printed entry has determinant \(-84\). Current LaTeX faithfully retains the printed digit 4 and period. IA leaf 161 gives 5 with a comma.

out/analysis/determinans_phase8_scan_crops/I156_table.png; [355, 1767, 1362, 2249]; factor 1.5; native source 10376..10388; NDS19-LIST; source/crop/native hashes and independent integer calculations in analysis/notation_determinans_scan_peer19_summary.json. Also analysis/c2_I156/READING.md and VARIANTS.tsv.

## Werke I · Scan 156

Article 175; LaTeX line 121; full scan read in C2

**Printed reading**

\(aa'=(a\alpha+b\beta)^2+D\gamma\gamma\)

**Proposed reading**

\(aa'=(a\alpha+b\gamma)^2+D\gamma\gamma\)

The preceding leading-coefficient transformation and the source relation between the determinant and coefficients require gamma in the squared expression. A proper substitution gives a concrete contradiction to the printed beta identity. Current LaTeX matches the beta glyph. The edition sets a looped beta. The variable in the printed expression is still beta.

out/analysis/determinans_phase8_scan_crops/I156_identity.png; [296, 2771, 1569, 3253]; factor 1.2; native source 11291..11327; NDS19-IDENTITY; source/crop/native hashes and independent integer calculations in analysis/notation_determinans_scan_peer19_summary.json. Also analysis/c2_I156/READING.md and VARIANTS.tsv.

## Werke I · Scan 152

Art. 172, product bound after adeoque, line 26

**Printed reading**

Göttingen p. 147, \(aa'\) non \(>\surd{\frac43 D}\)

**Proposed reading**

\(aa'\) non \(>\frac43 D\)

The separate bounds multiply to \(4D/3\). The properly equivalent reduced forms \((2,1,2)\) and \((2,-1,2)\) have product \(4\) against the radical bound \(2\). The California copy gives the weaker bound, sufficient to prove \(\gamma\in\{-1,0,1\}\). The principal reading stays. The cause of the witness difference is undetermined.

NDS19-BOUND. See analysis/c2_I152/bound.png, greyBound.png, gdFirstBound.png, greyFirstBound.png, bands.tsv, proof.py and forms.tsv. C2_I152_BOUND and C2_I152_MATH.

## Werke I · Scan 127

Heading immediately before art. 155, line 109. Initially a single comparison. Full page subsequently read in C2.

**Printed reading**

par formam

**Proposed reading**

per formam

The preposition per governs formam and specifies the form used for the representation. GDZ prints par here but per in the corresponding contents entry. The IA heading and contents both read per. Retain par at this location.

C2_I127_PAR. See analysis/c2_I477/parGDZ127.png, perIA132.png, perGDZ477.png, perIA482.png and crops.tsv.

## Werke I · Scan 126

Art. 154, LaTeX line 91, product before sive. Targeted check only.

**Printed reading**

\(amm+2bmn+cnn)(a\nu\nu-2b\mu\nu+c\mu\mu\)

**Proposed reading**

\((amm+2bmn+cnn)(a\nu\nu-2b\mu\nu+c\mu\mu)\)

In GDZ only the adjacent parentheses between factors appear. Substitution of \(M\) for the first trinomial in the next display confirms the product. Expansion verifies it. IA has all four parentheses. Keep the two signs visible in GDZ.

C2_I126_PRODUCT and C2_I127_MATH. See analysis/c2_I127/detail.tsv, GDZ126_0.png through GDZ126_2.png and IA131_0.png through IA131_2.png.

## Werke I · Scan 28

Art. 31, immediately before nihil reale, line 55

**Printed reading**

\(\frac{a}{b}\ (\mathrm{mod.}\ c)\)

**Proposed reading**

\(\frac{b}{a}\ (\mathrm{mod.}\ c)\)

The fraction denotes solutions of \(ax\equiv b\pmod c\). For \(a=2,b=1,c=4\) the printed fraction gives \(x\equiv2\pmod4\), although the stated obstruction holds. The repaired fraction has no value, as required. The definition, the next sentence and IA 33 agree on that order. Retain the principal reading.

Targeted reading. See analysis/c2_german_peer/p28a.png, p28b.png, g28a.png, g28b.png and arithmetic.py. C2-PRINTING-GER-I028-INK, C2-PRINTING-GER-I028-MATH.

## Werke I · Scan 368

Art. 301, Centum determinantes negativi, line 105

**Printed reading**

a \(-801\) usque ad \(900\)

**Proposed reading**

a \(-801\) usque ad \(-900\)

The text specifies a hundred negative determinants and gives 360 genera. Ending at the positive number 900 would include 1,702 integers of both signs and zero in all. The negative hundred through \(-900\) gives exactly 360 genera. IA 373 prints both minus signs. Retain the printed endpoint in the text.

Targeted reading. See analysis/c2_german_peer/p368a.png, p368b.png, g368a.png, g368b.png, arithmetic.py and genera.tsv. C2-PRINTING-GER-I368-INK, C2-PRINTING-GER-I368-MATH.

## C3-I64-AB

Volume I principal scan I_s0064.png, C3 supplied witness, inspected 2026-12-13

Article 73 continuation; scan 64, printed page 59; physical063_066.tex line 10

**Printed claim**

The product \(AB\) belongs to exponent \(n\).

**Native reading and exact check**

The principal image first prints product \(AB\) as belonging to exponent \(n\), then in the same paragraph prints exponent \(mn\). Its own example has \(p=73,m=9,n=4,A=2,B=27,AB=54\). Direct multiplication gives \(54^4\equiv16\pmod{73}\); successive powers first reach \(1\) at exponent \(36\). The later \(mn=36\) matches that printed example. The original and both translations preserve the first \(n\).

**Treatment and scope**

Preserve printed \(n\) in original, English, and German. Record the concrete discrepancy only; no replacement theorem asserted.

**Checks**: A0001 (i_flags_early and root); C3-I64-AB-COMPUTE; C3-I64-AB-ROOT-COMPUTE.


## C3-II327-DECIDENT

C. F. Gauss, Werke II, 1876, IA werkecarlf02gausrich; principal native scans read 2026-12-13

Article 14, printed page 317, scan 327; definitions Articles 11 and 13 on scans 325–326; biquadratic_326_330.tex line60 before notation operation

**Printed claim**

The least residue of \(n^{\prime}+2n^{\prime\prime}+3n^{\prime\prime}\) modulo \(4\) is independent of the permitted partition into \(F,F^{\prime},F^{\prime\prime},F^{\prime\prime\prime}\).

**Native reading and exact check**

For \(m=3,M=1+i\), the identity \((1+i)(2+i)-3i=1\) proves coprimality. With base classes \(F_A=\{1,1+i\}\) and \(F_B=\{1,-1-i\}\), the classes obtained by multiplying by \(1,i,-1,-i\) each partition the eight nonzero residues. Their count vectors are \((1,0,0,1)\) and \((0,1,1,0)\), giving the literal expression residues \(0\) and \(2\). G022 supplies the exact quotient map and all finite checks.

**Treatment and scope**

Retain the printed two-prime final count in original, English and German. The comparison expression with \(3n^{\prime\prime\prime}\) gives \(3\) for each displayed partition; no repaired general theorem is asserted.

**Checks**: A0002 (root primary; ii_figures independent native reading and finite computation completed); C3-II327-DECIDENT-COMPUTE; C3-II327-DECIDENT-SECOND.


## C2-III-11

Gauss, Werke III, principal Göttingen witness PPN235999628, identified as1866 in records/VOLUMES.tsv; actual native source leaves52–53 read in C3.

Second proof, Article11, printed45–46, native52–53; original sections/second_paper_052_055.tex, with matching English/German second_paper_9_12.tex.

**Printed claim**

After the stated within-group symmetries, the print counts the terms with repetitions excluded by \(\frac{m(m-1)(m-2)(m-3)\cdots(m-\mu+1)}{(1\cdot2\cdot3\cdots\nu)(1\cdot2\cdot3\cdots\nu^{\prime})(1\cdot2\cdot3\cdots\nu^{\prime\prime})\cdots}\).

**Native reading and exact check**

The complete Article11 passage was read on native52–53 by root and iii_pages. In \(\mathbb Z[a,b,c,d]\), \(M=ab+cd\) has the stated within-block exchanges \((a\ b)\) and \((c\ d)\), with \(m=\mu=4\), \(\nu=\nu^{\prime}=2\). Two separate exhaustive computations produce exactly \(ab+cd,ac+bd,ad+bc\), each eight times among the24 substitutions. The literal fraction gives \(24/(2\cdot2)=6\). The extra simultaneous block exchange \((a\ c)(b\ d)\) fixes the same monomial coefficients. Exact substitution maps, all24 rows, source crop hashes and independent receipts are in G026.

**Treatment and scope**

The corrected count in the explicit four-variable example is \(3\). The six classes from the stated four within-block substitutions map exactly two-to-one onto those three polynomial images; the eight substitutions fixing \(M\) are listed. For the six Article12 factors displayed at these same four variables, the six constant monomials \(ab,ac,ad,bc,bd,cd\) are distinct. This completes the native confirmation and finite counterexample; no repaired general theorem is asserted and the historical text remains printed literally.

**Checks**: C2-SYM-BLOCK, C2DET-BLOCK, C2DET-BLOCK-TEST; C3-III11-NATIVE-ROOT; C3-III11-FINITE; C3-III-11-INDEPENDENT-NATIVE; C3-III-11-INDEPENDENT-FINITE; C3-III11-PRINTED-COUNT.


## C3-III383-AGM

C. F. Gauss, Werke III, principal1866 native scan; read2026-12-13

Article10, printed374, native383; recurrence native370; original sections/agm_382_383.tex

**Printed claim**

The displayed first-table fourth equality uses \(4(x^{\prime\prime\prime}-y^{\prime\prime\prime})\), and the second first right member asserts \(xx-y^{\prime}y^{\prime}=59\).

**Native reading and exact check**

The explicit polynomial evaluation at \((a_3,b_3,a_4,b_4)\), starting at \((\sqrt2,1)\), sends the difference of the first two printed members to a strictly negative value. Root independently obtains disjoint exact rational intervals. The separate map \(X\mapsto159737/20000,Y\mapsto4395207/1000000\) sends \(X^2-Y^2\) to \(44471928349651/10^{12}\), with exact residual \(-14528071650349/10^{12}\) from59.

**Treatment and scope**

Both printed expressions retained in the original and both targets. Two bounded evaluations only; no general repair theorem or exact-zero claim for the table truncation.

**Checks**: A0004; C3-III383-FINITE; independent_iii_figures.json; root_native_read.json.
