# Cheat sheet: hard places of the *Werke*, worked through

Each case is a place that needed more than one look: what the ink shows, the readings it allowed, what settled it, how often and by
what means it was checked, and the rule for the next such place. The pictures are close-ups cut from the scans at full resolution.
When a place you are reading looks like a kind listed here, open the case and put its pictures beside your close-up: compare the
shapes of the strokes, not the words of the description.

**Add to it as you work.** Every place you check more than twice, or settle with the grey second witness, a rendering, an
arithmetic check or a comparison with another page, becomes a case: a folder `cases/G<NNN>/` with its close-ups (PNG, at most 1,800
pixels wide, the place and its neighbours) and a `case.md` in the form of the cases below, and a row in `CASES.tsv`. Keep each case
short. The cheat sheet goes into every checkpoint, so that a later run, or this run after its context is compacted, finds what was
already learned. Five cases were written before the run, from the pages we looked at while preparing this task (G001-G005).

| Case | Volume, scan page (printed page) | Kind | In one line |
|---|---|---|---|
| [G001](cases/G001/case.md) | VII, 182 (176) | Greek and Latin look-alike | α of the Theoria Motus looks like an italic *a* in black and white |
| [G002](cases/G002/case.md) | VII, 182 (176) and our LaTeX of IV, VI, VII, IX, XI.1 | degree sign; our own conventions | a raised zero, encoded four ways in our volumes |
| [G003](cases/G003/case.md) | I, 145 (140) | prime and small letters | γ′ and α beside *a* in one formula: the grey copy settles them |
| [G004](cases/G004/case.md) | XI.1, 318 (signature 40) | unit over the decimal comma; a table check | the small s of seconds looks like an 8; the mean of 122 threads checks the digits |
| [G005](cases/G005/case.md) | XI.1, 400 (395) | small fraction in the line; editors' brackets | ⁷⁄₈ is a slanted case fraction, not a stacked one; Mill[imeter] keeps its brackets |

## Retained C2 continuation cases

These entries come from the supplied C2 path and title metadata. This index merge adds no source reading. The prior `INDEX_ADDITIONS.md` and `CASES_ADDED.tsv` remain unchanged.

| Case | Volume, scan page (printed page) | Supplied case title or kind |
|---|---|---|
| [G006](cases/G006/case.md) | I, 185 (180) | ordinal use of a raised mark; lexical-count ambiguity |
| [G007](cases/G007/case.md) | I, 17 (12) | damaged capital; distinct following word in two witnesses |
| [G008](cases/G008/case.md) | IV, 14 (9) | printed mathematical error; source preserved |
| [G009](cases/G009/case.md) | I, 473 (468) | Zero in an index table |
| [G010](cases/G010/case.md) | I, 474 (469) | Sign lost or absent in principal heading |
| [G011](cases/G011/case.md) | I, 475 (470) | Broken stems in decimal periods |
| [G012](cases/G012/case.md) | I, 152 (147) | Product bound |
| [G013](cases/G013/case.md) | I, 390 (385) | Looped beta and dots |
| [G014](cases/G014/case.md) | I, 478 (473) | Point or comma before an article reference |

## Volume I C3 cases

| Case | Volume, scan page (printed page) | Kind | Recorded result |
|---|---|---|---|
| [G015](cases/G015/case.md) | I, 64 (59) | Two printed product exponents | Retain \(n\) and \(mn\); the printed example gives \(54^4\equiv16\pmod{73}\) and first reaches \(1\) at exponent \(36\). |
| [G016](cases/G016/case.md) | I, section samples from 28 through 482; grey comparisons at 179 and 195 | Prime counts, raised zeros and rings | Thirty marked items; exact glyph-to-TeX forms, 21 measured node comparisons, and 204 file reconstruction hashes. |
| [G017](cases/G017/case.md) | I, 390, 424, 435, 437–438, 455–459 and 463 | Looped beta and four dots | 118 read beta positions; 113 original corrections and 118 in each target. Root additionally checked the 17 upper scan-458 positions. |
| [G018](cases/G018/case.md) | I, 127 (122), 152 (147), 477 (472), and named late comparison passages | Bare roots and Latin endings | Nine bounded root counterparts per target; six exact TeX output comparisons; occurrence-specific grammatical correspondences. |

