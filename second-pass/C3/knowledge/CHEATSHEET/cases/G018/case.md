# G018 — bare-root argument mapping and translated Latin endings

Volume I, bounded bare-root counterparts on scans 127, 152 and 477, with related translation-comparison mappings in the late Volume I passages. Native readings by `i_flags_early`, `i_flags_late` and `root` are identified in the place records. The box comparison below was performed by `i_flags_late` with XeLaTeX and the active English preamble.

## The nine printed roots and their disposition

| Scan (printed page) | Place pair | Printed expression and positions | Existing native crops |
| --- | --- | --- | --- |
| 127 (122) | P0848, P0904 | Bare radical followed by \((bb-ac)\), four times: heading, display, and two later inline expressions | `../C3_I_early/s0127_b0.png` through `s0127_b3.png` |
| 152 (147) | P0849, P0909 | Bare radical followed by \(\frac43 D\), four times: point III, reduced-form definition, individual coefficient bound and following product bound | `../C3_I_early/s0152_b0.png` through `s0152_b3.png`, `s0152_b6.png`, `s0152_b7.png` |
| 477 (472) | P0884, P0947 | Bare radical followed by \((bb-ac)\) in the contents entry for article 155 | `../C3_I_late/s0477_barless_left.png`, `s0477_barless_right.png` |

In each of these nine positions the source already used `\BareRoot` with the complete printed radicand. The targets used `\surd`. The standard’s N241 form was carried into both targets at these exact positions, together with the active original macro definition:

```tex
\newcommand{\BareRoot}[2][]{\mathord{\if\relax\detokenize{#1}\relax\surd\else{}^{#1}\!\surd\fi}{#2}}
```

The four original forms on scan 127 and the single form on scan 477 are `\BareRoot{(bb-ac)}`. The four on scan 152 are `\BareRoot{\frac43 D}`. Each target now has those exact calls. The following modulus formatting and the scan 152 product-bound slip are retained. The glyph and comma corrections already recorded under P0849 remain part of that place’s separate correction evidence.

This is bounded propagation of the current original’s nine forms. P0848 and P0884 have the outcome `notation applied`; P0849 retains `corrected`. Their target mates identify the paired repair. Six local rows of `NOTATION_APPLIED.tsv` identify N241, the two target editions and the three bounded locations.

## Explicit correspondence of the two argument forms

The optional index is empty in every call above. The macro therefore evaluates to the radical in an ordinary math atom followed by its grouped radicand. Its source expansion is `\mathord{\surd}{(bb-ac)}` or `\mathord{\surd}{\frac43 D}`. The comparison preserves the actual math-list grouping effects as follows.

For `\surd(bb-ac)` and `\BareRoot{(bb-ac)}`, the XeLaTeX output lists contain the same radical box and the same seven radicand atoms: opening parenthesis, \(b\), \(b\), minus, \(a\), \(c\), closing parenthesis. The new form encloses exactly those seven atoms and their existing glue in one additional, unshifted horizontal box of width 41.82544 pt. That box introduces no kern or glue. Each existing child node, including the 2.43329 pt medium math glue on both sides of the minus sign, is retained. The surrounding modulus nodes and their spacing are identical. This is the explicit mapping between the two output lists: enclose the parenthesized sublist in that zero-shift box, preserving its child list and the lists before and after it.

For `\surd{\frac43 D}` and `\BareRoot{\frac43 D}`, the former spelling already groups the entire fraction and \(D\). The two output lists are identical, including every nesting depth, radical box, fraction rule, fraction kern, glyph, ordinary italic correction and surrounding glue. In the bound context, the 3.04161 pt thick math glue after the greater-than sign is retained. In the definition context, the following comma and \(C\) and their glue are retained.

These are statements about the six exact contexts measured below. They establish the correspondence for the nine calls being propagated here.

## Actual box check

