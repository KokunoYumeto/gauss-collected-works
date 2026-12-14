"""Record actual G019 image readings and the bounded diagram decisions."""
from pathlib import Path
import csv
import hashlib
import json
import re
import sys
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c3_records as r

ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / 'out/knowledge/CHEATSHEET/cases/G019'
assert not any(p['id'] in ('D0050','D0051','D0052') for p in r.read_tsv('PLACES_DONE.tsv'))
unopened = {'II327_diamond_grey.png', 'II327_decident_context_native2x.png'}
rows = []
for path in sorted(CASE.glob('*.png')):
    with Image.open(path) as im:
        width, height = im.size
    assert width <= 1800, (path, width)
    name = path.name
    witness = 'Göttingen 1863 impression' if name.startswith('II1863') else ('1876 same-copy grey' if 'grey' in name else '1876 principal')
    page = re.search(r'p(\d+)', name).group(1) if name.startswith('II1863') else re.match(r'II(\d+)', name).group(1)
    status = 'actually opened; bounded figure, label or surrounding-line reading'
    reader = 'ii_figures'
    if name in unopened:
        status = 'generated, not opened by ii_figures; unused in this case proof'
        reader = ''
    elif name == 'II1863_p317_right_primes16x.png':
        status = 'actually opened exploratory crop; clipping superseded by complete right_label12x crop'
    rows.append({'image':name, 'witness':witness, 'page kind':'printed' if name.startswith('II1863') else 'scan',
                 'page':page,'width':width,'height':height,'SHA-256':hashlib.sha256(path.read_bytes()).hexdigest(),
                 'read by':reader,'reading extent':status})
with (CASE/'native_crop_receipt.tsv').open('w',newline='',encoding='utf-8') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n'); writer.writeheader(); writer.writerows(rows)
sources=json.loads((ROOT/'scratch/II_1863/sources.json').read_text())
(CASE/'comparator_sources.json').write_text(json.dumps(sources,indent=2)+'\n')

r.append_tsv('VARIANTS.tsv',[
 {'volume':'II','scan page':'327','place':'Article 15, right interior class label in the diamond',
  'principal visible':r'Upper \(F\) has two strokes, left one, lower none; the right raised patch is joined in both native and same-copy grey and its separated stroke count is locally concealed.',
  'other witness':'Göttingen 1863, PPN23599524X, printed317, image00000321; https://images.sub.uni-goettingen.de/iiif/image/gdz:PPN23599524X:00000321/full/full/0/default.png; SHA256 d6f8f6ae1e4fab09cd5a7ba58850eaa396bc0d64ad69f6f0259f408fbca74635',
  'other reading':'G019/II1863_p317_right_label12x.png: two descending feet separated by an interior white channel in the joined left pair, plus a separate rightmost stroke. The complete wider labels crop confirms upper two and left one.',
  'decision':r'Retain the existing right \(F^{\prime\prime\prime}\); exact three-prime count settled by the separate impression. Root and ii_notation independently read the complete comparison crop. The local 1876 concealment is explicitly retained in the evidence.',
  'place id':'D0051'},
 {'volume':'II','scan page':'320','place':'Hexakisoctaeder diagonal from lower-left vertex to centre',
  'principal visible':'Native and same-copy grey 6x crops show a short upward-left bent branch attached to the diagonal.',
  'other witness':'Göttingen 1863, PPN23599524X, printed310, image00000314; https://images.sub.uni-goettingen.de/iiif/image/gdz:PPN23599524X:00000314/full/full/0/default.png; SHA256 d9daae48df2fc6265479cc5f3d28011aea9b459144038710ee1a7439ec62d6fa',
  'other reading':'G019/II1863_p310_hexakis2x.png shows the matching straight diagonal without a bent branch at that site.',
  'decision':'Retain the existing qualified omission in the vector drawing. The comparison records physical presence and absence; printing intent remains qualified. Root independently read both principal and grey crops and the comparator.',
  'place id':'D0052'},
 {'volume':'II','scan page':'369','place':'Detached point immediately below final lattice row, between columns five and six',
  'principal visible':'A separate dot is present beneath the final row in both native and same-copy grey; a farther small margin speck is also visible. The 165 grid positions were counted separately.',
  'other witness':'Göttingen 1863, PPN23599524X, printed359, image00000363; https://images.sub.uni-goettingen.de/iiif/image/gdz:PPN23599524X:00000363/full/full/0/default.png; SHA256 7e7e70266ff6f63402a7488f6705cc356030a8e43a41a174ac564293c5294b54',
  'other reading':'G019/II1863_p359_below_native.png has an empty band at the matching immediate below-row site.',
  'decision':'Retain the existing qualified omission of the detached point. Its absence at the matching comparator site does not settle printing intent. Root independently read the two 1876 crops and the 1863 band.',
  'place id':'D0052'},
])
r.add_place('D0050',r'All eight editable assets were compared with native figures on scans 320,326,327,328,332,334,369 and their adjacent lines: triangle/Hexakisoctaeder, boundary diamonds, both class diagrams, article18 schemata, article20 triangle and four lattices. The six scan320 region beta glyphs and the adjacent \(\alpha<\varbeta<\gamma\) have an upper loop with a rounded lower body; seven exact glyph substitutions were carried to original and both targets, with one shared glyph definition per edition. Figure topology, coordinates, labels, rings, stars and source-visible major gaps are accounted for in G019/case.md and native_crop_receipt.tsv. Root independently read the seven changed native glyph positions; actual counterpart verification follows in its check event.',
            'corrected','carried into English and German','ii_figures')
