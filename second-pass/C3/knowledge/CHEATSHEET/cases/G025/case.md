# G025 — Volume III notation, raised-sign witnesses and emitting notes

**Current result:** all 45 marked notation places have a completed physical family mapping; root records the 30 target census settlements after the 15 source-family transactions. The source work changes 6,171 notation occurrences per edition in 3,156 exact ledger fragments, preserving every unselected byte. The current source certificate covers 321 notation files (75 original, 123 English, 123 German), with two additional target macro files for the explicit uncertainty on scan 388. PDF comparison is recorded separately in `out/reviews/III/`; this case makes no unperformed PDF-view claim.

## What was read

`iii_notation` actually opened the 109 prime-witness images listed in [primary_prime_readings.json](primary_prime_readings.json). They cover representative forms in each candidate-bearing section, all 15 five-prime occurrences, all six six-prime occurrences, all 29 combined superscripts and all 13 explicit left-prime tokens. Root independently read the earlier scopes; `iii_figures` independently read the 52 later images, with 77 exact physical associations in [iii_figures_selected_occurrence_readings.json](iii_figures_selected_occurrence_readings.json). The latter includes 37 selected section examples, 27 later combined forms and 13 explicit primes. Earlier two combined ordinal forms are on scan 23.

The unique raised-zero/circle census is **328 physical tokens on 74 emitting leaves**. Every candidate was actually compared with its native crop; the witness qualifications below remain part of the reading. The 37 earlier leaves contain 177 candidates, independently read by root. The 37 later leaves contain 151 candidates, independently read by `iii_pages`. Repeated views do not increase these totals. [primary_zero_readings.json](primary_zero_readings.json), [root_zero_readings.json](root_zero_readings.json) and [SECOND_READ_iii_pages.json](SECOND_READ_iii_pages.json) give the actual scopes and image hashes. A full image used to identify a page is not counted as a whole-page proof reading.

## Printed strokes and exact TeX mapping

The source table on scan 372 places one through four raised strokes before both letters in the rows above the unprimed row, and after both letters in the rows below it. The mapping retains the base, side and stroke count. Scans 141–142 and 185–204 supply the complete five/six-prime census. The 385–386 tokens already written as an explicit prime receive only braces; their left-side position stays fixed.

| Physical source family | Current TeX form | Changed tokens per edition |
|---|---|---:|
| Body single-prime runs plus 13 explicit single-prime tokens | `^{\prime}`; combined argument retained where present | 2,973 |
| Body double runs | `^{\prime\prime}` | 1,955 |
| Body triple runs | `^{\prime\prime\prime}` | 785 |
| Body four-stroke runs | `^{\prime\prime\prime\prime}` | 177 |
| Body five-stroke runs | `^{\prime\prime\prime\prime\prime}` | 15 |
| Body six-stroke runs | `^{\prime\prime\prime\prime\prime\prime}` | 6 |
| Deferred-note single/double/triple runs | One/two/three explicit prime atoms | 22 / 22 / 6 |
| Body unbraced circles / note circles / braced circles | `^{0}`, according to the actual occurrence readings | 53 / 4 / 11 |
| Existing unbraced zeros | `^{0}` | 142 |
| Existing braced body / note zeros | `^{0}` retained | 0 changes among 117 / 1 tokens |

The installed `latex.ltx` definitions at 14063–14078 were read: the active math apostrophe starts a superscript group, `\prim@s` emits `\prime`, another apostrophe continues it, and `\pr@@@t` consumes the following superscript argument into that same group. The five actual combined source forms in Volume III are mapped explicitly:

| Actual suffix | Resulting suffix | Physical occurrences |
|---|---|---:|
| `'^{\mathrm{ti}}` | `^{\prime\mathrm{ti}}` | 1 |
| `'''^{\mathrm{ti}}` | `^{\prime\prime\prime\mathrm{ti}}` | 1 |
| `'^2` | `^{\prime2}` | 20 |
| `'^3` | `^{\prime3}` | 6 |
| `'^4` | `^{\prime4}` | 1 |

The finite current proof compiled **22 pairs** with the actual pre-transaction common file. For every pair, the emitted inner node list and all three box dimensions agree. This includes the 12 left/right one-through-six examples, explicit-prime braces, zero/ring braces, the five combined forms, a scriptstyle triple and a subscripted double. [prime_morphism_receipt.json](prime_morphism_receipt.json) gives the measured values; [root_prime_node_check.json](root_prime_node_check.json) is root's independent parsing of the actual log. The proof establishes the listed TeX mappings. The native scans establish which glyph counts belong in the source.

