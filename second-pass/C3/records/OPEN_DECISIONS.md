# Open editorial questions · Volume I

1. Keep the principal copy visible when another impression corrects a mathematical error. In Table II a supplied minus is the selected reading. Both the digit on its own and the evidence for the minus remain available. On scan 152 the other impression omits the radical that makes the bound false. The origin of that mark in the principal witness remains uncertain.
2. Preserve the mark above the e of nexu as qualified. Retain the stop before 301 alongside the other copy's comma. Do not infer authorial spelling or punctuation from either discrepancy alone.
3. The ownership mark is part of this copy. The local translations identify the university by its historical name and preserve the five-line abbreviation. Distinguish a copy mark from Gauss's text.
4. The counterexample in the third-volume material was encountered in the terminology study. It has been checked algebraically against the supplied transcription. Its printed witness must still be checked during the ordered reading of that volume.
5. Review all outstanding formula differences individually, especially the unbarred roots and variants of beta. Inspect the German line divisions on a full installation. Preserve the separate tested navigation proposals pending their integration.
6. The current instruction suppresses in-session checkpoints. This delivery contains actual edition work and evidence. It carries neither a checkpoint number nor a final-edition designation.

---

## Earlier record through 10 December 2026

The following text is retained for provenance. Present-tense status statements below refer to the earlier run.

# Decisions and unresolved work

## OD001 — Scope and sequencing

The attached prompt is the operative task. The first work is the common standard; the first editorial volume will be I. The original, English, and German form one volume-level release. No later-volume editorial work is authorized to run alongside it by the task's sequencing rule. All-volume census and required global page checks are the explicitly required preliminary operations.

## OD002 — Input availability and scans

All three attachments arrived. Every one of the 12,071 manifest entries passes its size and SHA-256 checks; no input replacement was necessary. The source archives supplied locally are `GAUSS_STANDARD_CHECK.zip`, `GAUSS_STANDARD_CHECK_D_XI2.zip`, and `GAUSS_STANDARD_CHECK_D_XII.zip`.

Volume I's first-witness scan archive was fetched from the specified Drive `GAUSS_FINISH_ALL/check_scans/` folder (file id `1Hj5WafaC_3H_iCfqIpQMWdCc9QFlpG7x`), 51,661,548 bytes, SHA-256 `8da178b5e0df8c096e62297c7cec41202819a2736965f28449026eb95d9f4650`. It contains 482 page images, scan pages 2–483, with the GDZ cover omitted as documented by the package.

The Volume I grey witness was obtained in four provided parts from the same folder's `split/` subfolder. Each part's size and hash, the joined file's 715,184,360 bytes, and its SHA-256 `f0411f068a8a79b35e8d7df3d08f54c50ab1124a052b12fd91f2d9415c3b67bf` match that folder's split manifest. Extraction yields 468 files, including its page correspondence table. The different photographed leaf numbering is not treated as the first witness's scan-page numbering.

## OD003 — Unread pages in an interim ledger

The requested `original` status vocabulary contains only completed states; it has no truthful state for a page not yet read in this run. The interim `PAGE_RECORD.tsv` therefore includes all 7,964 keys but leaves completion-only fields empty until the work they assert has actually happened. These cells are unfilled evidence, not a new permitted final status. The finish checker must reject them. An inherited `blank` classification is carried as metadata without declaring a new visual check. The thirteen GDZ cover sheets are excluded by the supplied volume metadata and have the prompt's cover/no-text treatment.

Transcriber names are provenance carried from the supplied prompt and records, not newly verified model logs. A prior transcription or a check on 8–9 December never becomes a new scan reading by this run. `CHECKED_9DEC.tsv` contains 501 rows representing 473 distinct pages; the distinct count in the prompt is correct.

## OD004 — What the formula tool proves

The statement that `check_parts.py` compares every formula character for character is refuted by TC001–TC010 in `analysis/TOOL_CHECK_CERTIFICATES.tsv`. Its normalization erases all content of several formatting commands and uses a multiset that loses formula order; `\ensuremath` is outside its recognized mathematics. A passing result is structural screening, not literal equivalence. The required checker remains unchanged. A supplementary audit retains arguments and order, reports every lexical difference, and requires editorial review of permissible prose translation. It also explicitly reports its own unsupported macro-expansion/conditional semantics.

## OD005 — Census candidates and final decisions

The common standard must distinguish a counted source string, a candidate rendering in an aligned scope, a manually checked translation, and a visually identified printed sign. The same LaTeX superscript can be an ordinal mark, a degree, or an exponent. Counts do not settle the print. Canonical rules may be chosen at standard-building stage, but occurrence-level application waits for the relevant volume's scan reading. No automated global replacement is justified by raw census counts.

## OD006 — Uncertain-reading macro migration

Existing `\SourceUncertain` definitions have incompatible argument contracts. The new shared contract and the mapping of every old signature must be specified in `standards/STYLE.md` before applying it. Preserve the argument actually displayed in each source until a scan reading justifies a content correction.

## OD007 — Telegram intake

The folder `PRO_SOURCES/TELEGRAMS/GAUSS_STANDARD_CHECK/` was resolved through Drive metadata and listed at the start. Its id is `1GFoRiKnkSonxbGLFSKpufopFfyT51p0v`; its parent is the verified `TELEGRAMS` folder. It was empty. No numbered message has been received or acted on at that intake. Check again at each checkpoint and before any final release.

## OD008 — Recovering space during the census (2026-12-09)

Two census writes reported `OSError: [Errno 28] No space left on device`. No edition files were changed. The interrupted census tables are regenerated with atomic replacement and checked before use. The original Volume I and grey-witness archives were downloaded, hash-verified, and extracted; their download containers and grey split parts duplicate retained images and can be fetched again from the recorded Drive identifiers. These reproducible containers are removed to free approximately 1.48 GB. The primary archive SHA-256 is `8da178b5e0df8c096e62297c7cec41202819a2736965f28449026eb95d9f4650`; the assembled grey archive SHA-256 is `f0411f068a8a79b35e8d7df3d08f54c50ab1124a052b12fd91f2d9415c3b67bf`. Source images and the split-manifest receipt remain in scratch. Compressed occurrence records retain individual locations without consuming space for repetitive uncompressed columns. This changes storage only, not the coverage required.

## OD009 — The edition inventory controls the page checker

The first generated inventory listed only the 32 physically existing edition trees. An executed page check then reported 231 findings because its scope omitted the four unassembled X.1/XI.1 translation folders. No defect had been repaired. Preserve the 36 required edition entries, distinguish 32 existing trees from four required but unassembled targets, and leave the latter main-file/build fields empty until actually assembled. The corrected inventory restores the required checker scope. The diagnostic run with incomplete inventory is retained under `analysis/*inventory_scope_error*` and `PAGE_SCREEN_INCOMPLETE_INVENTORY.tsv`. No source file or supplied checker was changed.

## OD010 — Corollary preference needs the missing alternative

During the next contextual cohort review, worker choices found Folgerung/Folgerungen in I, II and V. The initial proposed G0032 rationale considered Korollar and Zusatz and therefore does not establish a complete majority. Retain the proposal status, include the additional alternative in the occurrence-level review, and do not apply a replacement rule until the same-sense volume counts are verified. No edition text was changed.

## OD011 — A targeted definition check during standard construction

The IV Articles 4–9 terminology review exposed a contradiction between a symbolic probability and its decimal. The common-standard phase reads all volumes without changing them, so a limited scan check was made to decide whether the terminology study was relying on a transcription error or a printed slip. The Drive primary archive is file `1-7seYO3V39LuB7ShPpmKKI3PFAaxkN6W`, 59,454,609 bytes, observed SHA-256 `21058456f765502c250b7f1c5e526a4b390177b2fce6e8da73bbbb30c0cf8590`. Only `IV/IV_s0014.png` was extracted for inspection; its SHA-256 is `ad77200fd97cc47a8556c4bfaa982ff5673435ef50e0fb879e72a5d934307b4e`. Size and selected-member CRC were checked; no externally supplied archive hash was available for comparison. G008 records two full-resolution crops and independent readings. The primary print itself has the erroneous fraction, which the transcription must retain. One source-slip record was added; no edition file, full-page record, build or volume-step completion changed. The full Volume IV pass remains after the earlier volumes.

## OD012 — Choosing a common label when no rendering has an absolute majority

The completed finite corollar-family review supersedes OD010's incomplete rationale. Across six volumes with an available German counterpart, Folgerung appears in three, Korollar in two, and Zusatz in one. Three of six is a plurality, not an absolute majority. Options were to retain the initial Korollar preference, select the largest observed volume group, or defer a common choice despite both modern labels being established. The edition adopts Folgerung for the deductive corollarium sense on the largest verified volume group, with the exact distribution retained and no claim of strict majority. The independently checked primary references confirm the accepted meanings of both Folgerung and Korollar; they do not prove a universal frequency preference. Historical titles and distinct supplementary-text functions retain their own rule boundaries. G0032 and its decision history record the refinement; no edition occurrence has yet been changed.

## OD013 — Finite cohorts are evidence, not the whole semantic census

The new expression-level studies add verified rendering evidence to CONSISTENCY.tsv. Their counting units remain separate from lexical discovery hits, earlier illustrative examples, sense controls, missing counterparts, and repeated versions of a historical statement. G0001's two cohorts have disjoint physical target spans, while SGG001 is expressly the same occurrence already recorded earlier. A missing target contributes no verified rendering. The forty cifra tokens are source-token comparisons; where two tokens share a longer target clause, that clause is not described as two distinct target passages. These controls allow a useful finite review to be completed without treating its bounded search pattern as an exhaustive semantic census. The common-standard gate remains open until the required broader census and decisions are complete.

