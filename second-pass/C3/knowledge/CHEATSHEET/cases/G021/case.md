# G021 — Volume II prime atoms and raised zero/ring shapes

Status: the notation source transactions are complete in all three editions. All27 owned census places and section-level applications are recorded. Native readings, the current finite TeX proof, and exact file reconstruction are complete; rendered review follows the final builds.

## Scope and evidence

The active input graph was followed in document order, retaining the actual SourceLeaf anchors through nested diagram inputs. The lexical inventory counts source tokens; each zero/ring decision below follows the opened scan contours. The precise crop list and SHA-256 values are in [native_readings.json](native_readings.json). Only those bounded regions receive reading credit.

| Source leaf | Candidate count read | Printed contour | Target atom |
|---|---:|---|---|
| 21 | 1 | narrow vertical zero | `^{0}` |
| 26 | 1 | narrow vertical zero | `^{0}` |
| 41 | 2 | narrow vertical zero | `^{0}` |
| 43 | 2 | narrow vertical zero | `^{0}` |
| 45 | 2 | narrow vertical zero | `^{0}` |
| 48 | 1 | narrow vertical zero | `^{0}` |
| 91 | 16 | narrow vertical zero | `^{0}` |
| 165 | 1 | narrow vertical zero | `^{0}` |
| 216 | 2 | round raised ring | `^{\circ}` |
| 237 | 1 | narrow vertical zero | `^{0}` |
| 253 | 1 | narrow vertical zero | `^{0}` |
| 254 | 1 | narrow vertical zero | `^{0}` |
| 260 | 3 | narrow vertical zero | `^{0}` |
| 265 | 6 | round raised ring | `^{\circ}` |
| 267 | 1 | narrow vertical zero | `^{0}` |
| 268 | 7 | narrow vertical zero | `^{0}` |
| 269 | 4 | narrow vertical zero | `^{0}` |
| 270 | 40 | narrow vertical zero | `^{0}` |
| 271 | 25 | narrow vertical zero | `^{0}` |
| 272 | 32 | narrow vertical zero | `^{0}` |
| 273 | 8 | narrow vertical zero | `^{0}` |
| 274 | 1 | narrow vertical zero | `^{0}` |
| 276 | 1 | round raised ring | `^{\circ}` |
| 277 | 2 | round raised ring | `^{\circ}` |
| 346 | 1 | narrow vertical zero | `^{0}` |
| 347 | 4 | narrow vertical zero | `^{0}` |
| 348 | 12 | narrow vertical zero | `^{0}` |
| 349 | 3 | narrow vertical zero | `^{0}` |
| 350 | 10 | narrow vertical zero | `^{0}` |
| 351 | 7 | narrow vertical zero | `^{0}` |
| 353 | 24 | narrow vertical zero | `^{0}` |
| 354 | 7 | narrow vertical zero | `^{0}` |
| 355 | 2 | narrow vertical zero | `^{0}` |
| 357 | 4 | narrow vertical zero | `^{0}` |
| 359 | 2 | narrow vertical zero | `^{0}` |
| 360 | 1 | narrow vertical zero | `^{0}` |
| 361 | 1 | narrow vertical zero | `^{0}` |
| 364 | 21 | narrow vertical zero | `^{0}` |
| 365 | 25 | narrow vertical zero | `^{0}` |
| 367 | 37 | narrow vertical zero | `^{0}` |
| 368 | 10 | narrow vertical zero | `^{0}` |
| 391 | 12 | narrow vertical zero | `^{0}` |
| 392 | 1 | narrow vertical zero | `^{0}` |
| 393 | 4 | narrow vertical zero | `^{0}` |
| 404 | 4 | narrow vertical zero | `^{0}` |

The angular mark on leaf165 and the four angle signs on leaf404 are vertically elongated in both principal and grey images. Their five current circle atoms therefore map to digit zero. The nine marks on leaves 265, 276 and 277 have short round contours and map from digit-zero atoms to circle atoms. This scope follows the individual ink, rather than a grammatical classification of enumerators. Leaf21 already has the verified braced digit-zero form. The unique census is353 signs on45 printed leaves; repeated crop views do not increase that count. The occurrence-specific map gives342 zeros and11 rings in each edition. The enumerators on364/365/367 retain their visibly elongated zero shapes. The English input anchors place two opening391 signs under390; their anchor bytes remain fixed.

