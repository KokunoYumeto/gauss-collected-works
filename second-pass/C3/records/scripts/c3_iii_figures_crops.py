"""Bounded III native crops and explicit actual-reading receipts."""
import hashlib
import json
from pathlib import Path
from PIL import Image

from c3_records import ROOT, OUT

CASE = OUT / "knowledge/CHEATSHEET/cases/G025"
MANIFEST = CASE / "iii_figures_crop_manifest.json"
READS = CASE / "iii_figures_actual_reads.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def crop(page, tag, box, scale=1, source=None):
    src = ROOT / (source or f"scans/III/III_s{page:04d}.png")
    dst = CASE / f"III{page}-iii_figures-{tag}.png"
    assert not dst.exists(), dst
    im = Image.open(src).crop(box)
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
    im.save(dst)
    rows = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else []
    rows.append({"image": dst.name, "source": str(src.relative_to(ROOT)),
                 "native box": box, "nearest enlargement": scale, "dimensions": im.size,
                 "SHA-256": sha(dst), "source SHA-256": sha(src)})
    MANIFEST.write_text(json.dumps(rows, indent=2) + "\n")
    return dst


def record(page, tags, finding, scope="selected section witnesses"):
    """Called only after the named images were actually opened and read."""
    rows = json.loads(READS.read_text()) if READS.exists() else []
    names = [f"III{page}-iii_figures-{tag}.png" for tag in tags]
    manifest = {r["image"]: r for r in json.loads(MANIFEST.read_text())}
    assert not any(set(names) & set(r["actually opened images"]) for r in rows)
    for name in names:
        assert sha(CASE / name) == manifest[name]["SHA-256"]
    rows.append({"page": page, "scope": scope, "read by": "iii_figures",
                 "actually opened images": names,
                 "image SHA-256": {name: manifest[name]["SHA-256"] for name in names},
                 "finding": finding})
    READS.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