## OD014 — Telegram 001: compatible additions and a conflicting phase description

Telegram 001 is a source-method message read from the authorized folder at 21:33 UTC. Its terminology canons, reader feedback and SGA glossary example are received with provenance in TELEGRAM_INTAKE.tsv. Incorporate occurrence-level GLOSSARY_ATTESTATIONS.tsv and GLOSSARY_INCONSISTENCIES.md, stronger reference traces, and the stated navigation requirements within the ordered volume pass. New explanations may use the writing guidance; historical source content is not expanded by it.

The message's last paragraph describes a later phase translating currently untranslated material. That conflicts with the operative prompt's explicit untranslated-page restriction, and the prompt also says telegrams cannot change its rules. Options were to import the entire other programme, ask for clarification, or apply the compatible guidance while preserving this task's explicit scope. Choose the last: retain the untranslated sets, continue without waiting, and record a truthful QA_ACCOUNT.md of the work actually completed. The SGA example is a method witness, not a replacement for Gauss-specific spelling, notation or preservation rules. No edition has been edited under this message.

## OD015 — preserve and replace the defective lexical count stratum

GNF001 was independently reproduced by glossary, notation and root. The single-character escape test in the historical math regular expression pairs dollars incorrectly after an even backslash run; it hides a prose Einheit at VI scan332. Checkpoint03 preserves that parser and its count tables so their earlier claims remain reproducible. The next normalization revision will fix delimiter parity in both the prose projection and its physical-offset projection, test the minimal and actual-file counterexamples, regenerate the full census, and retain explicit before/after counts. The eight running-header scope exceptions and the singular body pattern will be corrected with separately identified deltas. Existing manual physical alignments remain evidence; their old projected coordinates must not be relabeled as revised coordinates. No edition text is changed by this computational correction.

The glossary worker also identified two Hofrath tokens in IX hannover_foldout.tex, a nested input of hannover_428_437.tex, absent from the direct-input-only IX mapping. Root confirmed the nested input directive and mapper scope. Recursive IX text inclusion is therefore part of the pending coverage correction, with historical count preservation and a separate delta. The new133-office-head physical census is still work in progress and is not a completed target review.

## OD016 — reclaim retrievable alternate scans for census processing

The attestation rebuild required more headroom than the remaining scratch storage. Root retained all482 principal VolumeI scan images, the grayscale leaf map, and the three explicitly retained grayscale leaves including the consulted printedpage12 witness. The other alternate grayscale images were removed from scratch after their names, sizes and SHA-256 values were recorded in scratch_grey_retrieval_ledger.tsv. The verified original archive hash and retrieval provenance remain recorded under OD008 and the new summary. Those alternate leaves can be retrieved again from the authorized source when needed. No edition input or earlier checkpoint ZIP was deleted; no full-resolution principal scan was replaced by a lower-resolution copy.

## OD017 — checkpoint04 normalization and finite-cohort completion

This update supersedes the pending status in OD015; the historical descriptions remain as dated history. The revised scanner and generic-control matcher are shared by prose and exact-locator projection. The former parser and checkpoint03 counts remain frozen; stage comparisons isolate math exclusion, IX nested input, header/footer body scope, generic-control parity and the singular-body dictionary repair. An intermediate IX draft wrongly treated seven historical bodies as apparatus because of leading comments; that draft was rejected, preserved and replaced by the comment-stripped classification. The corrected IX change is three projections and26 pattern/unit quantities. Formula fragments cut by page markers remain a disclosed boundary limitation. No automated semantic equivalence follows from any recovered lexical count.

The133-office-head cohort now has158 available target counterparts and108 absent slots. Full versus short office wording uses the documented volume distribution; the explicit American-spelling preference separately selects councilor. Observed councillor forms remain exact in the evidence. The American dictionary also admits that spelling, so it is not labeled inherently ungrammatical. Historical titles remain protected. REF019–REF021 distinguish historical terminology precedent, dictionary support and regional spelling evidence. Manuscript/annotation cohorts preserve compound overlap and physical declaration strata; they are not whole-volume page readings.

## OD018 — retain method detail within the required event categories

The central event ledger had accumulated descriptive method names outside the six categories named by the prompt. Those labels described real work, but their location in the type column did not follow the requested schema. Root mapped each encountered descriptor explicitly, moved the original label verbatim into the outcome, and retained a raw-event hash and mapping table. Linguistic and reference reviews use used and rechecked in this run; deterministic parser, interval and count computations use computation or formal certificate. Existing targeted scan checks and genuine independent checks retain their original permitted types. Refutations retain the refined statement identifier in their method and outcome. No extra scan, page or proof credit is inferred from this metadata repair. The aggregator rejects an unreviewed new descriptor and reproduces the same canonical ledger on a second run. The raw component records remain available as provenance.

## OD019 — distinguish counterpart identity from historical mathematical sense

The quantitas integralis investigation reads eleven adjacent-pattern source phrases across all fourteen aligned original bodies and one separately located manuscript phrase split across integra- and les at a line break. All twenty-four source-linked target phrases have been physically located and read. The printed version of diary108 and its editorial quotation use entire quantities and ganze Größen, while the manuscript version uses integral quantities and Integralgrößen. Neighboring diary101, diary102 and III article8 have explicit integral-representation or differential-equation contexts. Options are a blanket lexical replacement, preserving all variation without examination, or resolving the historical object and sense in the relevant mathematical context. Choose the last. Counterpart identity is recorded separately from approval of the entire-quantity interpretation, and repeated historical statements are linked across witnesses. G0254 is reserved while this focused investigation proceeds; no edition changes or whole-page credit are made.

The focused review now supports integral quantity/Integralgröße as the conservative historical common term. Root and worker notation read the printed diary108 commentary, the manuscript contrast, and the cited III differential relations; the independent human French translation retains the integral family in entries101,102,108 (REF027, printed pp.41–42). This is a terminology choice, not a proof that the particular numerator and denominator lack the modern entire-function property. The entire/ganze wording is therefore a qualified standardization candidate, whose narrowing needs justification, rather than a certified blanket mathematical error. Cox's interpretation of102 remains explicitly tentative. The French reference's later integer-index wording does not override the Latin rational-index clause. Any additional explanation belongs to the standard's decision notes; this rule adds no new prose to the historical text or translations. G0254 remains reserved until the coordinated glossary insertion and recount; no edition changes or complete-page credit follow.

## OD020 — semantic correction of already permitted event labels

The independent follow-up to OD018 found that a permitted label can still describe the wrong kind of work. The audit reviewed408 existing proof-labeled rows:385 targeted-proof labels and23 independent-reproof labels. It proposes402 changes and retains six exact labels. The resulting classes are398 use-and-recheck events, seven actual targeted scan checks, two executed computational fixtures, and one independently derived mathematical result. Every non-type field is retained byte-for-byte. The exact old and corrected row hashes are recorded, and the central assembler applies the reviewed mapping after the older descriptive-label normalization. Root's mutation probe and the glossary worker's independent replay establish idempotence, old/corrected deduplication and rejection of changed reviewed proof outcomes without an approved exact hash. This is a correction of evidence metadata, not additional reading or proof credit. Component files preserve the original assertions for provenance.

## OD021 — keep heads, genres and scope boundaries in elliptic terminology

The146-anchor arithmetic-geometric adjective discovery contains43 earlier noun-phrase sources and103 new sources. The new sources have134 actual available target intervals and72 absent language slots. The broader lemniscatic discovery contains190 sources and191 available targets, including seven earlier function-source anchors. These adjective-level rules overlap the qualified noun rules and cannot be summed as separate lexical occurrences. Means, shared mean terms, interpolated series, sequences, mean numbers, functions, sines, cosines, integrals, periods, constants and cases retain their actual governing nouns. Historical qualifications and attribution remain part of the meaning. In particular, the source condition on the real part of \(\sqrt{mn}/m\) is not a condition that every argument be positive, and rational-index interpolation is not narrowed to integer indices. Protected external titles remain distinct from translated internal section references.

Two separately read source spellings, `Aritmetisch-Geometrischen` at III501 and `arithmetico-grometrica` at III379, lie outside the146-match declaration. Their four actual target counterparts are located and read, but neither spelling has been checked against print. Treat them as explicit orthographic extensions in the terminology evidence. Do not call them printed slips or transcription errors, normalize the source, or silently enlarge the original discovery denominator. All three governing-head additions and four integral/lemniscatic additions enter the dictionary through one measured seven-ID revision; the old253 definitions and count stratum are preserved and verified before reuse.

## OD022 — completed finite Nachlass and Körper strata

The original971-source Nachlass declaration is now fully classified, with1,366 present target associations and576 supported absences. The464 physical header settings are expression-class readings plus explicit structural alignments; their physical repetitions do not certify whole pages. The documentary default posthumous papers is qualified by ownership, grammatical construction and cited-title protection. The inherited Olbers book collection at XII264 is a source-only material-property exception; the Olbers papers at XI.1 325 have actual English and German counterparts. Four selected difficult cases have an independent root review. Compounds and spellings outside the declared pattern retain separate boundaries.

The Körper source set contains344 distinct physical keys. The prior nineteen and new325 are disjoint. The new650 language slots contain267 available target evidence associations,373 unavailable slots and ten structural-only running-head controls. A structural control without a selected target file is not counted as a missing translation. The seven algebraic-field sources and five number-field compounds remain distinct from332 other contextual uses. Source-level classification, direct lexical correspondence and supporting/anaphoric realization remain separate quantities. These finite completions do not close the common-standard adoption gate for all other recurring terms.