The reproducing script is `out/scripts/c3_bare_root_box_proof.py`. It copies the active English preamble into `bare_root_box_proof.tex`, typesets both spellings in all six local contexts, and records dimensions and shipped math nodes in `bare_root_box_proof.log`. XeLaTeX exited successfully. The script checks the exact wrapper mapping above for the parenthesized cases and full node-list identity for the fraction cases.

The table gives the width, height and depth reported for both old and new boxes, in points. Every old-to-new difference is exactly zero in the TeX dimensions.

| Exact context | Width of both | Height of both | Depth of both |
| --- | ---: | ---: | ---: |
| Parenthesized expression alone, scan 477 | 50.95045 | 8.2125 | 2.7375 |
| Parenthesized expression and italic heading modulus, scan 127 | 96.29863 | 8.2125 | 2.7375 |
| Parenthesized expression and inline upright modulus, scan 127 | 100.48155 | 8.2125 | 2.7375 |
| Parenthesized expression and display upright modulus, scan 127 | 100.48155 | 8.2125 | 2.7375 |
| Fraction radicand after the greater-than sign, scan 152 | 36.70323 | 9.46692 | 3.776 |
| Fraction radicand before the comma and \(C\), scan 152 | 38.62097 | 9.46692 | 3.776 |

No spacing difference appears in these actual contexts. The mapping retains the source’s bare radical and complete argument while applying its required macro spelling in both translations.

## Latin endings and comparison signatures

Other late Volume I flags are accounted for by precise local grammatical correspondences, with their unchanged mathematical expressions read on the scan and in both targets. The full evidence is given separately for every place in `REPORT_EXCEPTIONS.md`; the following examples show the method.

| Printed local phrase | English counterpart | German counterpart | Native evidence |
| --- | --- | --- | --- |
| \(a^{\mathrm{tam}}\) in the part clause on scan 381 | “one \(a\)-th” | “der \(a\)-te Teil” | `../C3_I_late/s0381_ordinal.png` |
| \(\varbeta^{\mathrm{ti}}\) gradus on scan 424 | “degree \(\varbeta\)” | “Grad \(\varbeta\)” | `../C3_I_late/s0424_degrees_left.png`, `s0424_degrees_right.png` |
| \(27^{\mathrm{plex}}\) in each of two square clauses on scan 453 | “\(27\) times a square” | “das \(27\)-Fache eines Quadrats” | `../C3_I_late/s0453_first_left.png`, `s0453_first_right.png`, `s0453_second_left.png`, `s0453_second_right.png` |
| \(\varbeta^{\mathrm{tae}}\), first the power of \(t\), then the powers of \(u,u^{\prime}\), on scan 456 | “power with exponent”, then “powers with exponent”, each followed by \(\varbeta\) | “Potenz mit dem Exponenten”, then “Potenzen mit dem Exponenten”, each followed by \(\varbeta\) | `../C3_I_late/s0456_i_a_left.png`, `s0456_i_a_right.png`, `s0456_i_b_left.png`, `s0456_i_b_right.png` |
| \(17^{\mathrm{mi}}\) saeculi on scan 470 | “\(17\)th century” | “des \(17\). Jahrhunderts” | `../C3_I_late/s0470_century_left.png`, `s0470_century_right.png` |

The suffix plex in the scan 453 clauses carries the multiplicative wording “times” and “-Fache”; it has its own explicit mapping. The power and degree clauses carry their precise exponent or degree value through the corresponding target phrase. The looped-beta repairs in these passages are recorded separately under G017 and their exact place IDs.

## Rule for the next place

Read the complete radicand and the adjoining signs, then inspect the active macro definition. An empty-index branch can be expanded explicitly, and its actual output list can be compared in the surrounding expression. Preserve the grouping result and record a measured spacing change wherever one occurs. For translated suffixes or abbreviations, identify their exact target words and retain the same degree, exponent, position or multiplier; give each occurrence its own local explanation. A matching mathematical expression still receives the standard’s required source macro when the selected notation reaches that counterpart.
