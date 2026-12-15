"""Write a reader's actual Hexagon page observations against one current PDF.

The caller supplies the pages and observations after opening their renders.
This utility prepares no images and awards no reading credit by itself.
"""
import csv
import hashlib
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIELDS = ["pdf_page", "why", "what_was_seen"]


def record(part, expected_pdf_sha256, observations):
    folder = ROOT / "out/hexagon" / part
    pdf = folder / (part + ".pdf")
    h = hashlib.sha256()
    with pdf.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    if h.hexdigest() != expected_pdf_sha256:
        raise RuntimeError("The PDF changed after the actual views")
    path = folder / "RENDERED.tsv"
    existing = []
    if path.exists():
        with path.open(newline="") as source:
            existing = list(csv.DictReader(source, delimiter="\t"))
    seen = {int(row["pdf_page"]) for row in existing}
    additions = []
    for page, why, observation in observations:
        if page in seen or not why.strip() or not observation.strip():
            raise ValueError("Duplicate page or empty actual observation")
        seen.add(page)
        additions.append(dict(zip(FIELDS, (str(page), why, observation))))
    rows = sorted(existing + additions, key=lambda row: int(row["pdf_page"]))
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                     dir=folder, suffix=".tsv", delete=False) as target:
        writer = csv.DictWriter(target, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        temporary = Path(target.name)
    temporary.replace(path)
    return len(rows)