## OD023 — measured incremental inventory under storage constraints

The seven new glossary definitions are added without changing any prior definition, parser or projection rule. A full repeated inventory would temporarily require two additional copies of the large attestation table. Instead, verify the old dictionary definitions and corpus-input hashes, retain the exact prior lexical rows, independently compute every new-definition census and physical projection, and check the combined equations. Preserve the checkpoint05 dictionaries and summaries as the measured baseline. Two reproducible unused parser caches were reclaimed after their owning worker confirmed they were no longer in use; their byte counts and hashes are in scratch_cache_reclamation06.json. No input, manual journal, earlier checkpoint or principal scan was removed. The resulting incremental certificate is computational evidence, not automatic semantic verification.


## OD024 — manual attestation with frozen lexical denominators

The currency review finds nine physical Louisd’or/Louisdor expressions outside the frozen spaced G0159 pattern. Their sixteen actual target counterparts were read, including an English expression on the other side of the source-page marker. Choose an explicitly manual-attested glossary row while retaining the lexical source count zero. Do not invent a candidate census row or silently revise the pattern. The separate eleven-source extension declaration also includes one digit-joined Thalern and one Gutegroschen compound; it does not enlarge the 178-source word cohort. Eight Latin Ducat-pattern verbs remain noncoin controls. Currency, physical coin, mass, reference-weight artifact, supported load and figurative uses stay distinct. The source print has not been inspected for these boundaries, so no spelling or spacing correction follows.

Instrument and Einheit imports likewise preserve structural-only slots, secondary target realizations and exact prior-pair exclusions. The phase10 certificate retains the exact 265,122 lexical rows and all 3,448 prior manual physical identities. Deriving 1,060 ID-associated variant records from existing readings creates no new reading credit. G0255/G0256 each have 90 reviewed adjective contexts but 87 noun-pattern containments; the broader number does not replace the lexical noun count.

The atomic merged-table attempt exhausted local disk space while writing a temporary. Its final predecessor retained the checkpoint06 SHA-256. After hashing/removing the incomplete temporary and reclaiming owner-confirmed reproducible completed-phase caches, the retry passed. Inputs, selected-reading journals, principal scans and prior checkpoint archives remain retained. The failure and recovery are recorded in checkpoint07_disk_retry.json and checkpoint07_cache_reclamation.json.

## OD025 — preserve control boundaries without separating printed words

The IX Heliotrope recall witness comes from deleting an ignored formatting command between an active TeX control word and an ordinary word. The adopted normalizer inserts a synthetic delimiter only at that resulting control boundary, respecting backslash parity and an absolute end anchor. Ordinary continuations across labels/page markers stay joined. Exact ae/oe/ss controls remain letter-producing continuations under the existing normalizer. Root rejected the first ligature-splitting candidate; an independent worker identified the final-newline anchor issue before adoption. Both histories are preserved.

Compare the old and revised normalized text on all16,404 witness units, preserve dictionary patterns, measure the changed count cells, then rebuild the native occurrence inventory. The result is265,280 lexical rows:158 net new lexical matches plus one separately documented same-ID physical-locator correction, expressed as159 added/one retired physical key. All4,637 checkpoint07 manual identities remain. The first VII62 quantitas now points to native1233–1242 (second-order clause) instead of duplicating native1946–1955 (fourth-order clause). Root and a second worker read the two clauses; no formula or whole-page certification follows.

Do not regenerate the finite manual cohort keys when normalized offsets shift. The recovered54 Bemerkung source matches already belong to the completed1,289-source physical declaration. Heliotrop source membership and the Einheit/Ideal frozen source sets do not change. No co-occurrence becomes a semantic translation count by this repair. The common standard remains unadopted for edition changes until its remaining semantic requirements are met.

A shared-filesystem exhaustion prevented the first merge before its predecessor was replaced. After completed cache reclamation, verify the exact predecessor against its immutable checkpoint07 ZIP member, retain that archive as rollback, and remove only the redundant uncompressed derived table to avoid another full-sized allocation. The complete new lexical intermediate remains until the atomic replacement succeeds. Inputs, scans, journals and earlier checkpoints remain. The successful retry and exact hashes are in checkpoint08_archive_backed_retry.json.


## OD026 — preserve printed slips and separate source from target page locators

Three bounded Volume I scan inspections establish printed slips, not transcription differences: NDS19-LIST at scan156, NDS19-IDENTITY at scan156, and NDS19-BOUND at scan152. Root and notation independently read the selected enlarged native-resolution crops. The source-slip ledger retains the printed expressions and records locally required expressions separately. The determinant calculation and proper-substitution counterexamples establish only those local inconsistencies; they do not certify the surrounding theorems. Apply the same distinction wherever the ordered page pass finds a mathematical inconsistency already in print. No source or translation edition changes occur in this standard-construction stage.

A separate target-page metadata error in the Einheit evidence is corrected: the source head is on scan132, and the English counterpart occurs after its scan133 marker. Keep source alignment132 and target page133; never force the target page to equal a source alignment unit. All 5,763 checkpoint08 manual physical identities remain unchanged. This is their sole identity-metadata delta. The first intermediate join inherited a stale evidence-class histogram even though its manual total had advanced. The join now derives that histogram from actual streamed rows and verifies equality with the combined total. Intermediate and final receipts retain their own measured stages.

An executor transport disconnection briefly prevented reads during this interval. Those failed calls supply no reading credit. The workspace resumed with files present; the interrupted root clauses were read again and the work continued from existing journals. No environment reconstruction or checkpoint restoration was required.


## C3 restoration — 2026-12-13T16:05:30.077139+00:00

All five attached archives were restored together under the task workspace. The base C2 input was extracted first, its edition package second, then the C3 records and the two attached scan archives. Edition content was not reviewed or changed during restoration.

Before restoration: disk total 20957446144 bytes, used 4092952576 bytes, free 15773974528 bytes. Memory: MemTotal 10206448 kB, MemFree 9272988 kB, MemAvailable 9487116 kB, SwapTotal 0 kB, SwapFree 0 kB. Cgroup memory limit: neither standard v2 memory.max nor v1 memory.limit_in_bytes is exposed.

The manifests were read before extraction. Every provided member listed by its matching manifest was checked for byte length and SHA-256 while streaming its extraction. The manifest files themselves have no self-hash entry. The old checkpoint ZIP is intentionally absent: MANIFEST.tsv names it as `(attached as itself)`, while this prompt supplies its continued state in the C2 edition package.

- `GAUSS_STANDARD_CHECK_C2.zip`: 56591045 archive bytes; SHA-256 `b2f44e6e7b959d99484e2504c246715fa8b564a5f3b0eb0a7694a8e066379f77`; 12433 files extracted; 12432 manifest members verified; 0 missing, 0 mismatched, 0 unexpected members.
- `GAUSS_STANDARD_CHECK_C2_edition_files.zip`: 95498770 archive bytes; SHA-256 `e9099717cd3de70304018fe8b46de8f70851feb91378d78a577a408b24e9bad1`; 3045 files extracted; 3045 manifest members verified; 0 missing, 0 mismatched, 0 unexpected members.
- `GAUSS_STANDARD_CHECK_C3.zip`: 295219 archive bytes; SHA-256 `820a61550cf34dfd158755fb04577e0c86f60e32cd9a66c03558fa1dcfbc413d`; 6 files extracted; 5 manifest members verified; 0 missing, 0 mismatched, 0 unexpected members.
- `GAUSS_STANDARD_CHECK_C2_D_XI2.zip`: 99160884 archive bytes; SHA-256 `6b4e9002ac1ca360ec894c62f6f59e84e3f802904fad0cec851e2e501b81e0c4`; 659 files extracted; 659 manifest members verified; 0 missing, 0 mismatched, 0 unexpected members.
- `GAUSS_STANDARD_CHECK_C2_D_XII.zip`: 86657205 archive bytes; SHA-256 `d8815f561d377adc63f7ac5a6d05a89ef7bc1e20fddf0c862adf1daabb1cb39c`; 449 files extracted; 449 manifest members verified; 0 missing, 0 mismatched, 0 unexpected members.

C3 resource measurement before Volume I scan download 2026-12-13T16:06:05.155026+00:00: disk free 14928310272 bytes.
Volume I principal scan source: Drive GAUSS_FINISH_ALL_D_I.zip, https://drive.google.com/file/d/1Hj5WafaC_3H_iCfqIpQMWdCc9QFlpG7x/view ; 51661548 bytes, SHA-256 8da178b5e0df8c096e62297c7cec41202819a2736965f28449026eb95d9f4650. Acquired using authenticated Drive raw fetch. C3 Telegrams folder https://drive.google.com/drive/folders/1pSajy3k4J8aBZvP3vxuCOhZHgAaLmV4R listed at start; empty, no messages to apply.

C3 resource measurement before grey witness 2026-12-13T16:09:25.931029+00:00: usage(total=20957446144, used=5045690368, free=14821236736); {'MemTotal': '10206448 kB', 'MemFree': '8761800 kB', 'MemAvailable': '9386924 kB'}.
Volume I grey witness obtained from Drive check_scans/split/GAUSS_FINISH_ALL_D_I_grey.zip.part001 through part004, fetched via authenticated Drive connector and joined while streaming. Each part and the whole match SPLIT_MANIFEST.json: 715184360 bytes, SHA-256 f0411f068a8a79b35e8d7df3d08f54c50ab1124a052b12fd91f2d9415c3b67bf. Archive source https://drive.google.com/file/d/1sGRv3goIyfzkim6xeG5CVE5cMrqozkCA/view ; split source https://drive.google.com/drive/folders/1wNXwLIlYPpaJTNqTo9I57dZY1kui7ECt . All page images are read only as witnesses and excluded from outputs; selected crops are review evidence.

