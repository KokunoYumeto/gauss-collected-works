#!/usr/bin/env python3
"""Record reader-supplied, actually viewed PDF/native comparisons.

This utility does not view images or infer findings. Each invocation supplies
the exact images already opened and the reader's finding for one source leaf.
"""
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone
from c3_records import OUT, event


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def record(volume, edition, worker, leaf, pdf_images, native_images, finding,
           prior_native_receipts=(), extra_manifests=()):
    assert edition in ('original', 'english', 'german')
    assert worker and finding.strip() and pdf_images and native_images
    dest = OUT / 'reviews' / volume.replace('.', '') / edition
    manifest_path = dest / 'render_manifest.json'
    manifest = json.loads(manifest_path.read_text())
    pdf = OUT / manifest['PDF']
    pdf_hash = sha(pdf)
    assert pdf_hash == manifest['PDF SHA-256']
    regions = {Path(r['image']).name: r for r in manifest['regions']}
    for path in extra_manifests:
        extra = json.loads(Path(path).read_text())
        assert extra.get('PDF SHA-256', pdf_hash) == pdf_hash
        for r in extra['regions']:
            name = Path(r['image']).name
            assert name not in regions or regions[name] == r
            regions[name] = r
    actual_pdf = []
    for name in pdf_images:
        r = regions[Path(name).name]
        assert sha(OUT / r['image']) == r['SHA-256']
        actual_pdf.append(r)
    assert len({r['image'] for r in actual_pdf}) == len(actual_pdf)
    native = []
    for name in native_images:
        path = Path(name)
        path = path if path.is_absolute() else OUT / path
        native.append({'image': path.relative_to(OUT).as_posix(), 'SHA-256': sha(path)})
    assert len({r['image'] for r in native}) == len(native)
    priors = []
    for name in prior_native_receipts:
        path = Path(name)
        path = path if path.is_absolute() else OUT / path
        priors.append({'file': path.relative_to(OUT).as_posix(), 'SHA-256': sha(path)})
    path = dest / (worker + '_actual_review.json')
    data = json.loads(path.read_text()) if path.exists() else {
        'volume': volume, 'edition': edition, 'worker': worker,
        'PDF': manifest['PDF'], 'PDF SHA-256': pdf_hash,
        'scope': 'Only the listed actually opened PDF and native images are credited. Findings concern the selected marked regions and confer no whole-page reading credit.',
        'readings': []}
    assert data['PDF SHA-256'] == pdf_hash
    assert not any(r['source leaf'] == leaf for r in data['readings'])
    row = {'source leaf': leaf, 'actual PDF images': actual_pdf,
           'actual native images': native, 'prior actual native receipts': priors,
           'finding': finding, 'recorded UTC': datetime.now(timezone.utc).isoformat(timespec='seconds')}
    data['readings'].append(row)
    data['source leaves'] = sorted(r['source leaf'] for r in data['readings'])
    data['actual PDF image count'] = len({v['image'] for r in data['readings'] for v in r['actual PDF images']})
    data['actual native image count'] = len({v['image'] for r in data['readings'] for v in r['actual native images']})
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    event('C3-' + volume + '-' + edition.upper() + '-PDF-' + str(leaf) + '-' + worker,
          worker, finding + ' Actual image hashes and PDF identity: ' + path.relative_to(OUT).as_posix() + '. No whole-page credit.')
    return {'leaf': leaf, 'actual PDF images': len(actual_pdf), 'actual native images': len(native)}
