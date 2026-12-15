# Readers and evidence · 13 December 2026

The four session readers are root, determinant, transit and printing. Root handled restoration, the symmetry family, original readings and integration. Determinant investigated the binary-form terminology and checked Table II. Transit worked on astronomical terms and Table I. Printing studied publication vocabulary and decimal periods. For each credited page PAGE_RECORD.tsv identifies the reader and a different checker. The earlier project designation GPT-6 Astra, ChatGPT Pro mode is retained where used as a role label. The current system identifies the model as GPT-6. A separate effort setting was not exposed.

Each reader compared the LaTeX and the scan in native-size bands, using larger details when necessary. A second copy was consulted when a sign, spelling or point was doubtful. The editor applied only local edits with a check on the preceding text. Full reading, correction and mathematical verification are separate claims. The reading roster is explicit. The code never computes it from file coverage.

The first proof exposed the need to set each prime in a separate column. The comparison of page markers exposed the ownership stamp omitted on the two translated versos. The contents proof required bottom alignment of wrapped titles. Local breaks in the German draft retain the wording and the grouping of the formula. These tests were run in the current volume as integration checks while the original reading remains open.

Reproducibility scripts in analysis/c2_root/ assume the supplied tree in the working directory, the source archives available under inp/ and the C2 evidence folders in out/analysis/. Work only on a copy. The historical verification script reads the original packages. The assembly scripts rebuild the recorded selections and would replace subsequent edits. sourceproof.sh and translateproof.sh assemble separate proof trees. record_builds.py checks the final logs against those trees. No script supplies missing readings.

---

## Earlier record through 10 December 2026

The following text is retained for provenance. Present-tense status statements below refer to the earlier run.

# Editorial workflow and evidence requirements

## Workers

| Worker id | Agent | Responsibility |
|---|---|---|
| root | GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK, worker root | Input verification, source access, ledgers, tool assurance, integration, and volume release gates. |
| glossary | GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK, worker glossary | Edition-wide technical terminology, explicit source-to-target evidence, corpus coverage. |
| notation | GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK, worker notation | Edition-wide sign encodings, macro contracts, source-shape checks, style specification. |
| choices | GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK, worker choices | Edition-wide recurring translation choices and verified passage examples. |

An agent's automated extraction is not an independent visual reading. No worker identity is assigned to a page merely because that worker ran a script that parsed the page. A different worker must inspect each correction against its cited evidence before the correction-checker field is completed.

## Input and edition isolation

The three supplied archives are extracted into one package. The manifest is read first; each of its 12,071 entries is checked for its exact size and SHA-256. The original package is kept immutable. Edition changes are made in a working copy and delivered only as changed or new files under `out/repo/`, with exact before/after records and a changed-file inventory. An unchanged input file, source scan, source book, or extraction of an external source is not packaged in a checkpoint.

The common standard is assembled before editorial changes. Census scripts may read all fourteen volumes for that purpose. After that gate the volume order is I, II, III, IV, VI, VIII, IX, VII, V, X.1, XI.1, X.2, XI.2, XII. No later-volume editorial reading, installation, or build begins before the current volume is released.

## Census evidence

Canonical reading order is obtained from the selected main document(s) and resolved inputs. Preambles, notices, archived candidates, and detached files are distinguished from printed document bodies. A printed note defined in the preamble is traced to its call site. Literal occurrences, page co-occurrences, sentence-aligned translation evidence, and visual identification of a printed sign have separate evidential status. Lexical counts are never represented as verified translations or as counts of a particular printed glyph. Every standard rule identifies its evidence and its applicability.

## Original-page reading

