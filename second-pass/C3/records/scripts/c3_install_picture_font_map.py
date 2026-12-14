#!/usr/bin/env python3
"""Restore the one official AMSFonts map entry required by the C3 circle macro.

No edition file or physical font is changed. The TFM name lcircle10 is mapped
to the already installed lcircle1.pfb with the literal upstream map entry.
The diagnostic receipt and before/after converter logs are retained under
analysis/III/runtime_font_diagnostic/.
"""
import hashlib
import pathlib
import tarfile
import urllib.request

from c3_records import ROOT
from c3_tex_env import LOCAL, environment

URL = 'https://ctan.math.illinois.edu/systems/texlive/tlnet/archive/amsfonts.tar.xz'
ARCHIVE_SHA256 = '8fa7a956504020982f0eeace49c2dc65ba7d19f178403030474d85c5709582b1'
MAP_MEMBER = 'fonts/map/dvips/amsfonts/latxfont.map'
MAP_SHA256 = '09163cfc750c6d642465fdd138f7bd419ef17a22e9a18bf9b0b6029566854b7e'
ENTRY = b'lcircle10 LCIRCLE10 <lcircle1.pfb\n'


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def install():
    archive_path = ROOT / 'downloads/amsfonts.tar.xz'
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    if not archive_path.exists():
        with urllib.request.urlopen(URL, timeout=45) as response:
            data = response.read()
        if sha256(data) != ARCHIVE_SHA256:
            raise ValueError('The upstream archive differs from the recorded input.')
        archive_path.write_bytes(data)
    if sha256(archive_path.read_bytes()) != ARCHIVE_SHA256:
        raise ValueError('The local archive differs from the recorded input.')
    with tarfile.open(archive_path) as archive:
        mapping = archive.extractfile(MAP_MEMBER).read()
        physical = archive.extractfile(
            'fonts/type1/public/amsfonts/latxfont/lcircle1.pfb').read()
    if sha256(mapping) != MAP_SHA256 or ENTRY not in mapping.splitlines(keepends=True):
        raise ValueError('The exact upstream map entry was not recovered.')
    existing_physical = pathlib.Path(
        '/usr/share/texlive/texmf-dist/fonts/type1/public/amsfonts/latxfont/lcircle1.pfb')
    if existing_physical.read_bytes() != physical:
        raise ValueError('The existing physical font does not match the upstream input.')
    for path, data in (
        (LOCAL / MAP_MEMBER, mapping),
        (LOCAL / 'fonts/map/pdftex/c3/pdftex.map', ENTRY),
    ):
        if path.exists() and path.read_bytes() != data:
            raise ValueError('Refusing to overwrite another runtime map: ' + str(path))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    environment()
    print('Activated the exact upstream lcircle10 -> lcircle1.pfb mapping.')


if __name__ == '__main__':
    install()
