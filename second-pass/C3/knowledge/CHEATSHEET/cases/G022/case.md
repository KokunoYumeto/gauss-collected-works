# G022 — The literal Decident expression on Volume II scan 327

## About these errata

Our models read the sources they use line by line, and in doing so they often notice mathematical slips. We collect them here for the authors of these works, and for anyone working on these subjects, to look at if they wish; each says how far it has been checked.

Place A0002; finding C3-II327-DECIDENT. Primary reader and computation: `root`, GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C3. The second reading is recorded separately when completed.

## The actual print and its transcription

The principal witness is *Werke*, Volume II, 1876, Internet Archive `werkecarlf02gausrich`, scan 327, printed page 317, Article 14. The immediately preceding definitions were read on scans 325–326. The local scan bundle and its SHA-256 are in `OPEN_DECISIONS.md`.

Article 14 prints four classes \(F,F^{\prime},F^{\prime\prime},F^{\prime\prime\prime}\), followed by their complete multiplication table for \(i,-1,-i\). The counts of the products \(MF\) in those classes are \(n,n^{\prime},n^{\prime\prime},n^{\prime\prime\prime}\). In the subsequent expression, the final \(n\) has **two visible prime strokes**:

\[
n^{\prime}+2n^{\prime\prime}+3n^{\prime\prime}.
\]

The sentence takes the least residue modulo \(4\), calls it \(N\), and asserts that \(N\) is independent of the partition into classes. The original source file already transcribes the final two strokes as `3n''`, and both translations have the same formula. The source and targets retain this printed reading. The global prime-token operation may replace the shorthand by its exact two-prime TeX atom sequence; it must retain the count of two.

The actual source file is `repo/original-language/volume-II/sections/biquadratic_326_330.tex`, line 60 before C3's notation operation. This finding arose while reading the context of D0051's class diamond. It was added as A0002 so that its independent check is tracked by the same finish gate as the supplied places.

## Exact quotient map and the two partitions

Use the Gaussian modulus \(m=3\) and multiplier \(M=1+i\). The exact map to residue pairs is

\[
\pi:\mathbb Z[i]\longrightarrow (\mathbb Z/3\mathbb Z)^2,
\qquad \pi(a+bi)=(\overline a,\overline b).
\]

Addition of pairs is componentwise, and multiplication is

\[
(\overline a,\overline b)(\overline c,\overline d)
=(\overline{ac-bd},\overline{ad+bc}).
\]

Expanding \((a+bi)+(c+di)\) and \((a+bi)(c+di)\) gives these two operations directly. The kernel consists exactly of the integers \(3u+3vi=3(u+vi)\); thus equality of the two residue pairs is precisely congruence modulo \(3\). Every residue pair occurs as the image of its displayed integer coordinates. The script also checks the displayed operations on all 81 pairs of the nine residue representatives.

The multiplier satisfies the exact integer identity

\[
(1+i)(2+i)-3i=1,
\]

so the source's coprimality requirement is met. Article 13, case I, removes only the zero class for \(a=3,b=0\), leaving the eight nonzero residue pairs.

The following table gives two complete partitions. All entries denote their residue classes modulo \(3\). The arrow from a column to the next is multiplication by \(i\), including the arrow from the last column back to the first.

| Partition | \(F\) | \(F^{\prime}\) | \(F^{\prime\prime}\) | \(F^{\prime\prime\prime}\) |
|---|---|---|---|---|
| A | \(\{1,1+i\}\) | \(\{i,-1+i\}\) | \(\{-1,-1-i\}\) | \(\{-i,1-i\}\) |
| B | \(\{1,-1-i\}\) | \(\{i,1-i\}\) | \(\{-1,1+i\}\) | \(\{-i,-1+i\}\) |

In each row, reducing the real and imaginary coordinates modulo \(3\) gives each nonzero pair exactly once. Multiplication by \(i\) sends \((a,b)\) to \((-b,a)\). Applying it once, twice and three times to each displayed class verifies all twelve relations in the printed table for each partition. These are explicit finite checks of the two displayed partitions.