1. Resolve the volume's listed doubts and every uncertain-reading macro against the correct scan. Retain the print's actual errors and record them as source slips. Use the grey witness where the first witness loses strokes; distinguish impression variants from damage.
2. Read numerical tables and formula-heavy pages first, then the remaining pages in volume order. Inspect full-resolution bands and smaller close-ups. The reader accounts for headings, running heads, every printed line, notes, signature marks, formulas, and every table cell.
3. Keep formulas in the existing TeX notation and delimiters. Use the supplied renderer where sign shape or layout needs comparison. Any computation checks only the particular numerical relationship it establishes; it does not certify unseen cells.
4. Record each difference as exact before/after LaTeX with its own scan evidence. The second worker views the corrected location and the same scan independently. Only then complete that correction's checker field.
5. Enter the actual visual printed-line count in `PAGE_RECORD.tsv`. Image projections, text line counts, and OCR counts are aids, not substitutes for that count. A page may be recorded as read only after the whole page is checked.

## Translation reading

Read each existing translated page sentence by sentence beside the corrected original, including headings, clauses, names, figures, notes, and mathematics. Preserve passages that already render the source. Make only reading propagation, translation repair, or a specifically identified standard change. Keep exact before/after text and a second worker's check of each correction. Pages in `records/UNTRANSLATED.tsv` remain untranslated.

Run the supplied `check_parts.py` and additionally compare mathematical regions in their original order with `out/scripts/math_literal_audit.py`. The supplementary audit does not discard command arguments. It deliberately flags legitimate translated words inside mathematics so that an editor can justify them; it is not a TeX interpreter or a semantic proof of equivalence.

## Build and release

Build the volume's original and existing translation editions with the recorded engines. Inspect errors, missing characters, and all overfull boxes above 2 pt. View every output page with a box above 10 pt and consecutive runs from every part. Do not repair content with a page image or scale a whole book to conceal a layout error. Record actual build evidence before adding a build row.

Run the supplied page check before each checkpoint and retain its exact output and report. Run the supplied finish check at volume release and final release. Its `complete` result is necessary, but it does not itself prove that workers actually read the scans. Release also requires the underlying review evidence. No closed status or finished-volume row is generated from a file's presence alone.

## Changes to this workflow in this run

- 2026-12-09: Distinguish reachable preamble-defined printed notes from detached files. The Volume III note macros made a body-only extraction incomplete. Preserve definition/call-site provenance and avoid counting definitions as additional printed occurrences.
- 2026-12-09: Add ordered literal mathematics screening. Executable cases TC001–TC010 show that the supplied checker erases entire formatting arguments, ignores some math macros, and compares a multiset of formulas. Retain that required tool, but do not use its pass result as proof of character-for-character preservation.
- 2026-12-09: Review uncertain-reading macro signatures before any migration. Existing volumes disagree about which argument is printed. A global macro replacement would change text.

## Checkpoints and telegrams

Checkpoints are cumulative ZIPs of the current output tree and documentation, at 45-minute work intervals. They exclude attached sources and earlier ZIPs. Before each checkpoint, run the page check, read any newly numbered message in the specified Drive telegram folder, write the outgoing telegram with the check's two lines first, and save the complete ZIP. A checkpoint records ongoing work; it does not release a volume or end the editorial process.

## Command-boundary normalization revision

Search normalization and physical projection now share one bounded delimiter predicate. A candidate must preserve the reported word, ordinary letter continuations, letter-producing ligatures, active-control backslash parity, existing newline/brace delimiters and native span mapping. A separate worker reviews these concrete risks before adoption. Compare all normalized witness units and frozen pattern counts, then regenerate actual mapped occurrences; do not carry normalized-coordinate IDs into new text without checking their physical identity.

Preserve the historical parser/count tables and the complete prior checkpoint. Account separately for new lexical matches, changed source-bearing metadata, shifted normalized-coordinate IDs, and actual physical-locator corrections. Exact locator computability does not prove semantic identity. Manual selected physical spans remain fixed and their retention is checked after each merge. These checks confer no source-scan or translation-page credit.


## C3 continuation: marked places, 13 December 2026

