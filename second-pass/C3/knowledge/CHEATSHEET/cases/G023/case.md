# G023 — Volume III figure readings

## Scope and actual readings

Worker `iii_figures` read both `original-language/volume-III/DIAGRAM_NOTES.txt` and `README.txt` in full. Their marked places are D0056–D0061. The six editable figure sources and all three edition counterparts were compared with the bounded native regions on scan leaves 36, 110, 486, 487, 490 and 492. The four subfigures on leaf 36 were each opened at native resolution. `native_read_receipt.json` lists only images actually opened, with exact hashes, dimensions, source coordinates and the finding attached to each image. These readings give no whole-page credit.

The principal scans are the 1866 Volume III witness, GDZ PPN235999628. The supplied grey archive contains the printed leaves 477, 478, 481 and 483 corresponding to principal scan leaves 486, 487, 490 and 492. It does not contain the two unpaginated plates. For those plates the actual matching images were located in the Internet Archive item [werkecarlf03gausrich](https://archive.org/details/werkecarlf03gausrich), using its [IIIF manifest](https://iiif.archive.org/iiif/werkecarlf03gausrich/manifest.json). The item's copyright-evidence field gives the stated date 1876. Identification used the visible figure contents, rather than a neighboring printed page number.

`comparator_sources.json` records the full image URLs, source dimensions, SHA-256 values and the actual content matches. Manifest canvas 40 / JP2 leaf 0041 contains figures 1 and 2 above 4 and 3. Canvas 114 / JP2 leaf 0115 contains the signed-region figure with labels 0 through 13. Both full sources are 2860 by 3886 pixels and remain outside the output tree; only bounded crops are included here.

## D0056 — Four-figure plate, scan 36

The principal plate has figures 1 and 2 above figures 4 and 3. Its caption punctuation is `Fig 1.`, `Fig.2.`, `Fig 4`, `Fig 3`. The figure-1 labels are \(G,G,P,C\); the right-hand \(G\) has an empty upper-right field. The matched 1876 image has one detached oblique prime at that field. The current three drawings preserve the principal \(G\), without adding the later prime.

Figure 2 contains the labels 0 through 15 and \(C\), its diameter and the six visible inward curves attached at 2, 4, 6, 10, 12 and 14. The detached short curved mark outward below 7 is visible in the principal. The matched 1876 region has a faint dotted radial continuation. That comparison does not establish a printing intention for the detached principal mark.

Figure 4 contains \(G,M,C,N,P\), its horizontal baseline, the principal curved branches and the separated vertical pieces. A small isolated crescent lies at the lower right. The matched 1876 region has additional faint dotted curves. The current qualified description of the principal crescent is retained; no intended meaning follows from the additional curves.

Figure 3 contains labels 0 through 4 and \(C\), the circle, diameter, the visible inward spiral from 2 and the short branch near 4. Faint additional curves in the other impression do not provide evidence that the principal's concealed contours were printed in that form. All four active drawings retain the witnessed principal labels and their existing qualified contour representation.

Root independently opened both right-\(G\) crops, both mark-7 crops and both figure-4 crops. Its exact reading receipt is `root_independent_native_read.json`.

## D0057 — Signed regions and the two strips

### Scan 110

The native figure contains labels 0 through 13, five plus signs, five minus signs and four open markers at 0, 11, 12 and 13. A separate filled dot is present near crop coordinate (744,567) in `III110_region_native.png`. The matched interior region of the 1876 crop has no such filled dot. Its intended diagrammatic role remains uncertain; the principal dot is retained. The other impression also has a dotted outer circular boundary that the principal crop does not resolve. No such added boundary is supplied to the principal drawing.

The major gaps in the principal curve and the detached strokes below 6 remain as observed. The detached exterior strokes receive no mathematical interpretation. Root independently read both signed-region crops, including the marker counts and the dot site.

### Scan 486: one correction

The strip labels are \(i\), \(1+i\), \(0\), and the region for \(t\) and \(1/t\). The principal lower boundary is continuous. The tight native crop shows an uninterrupted black connection across native coordinates approximately \(x=1216\) through \(1283\), at \(y=2441\). The matched grey crop shows the same continuous boundary. The separated curved bracket pieces remain visible.

The former TikZ lower boundary consisted of the segments from (86,221) to (184,221) and from (251,221) to (728,221). The exact correction replaces those two lines with the single segment from (86,221) to (728,221) in each of the three edition files. All label bytes and the curved bracket paths are retained. The note's general wording about a visible gap is not used as evidence for the removed lower-boundary gap; the actual separated bracket pieces remain in the drawing.

`strip486_edit_receipt.json` records the three exact byte patches and inverse reconstruction. Root opened both principal crops and the grey strip before the correction. Its completed forward/inverse counterpart replay, including all three whole-file hashes, is recorded in `strip486_root_counterpart_check.json`.

### Scan 487

The second strip has the labels \(\tfrac12 i\), \(0\), \(t\), two continuous horizontal boundaries, the left vertical boundary and the two curved bracket pieces. The current original, English and German diagrams match these native labels and paths within this bounded reading. No correction was needed.

## D0058 — Pentagram and pentagon

### Scan 490: all 35 labels

The four native quadrant crops and the supplemental top band cover all 35 label entries. The following lists use the positions in the editable drawing only to identify each observed label; they do not assign an analytic model to the printed curves.

| Group | Observed labels, in the source-file traversal order |
|---|---|
| Five interior arcs | \(1,2,3,4,5\) |
| Ten outer arc labels | \(2,5,3,1,4,2,5,3,1,4\) |
| Ten intermediate labels | \(R-2,R-1,R-3,R-2,R-4,R-3,R-5,R-4,R-1,R\;5\) |
| Five pairs at crossings | \(4,4;\ 5,5;\ 1,1;\ 2,2;\ 3,3\) |

The tight principal crop `III490_Rgap5_native4x.png` shows a blank between \(R\) and \(5\). In the actual matched grey crop `III490_Rminus5_grey4x.png`, a distinct intervening minus is present. The principal blank is retained in all three editions. The short isolated stroke above the broken outer arc is visible in `III490_top_band_native.png`; its description as a possible curve fragment remains qualified. Root independently opened both tight label crops and the top band; its hashes and findings are included in `root_independent_native_read.json`.

### Scan 492: six glyph corrections

The ten Greek products, starting at the top and proceeding clockwise, read

\[
\delta\varepsilon,\quad
\delta\varepsilon\alpha,\quad
\varepsilon\alpha,\quad
\varepsilon\alpha\varbeta,\quad
\alpha\varbeta,\quad
\alpha\varbeta\gamma,\quad
\varbeta\gamma,\quad
\varbeta\gamma\delta,\quad
\gamma\delta,\quad
\gamma\delta\varepsilon.
\]

Here `\varbeta` names the editable glyph mapped to the observed curled head and closed lower bowl. There are five such beta positions in the products. The ten Latin angle labels read \(C,A,D,B,E,C,A,D,B,E\). The adjacent cosine line contains the sixth observed looped beta, \(\cos B=\varbeta\), among the five cosine identities.

The six exact positions in each edition were changed from `\beta` to `\varbeta`. The already established glyph definition was added once to each Volume III `common.tex`: Noto Serif Italic U+03D0 inside an ordinary math atom. No product order, Latin angle label or variable position changes. `beta_edit_receipt.json` contains all nine file transactions and the 21 physical change fragments, including the three shared definitions. Every inherited byte reconstructs exactly, including the mixed CRLF and bare-LF common files. Root independently opened both native crops and then replayed all transactions forward and inverse; see `beta_root_counterpart_check.json`.

## D0059–D0061 — Scope of the modern notes

D0059 records the note's explicit qualification of printing intention and concealed contours. The actual comparisons above retain those qualifications and record the precise exceptions instead of extending a witness-specific observation into a general certainty.

D0060 describes modern fonts, editable paths and source-page references. It supplies no additional unresolved historical sign beyond the marked figure readings already examined here. The target strip prose has the stated language counterparts while its mathematical labels retain the exact mapped positions.

D0061 contains authorship and modern-production credits, together with a qualification of damaged contours and typeface identity. It makes no additional unresolved source-glyph request. The present bounded checks do not certify every historical letterform, printing contour or page in the volume.

The two entire-note reads are recorded once in `ASTRA_NOTE_FILES_READ.tsv`. No additional genuinely unlisted place was found in those notes. Final rendered comparisons belong to the subsequent stable-build review and receive their own receipts.
