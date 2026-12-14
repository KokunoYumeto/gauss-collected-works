"""Root's explicit IV readings; no image selection or reading is automatic."""
import json
from pathlib import Path
from c3_records import OUT, event
from c3_record_pdf_review import record, sha

CASE = OUT / 'knowledge/CHEATSHEET/cases/G028'
ADDED = CASE / 'root_additional_native_pdf_contexts.json'


def native(leaf, names, finding):
    data = json.loads(ADDED.read_text()) if ADDED.exists() else {
        'volume': 'IV', 'worker': 'root',
        'scope': 'Only actually opened native crops; targeted contexts, no whole-page credit.',
        'leaves': []}
    assert not any(r['leaf'] == leaf for r in data['leaves'])
    assert names and finding
    images = []
    for name in names:
        path = CASE / name
        images.append({'image': path.relative_to(OUT).as_posix(), 'SHA-256': sha(path)})
    data['leaves'].append({'leaf': leaf, 'actual images': images, 'finding': finding})
    ADDED.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    event('C3-IV-NATIVE-PDF-PREP-' + str(leaf), 'root', finding +
          ' Exact actually viewed image hashes: ' + ADDED.relative_to(OUT).as_posix() + '.')


def pdf(leaf, names, finding, extra_manifests=()):
    images, priors = [], []
    for name in ('root_early_zero_readings.json', 'root_encountered_beta_readings.json',
                 'root_prime_second_readings.json', 'root_additional_native_pdf_contexts.json'):
        path = CASE / name
        if not path.exists():
            continue
        data = json.loads(path.read_text())
        matched = [r for r in data['leaves'] if r['leaf'] == leaf]
        if not matched:
            continue
        priors.append(path)
        for r in matched:
            for entry in r['actual images']:
                full = entry['image'] if isinstance(entry, dict) else (CASE / entry).relative_to(OUT).as_posix()
                if full not in images:
                    images.append(full)
    if any('-review-native' in name for name in images):
        priors.append(CASE / 'original_review_native_contacts.json')
    return record('IV', 'original', 'root', leaf, names, images, finding,
                  prior_native_receipts=priors, extra_manifests=extra_manifests)
