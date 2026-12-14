# G019 — Eight Volume II figures, their labels and detached marks

Places D0050–D0052; primary reader `ii_figures`, GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C3. The figure readings concern scans 320, 326, 327, 328, 332, 334 and 369 of the principal 1876 witness. Both complete note files were read: `original-language/volume-II/DIAGRAM_NOTES.txt` and `README.txt`. Their remaining policy and provenance passages are recorded separately under D0053–D0055. Every concrete figure locator in those files belongs to the supplied places.

## The eight assets and the native reading

All paths below are under each edition's `diagrams/` directory. Before this run's changes, the eight files were byte-identical across original, English and German. That equality located the counterparts; the following decisions came from the native images.

| Native scan (printed page) | Asset | Actual reading and disposition |
| --- | --- | --- |
| 320 (310) | `native320_triangle.tex` | Three sides, interior \(pqr\), and the adjacent equation \(px+qy+rz=1\). Retained. |
| 320 (310) | `native320_hexakis.tex` | Six-sided boundary and three opposite diagonals, with six alpha/beta/gamma permutations. The six beta glyphs and the beta in the inequality beneath have the looped form; these seven glyph commands were corrected. The separate bent-stroke question is below. |
| 326 (316) | `native326_boundaries.tex` | Both diamonds have corner labels \(m,(1+i)m,im,0\). The left diamond has four rings, the right thirteen; the recorded major gaps agree with the source. Retained. |
| 327 (317) | `native327_classes.tex` | Four outer labels, eight edge rings, an interior cross and four paired ticks. Region prime counts are upper two, left one, right three, lower zero. The right count is established by the separate 1863 impression as detailed below. |
| 328 (318) | `native328_classes.tex` | The left diagram has four internal and eight outer rings; its region counts are upper-left one, upper-right two, lower-left zero and lower-right three primes. The triangle's literal upper label is \((\frac14+\frac34 i)m\); the remaining labels are \(m\), \((\frac12+\frac12 i)m\), \(\frac12m\), \((\frac14+\frac14i)m\), and \(0\). These labels are retained as printed. |
| 332 (322) | `native332_schemata.tex` | Both main square arrangements have sixteen marked positions. The two small right schemata each have six points and the four region labels \(1,2,2,3\). The lower small schema has \(\frac12\) alone below its left corner. Retained. |
| 334 (324) | `native334_triangle.tex` | Triangle labels \(\frac12(1+i)m\), \((-1+i)m\), and \(0\). Retained. |
| 369 (359) | `native369_lattice.tex` | Fifteen rows of eleven positions, with four stars and six circles. The four parallelograms, two major edge gaps and irregular point spacing agree with the source. The detached point is considered separately below. |

The labelled crop receipt records the images actually opened, their hashes and pixel dimensions. Figures and neighbouring lines were viewed at native resolution, with nearest-neighbour enlargement for small marks. The full-page navigation images supplied locators only. This case supplies targeted figure readings.

## Seven beta forms on scan 320

The six region sequences, in upper-left, upper-right, middle-left, middle-right, lower-left and lower-right order, are

\[
\varbeta\alpha\gamma,\quad
\alpha\varbeta\gamma,\quad
\gamma\alpha\varbeta,\quad
\alpha\gamma\varbeta,\quad
\gamma\varbeta\alpha,\quad
\varbeta\gamma\alpha.
\]

The adjacent inequality is \(\alpha<\varbeta<\gamma\). The small upper loop and rounded lower body are visible in `II320_hexakis_native2x.png`, corroborated by the same-copy grey crop, and in `II320_inequality_native4x.png`. Root independently opened those native crops and confirmed all seven positions.

Each of these seven old `\beta` calls maps to `\varbeta` at the same syntactic position. The original inequality is in `sections/ternary_316_320.tex`; both translated inequalities are in `sections/ternary_319_320.tex`. The six node coordinates, all neighbouring alpha/gamma tokens, and both comparison signs remain byte-identical. The common preamble in each edition receives the exact released Volume I definition:

```tex
\newfontfamily\GaussBetaFont{Noto Serif Italic}
\newcommand{\varbeta}{\mathord{\text{\GaussBetaFont\symbol{"03D0}}}}
```

This explicitly maps the command to the Noto Serif Italic character U+03D0 inside an ordinary math atom. The distinct source glyph is assigned to the same seven displayed variable positions. `beta_edit_receipt.json` lists the nine touched files, their before/after hashes and exact inverse byte reconstruction. There are seven glyph substitutions plus one preamble insertion per edition. All nine inherited CRLF line endings were preserved. The separately owned scan-91 beta repairs use this same preamble definition.

## The joined right label on scan 327

`II327_labels_native4x.png` shows two raised strokes above, one at the left, and a joined patch at the right. `II327_labels_grey4x.png` is a grey rendering of the same photographed 1876 copy and leaves the right patch joined. The right label's exact three-stroke count is supported by the separate 1863 impression.

