# Independent reading and finite count — P0828 / C2-III-11

## Printed passage actually read

Worker iii_pages independently opened all eight Article11 crops named in [independent_native_read.json](independent_native_read.json), with the precise principal-scan rectangles and hashes. The reading extends from the Article11 heading on scan52 through its concluding paragraph on scan53. It does not give either leaf whole-page credit, and it makes no claim to have read Article12.

The printed setup takes a function \(M\) of indeterminates \(a,b,c,\ldots\), and calls the number of the selected indeterminates appearing in it \(\mu\). The first displayed count is the falling product \(m(m-1)\cdots(m-\mu+1)\). The next paragraph describes symmetry with respect to \(\nu\) indeterminates and then \(\nu'\) other indeterminates, followed by further groups. It states the factorial-product multiplicity and then, on scan53, prints the quotient of the falling product by those group factorials as the count after retaining only one of identical terms. The read passage adds no clause excluding a permutation that exchanges two groups. These words and the quotient are present in the supplied original at the marked lines.

## Explicit substitution map

The calculation below uses the finite input \(M=ab+cd\) in \(\mathbb Z[a,b,c,d]\), with \(m=\mu=4\) and the displayed groups \(\{a,b\}\), \(\{c,d\}\). The swaps within those groups give \(ba+cd\) and \(ab+dc\), respectively. Both have coefficient vector \((1,0,0,0,0,1)\) on the ordered monomial list \((ab,ac,ad,bc,bd,cd)\), exactly the vector of \(M\).

A four-letter word in the first table column means the images of \((a,b,c,d)\) in that order. The input support is the pair of exponent vectors \((1,1,0,0)\) and \((0,0,1,1)\). For a word \(s\), the variable-substitution map sends each exponent vector \(e\) to the vector whose coordinate at \(j\) is the sum of \(e_i\) over the indices whose letter \(s_i\) is the \(j\)-th variable. The two resulting monomial coefficient functions are added. This specifies the exact homomorphism used from the written substituted expression to its polynomial coefficient function; term order and factor order are not discarded without that map.

All bijections are enumerated as the length-four words over \(a,b,c,d\) containing each letter once. Their number is \(4\cdot3\cdot2\cdot1=24\). The calculation uses neither the root worker's certificate nor the previously reported count.

| Images of \((a,b,c,d)\) | Ordered substituted expression | Coefficients on \((ab,ac,ad,bc,bd,cd)\) | Output polynomial |
|---|---|---|---|
| \((a,b,c,d)\) | \(ab+cd\) | \((1,0,0,0,0,1)\) | \(ab+cd\) |
| \((a,b,d,c)\) | \(ab+dc\) | \((1,0,0,0,0,1)\) | \(ab+cd\) |
| \((a,c,b,d)\) | \(ac+bd\) | \((0,1,0,0,1,0)\) | \(ac+bd\) |
| \((a,c,d,b)\) | \(ac+db\) | \((0,1,0,0,1,0)\) | \(ac+bd\) |
| \((a,d,b,c)\) | \(ad+bc\) | \((0,0,1,1,0,0)\) | \(ad+bc\) |
| \((a,d,c,b)\) | \(ad+cb\) | \((0,0,1,1,0,0)\) | \(ad+bc\) |
| \((b,a,c,d)\) | \(ba+cd\) | \((1,0,0,0,0,1)\) | \(ab+cd\) |
| \((b,a,d,c)\) | \(ba+dc\) | \((1,0,0,0,0,1)\) | \(ab+cd\) |
| \((b,c,a,d)\) | \(bc+ad\) | \((0,0,1,1,0,0)\) | \(ad+bc\) |
| \((b,c,d,a)\) | \(bc+da\) | \((0,0,1,1,0,0)\) | \(ad+bc\) |
| \((b,d,a,c)\) | \(bd+ac\) | \((0,1,0,0,1,0)\) | \(ac+bd\) |
| \((b,d,c,a)\) | \(bd+ca\) | \((0,1,0,0,1,0)\) | \(ac+bd\) |
| \((c,a,b,d)\) | \(ca+bd\) | \((0,1,0,0,1,0)\) | \(ac+bd\) |
| \((c,a,d,b)\) | \(ca+db\) | \((0,1,0,0,1,0)\) | \(ac+bd\) |
| \((c,b,a,d)\) | \(cb+ad\) | \((0,0,1,1,0,0)\) | \(ad+bc\) |
| \((c,b,d,a)\) | \(cb+da\) | \((0,0,1,1,0,0)\) | \(ad+bc\) |
| \((c,d,a,b)\) | \(cd+ab\) | \((1,0,0,0,0,1)\) | \(ab+cd\) |
| \((c,d,b,a)\) | \(cd+ba\) | \((1,0,0,0,0,1)\) | \(ab+cd\) |
| \((d,a,b,c)\) | \(da+bc\) | \((0,0,1,1,0,0)\) | \(ad+bc\) |
| \((d,a,c,b)\) | \(da+cb\) | \((0,0,1,1,0,0)\) | \(ad+bc\) |
| \((d,b,a,c)\) | \(db+ac\) | \((0,1,0,0,1,0)\) | \(ac+bd\) |
| \((d,b,c,a)\) | \(db+ca\) | \((0,1,0,0,1,0)\) | \(ac+bd\) |
| \((d,c,a,b)\) | \(dc+ab\) | \((1,0,0,0,0,1)\) | \(ab+cd\) |
| \((d,c,b,a)\) | \(dc+ba\) | \((1,0,0,0,0,1)\) | \(ab+cd\) |

The complete table yields exactly the three coefficient functions of \(ab+cd\), \(ac+bd\), and \(ad+bc\), eight occurrences each. Their coefficients at the monomials \(ab\), \(ac\), and \(ad\) distinguish the three functions directly. In particular, the substitution word \(cdab\) sends \(ab+cd\) to \(cd+ab\), with the same coefficient function as the input; it exchanges the two displayed groups.

For these exact printed parameters, the displayed fraction evaluates to
\[
\frac{4\cdot3\cdot2\cdot1}{(1\cdot2)(1\cdot2)}=6,
\]
while the explicit output set has cardinality \(3\). Thus the recorded discrepancy is confirmed by this finite input and the actual printed passage. The printed wording and quotient remain in the edition. No replacement general theorem or conditional repair is asserted here.

## Reproducibility and bounds

[independent_substitution_map.json](independent_substitution_map.json) gives every input substitution, both ordered terms, each output exponent vector and coefficient, and the complete fibres. [independent_substitution_map.tsv](independent_substitution_map.tsv) gives the compact table. The authoring program is `out/scripts/c3_iii_article11_independent.py`; it uses an exhaustive Cartesian enumeration and exact integer coefficient maps. Root owns the SOURCE_FINDINGS record; this worker has not edited it or any edition file.
