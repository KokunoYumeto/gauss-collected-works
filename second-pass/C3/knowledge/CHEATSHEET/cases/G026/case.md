# G026 — Article 11: the printed repetition count

## Native reading and extent

Root opened eleven native-resolution crops from Volume III, principal Göttingen 1866 witness PPN235999628, source leaves 52–53, printed pages 45–46. Eight crops cover Article 11 from its heading through its closing paragraph; three cover the opening and displayed factors of Article 12. The two reduced navigation images confer no reading credit. `root_viewed_names.json` lists the actual openings, and `native_regions.json` binds each crop to its source hash and pixel rectangle. No whole-page credit is added.

The first page explicitly permits a function symmetric within the first group of \(\nu\) variables, within a second group of \(\nu^{\prime}\) others, and within further groups. It prints their factorial product. The next page prints the falling factorial divided by that product and names the resulting collection *complexum omnium* \(M\) *exclusis repetitionibus*. The actual numerator, denominator and surrounding claim agree with the supplied original transcription and its English and German counterparts. The full Article 11 passage contains no restriction excluding a simultaneous exchange of the two groups in the concrete example below.

## Exact substitution map

Use the polynomial ring \(R=\mathbb Z[a,b,c,d]\), with \((a_1,a_2,a_3,a_4)=(a,b,c,d)\). Each of the twenty-four permutations \(\sigma\) acts through the explicit map

\[
\rho_\sigma\left(\sum_{e\in\mathbb N^4}c_e\prod_{j=1}^4a_j^{e_j}\right)
=\sum_{e\in\mathbb N^4}c_e\prod_{j=1}^4a_{\sigma(j)}^{e_j}.
\]

Addition is preserved coefficient by coefficient. The image of the product of exponent vectors \(e,f\) has the permuted vector of \(e+f\), which is the sum of their two permuted vectors; expansion therefore preserves multiplication. The inverse is \(\rho_{\sigma^{-1}}\). In particular, this exact map sends

\[
M=ab+cd
\quad\text{to}\quad
\sigma(a)\sigma(b)+\sigma(c)\sigma(d).
\]

The finite calculation stores every coefficient and exponent vector. Reordering dictionary keys changes only their serialization: the coefficient of each monomial remains exactly the same. Equality is tested by these coefficients in the displayed polynomial ring.

## Exhaustive four-variable calculation

The two specified within-group exchanges are \((a\ b)\) and \((c\ d)\). Their four permutations each fix \(M\). All four variables occur: the coefficients of \(ab\) and \(cd\) are both one, so the passage's selected variables have \(m=\mu=4\), with group sizes \(\nu=\nu^{\prime}=2\).

| Polynomial image | Substitutions producing it |
|---|---:|
| \(ab+cd\) | \(8\) |
| \(ac+bd\) | \(8\) |
| \(ad+bc\) | \(8\) |

The three coefficient vectors are distinct: their nonzero degree-two monomials are, respectively, \(\{ab,cd\}\), \(\{ac,bd\}\), and \(\{ad,bc\}\). The twenty-four substitutions exhaust the permutations of the four named variables. The code checks all \(576\) ordered compositions of these maps on the chosen polynomial.

The printed fraction evaluates to

\[
\frac{4\cdot3\cdot2\cdot1}{(1\cdot2)(1\cdot2)}=6.
\]

The six classes obtained from the four within-group permutations have an explicit two-to-one map onto the three polynomial images. The additional exchange \((a\ c)(b\ d)\) sends \(ab+cd\) to \(cd+ab\), with the same two monomial coefficients, and pairs those six classes. `finite_count.json` lists all twenty-four substitutions, all eight permutations fixing \(M\), and all six classes. Thus the literal count of distinct expressions in this four-variable example is three. The original printed expression remains in the edition.

## Precisely retained scope

The Article 12 display supplies the six factors with pairs \((a,b),(a,c),(a,d),(b,c),(b,d),(c,d)\). In this same four-variable instance their constant monomials \(ab,ac,ad,bc,bd,cd\) are distinct, so the displayed count of six factors holds for that instance. This record supplies no repaired general theorem and no finding about the later proof.

The primary computation is `out/scripts/c3_iii11_finite_count.py`, with its exhaustive output in `finite_count.json`. The independent source reading and separate computation are being recorded by iii_pages; this primary case note does not claim that second check before its receipt is complete.

## Independent completion

iii_pages independently opened all eight Article11 crops and generated all four-letter words, retaining the twenty-four bijections. A separate exponent-support substitution calculation yields the same three polynomials with multiplicity eight. The exact independent24-row map and source-reading extent are in independent_substitution_map.json, independent_substitution_map.tsv, independent_native_read.json and independent_read_iii_pages.md. That reader makes no Article12 claim. P0828 is settled as source slip kept as printed; C2-III-11 now names the actual native witness and the finite result.