r.add_place('D0051',r'The principal and same-copy grey article15 right label have a fused raised patch; the separate 1863 printed317 complete 12x crop resolves three strokes: two feet within a joined left pair plus a separated right stroke. Upper two, left one and lower zero also agree. Existing \(F^{\prime\prime\prime}\) is retained. The personally read scan328 triangle literally has \((\frac14+\frac34i)m\); scan332 lower small right schema has \(\frac12\) alone. G019 gives exact witnesses, hashes and native crop locators; root independently confirmed the full 1863 label reading.',
            'settled by the second witness','nothing changed','ii_figures',checked='root')
r.add_place('D0052',r'Across six native lattice row crops, fifteen rows of eleven positions give 165 grid positions; stars occur at rows/columns \((1,4),(7,10),(9,10),(13,4)\), circles at \((3,2),(5,4),(5,8),(7,2),(11,4),(13,8)\). The detached dot below the final row and the bent branch on scan320 both appear in principal and same-copy grey; their matching 1863 sites show an empty below-row band and straight diagonal. The existing note qualifies printing intent, and that qualification and vector omission remain. Root independently read all six physical-mark comparison crops; the exact scope and hashes are in G019.',
            'right as it stands','nothing changed','ii_figures',checked='root')
r.event('D0051','root',
        'Independent visual reading reported to ii_figures: the complete G019/II1863_p317_right_label12x.png has two descending feet separated by an interior white channel within the joined left pair plus a separate third right stroke. The wider 4x label crop confirms upper two and left one. Native and same-copy grey remain locally fused at the right label; three is settled by this explicitly identified 1863 impression.')
r.event('D0052','root',
        'Independent visual reading reported to ii_figures: native/grey II320 bent-stroke crops show an upward-left branch on the lower-left-to-centre diagonal; the 1863p310 crop shows that diagonal without the branch. Native/grey II369 below-row crops show a dot between bottom columns five and six plus a farther speck; the 1863p359 band is empty at the matched immediate below-row site. Existing printing-intent qualification retained. This check covers those six comparison crops.')
r.append_tsv('knowledge/CHEATSHEET/CASES.tsv',{'case':'G019','volume':'II','scan page':'320,326,327,328,332,334,369','printed page':'310,316,317,318,322,324,359','kind':'Eight editable figures, looped beta, joined primes and detached marks','files':'cases/G019/case.md; cases/G019/native_crop_receipt.tsv; cases/G019/beta_edit_receipt.json; cases/G019/comparator_sources.json','decision':'Seven scan320 beta glyphs corrected in all three editions; right scan327 triple-prime settled by 1863; literal fractions, 165 lattice positions and qualified detached-mark omissions retained.','checked by':'root (seven beta native readings; right class label; six mark-comparison crops); ii_notation (class label)','written by':'ii_figures'})
r.append_markdown('knowledge/CHEATSHEET/INDEX.md',
 r'| [G019](cases/G019/case.md) | II, 320, 326–328, 332, 334, 369 | Eight editable figures, looped beta, joined primes and detached marks | Seven beta glyphs corrected in all three editions; 1863 resolves the right triple-prime; literal fractions, 165 grid positions and qualified mark omissions retained. |'+'\n')
provenance='\n## C3 Volume II: separate 1863 figure comparison (G019)\n\n'
provenance+='The principal 1876 witness and its supplied grey rendering photograph the same copy. For the joined right class label and the two noted detached marks, ii_figures retrieved the separate Göttingen 1863 impression, catalogue https://gdz.sub.uni-goettingen.de/de/id/PPN23599524X and manifest https://manifests.sub.uni-goettingen.de/iiif/presentation/PPN23599524X/manifest. Only printed pages 310, 317 and 359 were retrieved. All three native PNGs are 2976×4024; full downloaded pages remain outside out/. Exact sources:\n\n'
for source in sources:
    provenance+=f"- Printed page {source['printed page']}, image {source['image index']}: {source['URL']}; {source['bytes']} bytes; SHA-256 `{source['SHA-256']}`.\n"
provenance+='\nG019 records the actual bounded crops, reader identities and hashes. The 1863 right label resolves three raised strokes. The two other comparisons establish local presence/absence while the existing printing-intent qualification is retained. Root independently read the complete right-label crop and the six detached-mark comparison crops.\n'
r.append_markdown('OPEN_DECISIONS.md',provenance)
r.event('C3-II-G019-FIGURES','ii_figures',
        f'Finished all eight native figure readings for D0050–D0052. Retained {len(rows)} bounded G019 PNG assets; {sum(bool(v["read by"]) for v in rows)} were actually opened by ii_figures, including one explicitly superseded clipped exploratory crop; two generated images receive no opening credit. Hash/dimension receipt and exact separate-impression source metadata recorded. Seven source-glyph substitutions per edition are the only figure/body edits by this worker. No whole-page certification.')
print({'crops':len(rows),'actually_opened':sum(bool(v['read by']) for v in rows),'places_recorded':['D0050','D0051','D0052']})
