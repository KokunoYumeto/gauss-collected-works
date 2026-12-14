# G020 — Volume II: a bookmark sign, the title portrait, cited titles, and a blank leaf

Worker: GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C3, worker `ii_pages`.

Places: P0409; P0129, P0131, P0134; P0132, P0135; P0130, P0133, P0136. The mathematical heading was examined first, followed by the other leaves in source-page order. Each decision rests on the native scan crops listed below and on the active source and both target files. These decisions add no whole-page reading credit to `PAGE_RECORD.tsv`.

## Scan 209: the literal sign occurs in a navigation argument

The first heading prints \(X^m-1\equiv0\), followed by a full stop. The native crop shows the uppercase base letter, the smaller raised exponent, the minus, both numerals, and three parallel horizontal strokes. The lower title reads “ANALYSIS RESIDUORUM. CAPUT SEXTUM. PARS PRIOR.” The opening line of Article 237 provides another clear three-stroke relation in \(x^n\equiv1\).

The exact code-to-print correspondence is:

| Location | Function and content |
| --- | --- |
| Original `sections/notices_end_nachlass_206_210.tex:26` | Explicit `\pdfbookmark` navigation argument; this is the physical source occurrence containing U+2261 that the census reports. |
| Original same file, line 28 | The visible heading contains `$X^m-1\equiv0$`, with its full stop immediately after the math delimiter. |
| English `sections/manuscript_residues_237_246.tex:18` | The translated heading contains the same exact mathematical code. |
| German same relative file, line 18 | The translated heading contains the same exact mathematical code. |

The formula's base, raised exponent, subtraction, numerals and relation are retained position by position in all three visible headings. N205 assigns `\equiv` to the observed triple horizontal line; that form is already present. The original common file loads `hyperref` with its Unicode option. The two translated navigation arguments are prose labels, while their visible headings retain the formula. The source-code census occurrence therefore receives the closed outcome `not about the text`: no visible page content requires replacement, and no notation application or translation edit is claimed. This conclusion concerns these actual source arguments and printed headings; it does not depend on assuming that arbitrary Unicode and mathematical encodings have the same behavior.

## Scan 9: the inherited image is the printed portrait

The native title page shows the engraved profile facing left, including the swept-back hair, face and cut neck, below “ZWEITER BAND.” The vignette contains no inscription. The title, printing statement, publisher, Göttingen place name and 1876 date are separately typeset in `sections/front_titles.tex:13-23` in the original and both targets.

The three inherited `assets/title_profile_contrast.png` files are each 840 by 990 pixels and share SHA-256 `78a5946bbdc8e04688f04bafd0ec10800afb554494165db9d4faaa2d488c30a9`. The inspected asset agrees with the profile and linework visible in the native portrait crop. The image is retained under transcription rule 7. Three full-path rows were added to `ILLUSTRATIONS.tsv`, one for each edition; each identifies the portrait and the separately transcribed text. P0129, P0131 and P0134 each have their own explanation and page-check exception. No image was replaced.

## Scan 191: the language flags select cited titles

The source prints the French title beginning “Recherches sur l’irréductibilité Arithmétique et Géométrique”, ending “des nombres et de leurs puissances.” Its German parenthesis gives the absence of a publication place and the page count and format. The later notice begins the Latin title “Cribrum Arithmeticum”, continuing on this leaf through the printed \((1020000)\), \(2,3,5\), and the phrase ending “sed omnino”. The two journal headings retain their respective capitalization.

Translation rule 4 preserves these cited titles in their original languages. The English counterpart translates the parenthesis to “No place of publication” and “25 pages in large quarto”; its review paragraph corresponds to the complete seven printed lines of German prose. The German counterpart has “25 S. in großem Quartformat” and the current spellings and forms in its review paragraph. Both targets were compared through the next source-leaf boundary. The two language flags receive separate, exact `not-translated` exceptions under P0132 and P0135. No wording was rewritten.

## Scan 396: the source leaf is blank

Eight overlapping tiles cover the native scan's entire 2606 by 3938 pixels without resizing. They show isolated specks across otherwise blank paper, with no printed line, heading, folio, formula or illustration. The original file `sections/complexe_396_400.tex` retains its existing source marker and empty-verso comment; the two targets `sections/complex_I.tex` retain the corresponding marker-only interval before the next leaf. P0130, P0133 and P0136 each receive a distinct exception explaining their edition's empty interval. `PAGE_RECORD.tsv` was preserved in full.

## Result and next-use rule

Nine places were settled: eight `exception recorded` outcomes and one `not about the text` outcome. The changes comprise three illustration-registry rows, eight page-check exceptions, nine place decisions and their check events. There are no edition-file changes, no translation-change ledger rows, and no changing outcome awaiting a second reader.

At a future flag, inspect both the native printed feature and the exact code location. A literal source-code count supplies a location, not the role of that location in the page. A portrait record needs the actual image and surrounding typeset text; a language exception needs the cited-title boundaries and translated prose; a blank classification needs direct inspection of the leaf's extent. None of these conclusions is transferred to another place without that inspection.

## Native crops actually opened

The following table supplies exact crop coordinates in the principal scan, with no enlargement or resampling, and the SHA-256 of every opened image. The originals are `scans/II/II_s0009.png`, `II_s0191.png`, `II_s0209.png` and `II_s0396.png`; their acquisition and source hashes are in the run's source records. No second-witness reading is claimed for these decisions: the principal images settle the named features.

