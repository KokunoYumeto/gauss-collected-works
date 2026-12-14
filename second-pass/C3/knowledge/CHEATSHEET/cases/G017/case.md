# G017 — looped beta counterparts and four printed dots in Volume I

Volume I, selected comparison passages on scans 390, 424, 435, 437–438, 455–459 and 463. Read by `i_flags_late`; independent second readings by `root` and `i_flags_early`, recorded under the individual place IDs. The close-ups remain in `../C3_I_late/`, so that their existing record references continue to resolve.

## What the ink shows

At these particular occurrences the beta has a small looped head and a closed rounded lower bowl. Both features remain visible in the small exponent forms on scans 455–459. The printed Latin \(b\) in the adjacent expressions has its own ascending stroke and bowl; the equation and period-label context was read along with each shape. The following table gives the bounded scope of each reading and the count of actual printed beta occurrences, excluding repeated ink in overlapping crops.

| Scan (printed page) | Primary place | Bounded passage | Beta signs | Native crops in `../C3_I_late/` |
| --- | --- | --- | ---: | --- |
| 390 (385) | P0857 | Remainder definition and its four uses near the top | 5 | `s0390_top_left.png`, `s0390_top_right.png` |
| 424 (419) | P0862 | Article 342, factor and degree paragraph | 6 | `s0424_beta_upper_left.png`, `s0424_beta_upper_right.png`, `s0424_degrees_left.png`, `s0424_degrees_right.png` |
| 435 (430) | P0868 | Paragraph above article 351, then article 351’s first paragraph | 17 | `s0435_a_left.png`, `s0435_a_right.png`, `s0435_article_start_left.png`, `s0435_article_start_right.png`, `s0435_b_left.png`, `s0435_b_right.png`, `s0435_article_end_left.png`, `s0435_article_end_right.png` |
| 437 (432) | P0869 | First and final paragraphs | 6 | `s0437_a_left.png`, `s0437_a_right.png`, `s0437_last_left.png`, `s0437_last_right.png` |
| 438 (433) | P0870 | Degree, root-count and product clauses | 7 | `s0438_a_left.png`, `s0438_a_right.png`, `s0438_b_left.png`, `s0438_b_right.png`, `s0438_c_left.png`, `s0438_c_right.png` |
| 455 (450) | P0874 | Article 360 opening through the final displayed period | 8 | `s0455_beta_left.png`, `s0455_beta_right.png` |
| 456 (451) | P0875 | Period setup and point I, including its concluding coefficient paragraph | 16 | `s0456_setup_left.png`, `s0456_setup_right.png`, `s0456_i_a_left.png`, `s0456_i_a_right.png`, `s0456_i_b_left.png`, `s0456_i_b_right.png`, `s0456_i_c_left.png`, `s0456_i_c_right.png` |
| 457 (452) | P0876 | Two top displays, point II and point III | 29 | `s0457_top_left.png`, `s0457_top_right.png`, `s0457_ii_a_left.png`, `s0457_ii_a_right.png`, `s0457_ii_b_left.png`, `s0457_ii_b_right.png`, `s0457_iii_start_left.png`, `s0457_iii_start_right.png`, `s0457_iii_left.png`, `s0457_iii_right.png` |
| 458 (453) | P0877 | Opening continuation of point III, point IV, and final observation beginning “Ex magno numero observationum” | 21 | `s0458_top_left.png`, `s0458_top_right.png`, `s0458_iv_left.png`, `s0458_iv_right.png`, `s0458_example_left.png`, `s0458_example_right.png` |
| 459 (454) | P0878 | Opening equation \(\varbeta=n-1\) | 1 | `s0459_opening_left.png`, `s0459_opening_right.png` |
| 463 (458) | P0880 | Point II polynomial and following coefficient list | 2 | `s0463_ii_left.png`, `s0463_ii_right.png` |

