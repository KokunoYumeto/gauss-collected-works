"""Record actual English PDF/native image comparisons supplied by ii_pages.

No image is credited by discovery, hashing, rendering, or extraction. Call
record only after the named images have actually been opened and compared.
"""
from pathlib import Path
import hashlib
import json
import sys

sys.path.insert(0, str(Path(__file__).parent))
from c3_records import OUT, event

DEST = OUT / 'reviews/II/english'
RECORD = DEST / 'ii_pages_review.json'
RECEIPT = DEST / 'ii_pages_receipt.md'
MANIFEST = DEST / 'render_manifest.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(data):
    RECORD.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    complete = sum(row['status'] == 'reviewed' for row in data['leaves'])
    lines = ['# Volume II English notation review — ii_pages\n\n',
             f"Status: {complete} of {len(data['leaves'])} assigned source-leaf comparisons recorded. "
             'Only the exact images listed beneath a completed finding receive viewing credit. '
             'The findings concern the named mathematical scopes; no whole-source-page reading '
             'credit is asserted.\n\n',
             '## Build binding\n\n',
             f"- PDF: `{data.get('PDF') or 'pending'}`.\n",
             f"- PDF SHA-256: `{data.get('PDF SHA-256') or 'pending'}`.\n",
             f"- Shared render-manifest SHA-256: `{data.get('render manifest SHA-256') or 'pending'}`.\n\n",
             'The machine record [ii_pages_review.json](ii_pages_review.json) contains every viewed '
             'image hash, exact final notation fragments, and the bounded local glyph-change rows.\n\n',
             '## Leaf findings\n\n']
    for row in data['leaves']:
        lines += [f"### Source leaf {row['source leaf']}\n\n", row['target scope'] + '\n\n',
                  f"**{row['status']}.** {row.get('finding') or 'Comparison pending.'}\n\n"]
        for field in ['viewed PDF images', 'viewed native images']:
            lines.append(field.capitalize() + ':\n\n')
            assets = row[field]
            if not assets:
                lines.append('None recorded.\n\n')
                continue
            for asset in assets:
                path = Path(asset['image'])
                target = path.name if field == 'viewed PDF images' else '../../../' + path.as_posix()
                lines.append(f"- [{path.name}]({target}), SHA-256 `{asset['SHA-256']}`.\n")
            lines.append('\n')
    RECEIPT.write_text(''.join(lines))


def bind():
    data = json.loads(RECORD.read_text())
    manifest = json.loads(MANIFEST.read_text())
    assert sha(OUT / manifest['PDF']) == manifest['PDF SHA-256']
    assert data['PDF SHA-256'] in (None, manifest['PDF SHA-256'])
    for row in data['leaves']:
        bands = [x for x in manifest['regions'] if x['source leaf'] == row['source leaf']]
        assert bands, row['source leaf']
        row['PDF bands to open'] = bands
        if row['status'] != 'reviewed':
            row['status'] = 'pending actual comparison'
    data['PDF'] = manifest['PDF']
    data['PDF SHA-256'] = manifest['PDF SHA-256']
    data['render manifest SHA-256'] = sha(MANIFEST)
    data['status'] = 'stable PDF bound; actual comparisons in progress'
    save(data)
    return data['PDF SHA-256'], sum(len(row['PDF bands to open']) for row in data['leaves'])


def record(leaf, pdf_images, native_images, finding):
    data = json.loads(RECORD.read_text())
    assert data['PDF SHA-256'] and sha(OUT / data['PDF']) == data['PDF SHA-256']
    assert sha(MANIFEST) == data['render manifest SHA-256']
    row = next(r for r in data['leaves'] if r['source leaf'] == leaf)
    assert row['status'] != 'reviewed', leaf
    assert finding.strip()
    expected_pdf = {Path(x['image']).name: x for x in row['PDF bands to open']}
    assert set(pdf_images) == set(expected_pdf), (leaf, 'PDF image list mismatch')
    expected_native = {Path(x['image']).name: x for x in row['native evidence to reopen']}
    assert set(native_images) == set(expected_native), (leaf, 'native image list mismatch')
    viewed_pdf = []
    viewed_native = []
    for names, expected, target in [(pdf_images, expected_pdf, viewed_pdf),
                                    (native_images, expected_native, viewed_native)]:
        for name in names:
            asset = expected[name]
            assert sha(OUT / asset['image']) == asset['SHA-256']
            target.append({'image': asset['image'], 'SHA-256': asset['SHA-256']})
    row['viewed PDF images'] = viewed_pdf
    row['viewed native images'] = viewed_native
    row['finding'] = finding
    row['status'] = 'reviewed'
    if all(r['status'] == 'reviewed' for r in data['leaves']):
        data['status'] = 'all twenty assigned comparisons recorded'
    save(data)
    event('C3-II-EN-PDF-' + str(leaf), 'ii_pages',
          'Actual English PDF/native comparison, stable PDF SHA-256 ' + data['PDF SHA-256'] + '. '
          + finding + ' PDF images actually opened: ' + ', '.join(pdf_images)
          + '. Native images actually opened: ' + ', '.join(native_images)
          + '. Hashes and exact image paths are in reviews/II/english/ii_pages_review.json. '
          'No whole-source-page reading credit is asserted.')
