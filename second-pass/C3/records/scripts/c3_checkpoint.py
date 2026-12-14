#!/usr/bin/env python3
"""Stream the current continuation under C3 Telegram001 into <=95 MiB parts.

Current edition sources and their build inputs are complete, including inherited
sources. Other unchanged attachments remain supplied by the attachments. Source
reading notes, working proofs and certificates stay; reproducible page images,
obsolete build copies and auxiliary caches stay outside the package.
"""
import argparse
import csv
import hashlib
import pathlib
import re
import zipfile
import json

from c3_records import ROOT, OUT
from c3_build import resource_measurement

LIMIT = 95 * 1024 * 1024
EDITION_INPUT_SUFFIXES = {'.tex', '.bib', '.png', '.jpg', '.jpeg', '.pdf', '.eps',
                          '.svg', '.ttf', '.otf', '.sty', '.cls', '.bst', '.py',
                          '.ps1', '.sh'}


def useful_c3_path(path, rel):
    parts = pathlib.PurePosixPath(rel).parts
    if '__pycache__' in parts or path.suffix in {'.pyc', '.zip', '.aux', '.out', '.xdv', '.lock'}:
        return False
    if any(part.startswith('before_') for part in parts) and rel.startswith('out/reviews/'):
        return path.name == 'RETENTION.md'
    if any(part.startswith('failed_') for part in parts) and rel.startswith('out/builds/'):
        return path.suffix in {'.json', '.md'}
    # Native crop coordinates/hashes and actual readings remain in their notes;
    # input scans and all rendered/cropped page images are reproducible sources.
    if path.suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp'} and not rel.startswith(('out/repo/', 'out/api_translations/')):
        return False
    if rel.startswith('out/builds/') and path.name.startswith('pass_'):
        return False
    return True


def effective_edition_inputs():
    """One current copy at each edition path; overlay wins byte for byte."""
    result = {}
    for tree in ('repo', 'api_translations'):
        for base in (ROOT / tree, OUT / tree):
            if not base.exists():
                continue
            for path in sorted(base.rglob('*')):
                if path.is_file() and path.suffix.lower() in EDITION_INPUT_SUFFIXES:
                    result['out/' + tree + '/' + path.relative_to(base).as_posix()] = path
    # The named finish and scan/render tools remain concrete runnable files.
    for path in sorted((ROOT / 'tools').rglob('*')):
        if path.is_file() and path.suffix in {'.py', '.sh'}:
            result['tools/' + path.relative_to(ROOT / 'tools').as_posix()] = path
    return result


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for data in iter(lambda: f.read(1024 * 1024), b''):
            h.update(data)
    return h.hexdigest()


