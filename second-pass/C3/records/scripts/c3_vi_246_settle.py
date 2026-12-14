#!/usr/bin/env python3
"""Settle the retained VI246 punctuation after both tight witness readings."""
import json, hashlib
from c3_records import OUT, append_tsv, add_place, read_tsv

D = OUT/'knowledge/CHEATSHEET/cases/G030'
p = D/'A0023_punctuation_inquiry.json'
j = json.loads(p.read_text())
assert not any(r['id']=='A0023' for r in read_tsv('PLACES_ADDED_BY_RUN.tsv'))
j['independent tight reader'] = 'root: actually opened both principal and matched-grey tight crops; confirms retained principal trace'
j['outcome'] = 'right as it stands'
j['translations'] = 'nothing changed'
p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
note = '''# A0023 — Leaf 246, row 19 punctuation

The broad principal crop initially gave vi_notation an impression of no comma between 94 and 15. The subsequent tight crop visibly resolves a detached low comma-like trace at that exact site. The matched grey row does not resolve that trace. Root and vi_notation both actually opened the tight principal and grey images. The current principal-based `94,\\ 15` is retained in all three editions. No punctuation intent or image-processing cause is assigned, and no source byte is changed.

The original provisional finding remains in the historical rendered-review row, with the explicit tight-crop correction in its follow-up. The exact current source fragments, offsets, image boxes and hashes are in [A0023_punctuation_inquiry.json](A0023_punctuation_inquiry.json). The tight principal image is [VI246-A0023-row19-principal.png](VI246-A0023-row19-principal.png); the matched grey image is [VI246-A0023-row19-grey.png](VI246-A0023-row19-grey.png).

Outcome: **right as it stands**. Translations: **nothing changed**. Primary reader: vi_notation. Independent checker: root.
'''
(D/'A0023_case.md').write_text(note)
source = j['exact current counterparts'][0]
evidence = j['finding']+' Root independently opened both tight witnesses and confirmed retention. Exact current original, English and German fragments and hashes are in G030/A0023_punctuation_inquiry.json.'
append_tsv('PLACES_ADDED_BY_RUN.tsv', {'id':'A0023','volume':'VI','scan page':'246',
    'file (under repo/)':source['file'],'line':str(source['line']),
    'kind':'punctuation witness inquiry during rendered comparison',
    'what the note says':evidence,'note file':'out/knowledge/CHEATSHEET/cases/G030/A0023_case.md'})
add_place('A0023',evidence,'right as it stands','nothing changed','vi_notation',checked='root')
append_tsv('VARIANTS.tsv',{'volume':'VI','scan page':'246','place':'Tafel IV, VI-s B column, row19, 94 and15',
    'principal visible':'Detached low comma-like trace between94 and15, resolved in the tight native crop.',
    'other witness':'IA:werkecarlf06gausrich, VI_grey_leaf0251_p241.jpg, our246/printed241; exact matched row in G030/VI246-A0023-row19-grey.png',
    'other reading':'94 and15 without a resolved intervening comma.',
    'decision':'Retain the principal-based comma already present in all three editions. The initial broad-crop no-comma impression is explicitly corrected by the actual tight principal view. No punctuation intent or image-processing cause is assigned. Both tight witnesses opened by vi_notation and root.',
    'place id':'A0023'})
rp=OUT/'reviews/VI/original/vi_notation_actual_review.json';review=json.loads(rp.read_text())
rr=next(r for r in review['readings'] if r['source leaf']==246)
follow=next(x for x in rr['follow-up comparisons'] if x.get('receipt')==p.relative_to(OUT).as_posix())
follow['receipt SHA-256']=hashlib.sha256(p.read_bytes()).hexdigest()
follow['outcome']='A0023 right as it stands; root independently checked both tight witnesses; no source mutation'
rp.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n')
print('A0023 settled with exact retained source and witness variant')
