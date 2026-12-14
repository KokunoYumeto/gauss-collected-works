#!/usr/bin/env python3
"""Build the explicitly selected active volume only.

Input files are resolved from out/repo over repo into a disposable build tree.
The installed engine is configured by c3_tex_env; no input is written by TeX.
Current PDFs and complete logs are retained for the mandated visual review.
"""
import argparse
import concurrent.futures
import csv
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
from datetime import datetime, timezone

from c3_records import ROOT, OUT, append_markdown, append_tsv, event
from c3_tex_env import environment, ensure_xelatex


def resource_measurement(reason):
    disk = shutil.disk_usage(ROOT)
    mem = {}
    for line in pathlib.Path('/proc/meminfo').read_text().splitlines():
        key, value = line.split(':', 1)
        if key in ('MemTotal', 'MemAvailable', 'SwapFree'):
            mem[key] = value.strip()
    cg = pathlib.Path('/sys/fs/cgroup/memory.max')
    cap = cg.read_text().strip() if cg.exists() else 'not exposed'
    stamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
    text = (f'\n- {stamp}, before {reason}: disk free {disk.free:,} bytes '
            f'of {disk.total:,}; memory {mem}; cgroup memory.max {cap}.\n')
    append_markdown('OPEN_DECISIONS.md', text)
    print(text.strip(), flush=True)


def stage(base, volume, edition, main):
    dest = ROOT / 'build' / volume.replace('.', '') / edition
    dest.mkdir(parents=True, exist_ok=True)
    inputs = {}
    skip = {'.aux', '.log', '.toc', '.out', '.fls', '.fdb_latexmk', '.synctex', '.gz'}
    for parent in (ROOT / 'repo' / base, OUT / 'repo' / base):
        if not parent.is_dir():
            continue
        for path in parent.rglob('*'):
            if not path.is_file() or path.suffix in skip:
                continue
            rel = path.relative_to(parent)
            if rel.name == pathlib.Path(main).with_suffix('.pdf').name:
                continue
            if '__pycache__' in rel.parts:
                continue
            inputs[rel] = path
    for rel, source in inputs.items():
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_symlink() or target.exists():
            target.unlink()
        target.symlink_to(source.resolve())
    return dest


def build_one(volume, edition, base, engine):
    candidates = ('source.tex', 'main.tex') if edition == 'original' else ('main.tex', 'source.tex')
    main = next((name for name in candidates
                 if (OUT / 'repo' / base / name).exists() or (ROOT / 'repo' / base / name).exists()), None)
    if main is None:
        raise ValueError(f'No main source at {base}')
    work = stage(base, volume, edition, main)
    stem = pathlib.Path(main).stem
    result_dir = OUT / 'builds' / volume.replace('.', '') / edition
    result_dir.mkdir(parents=True, exist_ok=True)
    previous_aux = None
    exit_code = 0
    log_path = work / (stem + '.log')
    for run in range(1, 5):
        prior_log = ((log_path.stat().st_mtime_ns, log_path.stat().st_size)
                     if log_path.exists() else None)
        result = subprocess.run([engine, '-interaction=nonstopmode', '-halt-on-error', main],
                                cwd=work, env=environment(), text=True,
                                errors='replace', stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (result_dir / f'pass_{run}.txt').write_text(result.stdout)
        exit_code = result.returncode
        if exit_code:
            break
        aux = work / (stem + '.aux')
        current_aux = hashlib.sha256(aux.read_bytes()).hexdigest() if aux.exists() else ''
        if run >= 2 and current_aux == previous_aux:
            break
        previous_aux = current_aux
    current_log = ((log_path.stat().st_mtime_ns, log_path.stat().st_size)
                   if log_path.exists() else None)
    # An engine can fail before opening its log (for example format lookup).
    # In that case the actual process output describes this run; an old log
    # retained in the build directory belongs to a previous invocation.
    log = (log_path.read_text(errors='replace')
           if current_log is not None and current_log != prior_log else result.stdout)
    errors = len(re.findall(r'^! ', log, re.M))
    if exit_code and not errors:
        errors = 1
    missing = len(re.findall(r'Missing character:', log, re.I))
    overfull = sum(float(n) > 2 for n in re.findall(r'Overfull \\[hv]box \(([-.\d]+)pt too (?:wide|high)\)', log))
    # A converter failure can terminate XeTeX before its buffered log is
    # flushed. Preserve the actual process transcript as well as that log.
    # Count TeX diagnostics above once, before appending the transcript.
    transcript = result.stdout
    if exit_code and transcript not in log:
        log += '\n\nActual engine/converter process transcript (exit ' + str(exit_code) + '):\n' + transcript
    (result_dir / 'build.log').write_text(log)
    (result_dir / 'process_result.json').write_text(json.dumps({
        'volume': volume, 'edition': edition, 'command': [engine, '-interaction=nonstopmode', '-halt-on-error', main],
        'completed passes': run, 'return code': exit_code,
        'process transcript SHA-256': hashlib.sha256(transcript.encode()).hexdigest(),
        'complete retained log SHA-256': hashlib.sha256(log.encode()).hexdigest(),
        'TeX errors': errors, 'missing characters': missing,
    }, indent=2) + '\n')
    pdf = work / (stem + '.pdf')
    pages = 0
    if pdf.exists() and not exit_code:
        import fitz
        with fitz.open(pdf) as doc:
            pages = len(doc)
        shutil.copyfile(pdf, result_dir / (volume.replace('.', '') + '_' + edition + '.pdf'))
        for suffix in ('.aux', '.out'):
            p = work / (stem + suffix)
            if p.exists():
                shutil.copyfile(p, result_dir / ('build' + suffix))
    row = {'volume': volume, 'edition': edition, 'main file': base + '/' + main,
           'engine': engine, 'pages': str(pages), 'errors': str(errors),
           'overfull over 2pt': str(overfull), 'missing characters': str(missing)}
    if not errors and not missing and pages > 0:
        append_tsv('BUILDS.tsv', row)
    event('C3-BUILD-' + volume + '-' + edition, 'root',
          f'{engine}, {pages} pages, {errors} errors, {missing} missing characters, '
          f'{overfull} overfull boxes over 2pt; logs at {result_dir.relative_to(OUT)}. '
          'Visual review is a separate recorded action.', 'computation or formal certificate')
    print(row, flush=True)
    return not errors and not missing and pages > 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--volume', required=True)
    ap.add_argument('--edition', action='append', choices=['original', 'english', 'german'],
                    help='Rebuild only a specified edition; repeat for several. Default: every available edition.')
    args = ap.parse_args()
    row = next(r for r in csv.DictReader((ROOT / 'records/VOLUMES.tsv').open(), delimiter='\t')
               if r['volume'] == args.volume)
    engine = row['engine']
    if engine != 'xelatex':
        raise ValueError('This engine needs its format setup before the volume is built: ' + engine)
    resource_measurement('the build of Volume ' + args.volume +
                         (' (' + ', '.join(args.edition) + ')' if args.edition else ' (all available editions)'))
    ensure_xelatex()
    editions = [('original', row['original in repo/']), ('english', row['English in repo/']),
                ('german', row['German in repo/'])]
    available = [(name, base) for name, base in editions if base and base not in ('none', '-')
                 and (not args.edition or name in args.edition)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        jobs = [pool.submit(build_one, args.volume, name, base, engine) for name, base in available]
        outcomes = [job.result() for job in jobs]
    raise SystemExit(0 if all(outcomes) else 1)


if __name__ == '__main__':
    main()