Only the active volume is read and edited. The root worker obtains the scans, independently reads changed or notation-deciding places, builds the three editions, and maintains checkpoints and the release check. Worker i_flags_early reads Volume I translation flags on scans 37 through 286; worker i_flags_late reads those on scans 381 through 477. Worker i_notation reads the 30 Volume I notation places and their occurrence contexts, applying changes after the translation readers finish. The restoration worker verified attached archive members without reading edition text. There are no listed Astra note files for Volume I.

Each reading uses native-resolution crops of the source and its surrounding line; the grey witness resolves losses in the principal scan. A record is written only after that reading. A second worker separately views the source for every outcome requiring one. Exact edits are recorded in the existing changes tables; the earlier rows gain only their empty C3 place column. Shared tables use locked appends to avoid overwriting concurrent records. The supplied checker is a structural gate and does not confer visual credit. PAGE_RECORD.tsv is preserved because targeted place checks do not constitute a whole-page reading. No later-volume task runs while Volume I remains open.

## Volume II active workers

After the successful VolumeI gate, ii_figures (i_flags_early) reads the two complete edition note files and the eight mathematical figures they qualify. ii_pages (i_flags_late) reads the portrait, cited-title language flags, empty-page flag and the equivalence-sign metadata place. ii_notation (restore_inputs) reads and maps the remaining27 notation items section by section. Root obtains and verifies both scan bundles, independently reads changed or disputed decisions, and performs the current-volume builds and release check. Shared prime and bracing mappings reuse the inspected active TeX expansion only where the actual token structure agrees; nested forms receive their explicit atom mapping. The31-source-leaf VolumeI render scope and any unmarked global recoding are separately recorded, with no whole-page reading credit.

### Build-event vocabulary and generic review locator

The active-volume build script now records compiler results under `computation or formal certificate`, using the prompt's check-event vocabulary. Earlier events labelled `build` remain in the append-only log; they describe the same concrete command results and are not deleted or retroactively rewritten. The rendered-source-leaf helper now accepts the current volume explicitly and follows the build script's dot-free directory names. It reads no other volume.

### Event classifications and current review retention

EVENT_TYPE_CORRECTIONS.tsv maps77 earlier C3 event labels to the requested type vocabulary by exact original-row hash; appended classification events add no reading or computation credit. The source log remains unmodified. The event writer now rejects other labels. Superseded II PDFs and images from the pre353-beta review are assigned to checkpoint03; current receipts carry unchanged images by exact byte equality and the one changed band per edition by actual reopened comparison.

## Volume III active workers

After the actual Volume II release gate, iii_figures (i_flags_early) handles D0056–D0061 and the complete two edition note files; iii_pages (i_flags_late) handles the five page flags and then independent native notation readings; iii_notation (restore_inputs) inventories and reads the45 notation items, preserving the provenance of preamble-defined notes and their call sites. Root independently checks changed readings and confirms the C2-III-11 source claim on native52–53, then builds and releases the active volume. No later volume is opened.

## Volume IV active workers

After the actual Volume III release, iv_notation (restore_inputs) inventories the active IV input graph and reads the prime forms; root independently reads those source contexts. Raised-sign candidates are divided at the treatise boundary after source262: root reads52 early source leaves with494 positions, and iv_figures (i_flags_early) reads98 late leaves with590 positions. iv_notation independently rereads the early set, while iv_pages (i_flags_late) independently rereads the late set after handling the six page flags. The six page flags are individually resolved against their native contexts; any text repair is independently reread. No ASTRA-listed note files belong to IV. The actual original READ_ME and RIGHTS_AND_CREDITS files were read; no standalone translation-note files were found. G028 records notation, G029 the page flags. Only iv_notation writes notation changes; pageflag edits coordinate exact scopes before overlapping writes. No later volume is opened.

## Volume VI active after IV release