C3 place bookkeeping: a paired English/German comparison can concern one repair carried into both targets. The repair receives exact EN/DE change records under the first flag settled. The second flag is read in its target and recorded as right as it stands after that repair, naming the first flag in its evidence. This avoids counting one physical edit twice. The second scan reading remains required and is logged for the repair.

C3 build-environment check 2026-12-13T16:14:55.515896+00:00: xelatex exists but its initial font diagnostic failed before reading source: "I can't find the format file `xelatex.fmt'!". Font file /usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf is present, with separate glyphs for U+03B2 and U+03D0; the fontconfig family query alone did not establish XeTeX availability. Installing/configuring the missing engine format is necessary for the required volume build.

## C3 evidence paths and build artifacts

G015–G018 are the numbered cheat-sheet cases for this run. Their already-cited native crops remain in the descriptive C3 case folders; the numbered case notes link to those exact files, keeping earlier reading-event paths valid and avoiding duplicate image files. The attached checkpoint rule expressly retains current build PDFs and current review assets; these are kept with build logs for reproducible review. Edition source files remain the editorial deliverable. A superseded review will retain its receipt and the checkpoint containing its images.


### C3 I notation: shared census items and exact changes

Each sign family occurs as three census items, one per edition. The operation is performed once under the original-edition item, with exact counterpart changes in both translation ledgers. After that operation the English and German census examples are inspected in their resulting current text and recorded as right as they stand, with no additional physical edit. NOTATION_APPLIED associates all three ids with the same section decision. This avoids counting one physical change more than once. The six already-braced rings in each edition are retained after actual scan reading. Root approved these family groups: {'p1': ('P0514', 'P0512', 'P0513'), 'p2': ('P0568', 'P0566', 'P0567'), 'p3': ('P0620', 'P0618', 'P0619'), 'p4': ('P0659', 'P0657', 'P0658'), 'p5': ('P0678', 'P0676', 'P0677'), 'p6': ('P0690', 'P0688', 'P0689'), 'p7': ('P0699', 'P0697', 'P0698'), 'zero': ('P0752', 'P0750', 'P0751'), 'ring': ('P0702', 'P0700', 'P0701'), 'ring-retained': ('P0737', 'P0735', 'P0736')}.

The principal scan195 makes the index-zero contour nearly round. Grey leaf200 shows the t/u zero indices elongated with weighted sides and the case mark shorter and rounder. Native scan63 separately shows an elongated zero in an enumeration. These visible forms govern N001/N002; grammatical use does not assign a glyph. No cause is asserted for the witness-image shape difference.

- 2026-12-13T16:44:09+00:00, before the three-edition build of Volume I: disk free 12,892,565,504 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9412264 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T16:43:39Z, checkpoint01 Telegram intake: folder GAUSS_STANDARD_CHECK_C3 listed successfully and contained no files; no incoming message to incorporate.

- 2026-12-13T16:47:12+00:00, before streaming GAUSS_STANDARD_CHECK_C3_checkpoint_01: disk free 12,879,384,576 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9377916 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- Checkpoint01 captured at 2026-12-13T16:47Z and saved successfully: 567 current C3 members, 13,318,703 bytes, SHA-256 `ab82676b9437ac9b6c3b4354834d9c9810b05c16cf3d09fb09003603793d9375`. Drive file `1a_oFVd_wn5aCO77sxeFSbk7GTIV2jJEs`; persistent file `libfile_ad23f8af29788191ad0bd9939b8d0741`. The returned local version attribute was set and verified. Volume I remains open for its in-volume rendered review and final diagnostic release. Next scheduled checkpoint is 17:31 UTC, following the original 45-minute cadence.

### Volume I rendered review scope

The current builds are visually compared with native source crops at the 31 marked-place and explicit-correction leaves listed in `scripts/c3_pdf_leaf_review.py`. Global prime and superscript-bracing recodings also affect unmarked leaves; those occurrences have the exact active-TeX atom morphisms and inverse/forward byte reconstruction recorded in G016. The visual receipts name only regions actually opened. They confer no whole-page reading credit and do not claim a visual reading of the unmarked occurrences.

- 2026-12-13T16:54:37+00:00, before the three-edition build of Volume I: disk free 12,847,341,568 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9391048 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

### Scan457 continuation found during rendered review

The first original-PDF review exposed thirteen remaining ordinary beta encodings outside the sixteen already corrected in point II. Native crops settle all thirteen as the same looped sign. They were corrected in all three editions after independent readings by i_flags_late and root. The pre-correction current PDFs and rendered bands are preserved under `reviews/I/before_457_fix` for their first checkpoint, checkpoint02. New render hashes will identify every changed review image; unchanged image bytes retain their actual prior visual review.

- 2026-12-13T16:59:55+00:00, before the three-edition build of Volume I: disk free 12,734,124,032 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9397476 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

### Volume I progress-row/check order

The prompt places the PROGRESS_C3 row after a complete volume check, while the supplied checker requires that row before it can print complete. After the actual readings, independent checks, builds and all three rendered reviews finished, the row is entered from their measured counts, then the volume check is run. Its actual output determines release. This resolves the record-order dependency without substituting a checker pass for a reading. The next scheduled checkpoint is02; no checkpoint is created at the volume boundary.

### Volume I released; Volume II opened

The volume gate printed `complete (places, volume I)` for150/150 places after the source checks, all independent readings and all three clean rendered editions. C3 exact change fragments: original4460, English4484, German4484. VolumeII is now the sole active edition. The release will be named in the next scheduled checkpoint02 message.

- 2026-12-13T17:08:09+00:00, before download and extraction of active VolumeII principal and grey scans: disk free 12,716,527,616 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9414436 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T17:11:48+00:00, before extract GAUSS_FINISH_ALL_D_II.zip: disk free 12,449,558,528 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9369772 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

Active VolumeII principal source obtained from the designated Drive check_scans folder as `GAUSS_FINISH_ALL_D_II.zip`; received 47726597 bytes, SHA-256 `c308f17b84d3adfd4a6d9ce7c8d0b72f9b56eed651690d4495fce966194d0fe2`. ZIP extraction succeeded. Download URL credentials are excluded from the records.

- 2026-12-13T17:11:55+00:00, before extract GAUSS_FINISH_ALL_D_II_grey.zip: disk free 11,905,634,304 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9359828 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

Active VolumeII grey source obtained from four designated Drive split parts, each checked against `SPLIT_MANIFEST.json`, joined by streaming, and all part files removed only after the whole was verified. `GAUSS_FINISH_ALL_D_II_grey.zip`: 719545907 bytes, SHA-256 `bc6b81888662ac9cc914b51dbc7d251e6f273a3943b6df0634421cd7e4a5a697`. Extracted under `scans_second/`; use the archive’s GREY_MAP for witness alignment.

### Volume II source-transfer retries and citations

The first raw Drive fetches returned `Transport closed`; one returned `Action failed`. These calls had omitted `include_base64=false`. Retrying the same authorized files with the documented streaming-reference option succeeded for the principal and all four grey parts. No cause beyond the returned error text is asserted. The reusable downloader streams each file and excludes its temporary signed-URL input from all deliverables.

Principal citation: Gauss, Werke II,1876, designated principal witness `IA:werkecarlf02gausrich`, Drive archive https://drive.google.com/file/d/1xs5xsuy-Mq_Ow0GBJS0JKuJjK5RhbW8P/view . Grey archive https://drive.google.com/file/d/1jWW1_HTEK5UF_dxy5V68JWkxMXyPGYON/view ; split parts in https://drive.google.com/drive/folders/1wNXwLIlYPpaJTNqTo9I57dZY1kui7ECt . Whole and part hashes are recorded above and in the supplied split manifest. The grey files photograph the same1876 copy; the1863 impression mentioned by the earlier note is not among these two supplied witnesses. Actual page use is recorded in the places and case receipts.

### C3-II327-DECIDENT — additional source finding

During the native context reading for D0051, root found the final two-prime count in Article14. The existing text preserves it. A concrete two-partition computation contradicts the printed invariance claim; A0002 and G022 were added under the prompt's source-finding rule, using the same closed outcome and independent-reading requirement. The exact quotient map, all8 residues, and products are recorded. No replacement general theorem is proposed; no edition text is changed for this finding. The second reader is assigned and remains pending.

### Checkpoint02 Telegram intake

Listed PRO_SOURCES/TELEGRAMS/GAUSS_STANDARD_CHECK_C3 at 2026-12-13 17:29 UTC through the Drive connector. The result contained zero files and no continuation token. No new incoming message exists in that listing. All three workers acknowledged a short write freeze for the scheduled17:31 snapshot; native reading continues from existing crops.

- 2026-12-13T17:31:08+00:00, before streaming GAUSS_STANDARD_CHECK_C3_checkpoint_02: disk free 11,006,185,472 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9407560 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

### Checkpoint02 save receipt

Scheduled at17:31UTC on2026-12-13; streamed snapshot contains1,462 changed/new members,70,845,607bytes, SHA-256 `5c1fbcd214aeeebb56b19da5cfc165bc19cfb36f57b447df2e52aca9e4dbb4e7`. All CRCs and the immutable-source hashes passed. Saved in full to Drive root as `1nZAtdr_GcgJoYnzccaX04Ec7_HTv1wYj` and to persistent file `libfile_f37de19a1c808191bc84ce1f41104dc0`; returned version xattr0 was set and verified on the original local ZIP. Source writes resumed immediately after capture. The next checkpoint on the original45-minute cadence is18:16UTC. No earlier checkpoint was replaced or deleted.94 explicitly receipted prior-review images were omitted according to REVIEW_RETENTION.tsv; the superseded pre457 build/review is included here for its first and only checkpoint.

