# Table-Number Audit: Small Digit CNNs, Scripts, Logs, and Provenance

On 24 December 2026, while auditing the numerical tables across all fourteen books of Carl Friedrich Gauss's *Werke* (`178,645` table numbers), **Claude Opus 5.6 at effort max** (session `fork 1`, `local_5c7e951b`) wrote and trained two 3-fold ensembles of small PyTorch convolutional neural networks directly on the figures of these volumes, combined them with mathematical smoothness/sum/coordinate checks, and verified flagged disagreements against enlarged scan crops.

This folder preserves the trained PyTorch checkpoints, training logs, scripts, and per-entry correction logs so anyone working on historical mathematical tables can inspect, verify, or adapt the same workflow.

## 1. Summary of Results

- **Scope:** `178,645` numerical table cells across all 14 books (`I`–`XII`, incl. `X.1`, `X.2`, `XI.1`, `XI.2`).
- **Corrections verified against the scans (`logs/numfix_log.tsv`, `217` entries):**
  - **`125`** misread figures corrected (`102` in Volume IV, `7` in VII, `5` in II, `5` in IX, `3` in III, `3` in V).
  - **`92`** lost decimal points restored (`30` in XI.1, `23` in V, `18` in VI, `15` in IV, `3` in VII, `2` in III, `1` in IX).
- **Misprints of the original print bracketed in Modern German and English (`logs/brackets_log.tsv`, `37` entries):** `15` in VII, `12` in V, `8` in VI, `1` in II, `1` in IX (e.g. `1.[3]2840`; originals stay faithful to the print).
- **Honest scope limits:**
  - About `95%` of table cells agreed with the CNN reading; clear disagreements were inspected on enlarged scan crops by Claude Opus 5.6 at effort max.
  - In Volume IV, directions on pp. 451–480 were recomputed from coordinates on pp. 415–445, and every cell not confirmed by the network was inspected.
  - Outside Volume IV, about **`7,500`** table numbers were neither confirmed by the network nor all inspected individually (`scripts/look/unver.py`).
  - Formulas that nobody marked were not re-checked by this pipeline.

## 2. How the Self-Supervised 3-Fold Digit CNN Pipeline Works

Instead of labeling digits by hand, the pipeline bootstraps training labels from the existing LaTeX transcription and isolates test pages strictly by page fold:

1. **Connected-component glyph extraction (`scripts/tool/digits_img.py`, `digits_img2.py`):** Renders 14-volume scan crops, extracts connected components and bounding boxes `(w, h)`, and generates candidate splits for wide glyphs (two or three touching digits).
2. **Line/cell alignment (`digits_geo.py`, `digits_fit.py`, `digits_cells.py`, `digits_tokens.py`, `digits_list.py`):** Matches scan glyph rows to LaTeX table cells to harvest self-supervised `(glyph_image, box_features, digit_label)` pairs (`own.npz`), leaving out labels strongly contradicted by round 1 and overly wide glyphs (`width > 1.55 * median_width`).
3. **Architecture (`scripts/tool/digits_net.py`, `Net`):**
   - 5 `Conv2d` + `BatchNorm2d` + `ReLU` layers (`1 -> 32 -> 32 -> pool -> 64 -> 64 -> pool -> 96 -> pool`) on normalized 1-channel glyph bitmaps, concatenated with 2 normalized bounding-box features `(height/64, width/64)`.
   - Classifier head: `Linear(96*25 + 2, 160) -> ReLU -> Dropout(0.25) -> Linear(160, 11)` (`0`–`9` plus class `10` = non-digit / other glyph).
   - Size: `2,041,419` bytes (~2.0 MB) per checkpoint (`state_dict`).