Volume IV was released by its actual gate before any VI edition reading. The retained agent roles now are vi_notation (restore_inputs), owning prime and raised-sign source transformations in G030; vi_glyphs (i_flags_early), owning literal glyphs and font switches in G031; vi_pages (i_flags_late), owning the assigned note files and page flags in G032. Root retrieves witnesses and shares primary/secondary native readings. Source owners coordinate disjoint transformations and shared common.tex. Later volumes remain unopened.

## C4 continuation, 14 December 2026

C4 workers are root (source access, original final review, integration and volume release), restore (input restoration, VI note and counterpart accounting, matched witness retrieval), vi_english (remaining VI English final regions) and vi_german (remaining VI German final regions). Their identity in new check events is GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker followed by the worker id. C3 completed readings and builds remain inherited; only its pending final regions and concrete new discrepancies are handled. Earlier images carry through C3’s recorded exact image and geometry correspondence. Actual image opening, source changes and whole-page readings remain distinct.

## C4 Hexagon I.1 roles

After VI's release, restore builds the I.1 source conversion from the effective edition overlay; vi_english compares words of the same selected source content and the resulting PDF; vi_german prepares its About pages, references and metadata; root checks the required rendered pages, the final part gate and checkpoint. These are preparation and presentation checks of the already released Volume I text, not additional whole-page scan readings. I.1 is completed before another part is built.

## C4 Hexagon I.2–I.7 roles

After the saved I.1 test deposit, restore owns the six remaining Volume I source conversions and builds; vi_english independently checks their source selections, text comparisons and complete Volume I coverage; vi_german owns metadata and actual rendered checks of I.3/I.5/I.7; root owns actual rendered checks of I.2/I.4/I.6, navigation checks, integration and release gates. Exceptional mathematical extraction differences are assigned to the worker already viewing the relevant part. The page-render records distinguish actual page views from exact carried image identities. These are preparation checks of released text; no new native-scan or whole-page reading credit is claimed. No work on Volume II starts before all seven Volume I parts and coverage pass.


### C4 Volume II Hexagon work — opened 2026-12-14T06:31:50.449072+00:00

Volume I’s seven parts and coverage are released. For Volume II, restore owns current-source selection/conversion, builds and structural checks; vi_english independently checks source selection, words and complete-volume coverage; vi_german prepares part-specific About/References and metadata and reviews assigned rendered pages; root coordinates the same-volume work, reviews the remaining rendered pages, records the final PARTS rows, runs the required gates and checkpoints. Only Volume II is active; no III or later work begins until II is released. These are presentation and preservation checks of the already released edition, with no new scan-reading credit.

At 2026-12-14T06:48:48.938748+00:00, after all nine II builds and structural checks completed, restore took the actual rendered reviews of II.7 and II.9. Root retains II.1, II.3 and II.5 and the bounded whole-volume-to-reference word reconciliation; vi_german retains the four even parts. This uses the now-free builder alongside the readers, while vi_english independently checks every source selection, every part’s word residuals and final coverage. No additional review layer or source-reading credit is created.

## C4 Volume III Hexagon phase — 2026-12-14T07:21:22.587051+00:00

Volume II was released after all nine individual gates and its complete coverage check. Restore now owns III's eleven source-preserving part conversions/builds and structural evidence; vi_english owns independent source cuts, word comparisons and whole-volume coverage; vi_german owns part-specific About/References/metadata and assigned rendered reviews; root owns the other actual reviews, integration and gates. Only III may advance; IV and VI wait for its release. The same source-reference counter reconciliation distinguishes exact printed-TeX equality from raw PDF extraction differences. Four newly encountered II slips were settled by independent actual native views and retained as printed.


## C4 VIII note inventory and source-reading division

After VI release on14December2026 at09:50:30UTC, root assigned the46 listed VIII notes by their listed indices: English0–11, German12–23, restore24–35, root36–45. Every note was read in full. Root allocates the next free A IDs once, sharing IDs for repeated mentions. Only required note/place/event records are retained; temporary locator lists stay outside out. Explicitly singled-out authorial and editorial qualifications are included consistently with the inherited place list; generic comparison boilerplate is not a new reading. The native mathematical places are checked before other places; every required second reading is an actual separate-worker scan reading. No new whole-page credit follows from these targeted reads.