## C3 Volume II: separate 1863 figure comparison (G019)

The principal 1876 witness and its supplied grey rendering photograph the same copy. For the joined right class label and the two noted detached marks, ii_figures retrieved the separate Göttingen 1863 impression, catalogue https://gdz.sub.uni-goettingen.de/de/id/PPN23599524X and manifest https://manifests.sub.uni-goettingen.de/iiif/presentation/PPN23599524X/manifest. Only printed pages 310, 317 and 359 were retrieved. All three native PNGs are 2976×4024; full downloaded pages remain outside out/. Exact sources:

- Printed page 310, image 314: https://images.sub.uni-goettingen.de/iiif/image/gdz:PPN23599524X:00000314/full/full/0/default.png; 79552 bytes; SHA-256 `d9daae48df2fc6265479cc5f3d28011aea9b459144038710ee1a7439ec62d6fa`.
- Printed page 317, image 321: https://images.sub.uni-goettingen.de/iiif/image/gdz:PPN23599524X:00000321/full/full/0/default.png; 82520 bytes; SHA-256 `d6f8f6ae1e4fab09cd5a7ba58850eaa396bc0d64ad69f6f0259f408fbca74635`.
- Printed page 359, image 363: https://images.sub.uni-goettingen.de/iiif/image/gdz:PPN23599524X:00000363/full/full/0/default.png; 47532 bytes; SHA-256 `7e7e70266ff6f63402a7488f6705cc356030a8e43a41a174ac564293c5294b54`.

G019 records the actual bounded crops, reader identities and hashes. The 1863 right label resolves three raised strokes. The two other comparisons establish local presence/absence while the existing printing-intent qualification is retained. Root independently read the complete right-label crop and the six detached-mark comparison crops.

Checkpoint02 outgoing message was also saved beside its ZIP at Drive root, file id `1PHtAE8_55E_bHxw8C5Mo6pvzg4LJgbWM`. After that snapshot, the independent A0002 reading and arithmetic check were completed and appended; current records identify ii_figures as the second reader.


## Volume II notation transaction order

After the bounded beta patches and their independent exact-fragment checks, the final current prime proof covered39 combined occurrences in18 distinct forms,34 node/dimension pairs. The sequential physical transactions below use each original-edition census id and record matching English/German changes before settling the corresponding target census rows. The later target outcomes mean no additional edit after that named physical transaction. Order: P0517, P0571, P0623, P0662, P0681, P0693, P0755, P0705, then the retained native21 occurrence P0797/P0795/P0796. The candidate grouping is section-specific; zero/ring decisions come from353 individually read signs on45 distinct printed leaves.

- 2026-12-13T17:53:18+00:00, before the three-edition build of Volume II: disk free 10,901,168,128 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9439684 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T17:54:17+00:00, before installing the missing German Babel definitions and hyphenation patterns required by Volume II: disk free 10,891,386,880 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9375972 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

## Volume II German language dependencies, 13 December 2026 17:54 UTC

The first build passed in English (637 pages, zero errors/missing characters/overfull boxes over2pt). The original stopped at the existing Enke-letter guard with `Package Gauss source Error: German language patterns unavailable.` German stopped with `Package babel Error: Unknown option ngerman` and the explanation that `ngerman.ldf` was not found. The local format had only English patterns. Decision: supply the official TeX Live German Babel definitions and both historical/current German hyphenation patterns to the local TeX tree, retain the edition text and its existing language guards, regenerate the local format, and rebuild the two failed editions. Download locations/hashes are recorded in analysis/c3_german_tex_packages.json. A first downloader attempt reported `ModuleNotFoundError: No module named requests`; the replacement uses Python standard-library urllib.

The CTAN redirect download returned `HTTP Error 403: Forbidden`. The Illinois CTAN mirror supplied both official TeX Live archives; their exact URLs, byte sizes, SHA-256 values and installed members are in analysis/c3_german_tex_packages.json. The local format now loads English, historical German (1901), and current German (1996) patterns. The dependency archives and extracted upstream files remain outside out/.

- 2026-12-13T17:55:42+00:00, before the build of Volume II (original, german): disk free 10,882,555,904 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9394948 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- Volume II rendered review, native353: ii_pages directly encountered two looped beta signs in the required crop before \(\xi\) and \(\eta\). Root independently opened that crop and confirmed both. The correction is confined to these two positions and their three edition counterparts under P0755, with a new N102 application record. Previous PDF reviews retain their exact historical hashes; the rebuilt affected bands will be compared again.

- 2026-12-13T18:05:23+00:00, before snapshot of Volume II PDFs and reviewed bands before the native353 beta repair rebuild: disk free 10,850,738,176 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9088236 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T18:05:26+00:00, before the build of Volume II (all available editions): disk free 10,825,543,680 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9059976 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- C3 check-event type vocabulary: 77 existing events used descriptive labels beyond the requested vocabulary. The log remains append-only. EVENT_TYPE_CORRECTIONS.tsv gives an exact event-index/SHA-256 mapping to the requested type, with the reason for each mapping; the appended classification events assert no additional check. Hash input is the UTF-8 compact JSON array of the five original field values in header order. Future event calls reject labels outside the requested vocabulary.

- Volume II released after the actual command python tools/check_places.py . out --volume II printed complete (places, volume II),43/43 places. Current builds601/637/646 pages all have zero errors, missing characters and overfull boxes above2pt. Current change fragments1910 per edition. Volume III is now the sole active volume.

- 2026-12-13T18:09:20+00:00, before download and join the active Volume III scan archives: disk free 10,824,548,352 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '8983120 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T18:09:23+00:00, before extract GAUSS_FINISH_ALL_D_III.zip: disk free 10,596,712,448 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9264548 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

Active VolumeIII principal source obtained from the designated Drive check_scans folder as `GAUSS_FINISH_ALL_D_III.zip`; received 48526240 bytes, SHA-256 `c3c940b043387ebfc10c2346b7bd97506912f5c0947c9308eea46f59b8482adf`. Source: https://drive.google.com/file/d/1jDE3NM8q5dmaGvaWFaUwQD8ZwZ_0CHdJ/view. ZIP extraction succeeded. Download URL credentials are excluded from the records.

- 2026-12-13T18:09:31+00:00, before extract GAUSS_FINISH_ALL_D_III_grey.zip: disk free 10,130,685,952 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9351656 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

Active VolumeIII grey source obtained from 3 designated Drive split parts, each checked against `SPLIT_MANIFEST.json`, joined by streaming, and all part files removed only after the whole was verified. `GAUSS_FINISH_ALL_D_III_grey.zip`: 594286150 bytes, SHA-256 `1d5abc3f6fedcff9e08277ec5a204c2d5e0e24d0cbbc5af1ea7f01c1856c09b8`. Sources: GAUSS_FINISH_ALL_D_III_grey.zip.part003: https://drive.google.com/file/d/1nIZHs3eq-9fEL1aFgpBn4c7ku77OIwwz/view?usp=drivesdk; GAUSS_FINISH_ALL_D_III_grey.zip.part002: https://drive.google.com/file/d/1u3xmEtSxclcLa78BRNT49GevJ9PcxGYp/view?usp=drivesdk; GAUSS_FINISH_ALL_D_III_grey.zip.part001: https://drive.google.com/file/d/1Hf1jjGy5PXqi3-VqOieTw2JOBe4xl4vZ/view?usp=drivesdk. Extracted under `scans_second/`; use the archive’s GREY_MAP for witness alignment.

- Near18:14UTC on2026-12-13, checkpoint03 preparation Telegram intake: the designated C3 Drive folder listing returned zero files and no continuation token. No numbered message has been received.

- 2026-12-13T18:16:44+00:00, before streaming GAUSS_STANDARD_CHECK_C3_checkpoint_03: disk free 9,506,263,040 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9358912 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

## Checkpoint03 saved

2026-12-13T18:18:23+00:00 save receipt. Both parts saved successfully, with original local xattrs set to version0 and archive hashes rechecked.
- GAUSS_STANDARD_CHECK_C3_checkpoint_03_part1.zip: 61038124 bytes, 1624 members, SHA-256 `5629d59bd8d3d8648bed76c9d46f694ee404fee527be9adb78891c25c22154b3`; Library `libfile_327e70d82688819190082bf9e7f80347`; Drive `1kwkjUEz3GIRhey7z60JGrJiQhriFGNb_`.
- GAUSS_STANDARD_CHECK_C3_checkpoint_03_part2.zip: 26639201 bytes, 508 members, SHA-256 `18538664e70b1930fe2a509f50c09552100212e9a468934462a549cde5c2ef07`; Library `libfile_7a0ef9fb0b4081918cc023f81ac38165`; Drive `1ABve-7hOvfVlRqZQq3yNuWGKuOUk0So9`.
Outgoing message saved inside the archive and separately at Drive root, id `1_euVgKnHwY3CGhtdkM_rNaY9LNj7l-1s`. This snapshot contains199/1975 place records and actual releases I and II. Work resumed immediately after capture. Next scheduled checkpoint19:01UTC.


## C3 Volume III — G023 actual plate sources and qualified variants

