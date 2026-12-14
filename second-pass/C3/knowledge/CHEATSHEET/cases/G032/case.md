# G032 — Volume VI page flags, qualified traces, and the missing 1827 notice

## Scope and actual readings

Worker **vi_pages** read the complete two ASTRA-listed note files, both actual VI README files, the33 marked page-check places, and the bounded mathematical places listed below. The ASTRA paths labelled VI contain `volume_V` edition notes whose actual content concerns Volume V (1867); their complete-file readings are recorded with that concrete volume mapping. No physical Volume V text was opened.

The native/grey image manifests record exact source files, unscaled crop boxes and hashes. The corresponding reading receipts name only actual opened images. These are marked-region readings and add no whole-page credit. Root independently opened every changing or unresolved qualified place and the four changing contents contexts.

## Qualified mathematical places

| Place | Scan | Visible witness result and exact decision |
|---|---:|---|
| A0007 |288|Raised \(s\) after45 has a detached lower trace, dot-like in the principal and short-horizontal in the grey copy. Retain the existing lower-rule contour.|
| A0008 |296|One oblique principal trace and two staggered grey components between6 and2 do not supply a complete identified character. Preserve the observed contour through `SourceUncertain`; raised \(s\) and double prime remain unselected alternatives.|
| A0009 |328|Before13, both copies show a vertical stem and right arm; adjacent complete plus signs have left arms. Preserve the contour and record \(+\) only as an unselected identity alternative.|
| A0010 |340|Two detached raised traces occur before numerator2 over35. Preserve the trace drawing and an explicit unidentified-character alternative.|
| A0011 |503|Grey gives a full crossing vertical stroke, resolving the May9 residual to \(+2.6\).|
| A0012 |567|Grey resolves the lower digit to3: \(1\frac13\) Gran.|
| A0013 |590|Grey distinctly gives numerator1 and denominator9: \(\frac19\).|
| A0014 |597|Grey resolves the lower digit to3: \(1\frac23\) Linien.|
| A0015 |602|Grey resolves the final denominator digit to3: \(\pm\frac1{723}\).|
| A0016 |452|Both collected copies leave the first decimal digit of24.86 incomplete. Display \(10\quad24.86\) and retain \(10\quad24.06\) as the exact alternative. The source note’s first-print value remains an attribution; no first-print image reading was performed.|

The27 exact edition-fragment changes are in [qualified_exact_changes.json](qualified_exact_changes.json). The23 actually opened principal/grey crops and root’s second readings are in [qualified_crop_manifest.json](qualified_crop_manifest.json). The canonical `\newcommand{\SourceUncertain}[2]{#1}` was added by vi_glyphs exactly once per current VI common file; the first argument is the displayed reading. The retained metadata D0038/D0039 points to these individual place decisions.

## Page-check results

The18 no-text flags correspond to the precisely recorded blank leaves, ownership stamp, or handwritten leaf numbers on scans3,5,7,31,43,57,75,127,487. Their native regions and exact `SourceLeaf`/`null` counterparts are recorded in [blank_page_flag_receipt.json](blank_page_flag_receipt.json). Earlier `PAGE_RECORD` files are preserved.

The three portrait flags on scan4 register the existing head-and-neck engraving in `ILLUSTRATIONS.tsv`. All three existing portrait assets and all six native title-page regions were actually opened. The separate title/author/publication words remain LaTeX; no picture was substituted.

The three German Hofrath flags on inherited scans407,450,455 refer to literal historical titles or an explicitly attributed historical rank quotation in complete editorial-note files. The corresponding native headings and reached body contexts were read. The scan455 note concerns the letter that actually begins on456. [titleflag_receipt.json](titleflag_receipt.json) and [titleflag_crop_manifest.json](titleflag_crop_manifest.json) retain the exact scope. Translation rule4 expressly covers quoted book/paper titles; the rank attribution is justified by its explicit comparison-quotation context. No first-print viewing is claimed.

The nine contents flags on666–669 are closed after all24 native context crops were actually opened. The source first entry is now Grahm, while the next remains Graham; the date beside the1812 Connoissance title is14. The other two source changes select plain `Magnetisme` and `theoretica` from the matched grey copy. The principal’s detached low trace before line-opening netisme and rising trace above c remain documented as witness differences, without a cause being assigned. Both targets already carried the selected readings.

Direct paired witnesses:

- [VI666-magnetisme-native.png](VI666-magnetisme-native.png), [VI666-magnetisme-grey.png](VI666-magnetisme-grey.png).
- [VI667-theoretica-native.png](VI667-theoretica-native.png), [VI667-theoretica-grey.png](VI667-theoretica-grey.png).

[contents_flag_receipt.json](contents_flag_receipt.json) records the four source-fragment edits and hashes. [contents669_entry_mapping.json](contents669_entry_mapping.json) gives all26 exact original/English/German entry arguments, their25 page references, and the exact definitions that emit every entry/reference argument. The printer’s imprint is present in both targets. The667–668 De Zach title is joined across the native boundary without losing either printed portion. Quoted French, Latin, Italian and English titles account for the language flags.

## A0017 — restore the complete October11,1827 notice

The original lines1–44 of `observations1827_1830_466b_467.tex` give the complete notice on scan466. Both active target input graphs skipped it between the1827 solar-height item and the separate1829 Ceres item. The absence was confirmed by searching all655 active target TeX files per language for distinctive table strings and the notice anchor.

The notice includes its citation/date, eight solar rows, two explanatory paragraphs and five Ceres rows. Native Ceres October3 and4 have leading minus signs, giving \(-13\;41\;34.8\) and \(-13\;45\;6.0\); all five last-column entries are negative. Those two original cells were repaired. The complete44-line translation was added as `solar_ceres1827_466b.tex` in each target and reached immediately after `sunheight1827_465b_466a.tex`, before the existing following page break. It inherits the current native466 anchor and adds no duplicate `SourceLeaf`.

Both targets have exactly the corrected original’s59 mathematical spans, in the same order. The printed September15 final \(+2.60\) and October6 Ceres right ascension \(9\;56\;52.9\) remain unchanged. Root read native regions03–06, original lines1–55 and both complete drafts before application.

- [A0017_crop_manifest.json](A0017_crop_manifest.json): eight actual native views, including the surrounding notice boundaries.
- [A0017_preparation.json](A0017_preparation.json): omission search and exact source scope.
- [A0017_applied_receipt.json](A0017_applied_receipt.json): five file plans, six exact ledger changes, preimage/postimage hashes and CRLF counts.

## Editorial-note provenance

The additional50 complete notation-bearing editorial-note files (25 per language) were read and their110 mathematical spans mapped in `../G030/EDITORIAL_NOTE_READINGS_vi_pages.json` and its readable companion. Fifty-four spans have exact collected-source counterparts;56 are separately attributed first-print/comparator quotations. Their physical emission position is retained separately from the page they quote.

## Rule for reuse

Compare the literal contour with its immediate native context and the matched second witness. Preserve a surviving contour when its identity remains undecided. When a second witness supplies the complete character, record the exact local substitution and its counterpart mapping. For an apparent short translation, map complete emitted entry or notice arguments before changing text; a source-file count alone does not establish a missing passage.


## Added trace doubt A0021

See `A0021_case.md` and `A0021_applied_receipt.json` for scan53 formula19: the displayed detached mark is preserved by an identity-expanding uncertainty wrapper in all three editions, with two exact finite evaluations recorded separately from its unresolved identity.
