"""Bind only iv_pages' earlier actual native views to explicit PDF views.

The caller supplies the PDF images actually opened and the visual finding.
No images are opened and no visual findings are inferred by this helper.
"""
import json
from pathlib import Path
from c3_record_pdf_review import record as record_pdf

OUT = Path(__file__).resolve().parents[1]
G = 'knowledge/CHEATSHEET/cases/G028/'
RECEIPTS = [
    G + 'IV_LATE_RAISED_SECOND_iv_pages.json',
    G + 'IV_EARLY_RAISED_SECOND_iv_pages.json',
    G + 'IV_ENCOUNTERED_BETA_SECOND_iv_pages.json',
    G + 'IV_EARLY_ENCOUNTERED_BETA_SECOND_iv_pages.json',
    'reviews/IV/german/native_preparation_iv_pages.json',
]

def native_map():
    result = {}
    def add(leaf, image, receipt):
        image = image.removeprefix('out/')
        if '/' not in image:
            image = G + image
        row = result.setdefault(int(leaf), {'images': [], 'receipts': []})
        if image not in row['images']:
            row['images'].append(image)
        if receipt not in row['receipts']:
            row['receipts'].append(receipt)
    for receipt in RECEIPTS:
        data = json.loads((OUT / receipt).read_text())
        if receipt.endswith('native_preparation_iv_pages.json'):
            for row in data['readings']:
                for image in row['actual native images']:
                    add(row['source leaf'], image['image'], receipt)
        elif 'observations' in data:
            for row in data['observations']:
                add(row['leaf'], row['actually opened image'], receipt)
        else:
            for row in data['actually opened images']:
                add(row['leaf'], row['image'], receipt)
    return result

def record(leaf, pdf_images, finding):
    row = native_map()[leaf]
    return record_pdf('IV', 'german', 'iv_pages', leaf, pdf_images,
                      row['images'], finding, row['receipts'])

if __name__ == '__main__':
    plan = json.loads((OUT / 'analysis/IV_pdf_review_plan.json').read_text())
    rows = native_map()
    missing = sorted(set(plan['assignments']['german/iv_pages']) - set(rows))
    assert not missing, missing
    print('Every assigned leaf has previously actually opened native images. No PDF comparison credit is created by this check.')
