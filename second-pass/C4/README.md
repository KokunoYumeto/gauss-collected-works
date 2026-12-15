# Second pass, run C4 (14 December 2026)

The run GAUSS_STANDARD_CHECK_C4 (GPT-6 Astra (OpenAI) in ChatGPT Pro mode; its prompt and package prepared by Claude Opus 5.5 at
effort max) continued the second pass over this edition from run C3's checkpoint 10. Like C3, it went through the places that
earlier passes had marked for a second look, and the places the runs added themselves, and checked each against the GDZ scans:
every change rests on a primary reading and an independent second reading of the scan. It also applied the edition's notation
standard to the original-language text and both translations.

## State at its checkpoint 15 (14 December 2026, 16:38 UTC), its last

- **653 of the 2,374 places are settled** (2,221 supplied, 153 added by the runs): every place of Volumes I (150), II (47),
  III (64), IV (28), VI (188) and VIII (176). The places of the later volumes were not reached.
- **Volume VI passes the run's finish check.** All three editions were rebuilt with no errors and no missing characters
  (1,114 / 1,182 / 1,223 pages), and the run's final comparison of the rebuilt regions is in `records/reviews/VI/`.
- **Volume III has one correction more than at C3's release:** on printed page 485 the exponent is 2/3, where all three
  transcriptions had 2/6 (place A0141, with an independent second reading).
- **Volume VIII: all 176 places are settled and its place check passes.** The 18 notation cases are applied. Four slips of the
  printed text found in the final review are recorded as findings and left as printed (A0149 to A0152), and one conjunction of
  the English translation on printed page 280 is corrected (A0153). Two raised marks stay recorded as uncertain.
- **Reference lists.** At our request the run added a short list of references at the end of each edition of Volumes III and
  VIII, for the human works that our own added notes cite, with entries the run verified at their sources. When the run ended it had reviewed
  those added pages for part of Volume VIII and for none of Volume III. The lists are built into the whole volumes (no TeX
  error, no missing character); they were not read again here.
- Volumes I, II and IV are unchanged from C3's release.

## What this commit changes

- **Volumes VI and VIII, and the later changes of Volume III:** 1,517 files in `original-language/volume-{III,VI,VIII}/` and
  `translations/volume_{III,VI,VIII}/` (III: 14, VI: 781, VIII: 722). Volume VI's changes had been on the branch
  [`second-pass-c3`](https://github.com/KokunoYumeto/gauss-collected-works/tree/second-pass-c3) while the run finished the volume.
  - The merge is three-way, against the snapshot the runs started from. Six files had been changed both here (the credit
    lines of 10 December 2026) and by the run; each keeps both changes: `assemble_reader.py` and `edition_note.tex` of the
    English and German Volume VIII, and `translation_sources.tex` of the English and German Volume III. A file changed only
    here since the snapshot keeps the version here.
  - Each file keeps its line endings as stored here.
- **`records/`:** the run's own records at its checkpoint 15, as it delivered them: its account of its state and its note at
  each checkpoint, each place with its outcome (`PLACES_DONE.tsv`, `PLACES_ADDED_BY_RUN.tsv`), the append-only history of every
  reading and check (`CHECK_EVENTS.tsv`), the exact changes in each edition (`CHANGES_ORIGINAL.tsv`, `CHANGES_EN.tsv`,
  `CHANGES_DE.tsv`, cumulative over C3 and C4), the findings about the printed source (`SOURCE_FINDINGS.tsv`,
  `SOURCE_SLIPS.tsv`, `VARIANTS.tsv`, `DOUBTS.tsv`), the notation cases (`NOTATION_APPLIED.tsv`), and under `analysis/`,
  `bibliography/`, `reviews/`, `builds/` (logs and receipts, without the PDFs), `scripts/` and `tools/` what stands behind
  them. Not included: the run's builds of the volumes in parts, which are not used, and its working notes of single cases.
  Addresses of the project's working storage in these records are replaced by `[private Drive location]`; the same is done
  in this commit for the records of run C3.

## The whole volumes

The whole volumes built from these sources (the original text with both translations in one document, pdfLaTeX) were submitted
to Hexagon on 15 December 2026: Volumes I, II, III and IV as the next version of their deposits, and Volume VI as its first;
Volume VIII's next version is in preparation. Each was built and checked here as a whole: no TeX error, no missing character,
no line more than 2 pt into the margin, and the words of each part compared with the readers of the same text.

No human has read these editions in full.
