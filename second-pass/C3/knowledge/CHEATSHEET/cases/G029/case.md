# G029 — Volume IV portrait, blank verso, quoted title and place name

## Actual evidence and scope

Worker **iv_pages** opened sixteen native crops at their original pixel resolution. [crop_manifest.json](crop_manifest.json) records every box, source hash and crop hash. [receipt.json](receipt.json) gives the six distinct decisions, exact active source files, portrait hashes and literal counterpart strings. The original and English portrait assets were visually compared with the native portrait; the German asset has exactly the same bytes as the English asset. These are bounded place checks, with no added whole-page credit in `PAGE_RECORD.tsv`.

The IV ASTRA note list has no rows. No standalone target edition-note files were confirmed. Both target `sections/edition_title.tex` files were read as edition text, and the original `READ_ME.md` and `RIGHTS_AND_CREDITS.md` were read in full. These files supply no additional unlisted bounded reading.

## Scan 4 — P0142, P0144 and P0145

The [native portrait](IV004-portrait.png) shows the complete left-facing engraved profile, including hair, facial contour, chin and the oblique lower neck edge. There is no inscription inside it. The original and target assets retain that portrait subject. Three separate exact paths have been entered in `ILLUSTRATIONS.tsv` with kind `portrait`.

The [left title strip](IV004-title-left.png) and [right title strip](IV004-title-right.png) give **CARL FRIEDRICH GAUSS**, **WERKE** and **VIERTER BAND.** The [left imprint strip](IV004-imprint-left.png) and [right imprint strip](IV004-imprint-right.png) give **HERAUSGEGEBEN**, **VON DER**, **KÖNIGLICHEN GESELLSCHAFT DER WISSENSCHAFTEN**, **ZU GÖTTINGEN**, **1873.** All three front-title files supply these surrounding words as text, with the English wording translated. The inherited target image filename contains 1870; the native imprint actually read is 1873. No image replacement or edition-text change was made.

## Scan 5 — P0143

The eight `IV005-blank-r…-c….png` tiles partition the complete (2768\times3824)-pixel native scan. Every tile was opened. Two oval library ownership stamps occupy otherwise empty paper with isolated specks. There is no text of the 1873 edition on this verso.

The original front-title file already comments that native 005 is blank apart from two library stamps and retains `\SourceLeaf{005}` immediately before `\SourceLeaf{006}`. The `no-text` exception records that precise situation. The entire previous `PAGE_RECORD.tsv` is unchanged; its hash is recorded in the receipt.

## Scan 353 — P0146

The [left context](IV353-title-context-left.png) and [right context](IV353-title-context-right.png) show the explicit introduction **unter dem Titel:** followed by the italic title *Allgemeine Auflösung der Aufgabe, die Theile einer gegebenen Fläche auf einer andern gegebenen Fläche so abzubilden, dass die Abbildung dem Abgebildeten in den kleinsten Theilen ähnlich wird.* Both flagged words occur inside that title. Its complete LaTeX string is identical in the original, English and German files. The surrounding German prose already uses **Teilen** and **Teile** outside the quoted title.

Translation rule 4 preserves quoted book and paper titles in their original language. The exception therefore retains these two literal title words. No general spelling change was made.

## Scan 428 — P0147

The [coordinate-register context](IV428-werther-context.png) reads the four-cell row

\[
-61592.1\qquad +104841.6\qquad\text{Werther}\qquad 5.
\]

The preceding entry is **Ofensburg Pavillon** and the following entry **Esbeck**. The word **Werther** occupies their same place-name column. Its exact row, including both signed coordinates and the final number, is present in all three edition files. Translation rule 4 retains source place names, so this detector hit receives an exception.

## Reusable decision

Resolve a spelling detector hit using the actual syntactic and typographic context. Here one complete quoted title and one exact coordinate-register row provide the mapping to the target text. For an image flag, inspect the illustration and its surrounding typeset words, then register each exact asset path. For a marker-only verso, inspect its complete native surface and describe the actual content in the exception record.