In `II1863_p317_right_label12x.png`, the joined left pair has two descending feet separated by an interior white channel, and a separate third stroke stands to its right. The wider `II1863_p317_labels4x.png` also supplies the upper two and left one. Root and `ii_notation` independently opened the complete comparison crop and concurred. The earlier exploratory `II1863_p317_right_primes16x.png` clipped the last part of the mark; the complete 12× crop supplies the count.

The existing \(F^{\prime\prime\prime}\) label is retained. The principal's concealed contours remain locally uncounted. D0051 is settled by the separate witness, with the exact source provenance below. The note's two other concrete readings were personally checked in `II328_triangle_label_native4x.png` and `II332_schemata_right_native2x.png`: the upper triangle fraction and the lower schema's lone \(\frac12\) remain as printed. The nearby Article 14 sum was separately added as A0002 and is documented in [G022](../G022/case.md).

## Lattice positions and the two qualified mark decisions

The six overlapping `II369_lattice_rows*_native2x.png` crops were read across all fifteen rows. Rows and columns here run from top and left. The stars occur at \((1,4),(7,10),(9,10),(13,4)\), and the rings at \((3,2),(5,4),(5,8),(7,2),(11,4),(13,8)\). These correspond exactly to the existing point, star and circle coordinates. The three raised-label counts are individually visible in `II369_upper_label_native4x.png` and `II369_left_labels_native3x.png`: two joined above, one above the lower left pair, and three below. The plain theta beside the first parallelogram was read in the full row crops. This accounts for all 165 grid positions, four stars and six rings without changing their measured spacing.

The 1876 native and same-copy grey below-row crops show a detached dot between columns five and six, below the final row; a farther small speck also appears in that margin. `II1863_p359_below_native.png` shows an empty band at the corresponding immediate below-row site. On scan 320, the native and grey 6× crops show an upward-left bent branch attached to the lower-left-to-centre diagonal. `II1863_p310_hexakis2x.png` shows the corresponding continuous straight diagonal without that branch. Root independently opened all six comparison images and confirmed these physical observations.

The existing note explicitly qualifies its printing-intent interpretation. That qualification and the omission of these two marks from the mathematical vector drawing are retained under D0052. The observed difference between impressions establishes the local presence and absence; it does not establish the intention behind the marks. There is no source equation repair associated with this decision.

## Witness addresses and hashes

Principal and same-copy grey: *Werke*, Volume II, 1876, Internet Archive `werkecarlf02gausrich`; native scan pages 320, 326, 327, 328, 332, 334 and 369. The supplied principal and grey archive hashes and retrieval addresses are retained in `OPEN_DECISIONS.md`.

Separate impression: *Werke*, Band II, **1863**, Göttingen Digitisation Centre, [catalogue PPN23599524X](https://gdz.sub.uni-goettingen.de/de/id/PPN23599524X); [IIIF manifest](https://manifests.sub.uni-goettingen.de/iiif/presentation/PPN23599524X/manifest). The three native comparator pages are 2976×4024 one-bit PNGs:

| Printed page | Exact image address | SHA-256 |
| --- | --- | --- |
| 310 | `https://images.sub.uni-goettingen.de/iiif/image/gdz:PPN23599524X:00000314/full/full/0/default.png` | `d9daae48df2fc6265479cc5f3d28011aea9b459144038710ee1a7439ec62d6fa` |
| 317 | `https://images.sub.uni-goettingen.de/iiif/image/gdz:PPN23599524X:00000321/full/full/0/default.png` | `d6f8f6ae1e4fab09cd5a7ba58850eaa396bc0d64ad69f6f0259f408fbca74635` |
| 359 | `https://images.sub.uni-goettingen.de/iiif/image/gdz:PPN23599524X:00000363/full/full/0/default.png` | `7e7e70266ff6f63402a7488f6705cc356030a8e43a41a174ac564293c5294b54` |

Only the bounded comparison crops enter the deliverable. The complete downloaded comparator pages remain outside `out/`.

## Reusable reading rule

A joined raised patch needs an explicit stroke-count witness. Record the principal's visible contour first, then identify the exact other impression and the complete comparator crop. For detached ink, separately record physical presence, the corresponding other-impression site and the qualification attached to printing intent. Retain the literal fractional labels independently of a reconstructed geometry.

### Root active-counterpart check

Root inspected all three editions' actual diffs and independently reconstructed the nine changed files byte-for-byte using only the six labelled beta positions, the adjacent inequality beta, and the same two-line glyph definition. `beta_root_counterpart_check.json` records the resulting hashes. This supplements root's actual native glyph reading and completes D0050's independent source/counterpart check; the current built figure review is recorded after the build.

### Completed figure PDF comparisons

The eight assets were compared visually to the native/comparator crops in all three stable Volume II builds: 24 asset/edition comparisons. The exact seven-beta scope on scan 320 was included. The receipt at [ii_figures_receipt.md](../../../../reviews/II/figures/ii_figures_receipt.md) and its companion JSON bind the three PDF hashes, 33 actually viewed shared bands, one additional English 600 dpi triangle detail, and 18 source crops actually reopened. Locator/blank images receive no figure credit. All seven figure leaves were completed in each edition without a discrepancy in the named scope; no edition file was changed during PDF review. The event C3-II-FIGURE-PDF-REVIEW records completion.
