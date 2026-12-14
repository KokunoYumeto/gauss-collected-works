"""Append manually supplied independent native readings for the assigned II leaves."""
from pathlib import Path
import hashlib
from c3_records import OUT, event

BASE = OUT / 'knowledge/CHEATSHEET/cases/G021'
RECEIPT = BASE / 'SECOND_READ_ii_pages.md'
ASSIGNED = [346,347,348,349,350,351,353,354,355,357,359,360,361,364,365,367,368,391,392,393,404]

def record(leaf, finding, names):
    assert leaf in ASSIGNED
    old = RECEIPT.read_text() if RECEIPT.exists() else '# Volume II independent native readings by ii_pages\n\nThese entries report actual opened native crops and the observed glyphs. They assign no edition changes or checker fields before an actual patch is inspected.\n\n'
    assert f'## Scan {leaf}\n' not in old
    paths = [BASE / name for name in names]
    assert all(p.exists() for p in paths)
    addition = f'## Scan {leaf}\n\n{finding}\n\nOpened native crops:\n\n'
    for p in paths:
        addition += f'- [{p.name}]({p.name}) — SHA-256 `{hashlib.sha256(p.read_bytes()).hexdigest()}`.\n'
    RECEIPT.write_text(old + addition + '\n')
    event(f'C3-II-SECOND-{leaf}', 'ii_pages', finding + ' Actual opened crops: ' + ', '.join('knowledge/CHEATSHEET/cases/G021/' + name for name in names) + '.')

