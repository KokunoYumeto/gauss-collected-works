"""Install pinned TeX Live 2025 Greek and existing wasy Type 1 runtime maps.

Only this reproducible program and the small receipt belong to the deliverable.
The upstream archives, fonts, maps and probe outputs remain local runtime inputs.
No package binaries or font files are copied to a Hexagon upload directory.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
import datetime

from c3_tex_env import environment

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / 'texmf-c3'
SCRATCH = ROOT / '_c4_greek_runtime'
BASE = 'https://ftp.math.utah.edu/pub/tex/historic/systems/texlive/2025/tlnet-final/archive/'
PACKAGES = {
    'greek-fontenc': (33388, '96d44783eb05cdaff3ed965fcef3106636bf250edb61dea4714f2cbcb1aeac27'),
    'greek-inputenc': (6864, 'ce0405bb0402a07266a0d43b13a313fb897ecf96b355b00c2394c9c31416f513'),
    'cbfonts-fd': (3312, '610a9dac3e190bb610ea6c3d7fa7702af14ebe9a30ffce0e3caa192ebb8419af'),
    'cbfonts': (66006520, 'b4ec36812e215fcc2ba2e7b12df17bf98adf31b77c044f22d4c5568465e8f0ee'),
}


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def merge_map(source):
    target = LOCAL / 'fonts/map/pdftex/c3/pdftex.map'
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.with_suffix('.lock').open('a+b') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        before = target.read_bytes() if target.exists() else b''
        entries = {}
        for line in before.splitlines():
            if line.strip() and not line.lstrip().startswith(b'%'):
                entries.setdefault(line.split()[0], []).append(line)
        added = []
        for line in source.read_bytes().splitlines():
            if not line.strip() or line.lstrip().startswith(b'%'):
                continue
            name = line.split()[0]
            if name in entries:
                if any(x.split() != line.split() for x in entries[name]):
                    raise RuntimeError('Conflicting runtime map: ' + name.decode())
            else:
                added.append(line)
                entries[name] = [line]
        after = before.rstrip(b'\n') + b'\n' + b'\n'.join(added) + (b'\n' if added else b'')
        if added:
            with tempfile.NamedTemporaryFile(dir=target.parent, suffix='.map', delete=False) as f:
                f.write(after)
                pending = Path(f.name)
            pending.replace(target)
        return {'source': str(source), 'source_sha256': sha(source), 'added_entries': len(added),
                'target_sha256': sha(target)}


def install():
    SCRATCH.mkdir(exist_ok=True)
    if shutil.disk_usage(ROOT).free < 1_000_000_000:
        raise RuntimeError('Insufficient free space before runtime installation')
    receipt = {'UTC': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'packages': []}
    for name, (size, digest) in PACKAGES.items():
        path = SCRATCH / (name + '.tar.xz')
        if not path.exists() or path.stat().st_size != size or sha(path) != digest:
            with urllib.request.urlopen(BASE + path.name, timeout=45) as source, path.open('wb') as target:
                shutil.copyfileobj(source, target, 1024 * 1024)
        if path.stat().st_size != size or sha(path) != digest:
            raise RuntimeError('Pinned upstream package identity differs: ' + name)
        count = 0
        with tarfile.open(path) as archive:
            for member in archive:
                relative = Path(member.name)
                if not relative.parts or relative.parts[0] not in {'tex', 'fonts'}:
                    continue
                if relative.parts[:2] == ('fonts', 'source'):
                    continue
                if member.isdir():
                    continue
                if not member.isfile() or relative.is_absolute() or '..' in relative.parts:
                    raise RuntimeError('Unexpected runtime member: ' + member.name)
                destination = LOCAL / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as source, destination.open('wb') as target:
                    shutil.copyfileobj(source, target, 1024 * 1024)
                count += 1
        receipt['packages'].append({'name': name, 'URL': BASE + path.name, 'bytes': size,
                                    'sha256': digest, 'installed_files': count})
        print(name, count, 'runtime files', flush=True)
    env = environment()
    wasy = subprocess.check_output(['kpsewhich', 'wasy.map'], env=env, text=True).strip()
    if not wasy:
        raise RuntimeError('The installed wasy Type 1 map is absent')
    receipt['maps'] = [merge_map(LOCAL / 'fonts/map/dvips/cbfonts/cbgreek-full.map'),
                       merge_map(Path(wasy))]
    receipt['files'] = []
    for name in ['textalpha.sty', 'lgrenc.def', 'lgrenc.dfu', 'lgrcmr.fd', 'lgrlmr.fd',
                 'grmn1000.pfb', 'wasy10.pfb']:
        found = subprocess.check_output(['kpsewhich', name], env=env, text=True).strip()
        if not found or not Path(found).is_file():
            raise RuntimeError('Missing installed runtime file: ' + name)
        receipt['files'].append({'name': name, 'path': found, 'sha256': sha(Path(found))})
    receipt['status'] = 'Installed; production body views remain separate from this runtime receipt.'
    destination = ROOT / 'out/analysis/C4_GREEK_RUNTIME_INSTALL.json'
    destination.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'receipt': str(destination), 'maps': receipt['maps']}), flush=True)


if __name__ == '__main__':
    install()