## Prime shapes personally read

Leaf 129 shows the one-through-five ladder and the final five-prime mark as separate oblique strokes. Leaf 272 shows all three six-prime runs as six strokes; the neighbouring lower counts are visible in the same regions. The cited files are `II129-prime-ladder.png`, `II129-five-primes-final.png`, and `II272-six-primes-a.png`, `II272-six-primes-b.png`, `II272-six-primes-c.png`; root independently read these same regions.

For the diamond on leaf 327, G019 holds the native/grey crop evidence. The upper and left labels show two and one strokes respectively. The right raised patch remains fused in the principal and same-copy grey witness. I personally opened the 1863 comparator at `../G019/II1863_p317_labels4x.png` and `../G019/II1863_p317_right_label12x.png`: two descending feet under the joined left part, separated by an internal white channel, and a separate third right stroke. Root and ii_figures independently read that comparator. The specific GDZ source is PPN23599524X, printed page 317/image 321. Its source PNG SHA-256 is `d6f8f6ae1e4fab09cd5a7ba58850eaa396bc0d64ad69f6f0259f408fbca74635`. This diagram label does not change the separately printed final two-prime term in Article 14; G022 addresses that source claim.

The native328 quadrant labels were personally opened at ../G019/II328_class_labels_native4x.png: upper-left one, upper-right two, lower-right three, lower-left no raised stroke. The native369 upper label (II369_upper_label_native4x.png) has two descending feet joined at the top; the left labels (II369_left_labels_native3x.png) have one and three strokes. ii_figures independently read the same crops. Leaf353 shows a four-prime pi mark; leaf404 shows both four-prime q marks in principal and grey. These are actual printed counts.

## Exact TeX morphism

The mapper in `out/scripts/c3_ii_notation.py` replaces each actual run of k active math apostrophes with a braced list of k `\prime` atoms. A following explicit superscript belongs to the same superscript list under the installed LaTeX `pr@@@t` definition. Selected nested runs are recursively rewritten inside that consumed argument. An ignored math space terminates the final `\prime` control word before an ordinary letter such as k or g; all other argument bytes remain in order. The mapper checks that every selected candidate appears once in its outer disjoint fragments.

[prime_morphism_receipt.json](prime_morphism_receipt.json) records the completed finite TeX-node proof: 34 pairs with identical node lists and dimensions, including all 18 unique combined forms occurring 39 times in the active original edition. The paired source, PDF and complete log are [prime_morphism.tex](prime_morphism.tex), [prime_morphism.pdf](prime_morphism.pdf), and [prime_morphism.log](prime_morphism.log). The proof establishes the token/node morphism; the scan readings establish printed stroke counts.

## Bounded beta context

The Article 17 passage on leaf 91 contains twenty looped beta glyphs through the sentence ending solutiones diversas. All twenty were read in the six middle and two upper tight crops. Root independently read those eight regions. The applied local change is `\beta` to `\varbeta` at exactly those twenty positions in each edition. The following paragraph is outside this repair. The common macro was added by ii_figures, which owns the separate seven-glyph leaf320 repair. The additional twenty looped beta positions on364/365 are a separate bounded repair by ii_pages, with its own exact ledger rows and receipt BETA_LOCAL_364_365.md; those counts are not added to the twenty on91.

## Section prime witnesses

The twenty agreed additional source leaves were personally opened:14,52,61,72,86,158,165,203,212,240,255,256,277,280,289,303,315,318,324,523. Exact crops, SHA-256 values and local findings are in the prime-witness portion of native_readings.json. Independent receipts are SECOND_PRIME_READ_ii_pages.md and SECOND_PRIME_READ_ii_figures.md. The initial315 upper crops show only the heading and receive no prime reading credit; the actual reading uses II315-prime-context-left/right.png. The32 additional looped beta glyphs encountered in these bounded contexts have their own exact change rows, native counts and independent inverse check; see BETA_LOCAL_PRIME_CONTEXT.md.

The historical32-pair proof is preserved by prime_morphism_receipt_checkpoint02.json, naming the saved checkpoint02 ZIP. The final current39 combined occurrences contain18 unique forms after the bounded beta corrections, hence34 actual pairs; root independently checked the current nodes, dimensions and artifact hashes.

