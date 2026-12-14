# Volume IV bounded beta transaction preview

Prepared without edition writes. The selection contains 74 glyph positions in 41 exact mathematical spans per edition. One exact two-line glyph definition is added to each common.tex, giving 42 proposed physical change fragments per edition.

The explicit glyph mapping replaces the selected `\beta` control sequence with `\varbeta`. The latter expands through `\mathord` and `\text` to Noto Serif Italic U+03D0. The plan retains every other body byte, all prime counts, all existing CRLF line endings, and every SourceLeaf command. The only added line separators belong to the two new macro lines.

Each proposed file is evaluated forward and then inverted at its exact shifted offsets; the inverse reproduces the complete incoming byte sequence. No edition file has been written.

All selected target spans equal their source spans exactly except the existing text word on leaf 262: source `\text{sive}` corresponds to English `\text{or}` and German `\text{oder}`. Those target words stay fixed. The explicit two word substitutions are recorded solely in the source-to-target comparison map.

| Source leaf | Glyph positions per edition |
|---|---:|
| 44 | 2 |
| 45 | 2 |
| 46 | 2 |
| 53 | 3 |
| 56 | 20 |
| 57 | 8 |
| 70 | 6 |
| 251 | 2 |
| 253 | 5 |
| 259 | 2 |
| 261 | 5 |
| 262 | 4 |
| 314 | 2 |
| 315 | 1 |
| 316 | 3 |
| 337 | 2 |
| 338 | 5 |

iv_figures independently read the five positions on 253 and primarily read the thirteen positions on 314,315,316,337,338. Other selections come from the named readers; this preparation claims no additional native reading.

The notation lead owns application after its independent inspection and confirmation of the named native second-reader receipts. The exact fragments, character and byte offsets, preimage hashes, projected output hashes, and inverse replacements are in beta_local_plan.json.
