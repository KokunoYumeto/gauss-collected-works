# Volume VI final PDF geometry and image comparison

All current manifests cover the final 180 selected source leaves. The historical metadata snapshot preserves every earlier manifest and worker receipt as exact UTF-8 text, every old image hash and the old PDF geometry. No duplicate old PDF or image tree was created. Historical actual-reading receipts remain unchanged.

## Current PDFs

| Edition | Pages | SHA-256 |
|---|---:|---|
| original | 1114 | `883171e250d76d48f44bb98d9c8e29a6a5353a133c7735f79f2779ec791803c0` |
| english | 1182 | `ce984545c32aea32ae81320411d07f34601a8b4946658409a9b9f19085f8004c` |
| german | 1223 | `ac6cfc8bceb8fd6352245588c774e677b946e852e8827f84bcaf844ac4736c87` |

## Exact comparison

| Edition | Current generated images | Earlier actual identities carried | Earlier actual identities requiring a new view | New source-leaf bands |
|---|---:|---:|---:|---:|
| original | 1009 | 315 | 4 | 20 |
| english | 975 | 409 | 4 | 16 |
| german | 986 | 308 | 8 | 15 |

An earlier reading carries only where the current PNG bytes and the complete recorded geometry are identical. Render scale, color mode and PNG resolution are preserved. The English 288/296 details retain their 600 dpi metadata; the original 54/93 tight crops retain their 504 dpi scale. The full machine result names every image and its old/current geometry and hashes.

All four source-53 regions in each edition, twelve in total, remain identical in geometry and PNG bytes after A0021. The source-466 letter and source-642 note supplements remain in the comparison. The five new source leaves are 154, 157, 159, 160 and 162; their new bands require actual review. The nine known changed/new contexts also include 16, 164, 168 and 228, including any changed cell outside an earlier selected image.

## Earlier viewed regions requiring a final view

- `reviews/VI/english/s0163_pdf0161_note11_vi_pages.png`
- `reviews/VI/english/s0164_pdf0161_band01.png`
- `reviews/VI/english/s0164_pdf0161_band02.png`
- `reviews/VI/english/s0228_pdf0242_band02.png`
- `reviews/VI/german/s0016_pdf0016_band01.png`
- `reviews/VI/german/s0163_pdf0166_band01.png`
- `reviews/VI/german/s0163_pdf0166_band02.png`
- `reviews/VI/german/s0164_pdf0166_band01.png`
- `reviews/VI/german/s0164_pdf0167_band01.png`
- `reviews/VI/german/s0168_pdf0170_band02.png`
- `reviews/VI/german/s0168_pdf0171_band01.png`
- `reviews/VI/german/s0228_pdf0250_band02.png`
- `reviews/VI/original/s0016_pdf0015_band02.png`
- `reviews/VI/original/s0164_pdf0163_band01.png`
- `reviews/VI/original/s0168_pdf0167_band02.png`
- `reviews/VI/original/s0228_pdf0250_band01.png`

Page counts and page geometry are unchanged. The exact native-destination movements are recorded in the machine result: zero in original, one in English and three in German. Current main bands were recomputed from those final destinations. Fixed-geometry supplements were rerendered and their changed pixels are explicitly listed.

This is a computational correspondence and supplies no new visual or whole-page reading credit. Root, vi_pages and vi_glyphs are performing the assigned final native/PDF comparisons. The release gate remains pending their actual receipts. C3 Telegram001 retains this substantive comparison, the historical metadata and current PDFs/logs; reproducible images and obsolete build copies remain outside later checkpoints.