Literal asymmetric forms remain: the final cosine row on scan 421 has one prime on \(\varphi\) and two on \(y\), while the final sine row has two on \(\varphi\). The third numerator on scan 425 is \(4ss^{\prime}\), with one detached stroke after the second \(s\). Roman numerals and unrelated punctuation remain unchanged.

## Raised-zero contours and the one retained doubt

The 68 circle-token changes come from 66 individually read earlier signs on 28–30, 67–70, 236 and 239, plus the two signs on 494. In those scopes the recorded witnesses show the narrow vertically elongated zero contour. The current output has 328 selected zero atoms per edition: **327 with the stated witness support, plus one unresolved retained sign**.

The comparison remains qualified at these places:

- **268 note 21:** the principal raised contour is rounder; the mapped grey has a vertical oval with heavy sidewalls. The existing zero remains.
- **271:** the first raised 45 sign is rounder in principal than the following two; the grey shows three vertical oval contours. All three existing zeros remain.
- **302:** the principal fraction-numerator sign is short and nearly round; grey is vertically oval. The existing zero remains with both observations recorded.
- **320:** the first 360 sign is short and round in principal, while the second is tall; the grey first sign is vertically oval. The first existing zero remains with that qualification; the other 16 signs were read separately.
- **498:** some small principal signs are locally filled; the grey gives vertical oval contours. All five positions retain zeros.

On **388**, the first four table signs after \(360,180,90,85\) are readable vertical zeros. The fifth sign after \(71\), in the four-prime \(a\) row, is only a thin broken trace in principal; the grey shows no raised sign. Both `iii_pages` and `iii_notation` opened the exact table and enlarged sign crops. This fifth candidate receives **A0003**, a `DOUBTS.tsv` row and the established N404 form:

```tex
\newcommand{\SourceUncertain}[2]{#1}
\SourceUncertain{71^{0}}{71}
```

Substitution into the literal macro body returns exactly `71^{0}`. The previously displayed reading therefore stays, while `71` records the alternative with no raised sign. The macro and cell were applied after the main notation inventory, so the stored alternative adds no census candidate. [uncertain388_receipt.json](uncertain388_receipt.json) gives the six exact file changes. The grey's 53-minute value in the preceding 85-angle row is recorded as a witness variant; the principal 52-minute value stays.

On **117**, the first lower 45 superscript is outside the 19 zero candidates: its principal right foot/stem supports retaining the literal \(45^{\mathrm a}\). The newly retrieved 1876 image was actually content-matched by printed page 108, the ANZEIGE heading and the same lower R/T formulas. Its corresponding sign is a zero. Root independently opened the bounded comparator crop. [III117_comparator_provenance.json](III117_comparator_provenance.json) records the exact URL, source SHA-256, crop coordinates and actual use. Both readings remain in `VARIANTS.tsv`; the principal text is preserved.

## Notes counted at their definitions and located at their calls

| Note | Native emission | Physical candidate content |
|---|---:|---|
| HistoricalNoteText13 | 69 | Four circle tokens, each read as a vertical zero |
| HistoricalNoteText19 | 183 | One single- and one double-prime run |
| HistoricalNoteText21 | 268 | One retained zero, one single and one double |
| HistoricalNoteText26 | 352 | Fifteen single and nine double runs; six bounded looped betas |
| HistoricalNoteText30 | 382 | Five single, eleven double and six triple runs |

The original note 30 is defined in `common.tex`; target note definitions are physically separate files. The traversal reads the actual inputs, definitions and emitting calls, counts a token once in its physical definition, and retains every observed call locator. The initial C2 line number for note 30 pointed to a blank line after the inherited common-file additions. The current definition and actual emission resolved that locator. The completed physical prefix was retained; exact ledger reversal recovered every original dry-run preimage before continuing. No physical change was performed twice.

## Bounded looped-beta repairs

The notation reading directly encountered 54 looped beta signs per edition. Thirty-eight were read independently by `iii_notation` and root: 121×2, 141×11, 142×5, 208×7, 213×4, 246×3 and note 26 on 352×6. Sixteen were read independently by `iii_pages` and `iii_notation`: 306×1, 308×3, 333×4, 369×2 and 424×6. The coordinated transaction changes exactly those tokens from `\beta` to the existing `\varbeta` mathord, in 33 math fragments per edition. All 99 fragments and all 33 current file hashes were independently reversed and replayed; see [beta_combined_independent_check.json](beta_combined_independent_check.json).

The six separately read figure/context signs on 492 are recorded in G023. Before the later Article40 supplement documented below, the actual input graph contained 60 `\varbeta` uses per edition, including the six in note 26; the single macro declaration is excluded. N102 records this current scope separately while retaining its historical numerical census columns.

## Exact source and artifact receipts

