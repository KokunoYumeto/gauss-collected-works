# Second pass, run C3 (13 December 2026)

The run GAUSS_STANDARD_CHECK_C3 (GPT-6 Astra in ChatGPT Pro mode; its prompt and package prepared by Claude Opus 5.5 at effort max)
continued the second pass over this edition. It went through the places that earlier passes had marked for a second look, and the
places it added itself, 1,996 in all by its checkpoint 10, and checked each against the GDZ scans. Every change rests on a primary reading and an
independent second reading of the scan. The run also applied the edition's notation standard to the original-language text and both
translations: the raised zero against the degree ring, the number of primes, and Gauss's looped beta.

## State at its checkpoint 10 (13 December 2026, 23:37 UTC)

- **Volumes I, II, III and IV are released by the run's own finish check.** Every place of the volume is settled. All three editions
  (original, English, German) were rebuilt with no errors and no missing characters, and each changed region was viewed beside the
  scan. The run's builds had no box overfull by more than 2 pt, except three in the English and one in the German edition of Volume IV.
  This commit fixes those four in the build (see below).
- 464 of the 1,996 places are recorded so far.
- **Volume VI is in progress:** all 186 of its places are recorded, and its final builds succeed (1,114 / 1,182 / 1,223 pages,
  with no errors, no missing characters and no box more than 2 pt too wide). The final reading of the rebuilt regions and the
  run's finish check are pending. Its changed sources are on the branch
  [`second-pass-c3`](https://github.com/KokunoYumeto/gauss-collected-works/tree/second-pass-c3) until the run releases it.
- No later volume has been opened.

## What this commit changes

- **Volumes I-IV:** the run's changes are in `original-language/volume-{I,II,III,IV}/` and `translations/volume_{I,II,III,IV}/`
  (1,389 files). They include the 22 Volume I files of the earlier continuation C2, which the run carried and checked.
  - The merge is three-way, against the snapshot the runs started from. No file the runs changed had been changed here since, and
    the credit lines updated here on 10 December 2026 are kept.
  - Each file keeps its line endings as stored here. The run's hash records refer to the files as the run held them, most of them
    with CRLF line endings.
- **Volume IV, English and German `common.tex`:** a reader-level layout fix, added after the run. The three wide tables of
  `witwen_IV_H.tex` are scaled to the line width, and one paragraph of `superficies_260.tex` (German) gets more emergency
  stretch. No line now runs more than 2 pt into the margin, and the text is unchanged.
- **`records/`:** the run's own records, as it delivered them, updated to its checkpoint 10. Checkpoint 10 changed no file of
  Volumes I-IV.

| File | What it holds |
|---|---|
| `README.md`, `GAUSS_STANDARD_CHECK_C3_checkpoint_*_out.md` | the run's account of its state, and its note at each checkpoint |
| `PROGRESS_C3.tsv`, `PLACES_DONE.tsv`, `PLACES_ADDED_BY_RUN.tsv` | each place with its outcome, and the places the run added |
| `CHECK_EVENTS.tsv` | the append-only history of every reading and check: who, when, how |
| `CHANGES_ORIGINAL.tsv`, `CHANGES_EN.tsv`, `CHANGES_DE.tsv`, `CHANGED_FILES.tsv` | every exact change fragment, and every file it touches |
| `NOTATION_APPLIED.tsv`, `standards/NOTATION.tsv` | the notation decisions, occurrence by occurrence, and the standard |
| `SOURCE_FINDINGS.tsv`, `SOURCE_SLIPS.tsv`, `ERRATA.md` | places where the printed text itself is wrong; they are kept as printed, with a note |
| `DOUBTS.tsv`, `VARIANTS.tsv`, `OPEN_DECISIONS.md` | what stays open, the readings of the second witnesses, and the run's decisions and source requests |
| `analysis/`, `reviews/`, `builds/` | gate outputs, the rendered-page review receipts, and the build logs |
| `scripts/`, `tools/` | the run's scripts, and its finish checks |

## Not in this commit

- **The run's own PDFs.** They were built from the snapshot, which predates the credit lines of 10 December. The readers
  were rebuilt from this commit on 14 December 2026 with XeLaTeX, the run's build procedure: all twelve readers of Volumes
  I-IV (original, English, German), with no TeX errors, no missing characters and no box more than 2 pt too wide.
  - They replace Volumes I-IV and both collections in the release
    [gauss-english-german-2026-11-11g](https://github.com/KokunoYumeto/gauss-collected-works/releases/tag/gauss-english-german-2026-11-11g),
    under the same names, with the editable package.
  - They are added, dated 20261214, to
    [gauss-original-language-2026-10-24](https://github.com/KokunoYumeto/gauss-collected-works/releases/tag/gauss-original-language-2026-10-24).
- **The page images and the run's case files** (`knowledge/`, 169 MB of inventories and receipts). They are in its checkpoint. The
  case files are also on the branch `second-pass-c3`.

## Notable findings (from the run's records)

- **Problems in Gauss's printed text,** kept as printed, each with its finite check:
  - Volume II, Art. 14 (scan 327): the count n′ + 2n″ + 3n″ is claimed to be independent, modulo 4, of the admissible partition.
    For m = 3 and M = 1 + i, two admissible partitions give 0 and 2.
  - Volume III, Art. 11 (printed pp. 45-46): the displayed fraction gives 6, where the 24 substitutions give each of the three
    values eight times.
  - Volume III, leaf 383: an entry printed as 59 that the printed decimals put at 44.47.
- **Our own transcription, corrected:**
  - Volume IV, leaf 485: 22.087 for the printed 33.087.
  - Volume VI, leaf 16: 49 for 48 in a mean longitude.
  - Volume VI, leaf 228: the Ceres sign in the closing paragraph was set facing the wrong way; it now opens to the right, as printed.
  - Volume VI, leaf 466: a notice on the sun and Ceres was missing from both translations, and two Ceres rows had lost their minus
    signs.
- See `records/SOURCE_FINDINGS.tsv` and the checkpoint notes for every case.

The rights in the original work and the terms of this repository are as stated in the repository's [README](../../README.md#rights).