4. **Strict out-of-fold page splitting:** Every page is assigned to `fold = (page * 7 + vol) % 3`. Each network `net_f.pt` trains only on `fold != f` (6 epochs, `AdamW`, `OneCycleLR`, batch size `2048`, random `[-2, +2]` px shift augmentation, label smoothing `0.02`, mixed precision `torch.autocast('cuda')`) and scores **only pages it never saw during training**.
5. **Touching-digit splitting (`digits_net.py use`):** Wide connected components (`> 1.6x` median page digit width) are evaluated both whole and split into 2 or 3 parts; if the split scores higher, the parts replace the fused blob.
6. **Mathematical cross-checks (`coltest.py`, `smooth.py`, `smooth5.py`, `sums.py`, `diffs.py`):** Independent finite-difference smoothness, column-sum, and coordinate-to-direction recomputation checks catch defects that look clean visually (such as three broken `0`s in Volume VII that printed like `6`).
7. **Visual crop verification & atomic multi-text edits (`crops.py`, `strongsheet.py`, `numfix.py`, `brackets.py`):** Flagged cells are rendered side by side with neighboring cells for scan verification before applying changes atomically across reading editions and archive texts.

## 3. Training Metrics & Checkpoints (RTX 4080 SUPER)

| Round | Training Set (`digits_net.py train`) | Wall Time (3 folds) | Unseen-Page Fold 0 | Unseen-Page Fold 1 | Unseen-Page Fold 2 |
|---|---|---:|---:|---:|---:|
| Round 1 (`models/round1/`) | `621,078` digits + `310,539` other glyphs (`3,582` noisy labels dropped) | `~459 s` (`159s` + `300s`) | `98.850%` | `99.417%` | `98.689%` |
| Round 2 (`models/round2/`) | `648,884` digits + `324,442` other glyphs (`15,498` noisy labels dropped) | `469 s` (`7m 49s`) | `99.621%` | `99.614%` | `99.480%` |

### Checkpoint Checksums

| File | Bytes | SHA-256 |
|---|---:|---|
| `models/round1/net_0.pt` | `2,041,419` | `f57e459027135aefd2c85f7074c7a7f02061d25111efe07bb283bced98969e38` |
| `models/round1/net_1.pt` | `2,041,419` | `b2d0248953f262242ae87bf218a1785056ab1aa70f799471ba70903419ef4985` |
| `models/round1/net_2.pt` | `2,041,419` | `77412eed128d4f8f083379f25b2a127c75467b3512ddb4b3a9ba89f8d939633f` |
| `models/round2/net_0.pt` | `2,041,419` | `c9479c0c09d2ea5a26f207ac5b416c733229eadf18de208ba538dc23fb29e897` |
| `models/round2/net_1.pt` | `2,041,419` | `20e6b6f37957b6003f84c4f4fa624d6e3eb138768c27a416440e2bc32502e57f` |
| `models/round2/net_2.pt` | `2,041,419` | `273032fd124310e64c00181d79843d4349f1cc77fa0abd9cfdad3313ec4076fc` |

## 4. Contents & Portability Notes

- `models/round1/`, `models/round2/`: PyTorch `state_dict` checkpoints (`net_0..2.pt`) and raw training logs (`net_train*.log`).
- `logs/numfix_log.tsv`, `logs/brackets_log.tsv`, `logs/count.json`: full audit logs of all `217` table fixes and `37` bracketed print misprints.
- `scripts/tool/`, `scripts/look/`: the exact Python and shell scripts authored by Claude Opus 5.6 (effort max), with local machine paths replaced by the `GAUSS_WORK` / `GAUSS_SCANS` environment variables.
- **Excluded bulk intermediates (off GitHub by size):** The raw 18 GB per-page glyph bitmaps were deleted after the audit (reproducible from GDZ scans via `scripts/tool/digits_img2.py`); the intermediate `own.npz` arrays and `cells_*.json` / `geo_*.json` alignment tables (`~122 MB` zipped) are archived separately with the project's OCR training-data backup.

## 5. Provenance & Rights

- **Model & session:** Claude Opus 5.6 (Anthropic) at effort max (session `fork 1`, `local_5c7e951b`), 24 December 2026; packaged and published with path sanitization and SHA-256 verification on 25 December 2026.
- **License:** Dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
