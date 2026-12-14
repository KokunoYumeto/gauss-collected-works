#!/usr/bin/env python3
"""Install the exact retained free-font build inputs in the user font cache."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess

out_root = Path(__file__).resolve().parents[1]
manifest = json.loads((out_root / 'runtime/fonts/manifest.json').read_text())
font_destination = Path.home() / '.local/share/fonts/gauss_C3_VI'
font_destination.mkdir(parents=True, exist_ok=True)
for row in manifest['files']:
    font_source = out_root.parent / row['file']
    assert hashlib.sha256(font_source.read_bytes()).hexdigest() == row['SHA-256']
    if font_source.suffix == '.ttf':
        shutil.copyfile(font_source, font_destination / font_source.name)
subprocess.run(['fc-cache', '-f', str(font_destination)], check=True)
print('Retained free-font inputs verified and installed:', font_destination)