The supplied grey archive omits both unpaginated plates. The matching1876 plate images were retrieved from the official Internet Archive item https://archive.org/details/werkecarlf03gausrich through https://iiif.archive.org/iiif/werkecarlf03gausrich/manifest.json. Actual visible content matches identify manifest canvas40/JP2leaf0041 as the four-figure plate and canvas114/JP2leaf0115 as the signed-region plate. G023/comparator_sources.json records the exact full IIIF URLs,2860×3886 source dimensions and SHA-256 values; its crop receipt gives the actual viewed native coordinates. The item copyright-evidence field explicitly reports a stated1876 date. No unlocated GDZ1876 catalogue is asserted.

D0056 retains the principal unprimed right-hand \(G\), its detached mark below7 and the qualified figure4 crescent reading. D0057 retains the principal filled dot; its printing intent remains open. The matched impression's additional dotted contours are recorded only for that impression. D0058 retains principal \(R\;5\) against the matched grey \(R-5\), and the isolated outer-arc stroke has no asserted intended meaning. The exact continuous486 boundary and six492 looped-beta counterparts are separately corrected with byte receipts.

### Narrow control-word boundary audit after III239

The III inventory reader found one unbraced superscript control word directly before digits that the old regular-expression word boundary omitted. III now uses an explicit control-word boundary and retains its earlier census receipt. Root checked all active-overlay TeX files of the already released I/II for that exact omitted spelling: no occurrences. The broader search hits inside already braced combined superscripts are retained in the report. No earlier edition change or reading credit was needed. Evidence: `analysis/c3_released_control_word_boundary_audit.json`; reproducible script: `scripts/c3_released_control_boundary_audit.py`.


## Volume III physical notation order

The54 bounded beta changes per edition precede this notation snapshot. All33 files and99 fragments were independently reversed and replayed. The current finite proof covers29 combined occurrences in5 forms and22 actual node/dimension pairs. Existing retained-zero families are settled first, before new braced zeros are introduced. Physical order: P0803, P0802, P0523, P0577, P0629, P0665, P0684, P0696, P0522, P0576, P0628, P0711, P0710, P0740, P0758. Each original family writes all3 actual editions and their exact ledgers before root settles the English/German duplicate census records. Deferred note definitions remain physical single occurrences and carry their observed source-leaf call provenance. The unique zero/circle census is328 on74 leaves;327 have the specified witness support, while71 on388 is reserved for the following N404/A0003 step.


## Volume III physical notation order

The54 bounded beta changes per edition precede this notation snapshot. All33 files and99 fragments were independently reversed and replayed. The current finite proof covers29 combined occurrences in5 forms and22 actual node/dimension pairs. Existing retained-zero families are settled first, before new braced zeros are introduced. Physical order: P0803, P0802, P0523, P0577, P0629, P0665, P0684, P0696, P0522, P0576, P0628, P0711, P0710, P0740, P0758. Each original family writes all3 actual editions and their exact ledgers before root settles the English/German duplicate census records. Deferred note definitions remain physical single occurrences and carry their observed source-leaf call provenance. The unique zero/circle census is328 on74 leaves;327 have the specified witness support, while71 on388 is reserved for the following N404/A0003 step.


### Native388 retained uncertainty

After the complete notation census, A0003 stores the ambiguous raised trace after71 with the established N404 two-argument macro. The macro expands literally to its first argument, so the existing displayed71-zero remains byte-identical after expansion. The alternative stores71 without a raised sign. This one sign is excluded from print-confirmed zero totals. The main transaction has328 selected zero atoms per edition,327 with the stated witness support, plus this one retained doubt. G025/final_source_certificate.json reverses the explicit post-notation step before its notation reconstruction.


### Volume III scan117 additional witness

The supplied grey map had no counterpart for printed108. The retrieved1876 Internet Archive image at https://iiif.archive.org/image/iiif/3/werkecarlf03gausrich%2Fwerkecarlf03gausrich_jp2.tar%2Fwerkecarlf03gausrich_jp2%2Fwerkecarlf03gausrich_0122.jp2/full/max/0/default.jpg (canvas121, JP2leaf0122;2860×3886; SHA-256 59efb289dd3cd671cbe1e07642a7fbfac9ea6389846ad507055e6ab09f26b134) was actually opened and content-matched to principal scan117 by the ANZEIGE printed108 heading and the same lower R/T formulas. This full-image view establishes identity only; it is not a whole-page proof claim. The actual lower crop `knowledge/CHEATSHEET/cases/G025/III117-1876-lower-context.png` (SHA-256 88d8a7f9c67b145c6fd3593018d8a9e7d8f7aff252a9a78845bcc2095a85271d) shows a zero in the first lower45 superscript. The principal has a distinct right foot/stem and its literal raised-a form remains. Both witnesses and the retained principal reading are recorded in VARIANTS.tsv.

### III stable-source build resources — 2026-12-13T18:49:04.514229+00:00

Disk free 9298116608 of 20957446144 bytes; MemAvailable:    9415556 kB. All59 places settled before the three-edition build. Source writes released by iii_notation; no later-volume build begun.

- 2026-12-13T18:49:04+00:00, before the build of Volume III (all available editions): disk free 9,298,116,608 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9399548 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

### Volume III target picture-font runtime repair

The English and German failures were reproduced with the exact current circle-arrow macro in a small diagnostic XDV. The converter lacked the official `lcircle10 LCIRCLE10 <lcircle1.pfb` map; its metrics and physical font were already present. The same XDV converts after activation of that one upstream map line under `texmf-c3`. No new physical font was installed, and edition hashes are unchanged. Exact official archive URL, hashes and failure/success logs: `analysis/III/runtime_font_diagnostic/receipt.json`. Full edition rebuild remains root’s next action.

### III drawing-font dependency

The first original build succeeded542pages. English/German stopped at `xdvipdfmx:fatal: Cannot proceed without .vf or "physical" font for PDF output...`. Full failed logs remain in builds/III/failed_font_attempt_01. iii_pages matched the installed physical font to the missing map entry and supplied the exact local map; the same diagnostic XDV now converts. All569 active III files remain byte-identical across the environment repair. The two targets are rebuilt next. The original542-page PDF remains current.

The first III review locator stopped before rendering because native anchors below100 use zero-padded keys. The renderer now resolves actual native keys through their integer leaf values, with no edition modification.

- 2026-12-13T18:54:14+00:00, before the build of Volume III (english, german): disk free 9,274,249,216 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9078760 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

The first target retry encountered `File ended while scanning use of \@newl@bel`: the earlier converter failure had truncated the generated auxiliary files. The two failure logs and generated files are retained in builds/III/failed_aux_attempt_02. The disposable target aux/out/toc files were moved out before the clean retry; edition source bytes are untouched.

- 2026-12-13T18:54:50+00:00, before the build of Volume III (english, german): disk free 9,277,300,736 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '8902248 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

## Checkpoint 04 intake and resource check — 2026-12-13 19:00 UTC

The C3 Telegram folder was listed completely at 19:00 UTC and was empty. Available disk space was 9,232,891,904 of 20,957,446,144 bytes; MemAvailable was 9,383,728 kB. No incoming instruction was incorporated. Volume III final builds are clean; its actual PDF reviews remain in progress. Writers pause only for snapshot capture and then resume.

- 2026-12-13T19:00:56+00:00, before streaming GAUSS_STANDARD_CHECK_C3_checkpoint_04: disk free 9,232,871,424 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9372144 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

Checkpoint 04 capture completed at 19:01 UTC and both parts were saved successfully. It contains 3,201 changed or new members; the parts have 43,407,300 and 69,043,838 bytes. Both local archive hashes were rechecked after saving, and both returned file-version attributes were set and verified. Exact remote identifiers, hashes and outgoing-message URL are in `analysis/checkpoint_04_save_receipt.json`. Writers resumed immediately after capture. Next scheduled checkpoint: 19:46 UTC.

At 19:07 UTC, 3 historical event outcomes were found with doubled TeX delimiters caused by serialization. Their append-only rows remain. Three explicitly linked correction events now state the same findings with single TeX delimiters and control-word backslashes; the exact character map and original event hashes are included. No reading or page credit was added.

The completed pre333-repair Volume III builds and bounded actual-review assets were retained under `reviews/III/before_333_fix/`, using the later checkpoint retention clause. They first enter checkpoint05. Current source files remain in place; only superseded build/review outputs are preserved. The next comparison carries identical rendered images by byte equality and reopens every changed reviewed band.

- 2026-12-13T19:14:45+00:00, before the build of Volume III (all available editions): disk free 9,079,074,816 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9391220 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

The post333 renderer first stopped with `RuntimeError: Source anchor moved: regenerate current bounds before comparing.` The original native334 anchor moved from497.57000732421875 to497.78997802734375 points on PDF319; its source333 bounds were recomputed from the current anchors. No other original or translation anchor moved. The first generic render also converted four German note supplements from RGB to grayscale; preserving their actual RGB mode reproduces the old image bytes exactly. The completed comparison covers563 images; only two source333 bands in each edition differ. These six changed bands are assigned for actual reopened comparisons.

## Volume III released — 2026-12-13

The actual finish command printed `complete (places, volume III)` for59 of59 places. Final PDFs contain542/706/722 pages, with zero errors, missing characters and overfull boxes above2pt. The bounded current-image union is original99, English77, German82 across41 source-leaf contexts per edition. All six changed333 bands were actually reopened; exact byte comparisons carry the other reviewed bands. Each edition has3,200 exact C3 change fragments. The source/doubt findings remain literal, and no whole-page reading credit was added. Checkpoint04 is the earlier state; checkpoint05 will retain the final state and the required superseded review assets. Volume IV is now the sole active volume.

