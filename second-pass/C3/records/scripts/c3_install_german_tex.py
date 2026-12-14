#!/usr/bin/env python3
"""Restore the two official TeX Live dependencies required by Volume II.

Package bytes remain external inputs under downloads/ and texmf-c3/. The
deliverable retains this reproducible installer and the source/hash receipt.
"""
import hashlib
import json
import pathlib
import tarfile
import urllib.request

from c3_records import ROOT, OUT, append_markdown, event
from c3_tex_env import LOCAL, ensure_xelatex

PACKAGES = {
    'babel-german': 'e41afb1acd736ed01da5d41e585497e6c4f5cc65c4f8f0920c7699836eefd749',
    'hyphen-german': '2bbfc00f6362b8ff525f902c1b5de47bbbb8cba8840a2ccfaf6591daa748ab12',
}
BASE = 'https://ctan.math.illinois.edu/systems/texlive/tlnet/archive/'


def main():
    records = []
    for package, expected in PACKAGES.items():
        target = ROOT / 'downloads' / (package + '.tar.xz')
        source = BASE + target.name
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(source, timeout=45) as response, target.open('wb') as output:
                for block in iter(lambda: response.read(1024 * 1024), b''):
                    output.write(block)
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError('Dependency hash differs from recorded input: ' + package)
        installed = []
        with tarfile.open(target) as archive:
            for member in archive:
                name = pathlib.PurePosixPath(member.name)
                if not member.isfile() or not name.parts or name.parts[0] != 'tex':
                    continue
                if name.is_absolute() or '..' in name.parts:
                    raise ValueError('Unsafe archive member ' + member.name)
                path = LOCAL.joinpath(*name.parts)
                path.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as stream, path.open('wb') as output:
                    for block in iter(lambda: stream.read(1024 * 1024), b''):
                        output.write(block)
                installed.append(member.name)
        records.append({'package': package, 'source': source, 'sha256': actual,
                        'bytes': target.stat().st_size, 'installed': installed})
    language = LOCAL / 'tex/generic/config/language.dat'
    content = 'english hyphen.tex\ngerman loadhyph-de-1901.tex\nngerman loadhyph-de-1996.tex\n'
    if not language.exists() or language.read_text() != content:
        language.parent.mkdir(parents=True, exist_ok=True)
        language.write_text(content)
        (LOCAL / 'web2c/xelatex.fmt').unlink(missing_ok=True)
    ensure_xelatex()
    (OUT / 'analysis/c3_german_tex_packages.json').write_text(json.dumps(records, indent=2) + '\n')
    append_markdown('OPEN_DECISIONS.md', '\nThe CTAN redirect download returned `HTTP Error 403: Forbidden`. '
                    'The Illinois CTAN mirror supplied both official TeX Live archives; their exact URLs, byte sizes, '
                    'SHA-256 values and installed members are in analysis/c3_german_tex_packages.json. '
                    'The local format now loads English, historical German (1901), and current German (1996) patterns. '
                    'The dependency archives and extracted upstream files remain outside out/.\n')
    event('C3-II-GERMAN-TEX-DEPENDENCIES', 'root',
          'Installed the two recorded upstream archives in the local TeX tree and regenerated the XeLaTeX format '
          'with English, German1901 and German1996 patterns. Edition bytes were unchanged by this dependency repair.',
          kind='computation or formal certificate')
    print('Local German Babel definitions and both German pattern sets installed.')


if __name__ == '__main__':
    main()
