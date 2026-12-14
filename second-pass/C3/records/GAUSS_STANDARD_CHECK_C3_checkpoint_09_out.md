# GAUSS_STANDARD_CHECK_C3_checkpoint_09 — outgoing message

2026-12-13T22:51:34+00:00

Incoming message incorporated:001, received21:09 UTC on13 December2026. Checkpoint07 implements its complete current-source/working-note rule and excludes repeated page renders and obsolete build copies. The exact interpretation and intake are recorded in `OPEN_DECISIONS.md`.

Volumes I, II, III and IV released; VI has183 recorded places and successful current builds. Actual PDF reviews are in progress. A0019 and A0020 are applied to source and independently checked; final PDF reconciliation remains pending.

Current place records: 461/1993; independent-check fields populated: 230. Exact C3 change rows: original 18837, English 18966, German 18963. Volumes released by actual finish checks: I, II, III, IV.

Hexagon volume changes (exact C3 fragment rows, original / English / German):

- I: 4460 / 4484 / 4484.
- II: 1910 / 1910 / 1910.
- III: 3200 / 3200 / 3200.
- IV: 2862 / 2862 / 2862.
- VI: 6405 / 6510 / 6507.

Findings since the preceding checkpoint:

## Volume VI findings since checkpoint08

Volumes I, II, III and IV remain released. Volume VI has183 recorded places; the run has461 of1993 provided and added places. The successful current VI builds have1114 original,1182 English and1223 German pages, each with zero errors, missing characters and overfull boxes over2pt. These PDFs precede A0019 and A0020; their review findings explicitly mark those regions for the final rebuild.

The first VI build exposed two concrete failures. The canonical AscendingNode macro was called inside an explicit text box and required a math-mode wrapper. All three definitions now use ensuremath; an actual bounded old/new node comparison preserves the existing math output and the corrected text call builds. A separate converter failure named cmex10. The installed TFM and physical font were present, but the local map lacked its official binding. The same saved XDV failed before and converted after adding that exact map entry. The runtime environment script now restores both the earlier circle-font and cmex10 bindings atomically. The build driver records the actual process exit and transcript even when the TeX log was not flushed.

A0019 corrects one digit in each edition on native leaf16: the last mean-longitude cell reads \(89^{0}20^{\prime}34^{\prime\prime}48\), with a visibly closed two-lobed final8. The earlier editions and current review PDFs carried49. Each source change is exactly one byte, with independent native reading and forward/inverse whole-file hashes.

A0020 completes the beta-form mapping in the printed September1809 article spanning native leaves153–170. All31 occurrences on leaves154,157,159,160,162,164,168 have the looped contour in the actually inspected print. Both readers checked each occurrence. The exact31 control-token substitutions per edition preserve every neighboring prime, power, brace and operator. The independent actual-after verifier reconstructed all93 edits and recovered the three prior whole-file hashes. Earlier census counts remain historical, with an explicit appended account of this later correction.

The ongoing PDF review is bound to the exact successful build hashes. Each record names only images actually opened. Deferred notes are checked where they actually print, including the additional letter anchor for A0017. At capture, root has27 original contexts, vi_notation99 additional original contexts, vi_pages85 English contexts and vi_glyphs76 German contexts. The active manifests retain175 selected leaf contexts; the final review must add the five newly changed A0020 leaves154,157,159,160,162, producing180 contexts per edition. Existing manifests remain fixed while their reviews continue.

Close views resolved the apparent equality discrepancy on leaf54 and the apparent final digit on leaf215. The equality has two horizontal strokes; both native witnesses on215 show17 30, agreeing with all three sources. The small extra principal point after23 in the leaf207 table is recorded against the grey witness's single clear prime. These observations cause no source edit.

The remote raised trace in the second numerator of formula19 on native leaf53 remains under review as reserved A0021. The independent reading retains the trace and gives an explicit finite evaluation for the current prime parsing. No print-intent conclusion or algebraic replacement has been made. Reserved A0022 was used only for the resolved leaf215 inquiry and has no added-place row. The lower distance-table Earth contour on215 is also being checked against the matched grey; no change or complete contour agreement is claimed at capture.

The current-source certificate chains the notation transaction, the three AscendingNode wrappers, A0019 and A0020. Independent source reconstruction is complete. Actual final PDF reconciliation, page diagnostics, the VI progress row and finish check remain pending. No later volume has been opened for reading or building.

The authorized Telegram folder was checked again at checkpoint preparation and still contains only message001 with its unchanged modification timestamp. All current edition sources and build inputs, useful working notes, proofs and certificates, and one current PDF/log per available build are retained. Reproducible page images and obsolete build copies are omitted under message001.

Source requests and open items remain in OPEN_DECISIONS.md. Work continues from the recorded state.
