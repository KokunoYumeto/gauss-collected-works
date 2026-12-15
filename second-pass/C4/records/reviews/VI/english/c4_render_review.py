#!/usr/bin/env python3
"""Recreate recorded English VI review crops; rendering gives no reading credit."""
from pathlib import Path
import hashlib
import json

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "out"
record = json.loads((Path(__file__).with_name("c4_final_review.json")).read_text())
pdf = OUT / record["PDF"]
digest = lambda b: hashlib.sha256(b).hexdigest()
assert digest(pdf.read_bytes()) == record["PDF SHA-256"]
doc = fitz.open(pdf)
render = record["rendering"]
for row in record["actual PDF images"]:
    pix = doc[row["PDF page"] - 1].get_pixmap(
        matrix=fitz.Matrix(render["PDF scale"], render["PDF scale"]),
        clip=fitz.Rect(row["clip points"]), colorspace=fitz.csGRAY)
    pix.set_dpi(*render["PNG resolution"])
    data = pix.tobytes("png")
    assert digest(data) == row["SHA-256"], row["image"]
    dest = ROOT / row["opened image"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
for row in record["actual native images"]:
    source = ROOT / row["source"]
    assert digest(source.read_bytes()) == row["source SHA-256"], str(source)
    dest = ROOT / row["image"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    Image.open(source).crop(row["box"]).save(dest)
    assert digest(dest.read_bytes()) == row["SHA-256"], str(dest)
print("Recreated recorded crops with matching hashes; no new reading credit.")