- 2026-12-13T19:22:13+00:00, before download and join the active Volume IV scan archives: disk free 9,059,147,776 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9416860 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T19:22:16+00:00, before extract GAUSS_FINISH_ALL_D_IV.zip: disk free 8,789,975,040 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9383520 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

Active VolumeIV principal source obtained from the designated Drive check_scans folder as `GAUSS_FINISH_ALL_D_IV.zip`; received 59454609 bytes, SHA-256 `21058456f765502c250b7f1c5e526a4b390177b2fce6e8da73bbbb30c0cf8590`. Source: https://drive.google.com/file/d/1-7seYO3V39LuB7ShPpmKKI3PFAaxkN6W/view?usp=drivesdk. ZIP extraction succeeded. Download URL credentials are excluded from the records.

- 2026-12-13T19:22:23+00:00, before extract GAUSS_FINISH_ALL_D_IV_grey.zip: disk free 8,347,619,328 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9361888 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

Active VolumeIV grey source obtained from 3 designated Drive split parts, each checked against `SPLIT_MANIFEST.json`, joined by streaming, and all part files removed only after the whole was verified. `GAUSS_FINISH_ALL_D_IV_grey.zip`: 591579816 bytes, SHA-256 `4731fddb16093cf4d33f59357e2d7f52c560bdf5329126a48969cfe8b454a489`. Sources: GAUSS_FINISH_ALL_D_IV_grey.zip.part001: https://drive.google.com/file/d/1mz40-Qh-pfNbsV6R0uFZrHK563iK7MV4/view?usp=drivesdk; GAUSS_FINISH_ALL_D_IV_grey.zip.part002: https://drive.google.com/file/d/11YVwfhjDqrIA_TotN6wedUSAGQytuaHL/view?usp=drivesdk; GAUSS_FINISH_ALL_D_IV_grey.zip.part003: https://drive.google.com/file/d/1_O6ABpRo7gPOax-Oeqo3GQ93MgXpvy7S/view?usp=drivesdk. Extracted under `scans_second/`; use the archive’s GREY_MAP for witness alignment.


### C3 checkpoint05 preparation, 2026-12-13T19:45:24+00:00

The C3 Telegram folder was listed during19:43 UTC; it returned no files and no continuation token. No incoming message is awaiting incorporation. The completed III release follows its actual final source, build and image reconciliation; IV remains the sole active volume.

Checkpoint05 immediate Telegram intake, 2026-12-13T19:46:01+00:00: the authorized C3 folder again returned an empty files array and no continuation token. No incoming message is awaiting action.

- 2026-12-13T19:46:12+00:00, before streaming GAUSS_STANDARD_CHECK_C3_checkpoint_05: disk free 7,663,833,088 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9234196 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.


### Checkpoint05 saved, 2026-12-13T19:47:58+00:00

The cumulative C3 snapshot contains4,847 members in three ZIP parts totalling159,618,857 bytes. All three were saved successfully to Drive and the persistent file store, with the original local version xattrs set and verified. `analysis/checkpoint_05_save_receipt.json` records exact member counts, byte counts, SHA-256 values, upload identities and the outgoing message. The snapshot has258/1,977 place rows; I, II and III are released; IV remains active. All superseded III before_333_fix assets are present as listed in their retention receipt. No earlier checkpoint was changed. The next scheduled checkpoint is20:31 UTC.


## Volume IV physical notation order

The74 bounded beta glyph repairs per edition precede this snapshot. Exact physical family order is P0806 (initial braced zeros), P0526/P0580/P0632/P0668 (prime1–4), P0761 (initial unbraced zeros), then A0005 (the absent481 raised sign). Each original-family phase writes the three actual editions and their exact ledgers before the corresponding target census rows are inspected and settled. The1084 physical raised-sign tokens represent801 printed zeros,279 printed rings,3 hidden phantom zeros, and1 erroneous source superscript absent in both witnesses. The actual late-primary and late-secondary scope, plus the split early second readings, covers all150 source leaves. The prepared prime witness label calling352 a1830 notice is corrected here from the active heading:352 and356 belong to the same1843 notice. Native glyph associations remain unchanged.

- 2026-12-13T19:59:07+00:00, before the build of Volume IV (all available editions): disk free 7,472,160,768 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9406496 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T19:59:27+00:00, before the current Volume IV marked-region render: disk free 7,454,318,592 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9278784 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.


### Volume IV German retained layout point: source scan 260 / PDF page 275

The final German build reports one 43.79881 pt overfull paragraph at lines 9–11 of `repo/translations/volume_IV/german/sections/superficies_260.tex`. Worker `iv_pages` actually opened the bounded page-275 crop `reviews/IV/german/layout_0275_overfull.png` and inspected the affected line. It extends beyond the normal right text edge but remains wholly inside the physical page. The terminal minus is visible, and the final \(a\) continues at the start of the next line before “einsetzen”; no glyph is clipped or overlapped. This is retained as a legible layout point with no edition modification.

The exact crop coordinates, current PDF SHA-256 `4e4a8901888a1a423bb8a75ce2775c5db8742a0d82a853434c20626f84d52eb9`, and image SHA-256 `915aef79545543671e8014b3d8ebef908292ccfa481d95c7d4e081f500c61184` are in `reviews/IV/german/layout_0275_overfull.json`. Actual-view event: `C3-IV-GERMAN-LAYOUT-275`. This local legibility inspection adds no whole-page reading credit. The separate 94-leaf marked-region review is complete in `reviews/IV/german/iv_pages_actual_review.json` and `reviews/IV/german/iv_pages_receipt.md`.

The pre-A0006 Volume IV builds and actual-review assets are retained under `reviews/IV/before_485_fix/` for their first scheduled save in checkpoint06. Later archives retain the retention receipt and current review. Exact image equality carries unchanged viewed regions; changed reviewed regions receive new actual native/PDF readings.

- 2026-12-13T20:23:45+00:00, before the build of Volume IV (all available editions): disk free 7,212,306,432 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9367264 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

2026-12-13T20:23:45+00:00: the final IV English rebuild reported `I can't find the format file xelatex.fmt!` after mktexfmt found no configured entry. Original and German rebuilds succeeded in the same invocation. The exact failed English process output is retained at `builds/IV/failed_english_format_20261213T202345/pass_1.txt`; the previous build.log remained on disk and does not describe that early process failure. The English edition alone is retried after checking the local format setup. No source change.

- 2026-12-13T20:24:24+00:00, before the build of Volume IV (english): disk free 7,208,857,600 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9372492 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

The IV format-lookup failure exposed a shared configuration writer: every parallel edition invocation of `environment()` rewrote `texmf-c3/web2c/texmf.cnf` through a truncating open. The writer now compares the desired contents and uses an atomic replacement only when needed. This removes that observable transient-empty-file possibility; the exact cause of the one engine lookup failure was not established. Only the failed English build was retried.

## IV A0006 post-notation cell and actual original review split

Root and iv_pages independently read native485 Basdahl Postament as `8 | 38 | 33.087`. iv_notation additionally opened the direct crop and applied only the exact mathematical cell22.087→33.087 in original/English/German abrisse_485.tex line51. G028/a0006_receipt.json and final_source_certificate.json bind all three raw-byte preimages, final hashes, phased inverse/forward proofs and unchanged line endings/SourceLeaf anchors. Current fragments2862 per edition; changed paths616. The old notation receipt remains historical and unaltered.

The original review transfer is explicit: root59 contexts, iv_notation35 (104 actual PDF images,66 native files). The latter scope ends at474; root owns485 and the A0006 changed-region follow-up. All35 exact-view records and the human-readable receipt are complete against the historical original PDF. Final release awaits the rebuilt changed-region view and hash reconciliation.

- 2026-12-13T20:25:59+00:00, before IV post-A0006 bounded render comparison: disk free 7,210,893,312 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9374544 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

2026-12-13T20:29:48+00:00: checkpoint06 Telegram intake listed the C3 folder successfully; it was empty, with no continuation token. No incoming message or attachment was present.

2026-12-13T20:31:52+00:00: Volume IV actual finish gate printed `complete (places, volume IV)`,26of26. PROGRESS_C3 contains the completed counts required by the checker. I,II,III,IV are now released; Volume VI is next and has not yet been opened at this gate.

- 2026-12-13T20:31:53+00:00, before streaming GAUSS_STANDARD_CHECK_C3_checkpoint_06: disk free 7,196,651,520 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9154120 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T20:33:50+00:00, before the active Volume VI primary and grey scan downloads: disk free 6,877,982,720 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9028164 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T20:34:54+00:00, before download and join the active Volume VI scan archives: disk free 6,873,694,208 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9296788 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T20:34:59+00:00, before extract GAUSS_FINISH_ALL_D_VI.zip: disk free 6,469,353,472 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9171976 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

Active VolumeVI principal source obtained from the designated Drive check_scans folder as `GAUSS_FINISH_ALL_D_VI.zip`; received 82253647 bytes, SHA-256 `5122c52f06e44ecfa4a8124f63d5afc2b7ee2dc998955615aaedf33f3ffd635c`. Source: https://drive.google.com/file/d/12aIE3VIm2Pf_b7V8tTRw1TFtoWpdJP33/view. ZIP extraction succeeded. Download URL credentials are excluded from the records.

- 2026-12-13T20:35:09+00:00, before extract GAUSS_FINISH_ALL_D_VI_grey.zip: disk free 5,677,019,136 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '8920700 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