| Scan leaf | Opened image | Native box, left/top/right/bottom | SHA-256 |
| --- | --- | --- | --- |
| 209 | [II209_heading_left.png](II209_heading_left.png) | 100, 1110, 1400, 1490 | `7d39e4c9bbaf1d4962b101216654388f77f83d9e26621a03596de755f2c2367f` |
| 209 | [II209_heading_right.png](II209_heading_right.png) | 1300, 1110, 2606, 1490 | `d21dae8a21eaa34662ac3aeeeebf373167315af4a0b9b3b76a51a34364780ed0` |
| 209 | [II209_context_left.png](II209_context_left.png) | 100, 1720, 1400, 2110 | `306b85ee64ef495815b11fba08e68364b5a15df197b948ccecf9d4156fea86ac` |
| 209 | [II209_context_right.png](II209_context_right.png) | 1300, 1720, 2606, 2110 | `caed2f66eebeb50bbeebacd4cef22d9d7b4193c95188e605f27de2d2390f78ca` |
| 9 | [II009_title_top_left.png](II009_title_top_left.png) | 0, 300, 1400, 900 | `5a6a72908eefe802adf89170f088ad1d3a8c8b9ee74fc9bb8e0e0a9371116fa0` |
| 9 | [II009_title_top_right.png](II009_title_top_right.png) | 1300, 300, 2606, 900 | `d492e6c0c0d92c9c1ae5744b97f11a18216563981950ef07e90e873e09dd9603` |
| 9 | [II009_portrait_context.png](II009_portrait_context.png) | 650, 1100, 1950, 2390 | `080255551af7748ae07566860b2f938499f694b37c442bbdc3394f2178b327a4` |
| 9 | [II009_imprint_left.png](II009_imprint_left.png) | 0, 2580, 1400, 3400 | `289b1492d5806d924d74d14576ddc11fd00df091f8051b114f297e1db54db43a` |
| 9 | [II009_imprint_right.png](II009_imprint_right.png) | 1300, 2580, 2606, 3400 | `c18df7fa504a4c5f04d319155e063eb9a084282193c19593af192e6e2f99dda9` |
| 191 | [II191_heading_title_left.png](II191_heading_title_left.png) | 0, 1530, 1400, 1980 | `1e518ad5bc3a8d5bcd4757adc426bb0e08f3cc403069b9c2595b4537746e0b15` |
| 191 | [II191_heading_title_right.png](II191_heading_title_right.png) | 1300, 1530, 2606, 1980 | `fceba754391b6c71741634e6ec184f424147cc279aea803cd273027498528646` |
| 191 | [II191_prose_a_left.png](II191_prose_a_left.png) | 0, 1990, 1400, 2350 | `701739fa80ceb0626ac111b618b80f497cd2b2bfe922f8cb7f55b38df432a61d` |
| 191 | [II191_prose_a_right.png](II191_prose_a_right.png) | 1300, 1990, 2606, 2350 | `67c8d44872345991f5ba231f933236147e872233f2a53c7c0ed62367c6b1ff5e` |
| 191 | [II191_prose_b_left.png](II191_prose_b_left.png) | 0, 2310, 1400, 2650 | `9353a3bbe690e41e74837297f4ecef145301e29ae32754e848163f5722f1fe29` |
| 191 | [II191_prose_b_right.png](II191_prose_b_right.png) | 1300, 2310, 2606, 2650 | `481db6bb331ff4df9931e72fe5f585869de06a0ef636b9d4f0f1efb3e294edda` |
| 191 | [II191_latin_title_left.png](II191_latin_title_left.png) | 0, 2810, 1400, 3440 | `574fc8933a77e16a64f66be2b72cde7bc19b3519fe173bfee53cf5a184a0ff59` |
| 191 | [II191_latin_title_right.png](II191_latin_title_right.png) | 1300, 2810, 2606, 3440 | `8af81ba71daa84f61e88d1d2a2653b1e8561f797e4b3167d8d5716308cbf71d1` |
| 396 | [II396_r1_left.png](II396_r1_left.png) | 0, 0, 1350, 1050 | `27bb61a1cbf7debe2bf0443a0199f2d38ed810ec746a20387739c4be348da026` |
| 396 | [II396_r1_right.png](II396_r1_right.png) | 1250, 0, 2606, 1050 | `2df34ea0eeda8ba4cdb5e0b467d7cad836f2b0a07658c46090ff6f25e2bb6499` |
| 396 | [II396_r2_left.png](II396_r2_left.png) | 0, 1000, 1350, 2050 | `28bc81dc1373797bd66022f84bcf69becdf26d1828f54c689e6e64f1086e8699` |
| 396 | [II396_r2_right.png](II396_r2_right.png) | 1250, 1000, 2606, 2050 | `7e15d9d30ea405f7d3517f756d55519ddc14ff18ae732a70e0555ff2c08e6460` |
| 396 | [II396_r3_left.png](II396_r3_left.png) | 0, 2000, 1350, 3050 | `4155545df54849cc1a14bef766d6d9ba4eabddc57667f12776b8bc6c7086a99b` |
| 396 | [II396_r3_right.png](II396_r3_right.png) | 1250, 2000, 2606, 3050 | `6ec701b8ff3683dc372d202d58fb87ecd5b06cd4268a84063f261fe602879f02` |
| 396 | [II396_r4_left.png](II396_r4_left.png) | 0, 3000, 1350, 3938 | `6def9ac6d3b3af2a1c505f6728479434561450b76803327ad4b93377c0ac22d2` |
| 396 | [II396_r4_right.png](II396_r4_right.png) | 1250, 3000, 2606, 3938 | `ea0aeaf267ecbbf2b97f2a88eaf0fbe8073b7546d402e41ef6a2bc0bf3bb04ef` |