def retired_review_assets(checkpoint_number):
    """Return only explicitly receipted path/hash pairs past their first save.

    A changed image at the same path has a different hash and is retained by the
    caller. The manifest does not authorize deleting files or changing sources.
    """
    manifest = OUT / 'REVIEW_RETENTION.tsv'
    retired = {}
    if not manifest.exists():
        return retired
    with manifest.open(newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            if row['retention'] != 'retire after first checkpoint':
                continue
            first = int(row['first checkpoint number'])
            if checkpoint_number is not None and checkpoint_number <= first:
                continue
            rel = row['path']
            path = pathlib.PurePosixPath(rel)
            if (path.is_absolute() or '..' in path.parts or path.parts[0] != 'out'
                    or path.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp')):
                raise ValueError('Invalid explicit review-retirement path: ' + rel)
            digest = row['SHA-256']
            if not re.fullmatch(r'[0-9a-f]{64}', digest) or rel in retired:
                raise ValueError('Invalid or duplicate review-retirement hash: ' + rel)
            retired[rel] = digest
    return retired


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--name', required=True)
    args = ap.parse_args()
    if not args.name.startswith('GAUSS_STANDARD_CHECK_C3_') or '/' in args.name:
        raise ValueError('Use the required checkpoint/final basename without .zip')
    resource_measurement('streaming ' + args.name)
    baseline = {}
    for manifest, field in [('MANIFEST.tsv', 'sha256'), ('MANIFEST_C3.tsv', 'SHA-256')]:
        for row in csv.DictReader((ROOT / manifest).open(), delimiter='\t'):
            baseline[row['path']] = row[field]
    original_hashes = set(baseline.values())
    number_match = re.search(r'_checkpoint_(\d+)$', args.name)
    checkpoint_number = int(number_match.group(1)) if number_match else None
    retired = retired_review_assets(checkpoint_number)
    retired_count = 0
    files = []
    effective = effective_edition_inputs()
    continuation_manifest = OUT / 'analysis' / 'checkpoint_current_sources.json'
    continuation_manifest.write_text(json.dumps({
        'policy': 'GAUSS_STANDARD_CHECK_C3_in_001.md, received 2026-12-13T21:09:03Z',
        'rule': 'All current edition TeX and build-input files; out overlay wins; unchanged attached analytical tables stay in their supplied package.',
        'files': [{'archive path': rel, 'workspace source': source.relative_to(ROOT).as_posix(),
                   'SHA-256': sha(source), 'bytes': source.stat().st_size}
                  for rel, source in sorted(effective.items())]
    }, ensure_ascii=False, indent=2) + '\n')
    for path in sorted(OUT.rglob('*')):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel in effective or not useful_c3_path(path, rel):
            continue
        # This superseded review first appears in checkpoint02. Its receipt
        # remains; later checkpoints retain the current build and review.
        if ('out/reviews/I/before_457_fix/' in rel
                and path.name != 'RETENTION.md'
                and (checkpoint_number is None or checkpoint_number > 2)):
            continue
        if ('out/reviews/II/before_353_fix/' in rel
                and path.name != 'RETENTION.md'
                and (checkpoint_number is None or checkpoint_number > 3)):
            continue
        if ('out/reviews/III/before_333_fix/' in rel
                and path.name != 'RETENTION.md'
                and (checkpoint_number is None or checkpoint_number > 5)):
            continue
        if ('out/reviews/IV/before_485_fix/' in rel
                and path.name != 'RETENTION.md'
                and (checkpoint_number is None or checkpoint_number > 6)):
            continue
        digest = sha(path)
        if retired.get(rel) == digest:
            retired_count += 1
            continue
        if baseline.get(rel) == digest:
            continue
        if rel not in baseline and digest in original_hashes:
            print('Excluded relocated unchanged input:', rel)
            continue
        files.append((path, rel, digest, path.stat().st_size))
    for rel, path in sorted(effective.items()):
        files.append((path, rel, sha(path), path.stat().st_size))
    files.sort(key=lambda item: item[1])
    groups, current, upper = [], [], 0
    for item in files:
        # Deflate worst-case expansion plus both ZIP headers and a wide margin.
        estimate = item[3] + item[3] // 100 + 2048 + 4 * len(item[1].encode())
        if estimate > LIMIT:
            raise ValueError('A single member needs explicit large-file treatment: ' + item[1])
        if current and upper + estimate > LIMIT:
            groups.append(current)
            current, upper = [], 0
        current.append(item)
        upper += estimate
    if current:
        groups.append(current)
    dest = ROOT.parent / 'deliverables'
    dest.mkdir(exist_ok=True)
    for part, group in enumerate(groups, 1):
        suffix = '' if len(groups) == 1 else '_part' + str(part)
        path = dest / (args.name + suffix + '.zip')
        if path.exists():
            raise FileExistsError('Never overwrite an earlier checkpoint: ' + str(path))
        with zipfile.ZipFile(path, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6,
                             allowZip64=True) as archive:
            for source, rel, digest, size in group:
                archive.write(source, arcname=rel)
                if sha(source) != digest:
                    raise RuntimeError('Source changed during snapshot; reject this new archive: ' + rel)
        if path.stat().st_size > LIMIT:
            raise RuntimeError('Archive exceeds the required 95 MiB limit')
        with zipfile.ZipFile(path) as archive:
            bad = archive.testzip()
            if bad is not None:
                raise RuntimeError('Archive CRC failure: ' + bad)
        print(str(path), 'members=' + str(len(group)), 'bytes=' + str(path.stat().st_size),
              'sha256=' + sha(path), flush=True)
    print('Cumulative changed/new members:', len(files), 'parts:', len(groups),
          'explicitly retired review assets:', retired_count)


if __name__ == '__main__':
    main()
