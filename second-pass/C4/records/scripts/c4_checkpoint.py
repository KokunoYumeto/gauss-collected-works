"""Stream the current C4 changes into a checkpoint or explicit final archive.

Run from the restored work root. The exact overlaid input inventory is supplied
by --baseline; archives are never overwritten. Regular checkpoints keep a part
PDF only on its first save or after a rebuild; --final-output keeps every current
part PDF. --dry-run reports selection without writing an archive or any files.
This is packaging only and does not declare the task complete.
"""
import argparse
import csv
import datetime
import hashlib
import io
import json
import pathlib
import shutil
import subprocess
import sys
import zipfile


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def allowed(path):
    s = path.as_posix()
    if '__pycache__' in path.parts or path.suffix.lower() in {
        '.zip', '.tar', '.xz', '.gz', '.aux', '.toc', '.out', '.fls',
        '.fdb_latexmk', '.xdv', '.lof', '.lot', '.pyc', '.bak',
    }:
        return False
    # Rendered page images are reproducible; useful native close-ups are allowed.
    if path.suffix.lower() in {'.png', '.jpg', '.jpeg'}:
        return s.startswith('out/knowledge/CHEATSHEET/') or '/upload/' in s or s.startswith('out/repo/')
    if s.startswith('out/GAUSS_STANDARD_CHECK_C3_checkpoint_'):
        return False
    return True


def select_files(root, baseline, destination, final_output=False):
    # A Hexagon part PDF is retained in its first checkpoint (or after a rebuild).
    # Subsequent checkpoints retain its sources and records; the final includes
    # every part PDF. Prior archive manifests provide the exact hash identities.
    saved_part_pdfs = set()
    prior_archives = () if final_output else sorted(destination.glob('GAUSS_STANDARD_CHECK_C4_checkpoint_*.zip'))
    for prior_zip in prior_archives:
        with zipfile.ZipFile(prior_zip) as previous:
            if 'MANIFEST_C4_WORK.tsv' not in previous.namelist():
                continue
            manifest = previous.read('MANIFEST_C4_WORK.tsv').decode('utf-8')
            for row in csv.DictReader(io.StringIO(manifest), delimiter='\t'):
                if row['path'].startswith('out/hexagon/') and row['path'].endswith('.pdf'):
                    saved_part_pdfs.add((row['path'], row['sha256']))
    selected = []
    for folder in ('out', 'tools'):
        for path in sorted((root / folder).rglob('*')):
            relative = path.relative_to(root)
            if not path.is_file() or path.is_symlink() or not allowed(relative):
                continue
            size = path.stat().st_size
            digest = sha256(path)
            prior = baseline.get(relative.as_posix())
            if prior and size == int(prior['bytes']) and digest == prior['sha256']:
                continue
            if (relative.as_posix(), digest) in saved_part_pdfs:
                continue
            selected.append((path, relative.as_posix(), size, digest))
    return selected


def require_final_gates(root):
    """Use the supplied global checks; per-volume/part passes are insufficient."""
    failures = []
    for script, complete in (
            ('check_places.py', 'complete (places)'),
            ('check_hexagon_parts.py', 'complete (hexagon parts)')):
        result = subprocess.run(
            [sys.executable, str(root / 'tools' / script), '.', 'out'],
            cwd=root, text=True, capture_output=True)
        lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
        if result.returncode != 0 or not lines or lines[-1] != complete:
            detail = '\n'.join((result.stdout + result.stderr).splitlines()[-8:])
            failures.append(f'{script}: expected successful global "{complete}"\n{detail}')
    if failures:
        raise SystemExit('Final output requires both supplied global checks to be complete:\n'
                         + '\n'.join(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True, type=pathlib.Path)
    parser.add_argument('--destination', required=True, type=pathlib.Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--number', type=int, help='Create a regular numbered checkpoint.')
    mode.add_argument('--final-output', action='store_true',
                      help='Explicitly create the final archive, including all current Hexagon part PDFs.')
    parser.add_argument('--dry-run', action='store_true',
                        help='Report selected paths and hashes without writing any files; the output note may still be pending.')
    args = parser.parse_args()
    if args.number is not None and args.number < 1:
        parser.error('--number must be positive')
    root = pathlib.Path.cwd()
    name = ('GAUSS_STANDARD_CHECK_C4_FINAL' if args.final_output else
            f'GAUSS_STANDARD_CHECK_C4_checkpoint_{args.number:02d}')
    note = root / 'out' / f'{name}_out.md'
    target = args.destination / f'{name}.zip'
    if not args.dry_run:
        if not note.is_file():
            raise SystemExit('Write the output note before packaging: ' + str(note))
        if target.exists():
            raise SystemExit('An archive is never overwritten: ' + str(target))
        if args.final_output:
            require_final_gates(root)
    with args.baseline.open(newline='') as f:
        baseline = {r['path']: r for r in csv.DictReader(f, delimiter='\t')}
    selected = select_files(root, baseline, args.destination, args.final_output)
    if args.dry_run:
        print(json.dumps({
            'mode': 'final' if args.final_output else 'checkpoint',
            'dry_run': True, 'target': str(target),
            'completion_gates': 'not run (dry run)',
            'required_note': str(note), 'note_present': note.is_file(),
            'selected_files': len(selected),
            'uncompressed_bytes': sum(r[2] for r in selected),
            'selection': [{'path': relative, 'bytes': size, 'sha256': digest}
                          for _, relative, size, digest in selected],
        }, indent=2))
        return
    args.destination.mkdir(parents=True, exist_ok=True)
    resource = {
        'recorded UTC': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'disk free bytes': shutil.disk_usage(root).free,
        'memory': pathlib.Path('/proc/meminfo').read_text(),
        'selected files': len(selected),
        'uncompressed bytes': sum(r[2] for r in selected),
    }
    with zipfile.ZipFile(target, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
        for path, relative, size, digest in selected:
            z.write(path, relative)
        manifest = io.StringIO()
        writer = csv.writer(manifest, delimiter='\t', lineterminator='\n')
        writer.writerow(['path', 'bytes', 'sha256'])
        writer.writerows(r[1:] for r in selected)
        z.writestr('MANIFEST_C4_WORK.tsv', manifest.getvalue())
        z.write(args.baseline, 'INPUT_BASELINE_C4.tsv')
        z.writestr('C4_checkpoint_resources.json', json.dumps(resource, indent=2) + '\n')
    # testzip streams every member through CRC validation.
    with zipfile.ZipFile(target) as z:
        bad = z.testzip()
        if bad:
            raise SystemExit('ZIP CRC failure: ' + bad)
    result = {'file': str(target), 'bytes': target.stat().st_size,
              'sha256': sha256(target), 'files': len(selected),
              'uncompressed bytes': resource['uncompressed bytes']}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