## Direct evaluation of the printed quantity

For partition A,

\[
M\cdot1=1+i\in F,\qquad
M(1+i)=2i\equiv-i\in F^{\prime\prime\prime}\pmod3.
\]

Therefore \((n,n^{\prime},n^{\prime\prime},n^{\prime\prime\prime})=(1,0,0,1)\). The printed quantity gives \(N_A=0\).

For partition B,

\[
M\cdot1=1+i\in F^{\prime\prime},\qquad
M(-1-i)=-2i\equiv i\in F^{\prime}\pmod3.
\]

Therefore the count vector is \((0,1,1,0)\). The literal printed quantity is \(1+2+3=6\), whose least residue modulo \(4\) is \(N_B=2\). The two permitted partitions thus give different values, directly refuting the printed independence claim for this expression.

For comparison, inserting three primes on the final count yields \(3\) for partition A and \(1+2=3\) for partition B. This comparison concerns exactly these two partitions. It asserts no repaired general theorem and changes no printed formula.

## Reproducible certificate and reading extent

Run `python out/scripts/c3_ii327_decident_example.py` from the restored work root. The program writes [computation.json](computation.json), including every class, residue pair, product image, count and result. The assertions check both complete partitions, the twelve source relations for each, coprimality, the arithmetic map on 81 residue pairs, and the final values \(0\) and \(2\).

The native crops in [native_crops.tsv](native_crops.tsv) record exact boxes and SHA-256 hashes. Root opened all twelve listed crops at native resolution. The reading covers Article 11's definition, Article 13's exclusions and counts, and Article 14's class table and claim. It adds no whole-page reading credit. A second worker's actual reading and independent computation are recorded in the check log and in the supplement below.

## Independent check

### Completed independent reading and finite computation — ii_figures

The second reader `ii_figures` actually opened all twelve images listed in `native_crops.tsv`, reading both halves of Articles 11, 13 and 14. Article 11 defines a complete incongruent residue system. Article 13 case I removes only zero for \(a=3,b=0\), and its displayed count is \(aa+bb-1=8\). All twelve displayed rotation relations of Article 14 were read. The count table has three strokes on its last \(n\); the final \(n\) in the following printed sum has two separately visible strokes. The adjacent sentence asserts partition independence.

The independently written `out/scripts/c3_ii327_decident_independent.py` uses exact integer coordinate pairs and set-valued class matching; it does not import or execute the primary script. Expanding the Gaussian product gives \((ac-bd,ad+bc)\), exactly the pair operation used. Equal coordinate residues leave both coefficient differences divisible by \(3\), hence their Gaussian difference is \(3(u+vi)\); this verifies the congruence correspondence used in the computation. The identity \((1+i)(2+i)-3i=1\) was evaluated with integer arithmetic.

For each of the two supplied base classes, the independent program constructs the four classes by multiplication by \(1,i,-1,-i\). Each constructed partition contains all eight nonzero residue pairs exactly once, and all twelve source relations hold for each partition. For \(F_A\), the integer products are \(1+i\) and \(2i\), in classes \(F\) and \(F^{\prime\prime\prime}\), giving \((1,0,0,1)\). For \(F_B\), the products are \(1+i\) and \(-2i\), in classes \(F^{\prime\prime}\) and \(F^{\prime}\), giving \((0,1,1,0)\). The literal two-prime expression therefore evaluates to \(0\) and \(6\equiv2\pmod4\). This independently reproduces the concrete failure of the printed independence claim.

`independent_ii_figures.json` retains the two complete partitions, all 24 relation checks, the four products, count vectors, final values and twelve actually opened crop hashes. `independent_counterpart_receipt.json` records the actual source and both target files at this check: all preserve the expression with a two-prime final count. The second check changes no source or target equation and states no repaired general theorem.

