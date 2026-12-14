"""Record only manually read bounded prime witnesses on selected II leaves."""
from pathlib import Path
import hashlib
from c3_records import OUT, event
BASE = OUT / 'knowledge/CHEATSHEET/cases/G021'
RECEIPT = BASE / 'SECOND_PRIME_READ_ii_pages.md'
ASSIGNED = [14,52,61,72,86,158,165,203,212,240,255,256,277,280,289,303,315,318,324,523]

def record(leaf, finding, names):
    assert leaf in ASSIGNED
    old = RECEIPT.read_text() if RECEIPT.exists() else '# Volume II bounded independent prime readings by ii_pages\n\nOnly the stated prime examples and their local context were read. These entries do not give whole-leaf reading credit or authorize unviewed glyph changes.\n\n'
    assert f'## Scan {leaf}\n' not in old
    paths = [BASE / name for name in names]
    assert all(p.exists() for p in paths)
    addition = f'## Scan {leaf}\n\n{finding}\n\nOpened native crops:\n\n'
    for p in paths:
        addition += f'- [{p.name}]({p.name}) — SHA-256 `{hashlib.sha256(p.read_bytes()).hexdigest()}`.\n'
    RECEIPT.write_text(old + addition + '\n')
    event(f'C3-II-PRIME-SECOND-{leaf}', 'ii_pages', finding + ' Actual opened crops: ' + ', '.join('knowledge/CHEATSHEET/cases/G021/' + name for name in names) + '.')