The historical entry `C3-I64-AB` in `CASES_ADDED.tsv` and `INDEX_ADDITIONS.md` refers to [G015](cases/G015/case.md). Its original reading note remains at [C3_I_early/case.md](cases/C3_I_early/case.md). It supplies one case, with both references retained.

The existing `C3_I_early`, `C3-I-NOTATION` and `C3_I_late` evidence folders are retained at their recorded paths. G015–G018 link those existing images and proof artifacts. The scan-185 notation image has the byte-verified supplied-input alias recorded in G016; `out/scripts/c3_restore_case_alias.py` restores that path after a checkpoint overlay.

## Volume II C3 cases

| Case | Volume, scan page | Kind | Recorded result |
|---|---|---|---|
| [G019](cases/G019/case.md) | II, 320, 326–328, 332, 334, 369 | Eight editable figures, looped beta, joined primes and detached marks | Seven beta glyphs corrected in all three editions; 1863 resolves the right triple-prime; literal fractions, 165 grid positions and qualified mark omissions retained. |
| [G020](cases/G020/case.md) | II, 9, 191, 209, 396 | Bookmark metadata, portrait, cited titles and blank leaf | Nine places settled on 25 actual native crops; three portrait entries and eight page-check exceptions. |
| [G021](cases/G021/case.md) | II,45 zero/ring leaves and27 prime witness leaves | Prime atoms, zero/ring contours and bounded looped betas | Twenty-seven notation places;353 unique zero/ring signs;34 exact current TeX comparisons;3337 notation changes per edition and211 file reconstructions. |
| [G022](cases/G022/case.md) | II,325–327 | Printed count expression and concrete counterexample | Retain final two-prime count; two actual permitted partitions give residues \(0\) and \(2\), independently checked. |

- [G026 — Article11 printed repetition count](cases/G026/case.md): native confirmation of C2-III-11 and independent exhaustive four-variable substitution maps; historical text retained.

- [G024 — Volume III portrait and printed backward reference](cases/G024/case.md): five native-read page-check exceptions; exact original and target locators.

- [G023 — Volume III editable figures](cases/G023/case.md): six figure sources;24 actual native/comparator crops; continuous strip-boundary and six looped-beta corrections in each edition; principal variants retained with qualified intent.

- [G027 — Two literal Article 10 expressions](cases/G027/case.md): native383 formulas retained; separate exact polynomial and rational interval evaluations at the displayed inputs.

- [G025 — Volume III prime atoms, raised signs and emitting notes](cases/G025/case.md):45 notation places;328 physical zero/circle tokens on74 leaves, including one explicit retained doubt;22 exact TeX comparisons and321 file reconstructions; note definitions counted once with actual call provenance.

- [G029 — Volume IV portrait, verso and historical names](cases/G029/case.md): six native-read page-check exceptions; three portrait registry entries; no edition mutation.

- [G028 — Volume IV prime atoms, raised contours and bounded beta forms](cases/G028/case.md):18 notation places and A0005/A0006; complete150-leaf raised-sign map; seven exact TeX comparisons;74 bounded looped betas per edition; three hidden spacing zeros, literal bare28 on481, and the bounded Basdahl33.087 cell on485; exact current-source replay.

- [G031 — Volume VI printed glyphs and free fonts](cases/G031/case.md):93 literal-glyph places; selected section witnesses, sixteen ordinary-beta corrections, thirteen reflected Ceres signs and exact original/target atom maps.

- [G032 — Volume VI qualified traces, page flags and restored notice](cases/G032/case.md): 33 page flags and four transcriber-note rows; ten individually read qualified mathematical places; complete 1827 notice restored in both translations with exact table mapping; four bounded original contents repairs from native and grey witnesses.

- [G030 — Volume VI prime atoms, raised contours and quoted-source provenance](cases/G030/case.md):39 notation places and A0018; actual article witnesses and occurrence maps for mixed contours; six current node comparisons; exact emitting-note/quotation ownership and756 source-file reconstructions.
