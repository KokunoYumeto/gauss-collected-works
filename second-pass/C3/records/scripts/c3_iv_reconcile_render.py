#!/usr/bin/env python3
"""Re-render IV after A0006 and compare with the retained before_485_fix state.

Run only after root has retained the old PDFs/reviews and finished all builds.
This program verifies bytes and coordinates. It grants no visual reading credit
and does not change any actual-reading receipt. Changed reviewed regions require
an actual new view by their assigned reader.
"""
from __future__ import annotations

import copy
import hashlib
import io
import json
import math
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import fitz
from PIL import Image

from c3_records import OUT


EDITIONS = ("original", "english", "german")
REVIEW = OUT / "reviews/IV"
OLD = REVIEW / "before_485_fix"
RESULT = REVIEW / "post_485_render_comparison.json"


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def byte_sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def rel(path: Path) -> str:
    return path.relative_to(OUT).as_posix()


def image_path(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    if path.parts and path.parts[0] == "out":
        path = Path(*path.parts[1:])
    return OUT / path


def retained_image(path: Path) -> Path:
    return OLD / "reviews" / path.relative_to(REVIEW)


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def direct_png(doc: fitz.Document, spec: dict, scale: float) -> bytes:
    mode = spec["mode"]
    if mode not in ("L", "LA", "RGB", "RGBA"):
        raise ValueError(f"Unsupported retained image mode {mode}: {spec['image']}")
    colorspace = fitz.csGRAY if mode in ("L", "LA") else fitz.csRGB
    pix = doc[spec["PDF page"] - 1].get_pixmap(
        matrix=fitz.Matrix(scale, scale),
        clip=fitz.Rect(spec["clip points"]),
        colorspace=colorspace,
        alpha=mode in ("LA", "RGBA"),
    )
    return pix.tobytes("png")


def pixel_crop_png(parent: Path, box: list[int]) -> bytes:
    with Image.open(parent) as source:
        result = source.crop(tuple(box))
        buffer = io.BytesIO()
        result.save(buffer, format="PNG")
        return buffer.getvalue()


def candidate_scales(spec: dict) -> list[float]:
    """Finite candidates derived from recorded geometry; old bytes decide."""
    explicit = spec.get("recorded scale")
    if explicit is not None:
        return [float(explicit)]
    x0, y0, x1, y1 = spec["clip points"]
    width, height = spec["old dimensions"]
    estimates = [width / (x1 - x0), height / (y1 - y0)]
    # Pixel enclosure uses floor/ceil at the clip edges, so a height quotient
    # can differ slightly from the actual scalar. Round the measured quotient
    # on common exact grids, and accept a candidate only by exact old PNG hash.
    values = {1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0,
              8.0, 10.0, 200 / 72, 300 / 72}
    for estimate in estimates:
        values.add(estimate)
        for denominator in (1, 2, 4, 8, 10, 72, 100, 1000):
            values.add(round(estimate * denominator) / denominator)
    values = {x for x in values if 0 < x <= 20}
    return sorted(values, key=lambda x: min(abs(x - y) for y in estimates))


def main() -> None:
    if not OLD.is_dir():
        raise RuntimeError("Missing retained before_485_fix directory; do not render before preservation.")
    proof = {
        "volume": "IV",
        "created UTC": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "scope": "Pixel identity computation only. No visual or whole-page reading credit. Actual-reading receipts remain unchanged.",
        "retained root": rel(OLD),
        "editions": {},
        "manifests": [],
        "comparisons": [],
        "supplemental descriptor files": [],
    }
    old_docs, new_docs = {}, {}
    try:
        # Complete all page/anchor checks before any current image is changed.
        for edition in EDITIONS:
            current = OUT / "builds/IV" / edition / f"IV_{edition}.pdf"
            previous = OLD / "builds" / edition / current.name
            old_doc, new_doc = fitz.open(previous), fitz.open(current)
            old_docs[edition], new_docs[edition] = old_doc, new_doc
            old_keys = {name for name in old_doc.resolve_names() if name.startswith("native-")}
            new_keys = {name for name in new_doc.resolve_names() if name.startswith("native-")}
            moved = [
                {"name": name, "old": old_doc.resolve_link("#" + name),
                 "new": new_doc.resolve_link("#" + name)}
                for name in sorted(old_keys & new_keys)
                if old_doc.resolve_link("#" + name) != new_doc.resolve_link("#" + name)
            ]
            geometry = [
                {"PDF page": i + 1, "old": list(old_doc[i].rect), "new": list(new_doc[i].rect)}
                for i in range(min(len(old_doc), len(new_doc)))
                if old_doc[i].rect != new_doc[i].rect
            ]
            proof["editions"][edition] = {
                "old PDF": rel(previous), "new PDF": rel(current),
                "old PDF SHA-256": sha(previous), "new PDF SHA-256": sha(current),
                "old pages": len(old_doc), "new pages": len(new_doc),
                "native anchor count": len(old_keys),
                "removed native anchors": sorted(old_keys - new_keys),
                "added native anchors": sorted(new_keys - old_keys),
                "unchanged native anchor coordinates": len(old_keys & new_keys) - len(moved),
                "changed native anchor coordinates": moved,
                "changed page geometry": geometry,
            }
        failed = {
            edition: row for edition, row in proof["editions"].items()
            if row["old pages"] != row["new pages"] or row["removed native anchors"]
            or row["added native anchors"] or row["changed native anchor coordinates"]
            or row["changed page geometry"]
        }
        if failed:
            proof["status"] = "Stopped before image mutation: page or native-anchor equality failed."
            write_json(RESULT, proof)
            raise RuntimeError("Page/native-anchor coordinates changed; see " + rel(RESULT))

        manifests, supplements, specs = [], [], {}

        def register(region: dict, metadata: dict, path: Path, edition: str) -> None:
            image = image_path(region["image"])
            if image.relative_to(REVIEW).parts[0] != edition:
                raise ValueError("Image is outside its edition folder: " + str(image))
            previous = retained_image(image)
            expected = region["SHA-256"]
            if sha(previous) != expected or sha(image) != expected:
                raise ValueError("Current/retained image differs from old descriptor: " + str(image))
            with Image.open(previous) as old_image:
                dimensions, mode = list(old_image.size), old_image.mode
            entry = {
                "edition": edition, "image": rel(image), "path": image,
                "old image": rel(previous), "old path": previous,
                "old SHA-256": expected, "old dimensions": dimensions, "mode": mode,
                "PDF page": int(region.get("PDF page", metadata.get("PDF page"))),
                "source leaf": region.get("source leaf", metadata.get("source scan")),
                "descriptors": [rel(path)],
            }
            if "parent image" in region and "crop pixels" in region:
                entry.update({"kind": "unscaled parent-image crop",
                              "parent image": rel(image_path(region["parent image"])),
                              "crop pixels": region["crop pixels"]})
            else:
                clip = region.get("clip points", region.get("clip"))
                if not clip or len(clip) != 4:
                    raise ValueError("Missing exact clip: " + str(path))
                entry.update({"kind": "direct PDF clip", "clip points": list(clip)})
                scale = region.get("scale", metadata.get("scale"))
                dpi = region.get("dpi", metadata.get("dpi"))
                if scale is not None:
                    entry["recorded scale"] = float(scale)
                elif dpi is not None:
                    entry["recorded scale"] = float(dpi) / 72
            key = entry["image"]
            if key in specs:
                existing = specs[key]
                for field in ("edition", "old SHA-256", "PDF page", "kind",
                              "clip points", "parent image", "crop pixels"):
                    if existing.get(field) != entry.get(field):
                        raise ValueError(f"Conflicting {field} for shared image {key}")
                if "recorded scale" in entry:
                    existing.setdefault("recorded scale", entry["recorded scale"])
                if existing["source leaf"] is None:
                    existing["source leaf"] = entry["source leaf"]
                existing["descriptors"].append(rel(path))
            else:
                specs[key] = entry

        # Manifests are the only JSON evidence documents this program updates.
        # Single-image layout/value receipts are discovered but remain untouched.
        for edition in EDITIONS:
            for path in sorted((REVIEW / edition).rglob("*.json")):
                metadata = json.loads(path.read_text())
                if not isinstance(metadata, dict):
                    continue
                is_manifest = path.name == "render_manifest.json" or path.name.endswith("_manifest.json")
                is_supplement = ("image" in metadata and "SHA-256" in metadata
                                 and "PDF page" in metadata
                                 and ("clip points" in metadata or "clip" in metadata))
                if not (is_manifest and "regions" in metadata) and not is_supplement:
                    continue
                previous = OLD / "reviews" / path.relative_to(REVIEW)
                if not previous.is_file() or sha(path) != sha(previous):
                    raise ValueError("Descriptor differs from retained preimage: " + str(path))
                if metadata.get("PDF SHA-256") != proof["editions"][edition]["old PDF SHA-256"]:
                    raise ValueError("Descriptor does not name retained PDF: " + str(path))
                if path.name == "render_manifest.json" and metadata.get("dpi") != 300:
                    raise ValueError("Base manifest is not the expected actual 300 dpi render: " + str(path))
                if is_manifest and "regions" in metadata:
                    job = {"path": path, "edition": edition, "metadata": metadata,
                           "old manifest SHA-256": sha(path)}
                    manifests.append(job)
                    for region in metadata["regions"]:
                        register(region, metadata, path, edition)
                else:
                    supplements.append({"file": rel(path), "SHA-256": sha(path), "edition": edition})
                    register(metadata, metadata, path, edition)

        mutable = {job["path"] for job in manifests}
        immutable = {
            path: sha(path) for edition in EDITIONS
            for path in (REVIEW / edition).rglob("*")
            if path.is_file() and path.suffix in (".json", ".md") and path not in mutable
        }
        # Confirm every direct renderer against the retained old image. This
        # resolves all missing scales by exact old PNG equality, not appearance.
        direct = [spec for spec in specs.values() if spec["kind"] == "direct PDF clip"]
        for index, spec in enumerate(direct, 1):
            matches = []
            for scale in candidate_scales(spec):
                if byte_sha(direct_png(old_docs[spec["edition"]], spec, scale)) == spec["old SHA-256"]:
                    matches.append(scale)
                    break
            if not matches:
                raise ValueError("No exact old-render hash match: " + spec["image"])
            spec["scale"] = matches[0]
            spec["old render hash confirmed"] = True
            if index % 200 == 0:
                print(f"Confirmed {index}/{len(direct)} retained direct renders", flush=True)
        crops = [spec for spec in specs.values() if spec["kind"] != "direct PDF clip"]
        for spec in crops:
            if spec["parent image"] not in specs:
                raise ValueError("Unregistered parent image: " + spec["parent image"])
            old_parent = retained_image(OUT / spec["parent image"])
            if byte_sha(pixel_crop_png(old_parent, spec["crop pixels"])) != spec["old SHA-256"]:
                raise ValueError("Old unscaled crop hash mismatch: " + spec["image"])
            spec["old render hash confirmed"] = True

        with tempfile.TemporaryDirectory(prefix="c3-iv-render-", dir=OUT.parent) as temp:
            staging = Path(temp)
            remaining = dict(specs)
            rendered = {}
            while remaining:
                progress = False
                for key, spec in list(remaining.items()):
                    if spec["kind"] == "unscaled parent-image crop":
                        if spec["parent image"] not in rendered:
                            continue
                        data = pixel_crop_png(rendered[spec["parent image"]], spec["crop pixels"])
                    else:
                        data = direct_png(new_docs[spec["edition"]], spec, spec["scale"])
                    target = staging / spec["edition"] / spec["path"].name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data)
                    with Image.open(target) as new_image:
                        dimensions, mode = list(new_image.size), new_image.mode
                    if dimensions != spec["old dimensions"] or mode != spec["mode"]:
                        raise ValueError("Rendered dimensions/mode changed: " + key)
                    row = {field: value for field, value in spec.items()
                           if field not in ("path", "old path", "recorded scale")}
                    row.update({"new SHA-256": byte_sha(data), "new dimensions": dimensions,
                                "identical": byte_sha(data) == spec["old SHA-256"],
                                "old PDF SHA-256": proof["editions"][spec["edition"]]["old PDF SHA-256"],
                                "new PDF SHA-256": proof["editions"][spec["edition"]]["new PDF SHA-256"]})
                    proof["comparisons"].append(row)
                    rendered[key] = target
                    del remaining[key]
                    progress = True
                    if len(rendered) % 200 == 0:
                        print(f"Rendered {len(rendered)}/{len(specs)} current regions", flush=True)
                if not progress:
                    raise ValueError("Cyclic/unresolved parent-image crops: " + repr(sorted(remaining)))
            comparisons = {row["image"]: row for row in proof["comparisons"]}
            for key, staged in rendered.items():
                os.replace(staged, OUT / key)
            for job in manifests:
                metadata = copy.deepcopy(job["metadata"])
                rows = []
                for region in metadata["regions"]:
                    comparison = comparisons[rel(image_path(region["image"]))]
                    region.update({"SHA-256": comparison["new SHA-256"],
                                   "width": comparison["new dimensions"][0],
                                   "height": comparison["new dimensions"][1]})
                    rows.append(comparison)
                metadata["PDF SHA-256"] = proof["editions"][job["edition"]]["new PDF SHA-256"]
                write_json(job["path"], metadata)
                proof["manifests"].append({
                    "file": rel(job["path"]), "edition": job["edition"],
                    "old manifest SHA-256": job["old manifest SHA-256"],
                    "new manifest SHA-256": sha(job["path"]), "comparisons": rows})

        for path, digest in immutable.items():
            if sha(path) != digest:
                raise ValueError("Actual-reading receipt or other immutable record changed: " + str(path))
        proof["unmodified evidence documents"] = [{"file": rel(path), "SHA-256": digest}
                                                   for path, digest in sorted(immutable.items())]
        proof["supplemental descriptor files"] = supplements
        proof["comparisons"].sort(key=lambda row: row["image"])
        proof["compared image count"] = len(proof["comparisons"])
        proof["changed images"] = [row for row in proof["comparisons"] if not row["identical"]]
        proof["status"] = "Complete pixel comparison; changed reviewed regions await actual visual rereading."
        write_json(RESULT, proof)
        print(json.dumps({"editions": proof["editions"],
                          "compared image count": proof["compared image count"],
                          "changed images": [{key: row.get(key) for key in
                                              ("edition", "image", "source leaf", "PDF page", "old SHA-256", "new SHA-256")}
                                             for row in proof["changed images"]]}, indent=2))
    finally:
        for doc in list(old_docs.values()) + list(new_docs.values()):
            doc.close()


if __name__ == "__main__":
    main()