## Applied transactions and exact reconstruction

Each edition has **3,337 changed notation occurrences in1,854 exact math or per-leaf fragments**. The family counts are1,859 single-prime runs,774 double,328 triple,16 four,5 five,3 six,345 originally unbraced zero candidates, and7 originally unbraced circle candidates. The already canonical zero on21 receives no physical edit. The operations replace4,498 active math apostrophes with exactly4,498 explicit prime atoms in each edition.

The unique final contour census is342 zeros and11 rings per edition. Nine initial zero atoms became circles at265×6,276×1,277×2; five circle atoms became zeros at165×1 and404×4. Both216 circles are retained with braces. The actual residual inventory finds these canonical forms and no remaining candidate shorthand.

[notation_applied_receipt.json](notation_applied_receipt.json) gives the physical transaction order, per-family actual counts, and all211 file hash pairs. Reversing the recorded exact fragments recovers every actual pre-transaction byte; replay recovers every current byte. SourceLeaf tokens and all newline bytes agree. Math environments crossing markers were partitioned at the existing marker boundaries, with the markers retained in unchanged gaps. The literal printed Article14 expression retains its final two-prime count as recorded in G022.

Each original-family transaction was physically applied to all three editions and recorded before the corresponding English/German census items were inspected as already repaired. Those later settlements make no additional physical change. The three native21 census items retain their verified existing form.

Local beta repairs have separate receipts and occurrence counts: 20 on 91, 20 on 364–365, 32 across the six bounded prime-witness contexts, G019's 7 on 320, and the 2 additional positions on 353 found during PDF comparison. All 81 active-body `\varbeta` uses per edition are accounted for. The macro definition is outside that 81-glyph count. N102 records these actual examples while retaining its historical census columns.

The source-group names in NOTATION_APPLIED reproduce the active original file groups, with target counterparts assigned through their existing SourceLeaf anchors. The recorded native pages are representative prime witnesses or the occurrence-complete zero/ring readings, as specified by their evidence receipts. No whole-leaf read credit is assigned by this notation pass.

The independent supplied-input check in [final_source_certificate.json](final_source_certificate.json) confirms188 exact C2 preimages and23 preimages formed by the recorded local C3 corrections. The211 files comprise63 original,74 English and74 German files. Each current hash is recorded; no source copies were created.

## Additional native353 reading during PDF comparison

The two leading signs before \(\xi\) and \(\eta\) have a curled upper head and closed lower bowl. Their exact mapping is \(\beta\xi\mapsto\varbeta\xi\) and \(\beta\eta\mapsto\varbeta\eta\), retaining every other atom in the aligned display. The two positions were independently opened by ii_pages and root. The exact three-edition transaction, hashes and source crop are recorded in beta353_receipt.json. This adds two glyph changes in one math fragment to each edition.

## Final German notation review

The German notation review covers exactly the twenty assigned leaves (21, 72, 86, 91, 129, 165, 216, 237, 255, 256, 265, 272, 276, 277, 303, 315, 353, 364, 365 and 404). All 62 original rendered bands were actually opened. After the two-glyph repair on leaf 353, 61 bands remained byte-identical; the one changed band and its native crop were actually reopened. The looped signs before \(\xi\) and \(\eta\) now agree with that crop. No unresolved notation discrepancy remains in this assigned scope.

The current PDF SHA-256 is `c0a9f71e934c4fa3c49949299dccc97e1c30e2c7c46285db02980bb69161e880`. [The German review receipt](../../../../reviews/II/german/ii_notation_receipt.md), [its detailed image record](../../../../reviews/II/german/ii_notation_review.json), and [the historical-to-current hash certificate](../../../../reviews/II/german/ii_notation_final_certificate.json) give the exact bounded findings and viewed files. Other workers' original, English and figure reviews have separate receipts.

The current source certificate explicitly reverses the later two-glyph leaf 353 correction before checking the original notation preimages, and replays that correction last. All three post-repair whole-file hashes, all 211 notation preimages and the current residual inventory agree. The historical notation transaction receipt and the 34-pair prime proof are retained unchanged.