Active VolumeVI grey source obtained from 5 designated Drive split parts, each checked against `SPLIT_MANIFEST.json`, joined by streaming, and all part files removed only after the whole was verified. `GAUSS_FINISH_ALL_D_VI_grey.zip`: 1035942331 bytes, SHA-256 `f73ad248ee6636411db9dd484457f2405b6e2ae63386f75d096b38a4c87eed9d`. Sources: GAUSS_FINISH_ALL_D_VI_grey.zip.part001: https://drive.google.com/file/d/1w7jgyVaxNvvgqBfaYNpZhNlZinfGcJr4/view; GAUSS_FINISH_ALL_D_VI_grey.zip.part002: https://drive.google.com/file/d/1ZkMI7UxucPOXOXp9Pl0wqVHUTEHcaDtc/view; GAUSS_FINISH_ALL_D_VI_grey.zip.part003: https://drive.google.com/file/d/1if9nNJjKJwpMYBmxj5ZtP7vSnjB37VKj/view; GAUSS_FINISH_ALL_D_VI_grey.zip.part004: https://drive.google.com/file/d/1ArpYvyCyMFmyzUlpPL-MvzbW1NLQIuRa/view; GAUSS_FINISH_ALL_D_VI_grey.zip.part005: https://drive.google.com/file/d/1EU2b9D5mpUmtc27qAWE8S4kb0nllYLUu/view. Extracted under `scans_second/`; use the archive’s GREY_MAP for witness alignment.


## Volume VI note-list path mapping

The two ASTRA_NOTE_FILES_C3 entries assigned VI under `gauss-translation-after-volume-vi/work/v04_worker_574_585/t/volume_V/` were read whole by vi_pages. Their English and German bodies explicitly identify Volume V (1867), its ellipsoid, mechanics and fluid treatises, and the Volume V page ranges. ASTRA_NOTE_FILES_READ records their content volume as V and `none` for individual marked places. The chronological ancestor does not supply their content volume. No future Volume V edition or physical scan was opened.

2026-12-13T20:36:02+00:00: checkpoint06 saved in full as5streamedparts,7954members and323013136bytes, with all returned file versions recorded and every archive hash checked. Both authorized destinations accepted all five parts; the outgoing message was also accepted. Receipt: `analysis/checkpoint_06_save_receipt.json`. I,II,III,IV were released at capture; VI opened after capture. Next scheduled checkpoint is21:16UTC.

- 2026-12-13T21:09:03+00:00, before pre-checkpoint07 and VI continued native review: disk free 4,457,058,304 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9352164 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.


## C3 Telegram001 — current continuation contents, received 2026-12-13T21:09:03Z

The authorized folder contained GAUSS_STANDARD_CHECK_C3_in_001.md (Drive id1uU8tU8qy_-5kCIJqjqrqVTGnL6VJHdLX), read in full and preserved under incoming/C3_001/. It explicitly replaces all earlier checkpoint-content clauses. Its specific requirement to keep every current deliverable TeX, including restored TeX, governs those files; its exclusion of attached contents governs other unchanged input materials. From checkpoint07 the archive carries one effective copy of every edition TeX and build input at out/repo/ or out/api_translations/, with the current overlay taking precedence, plus the named check/build scripts. This packaging traversal gives no reading credit and opens no later volume for editorial work.

Working derivations, drafts, actual source readings, proofs, certificates, state tables and current PDFs with their final logs remain. Reproducible page renders and scan crops are omitted; their coordinate/hash manifests, witness source addresses, actual reading notes and review findings remain. Older build copies, before-and-after review trees and build auxiliary caches are omitted. Nothing in an earlier saved checkpoint is deleted. This inclusion policy replaces the former latest-review-image retention rule. Current sources are enumerated and hashed in analysis/checkpoint_current_sources.json. Unchanged analytical attachments remain available from the five supplied ZIPs, so no census table is recopied solely to increase package size.

- 2026-12-13T21:18:18+00:00, before streaming GAUSS_STANDARD_CHECK_C3_checkpoint_07: disk free 4,401,889,280 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9337120 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- Checkpoint07 captured2026-12-13T21:18:18Z and saved to both destinations, with all10,319 effective edition/check input files present among10,946 unique archive members. Three parts total76,454,169bytes; CRC, source-presence, returned upload success and Library xattrs verified. Exact paths/hashes/remote identifiers are in analysis/checkpoint_07_save_receipt.json. Incoming001 remains the latest message. The short capture pause is over; VI native reading continues. Next checkpoint due22:03:18UTC.


## Volume VI physical notation order

The qualified-mark, glyph/font, A0017 and A0018 transactions precede this exact source snapshot. The notation phases are P0813 (zero-retained), P0746 (ring-retained), P0544 (p1-note), P0545 (p1-body), P0596 (p2-note), P0597 (p2-body), P0641 (p3-body), P0775 (zero-note), P0776 (zero-body), P0723 (ring-note), P0724 (ring-body). Each original-family phase writes the actual three-edition fragments once before its corresponding target census rows are inspected. The body counterpart proof retains table233/234 cell permutations, custom math-emitting arguments, and all deferred-note call sites. Editorial quotations use their explicit provenance; separately attributed first-print/comparator quotes retain their own glyph atoms under the proved encoding identity and receive no new native-reading claim. Actual pages viewed remain separate from article-wide application counts.


## Volume VI physical notation order

The qualified-mark, glyph/font, A0017 and A0018 transactions precede this exact source snapshot. The notation phases are P0813 (zero-retained), P0746 (ring-retained), P0544 (p1-note), P0545 (p1-body), P0596 (p2-note), P0597 (p2-body), P0641 (p3-body), P0775 (zero-note), P0776 (zero-body), P0723 (ring-note), P0724 (ring-body). Each original-family phase writes the actual three-edition fragments once before its corresponding target census rows are inspected. The body counterpart proof retains table233/234 cell permutations, custom math-emitting arguments, and all deferred-note call sites. Editorial quotations use their explicit provenance; separately attributed first-print/comparator quotes retain their own glyph atoms under the proved encoding identity and receive no new native-reading claim. Actual pages viewed remain separate from article-wide application counts.

- 2026-12-13T22:03:23+00:00, before streaming GAUSS_STANDARD_CHECK_C3_checkpoint_08: disk free 4,114,960,384 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9380440 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T22:03:53+00:00, before the build of Volume VI (all available editions): disk free 4,034,138,112 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9376976 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

## C3 checkpoint08 saved

Captured2026-12-13T22:03:23Z; saved and verified after capture. Four parts contain11005 unique members and80805601 bytes. All10319 effective current edition/check inputs and the12 current successful build PDFs/logs from I–IV are present. Library attributes were set and checked; both authorized destinations accepted every part and the outgoing Drive message. Exact hashes, returned identifiers and membership checks: analysis/checkpoint_08_save_receipt.json. Volume VI has181 place decisions; its newly started builds are subsequent work. Next45-minute checkpoint is due22:48:23 UTC. The only incoming message remains001.

### VI converter font binding

The German unchanged-source prefix through `cometa1813_note.tex` compiled to a 30-page XDV. Its converter failed on `cmex10` with no valid map entry. The installed upstream `amsfonts/cm.map` binds the existing TFM to its existing Type 1 font with `cmex10   CMEX10   <cmex10.pfb`. Adding that exact line retained the previous circle-font entry and changed the identical-XDV converter return code from 1 to 0. No edition bytes or physical font files changed. The configuration helper now restores these exact checked map lines atomically. The diagnostic input, before/after transcripts, source hashes and independent verification are retained in `analysis/VI/runtime_font_diagnostic/receipt.json`.

- 2026-12-13T22:10:57+00:00, before the build of Volume VI (all available editions): disk free 4,003,102,720 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9371216 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T22:12:58+00:00, before Volume VI final changed-region PDF renders: disk free 3,850,625,024 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9276056 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T22:51:34+00:00, before checkpoint09 preparation: disk free 3,708,010,496 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9386748 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T22:51:35+00:00, before streaming GAUSS_STANDARD_CHECK_C3_checkpoint_09: disk free 3,707,990,016 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9364860 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- Checkpoint09 captured2026-12-13T22:51:35Z; saved and verified in four parts with11083 members and10319 current edition/check inputs. Each part is below95MiB. Receipt analysis/checkpoint_09_save_receipt.json records both saves, hashes and local version attributes. All15 current PDFs/logs are included; VI PDFs precede A0019/A0020 and remain under actual review. Next checkpoint due23:36:35 UTC.

- 2026-12-13T23:29:00+00:00, before VI final rebuild preparation after 175 current PDF contexts per edition: disk free 3,439,325,184 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9347592 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.

- 2026-12-13T23:31:46+00:00, before the build of Volume VI (all available editions): disk free 3,434,106,880 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9375864 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.


## Volume VI final render correspondence

The final 180-leaf manifests contain 2,970 current images. Exact historical geometry, image hashes and worker-receipt texts were captured before rebuilding, with no duplicate old PDF/render tree. The final comparison carries 315 of 319 original, 409 of 413 English and 308 of 316 German actual image identities by identical PNG bytes and geometry. Sixteen previously viewed images require actual new views, and five new source leaves require their first final-build views. All twelve source-53 regions preserve exact visible identity after A0021. The comparison and the recorded destination movements are in `reviews/VI/final_reconciliation/comparison.json`; the actual final review and release gate remain separate. Telegram001 keeps these useful notes/certificates and the current PDFs/logs while omitting reproducible images and obsolete build copies.

- 2026-12-13T23:36:47+00:00, before streaming GAUSS_STANDARD_CHECK_C3_checkpoint_10: disk free 3,426,816,000 bytes of 20,957,446,144; memory {'MemTotal': '10206448 kB', 'MemAvailable': '9362244 kB', 'SwapFree': '0 kB'}; cgroup memory.max not exposed.
