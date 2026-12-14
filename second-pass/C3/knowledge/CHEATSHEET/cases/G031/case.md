# G031 — Volume VI printed glyphs and free font bindings

## Scope and actual readings

This case settles the 93 provided literal-glyph notation places in Volume VI. The original source graph contains 859 emitting glyph sites, with the same counterpart count in each translation. The exact 31 letters in the Greek quotation on515 remain textual Greek, with their accents and apostrophe preserved. The other 828 sites carry the beta or astronomical forms listed in the exact inventory.

The native decision is section by section: 47 original physical section files, with 63 selected source leaves. Two further table leaves233–234 were opened to verify their printed column order and glyph contours while constructing the exact counterpart permutation. `actual_native_views.json` records 111 actual native image openings, including explicit failed locator crops that receive no target-glyph credit. The selected native witnesses establish the section form. Only the sixteen beta positions on109 and thirteen reflected-Ceres positions on338 are described as complete bounded occurrence readings. No whole page receives reading credit.

## Bounded corrections

On109 every one of the sixteen specified beta signs has a descending left stem and two right bowls. The four complete native bands were read by vi_glyphs and independently by root. The prior `ObservedBeta` calls at exactly these sites become \(\beta\).

On338 thirteen Ceres signs have an upper curve opening right and a crossed stem on the right. Both full native halves were read by vi_glyphs and root. The normal167/230 form opens left and has its crossed stem at left. The reflected font outline is defined by the exact map \((x,y)\mapsto(w-x,y)\) in a box of width\(w\). Applying it twice gives\((x,y)\); width, height and depth are unchanged. The actual compiled specimen was opened by both readers before application.

## Fonts and canonical source map

The astronomical font is DejaVu Sans, whose thirteen actual rendered forms were compared with native forms. The latitude font is GNU FreeSerif. Its variant beta has an upper curl and closed lower loop; the actual rendered ordinary and variant forms were viewed separately. The existing mathematical \(\beta\) binding is preserved and was also rendered and compared. The 43 inherited `ApproxBeta` sites and the sixteen ordinary109 sites use canonical \(\beta\); 132 remaining `ObservedBeta` sites use \(\varbeta\). The 51 earlier direct \(\beta\) atoms remain outside every changed source span.

The exact astronomical controls are \(\AscendingNode\), \(\DescendingNode\), \(\Opposition\), \(\MoonLeft\), \(\Mercury\), \(\Earth\), \(\Jupiter\), \(\Taurus\), \(\Virgo\), \(\Aquarius\), \(\Ceres\), \(\Pallas\), \(\Juno\), plus the scoped \(\CeresReversed\). New standard rowsN319–N322 record Taurus, Virgo, Aquarius and the reflected Ceres form. Unicode names are locators; the native contours and actual font specimens supply the form evidence.

Each edition receives 554 body token/wrapper changes. Existing canonical node calls remain in place and receive the shared glyph/font binding. Across all three editions the transaction has 1768 physical source fragments in 153 files: 1662 body fragments, 99 scoped aliases/definitions, 4 font switches and 3 shared support blocks. Those blocks also define `SourceUncertain` with the exact displayed-first-argument contract needed by the already completed G032 qualified marks.

The counterpart mapping contains 1718 original-to-target site pairs. On233–234 the original stores table cells by row, and the targets store the two columns in separate minipages. The explicit 216-entry pair receipt maps each glyph to its exact cell and atom index. Its projection deletes only whitespace and explicit horizontal-glue commands, preserving every numeral, operator, prime, superscript and glyph atom; raw strings are retained. The source layout itself is not altered by this glyph transaction.

## Evidence and bounds

- `initial_glyph_inventory.json`: original/target physical definitions and emitting sites before the bounded glyph pass.
- `section_native_plan.json`, `actual_native_views.json`: selected sections and actual image/hash findings.
- `reported_root_second_readings.json`: only the native and rendered images root actually reported opening.
- `font_glyph_census.json`, `font_specimen/specimen.png`, `font_specimen/canonical.png`: font-file identity and actual rendered glyphs.
- `glyph_applied_receipt.json`: every exact old/new source fragment, live output hash, inverse, and counterpart pair.
- `tables233_234_counterpart_map.json`: explicit table-cell permutation.

The free font archive is GNU's `https://ftp.gnu.org/gnu/freefont/freefont-ttf-20120503.zip` (SHA-256 `7c85baf1bf82a1a1845d1322112bc6ca982221b484e3b3925022e25b5cae89af`). The used FreeSerif.ttf has SHA-256 `658563c732eafdc851de2b3f38b27d0afcde5674b2f93440971b9693438c6494`. The full source archive remains outside the deliverable crops. Actual font rendering is part of this case; the final volume build and marked-region PDF comparisons remain the release step.


## A0019: native leaf16 terminal digit

The final mean-longitude cell on native leaf16 reads \(89^{0}\,20^{\prime}\,34^{\prime\prime}48\). The last digit has two enclosed lobes. The pre-repair German PDF shows \(49\) in that cell, and all three source counterparts contain the same terminal \(49\). Change only its final digit to \(8\). vi_glyphs and root independently opened the native crop and German PDF band.

Exact transaction: `A0019_applied_receipt.json`; final rendered comparison remains pending the coordinated rebuild.


## A0020: complete article beta occurrence map

All31 beta positions in the printed Summarische article on native leaves154,157,159,160,162,164,168 have the upper curl and closed lower bowl. Root and vi_glyphs read every listed occurrence independently. Each corresponding source token now maps from \(\beta\) to the existing canonical \(\varbeta\). The same 31-position map is applied in the original, English and German; all adjacent prime and power atoms are retained, including \(\varbeta^{\prime2}\) under the radical on164. Exact native views, offsets and whole-file inverse/replay appear in G031/A0020_applied_receipt.json.

This explicit later step updates the pre-A0020 claim that all51 inherited beta tokens were retained. All31 positions in this article were actually reread by two workers and now follow their native curled forms. The prior receipt remains an exact certificate of its historical input/output state.


## A0022: native leaf228 Ceres reflection

In the closing paragraph on native leaf228, the Ceres outline has its C-shaped upper curve opening right and its crossed vertical stem at the right. The reviewed German PDF has the opening and stem at the left. vi_glyphs and root independently opened both images. At the one corresponding site per edition, apply the existing \CeresReversed glyph, whose box map is \(R(x,y)=(w-x,y)\). Its second application is \(R(R(x,y))=(w-(w-x),y)=(x,y)\); the box width and vertical extent are preserved. No other glyph in the paragraph is changed.

The exact source transaction and appended count reconciliation are in `A0022_applied_receipt.json` and `A0022_current_counts.json`.