### C4 required outcome labels, 2026-12-14

The place writer now validates the prompt’s nine literal outcomes before appending. Eight existing VIII labels omitted “it” from “right as it stands”; only those labels were corrected, with the original readings and evidence retained. This prevents a format error from being counted as a valid settled place.

### VIII nonmathematical page sequence, 2026-12-14

After all mathematical place decisions and required second readings were recorded, primary native reading moved to the remaining places in ascending page order. A worker hands off the next native page when its current bounded reading and decision are finished. Counterpart inspection, required independent checks and record writing for already read pages may finish in parallel; the next phase waits for all required rows. This uses the workers without turning case prose into a reason to postpone the next page. Root retains the volume-release and checkpoint duties.


### C4 VIII notation phase3

All149 prior VIII places are recorded before this phase;18 notation census items remain. Primary reading groups are A: root, parts01–05; B: vi_german, parts06–08; C: restore, part09; D: vi_english, parts10–11. Each group uses actual article/letter scopes. All321 zero-coded positions are decided individually; triple/quadruple runs and special prime placements receive individual attention, and other prime forms have actual scope witnesses. Second-reading rotation is A→vi_german, B→restore, C→vi_english, D→root. Root applies verified transformations to all three texts and integrates required records after the readings. No whole-page credit is inferred from notation crops.


VIII notation allocation refinement: restore supplements A prime primary reading (apart from root’s eight individually read single primes on73), while keeping B independent reading. Root retains all59 A zero decisions and D independent reading. German remains A independent reader. Source application remains with root after actual primary/independent evidence.


### C4 VIII notation integration allocation

After completing primary D and independent C, vi_english prepared the VIII-specific finite TeX node/dimension proof and is preparing the exact all-three notation application proposal, without applying source changes. Root completed independent D and owns final source integration and ledgers. vi_german completes independent A; restore completes primary A primes and independent B. Two residual raised-sign shape doubts, A0147 and A0148, remain excluded from certain zero/ring classifications and will be represented explicitly at integration.


### C4 VIII final notation record allocation

All required primary and independent native readings are complete. vi_english applies the exact integrated source changes in place and writes their required change ledgers, after the program checks its current source bindings and counterpart contexts. This needs no additional admission or approval round. vi_german writes the required notation application and eighteen place records, with the source-unit reader pairs stated explicitly. Root writes the separate A0145/A0147/A0148 settlement rows and handles the scheduled checkpoint. Restore prepares the VIII component builder; actual builds wait for completed notation records.


## C4 Volume VIII Hexagon stage

After the supplied VIII place check passed175/175 and all210-leaf-per-edition changed-context reviews were complete, work moved to the current-source Hexagon form. The two oversized planned cuts are split at complete works beginning native207 and262; the required1832 and1825 boundaries remain native227 and415. The nine final native intervals are2-71,72-137,138-206,207-226,227-261,262-293,294-369,370-414 and415-467.

The restore worker owns the converter, source selection, build and actual rendered review of parts8 and9. The vi_english worker owns all metadata/About/References and actual rendered review of parts1 and2. The vi_german worker owns independent source intervals, source-reference word comparisons and whole-volume coverage, then actual rendered review of parts4 and6. Root owns the installed Cyrillic runtime, final navigation/font/asset checks and actual rendered review of parts3,5 and7, which contain the Cyrillic passages. Each reader writes its own concrete RENDERED.tsv observations. Render preparation and extraction checks grant no visual credit. Changed title/count material is freshly opened after renumbering; an earlier actually viewed body region is carried only when exact rendered identity and geometry support it. This division keeps the required checks parallel within the active volume.