There are one hundred eighteen individually read beta positions in this table. The original had already preserved the five on scan 390. The other one hundred thirteen were corrected locally in the original and carried into both translations; the five scan 390 counterparts were also repaired in each translation. The source and both target phrases were read before each change. The records contain the exact math spans, including their surrounding signs and suffixes.

The five scan 390 forms are \(i=\alpha f+\varbeta\), \(\alpha,\varbeta\), \(\varbeta<f\), \(r^{\varbeta}\), and \(\varbeta=0\). On the same native top crops the sequence following \(r^3\) contains four separate low dots. The original already encoded those four through `\GaussFourDots`; each target’s three-dot `\ldots` was replaced by the four-dot macro. Its definition expands to four `\ldotp` atoms inside `\mathinner`, so its dot count is explicit.

## Editorial disposition

The looped beta uses the standard’s N102 `\varbeta` form. Both translated preambles now carry the original’s macro, which selects the beta-symbol glyph U+03D0 in Noto Serif Italic and places it in an ordinary math atom. A formerly bare superscript argument such as `x^\beta` is written `x^{\varbeta}` so that the macro is grouped as the same single exponent. These grouping braces contribute no printed sign. The four-dot correction follows N243.

The original’s existing uncertainty after \(23\) in the scan 390 denominator list was copied into both corresponding translated lists. Its displayed comma and alternative point are retained; this run made no new decision about that punctuation. The relevant close-ups are `s0390_list_left.png` and `s0390_list_right.png`.

Several comparison flags also involve Latin raised endings. For example, scan 424’s \(\varbeta^{\mathrm{ti}}\) gradus has the English phrase “degree \(\varbeta\)” and the German phrase “Grad \(\varbeta\)”. The printed letter was repaired while these explicit linguistic correspondences were preserved and documented. G018 and the individual `REPORT_EXCEPTIONS.md` entries explain those mappings.

## What settled the readings

The principal scans show the looped head, lower bowl and dot count directly at native resolution. The corresponding source and target spans identify the same positions. `root` independently read the scan 390, 424, 435, 437, 438 and 463 crops; `i_flags_early` independently read every specified scan 455–459 crop, counted the forty-five beta signs in those five passages, and checked all thirty-eight changed math spans per edition. The place records identify each actual checker. These are local readings; they supply no whole-page reading credit.

After checkpoint 01, the upper scan 458 passages were additionally read at native resolution. They contain seventeen looped betas: three opening period labels, one exponent in the product, the point IV sum, and four positions in each of the three following displayed rows. Those seventeen were corrected as four additional exact math-span edits per edition under P0877; the earlier four in the final observation remain. The prior independent reading of those four remains in its check event. The additional upper-page reading and its independent checker are recorded separately under P0877.

During PDF review, the two top displays and point III on scan 457 were additionally read at native resolution. Their thirteen curled beta signs consist of three period labels and three coefficient exponents above point II, plus seven positions in point III. Eight exact math spans per edition carry the thirteen glyph changes under P0876. The earlier sixteen point II corrections and their independent-reading event remain, giving twenty-nine on scan 457. The six new native crops are listed above; the additional independent reading is recorded separately under P0876.

Root also compiled `beta_font_proof.tex` with the inherited Noto Serif Italic font and visually read the resulting `beta_font_proof.png`. The pair keeps the ordinary beta’s descender and the beta-symbol’s small upper loop and closed lower bowl. Event `C3-I-BETA-FONT` records that actual font check; the image SHA-256 is `1182e238ba1b8086082eb39212b67dfb80cdbabaf86ef5ba5e811bb378130bc4`. The existing font definition was retained.

## Rule for the next place

Follow the outline of the printed letter through its head and lower bowl, including at exponent size, and read the complete formula around it. Count distinct printed positions while accounting for crop overlaps. Match each position to both translated counterparts before applying the glyph macro. In a dot run, count each visible dot and inspect its baseline placement. A formula-comparison flag can combine a real glyph mismatch with a correctly translated ordinal ending; keep a separate explanation of the exact linguistic mapping.