The transaction partitions math fragments at existing `SourceLeaf` boundaries and preserves anchor tokens in the gaps. It preserves raw CRLF/LF bytes and all other unselected text. The 3,156 notation fragments per edition remove 10,128 active math apostrophes and add 10,128 explicit prime atoms. The 13 existing explicit primes receive braces without adding an atom. The actual residual inventory is 328 braced zeros per edition, with no remaining candidate prime shorthand or circle form.

[notation_applied_receipt.json](notation_applied_receipt.json) stores every phase's actual hashes and the 321 full-file inverse/forward certificates. [final_source_certificate.json](final_source_certificate.json) starts from the actual current files, reverses the explicit N404 step first, then reverses the notation ledger fragments to the true pre-transaction hashes. For original `common.tex`, this recovers the finite proof's actual preimage `c3e05fc6ccc044aab99135abf22fadab19441bbf890a57c99e330f3338f73d63`.

The current proof artifacts are retained with their measured receipt:

- TeX SHA-256: `54723fcf5c189748a2ae469ff4bb8df4f279ed6d9360c6e73db1d3f836be62c2`.
- PDF SHA-256: `62a3221deeae33397031280ec819eb0b865ef8524d6b46f47cf5e6d73af74399`.
- Log SHA-256: `f3c9987708ba3044bf62454a829f9042d3aff9ed9715bb49ad432dc08943d032`.

The initial lexical inventory remains historical. Its word-boundary regular expression missed the TeX control word followed by digits on 239; the corrected III scanner uses the actual control-word termination before a nonletter. `boundary_corrected_inventory.json` records the added physical token and the corrected 328/74 census. Root's narrow released-I/II lexical audit found no matching omitted spellings; no released edition was reopened by this III work.

## Retained initial planning note

The following was written before source reading was complete. Its 327/73 inventory and pending status are historical; the corrected current result above supersedes them.

# G025 — Volume III notation and emitting note definitions

Worker: `iii_notation`. Status: source reading in progress; no notation edits or completed place claims yet.

The active-input inventory follows the actual entry files, nested inputs, note definitions and their emitting call sites. It counts a physical token once while retaining all actual calls. The three editions agree in their initial notation totals. The 327 raised zero/ring candidates occur on 73 source leaves; their printed shapes are still being read. The candidate-bearing historical notes are 13 on leaf 69, 19 on leaf 183, 21 on leaf 268, 26 on leaf 352 and 30 on leaf 382. Their physical definitions and exact call-site locators are recorded in [initial_inventory.json](initial_inventory.json).

The existing recursive prime mapper is available for comparison with the actual current Volume III forms. Its prior proofs do not supply a Volume III source reading. The six-prime and five-prime occurrences, combined superscripts and explicit prime atoms will receive their own native witnesses and finite current-form comparison before mutation.

## Article 40 supplement from the final PDF comparison

The required prime comparison on native III333 exposed fifteen looped beta signs in the three displayed coefficient rows. There are five in each row: the primed coefficient and the powers \(\mu-j,\mu+j,2\mu-j,2\mu+j\) for the three displayed values \(j=1,2,3\). Both iii_figures and root actually opened the two native context crops; their exact hashes are in [beta333_article40_receipt.json](beta333_article40_receipt.json). The existing original PDF showed conventional beta at all fifteen positions. The supplement changes only those fifteen control sequences in each edition, preserving the twelve explicit prime atoms in the selected span and every remaining byte. The physical III graph now contains 75 uses per edition, including six deferred-note uses; each edition's single macro declaration is excluded. Historical numerical columns in N102 remain intact.

An earlier suspicion about the first exponent in the later \(\delta^m\) expression was withdrawn after opening tight native/PDF details: both show \(m\) alone, followed by \(3m\) on the second term. No exponent was changed. The pre-repair five-leaf PDF reading receipt remains in reviews/III/original/original_iii_figures_notation_review.json. Root's independent current-fragment check and rebuilt-PDF comparisons follow this exact transaction.

The three Article40 current files were independently reversed and replayed by `iii_notation`, recovering each immediately preceding certified full-file SHA-256 exactly. [final_source_certificate.json](final_source_certificate.json) now names that explicit post-notation step and its receipt hash for those three files; all other existing certificate rows remain carried unchanged. Each selected span keeps twelve explicit prime atoms and every non-beta byte, including raw line endings and SourceLeaf anchors. The existing 22-pair prime proof is unchanged.

## Final Volume III output comparison

After the additional fifteen Article40 beta forms were applied, all three rebuilt PDFs passed their logs. Both changed source333 bands in each edition were actually reopened and agreed with the native signs. Other reviewed bands are carried by exact image-byte correspondence. The application receipts describe their state when applied; the final review certificates under `reviews/III/` record the completed comparison. The Volume III finish check printed `complete (places, volume III)`.
