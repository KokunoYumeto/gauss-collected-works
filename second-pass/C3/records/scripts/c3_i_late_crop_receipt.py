"""Receipt for this bounded late-I scan review and its image files."""
from pathlib import Path
from PIL import Image
import hashlib,re,csv,collections
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'out/knowledge/CHEATSHEET/cases/C3_I_late'
places=list(csv.DictReader((ROOT/'out/PLACES_DONE.tsv').open(),delimiter='\t'))
late=[r for r in places if r['read by']=='i_flags_late']
assert len(late)==64
changing=[r for r in late if r['outcome'] in ('corrected','notation applied')]
pending=[r['id'] for r in changing if not r['checked by']]
text=r'''# C3 late Volume I review receipt

This review covers the 64 assigned English and German translation-comparison flags on scans 381–477. Each flag has its own local scan evidence in `PLACES_DONE.tsv` and `REPORT_EXCEPTIONS.md`; the readings do not certify complete pages. The 64 current outcomes are 50 exceptions, 11 corrections, 2 places right as they stand after paired repairs, and 1 notation application. All 12 text-changing primary places have an actual independent checker recorded.

The glyph findings are the 118 looped-beta positions listed by exact passage in G017: 113 local original corrections and 118 counterpart corrections in each target, plus the four-dot counterpart on scan 390. Seventeen of these positions are the additional upper scan 458 forms read after checkpoint 01; thirteen more are the scan 457 top-display and point III forms read during PDF review. G018 records the nine bounded bare-root counterpart forms on scans 127, 152 and 477 and the exact XeLaTeX node correspondence of their two argument forms. The current source slips and the scan 390 punctuation doubt were retained. All exact edits are in the change tables; the place-specific comparison exceptions retain their precise translated grammatical correspondence.

The following inventory identifies the image files of this review by hash and dimensions. Contact sheets and broad locator crops supply navigation only. Narrow crops cited by the place evidence supply the actual readings; the remaining saved crops retain neighboring context. The lower scan 425 list has been read in its two native-width halves. Individual findings and independent checker names remain attached to their place IDs.

## Image inventory

| File in this folder | Width | Height | SHA-256 | Role |
| --- | ---: | ---: | --- | --- |
'''
if pending:
 text=text.replace('All 12 text-changing primary places have an actual independent checker recorded.',f'{len(changing)-len(pending)} of the {len(changing)} text-changing primary places have an actual independent checker recorded; the added correction at '+', '.join(pending)+' awaits its additional independent reading.')
for p in sorted(D.iterdir()):
 if p.suffix.lower() not in ('.png','.jpg'):continue
 im=Image.open(p)
 role='navigation contact sheet' if p.name.startswith('locator_') else 'native crop; reading scope is the specifically cited passage'
 if im.width>1800 and p.suffix=='.png':role='broad locator crop; native-width reading is in the left/right halves'
 text+=f'| `{p.name}` | {im.width} | {im.height} | `{hashlib.sha256(p.read_bytes()).hexdigest()}` | {role} |\n'
text+='\n## Related rendered proof files\n\n'
for rel in ['knowledge/CHEATSHEET/cases/G017/beta_font_proof.png','knowledge/CHEATSHEET/cases/G018/bare_root_box_proof.tex','knowledge/CHEATSHEET/cases/G018/bare_root_box_proof.log','knowledge/CHEATSHEET/cases/G018/bare_root_box_proof.pdf']:
 p=ROOT/'out'/rel
 text+=f'- `{rel}` — SHA-256 `{hashlib.sha256(p.read_bytes()).hexdigest()}`.\n'
(D/'REVIEW_RECEIPT.md').write_text(text)
print('Wrote image hashes and bounded-review verdict to',D/'REVIEW_RECEIPT.md')
