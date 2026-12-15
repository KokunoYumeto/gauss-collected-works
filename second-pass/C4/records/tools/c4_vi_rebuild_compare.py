#!/usr/bin/env python3
"""Carry VI's completed region readings across the A0024 rebuild.

Run only after the parent announces the completed build. All PNGs are rendered
in memory. This preserves the C3 comparison and all actual-reading records,
writes one result JSON, and grants no reading credit to generated-only images.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import fitz

EDITIONS = ("original", "english", "german")
REVIEWS = {
    "original": "reviews/VI/original/root_final_actual_review.json",
    "english": "reviews/VI/english/c4_final_review.json",
    "german": "reviews/VI/german/vi_german_final_actual_review.json",
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def digest_json(value):
    return sha_bytes(json.dumps(value, separators=(",", ":")).encode())


def compare_edition(job):
    out, edition, prior, baseline, specs = job
    out = Path(out)
    pdf = out / prior["PDF"]
    old_hash, new_hash = prior["new PDF SHA-256"], sha_file(pdf)
    require(new_hash != old_hash, edition + ": A0024 rebuilt PDF is not present")
    require(prior["page geometry equal"], edition + ": C3 final page geometry needs separate reconstruction")
    old_geometry = baseline["page geometry"]
    old_anchors = dict(baseline["native destinations"])
    require(not prior["added native destinations"], edition + ": unrecorded final anchor coordinates")
    for name in prior["removed native destinations"]:
        del old_anchors[name]
    for move in prior["moved native destinations"]:
        require(old_anchors[move["name"]] == move["old"], edition + ": inherited anchor move is inconsistent")
        old_anchors[move["name"]] = move["new"]
    with fitz.open(pdf) as doc:
        geometry = [list(page.rect) for page in doc]
        anchors = {name: list(doc.resolve_link("#" + name)) for name in sorted(doc.resolve_names())
                   if name.startswith("native-")}
        removed = sorted(set(old_anchors) - set(anchors))
        added = sorted(set(anchors) - set(old_anchors))
        moved = [{"name": name, "old": old_anchors[name], "new": anchors[name]}
                 for name in sorted(set(old_anchors) & set(anchors)) if old_anchors[name] != anchors[name]]
        geometry_equal = old_geometry == geometry
        stable = geometry_equal and not (removed or added or moved)
        report = {
            "PDF": prior["PDF"], "old PDF SHA-256": old_hash, "new PDF SHA-256": new_hash,
            "old pages": prior["new pages"], "new pages": len(doc), "page geometry equal": geometry_equal,
            "old page geometry SHA-256": digest_json(old_geometry), "new page geometry SHA-256": digest_json(geometry),
            "changed page geometry": [{"PDF page": index + 1,
                                       "old": old_geometry[index] if index < len(old_geometry) else None,
                                       "new": geometry[index] if index < len(geometry) else None}
                                      for index in range(max(len(old_geometry), len(geometry)))
                                      if (old_geometry[index] if index < len(old_geometry) else None) !=
                                         (geometry[index] if index < len(geometry) else None)],
            "old native destinations SHA-256": digest_json(old_anchors),
            "new native destinations SHA-256": digest_json(anchors),
            "removed native destinations": removed, "added native destinations": added,
            "moved native destinations": moved, "document geometry and anchors equal": stable,
            "generated regions compared": len(specs), "exact PNG and region geometry matches": 0,
            "changed regions": [],
        }
        current = {}
        for index, spec in enumerate(specs, 1):
            mode = spec["mode"]
            require(mode in ("L", "LA", "RGB", "RGBA"), "unsupported recorded color mode")
            pix = doc[spec["PDF page"] - 1].get_pixmap(
                matrix=fitz.Matrix(spec["scale"], spec["scale"]), clip=fitz.Rect(spec["new clip points"]),
                colorspace=fitz.csGRAY if mode in ("L", "LA") else fitz.csRGB,
                alpha=mode in ("LA", "RGBA"))
            if spec.get("PNG resolution"):
                pix.set_dpi(*spec["PNG resolution"])
            encoded = pix.tobytes("png")
            current_hash = sha_bytes(encoded)
            dimensions = [pix.width, pix.height]
            current_mode = ("L" if pix.colorspace.n == 1 else "RGB") + ("A" if pix.alpha else "")
            equal = current_hash == spec["new SHA-256"] and dimensions == spec["new dimensions"] and current_mode == mode
            current[spec["image"]] = {"SHA-256": current_hash, "exact PNG and geometry match": equal}
            if equal:
                report["exact PNG and region geometry matches"] += 1
            else:
                report["changed regions"].append({
                    "image": spec["image"], "source leaf": spec["source leaf"], "PDF page": spec["PDF page"],
                    "clip points": spec["new clip points"], "scale": spec["scale"],
                    "old mode": mode, "new mode": current_mode, "PNG resolution": spec["PNG resolution"],
                    "old dimensions": spec["new dimensions"], "new dimensions": dimensions,
                    "old PNG SHA-256": spec["new SHA-256"], "new PNG SHA-256": current_hash,
                })
            if index % 250 == 0:
                print(f"{edition}: compared {index}/{len(specs)} recorded regions", flush=True)
        require(sha_file(pdf) == new_hash, edition + ": PDF changed during comparison")
    return edition, report, current


def actual_images(value):
    if isinstance(value, dict):
        if isinstance(value.get("image"), str) and value["image"].startswith("reviews/VI/") and value.get("SHA-256"):
            yield value
        for child in value.values():
            yield from actual_images(child)
    elif isinstance(value, list):
        for child in value:
            yield from actual_images(child)


def reconcile_readings(out, edition, specs, current, geometry_stable, plan_leaves):
    path = out / REVIEWS[edition]
    data = path.read_bytes()
    review = json.loads(data)
    by_image = {row["image"]: row for row in specs}
    historic = {row["image"] for row in specs if row["historical reading carries by exact identity"]}
    required = {row["image"] for row in specs if row["actual historical reading receipts"] or
                row["source leaf"] in (154, 157, 159, 160, 162)}
    prior_actual, directly_current = set(historic), set()
    unbound = []
    for image in actual_images(review):
        key = image["image"]
        if key not in by_image:
            unbound.append({"image": key, "SHA-256": image["SHA-256"]})
            continue
        spec = by_image[key]
        if image.get("PDF page", spec["PDF page"]) != spec["PDF page"] or \
                image.get("clip points", spec["new clip points"]) != spec["new clip points"]:
            unbound.append({"image": key, "reason": "actual-reading geometry differs from canonical region"})
            continue
        required.add(key)
        if image["SHA-256"] == spec["new SHA-256"]:
            prior_actual.add(key)
        if image["SHA-256"] == current[key]["SHA-256"]:
            directly_current.add(key)
    carried = {key for key in prior_actual if current[key]["exact PNG and geometry match"] and geometry_stable}
    covered = carried | directly_current
    by_leaf = defaultdict(set)
    for key in required:
        by_leaf[by_image[key]["source leaf"]].add(key)
    complete = [leaf for leaf in plan_leaves if by_leaf[leaf] and by_leaf[leaf] <= covered]
    pending = [{"source leaf": leaf, "required image names not yet matched to current actual reading": sorted(by_leaf[leaf] - covered),
                "has recorded required region": bool(by_leaf[leaf])}
               for leaf in plan_leaves if leaf not in complete]
    return {
        "actual review record": REVIEWS[edition], "actual review record SHA-256": sha_bytes(data),
        "historical C3 actual identities reaching its final build": len(historic),
        "prior actual identities including final C3/C4 views": len(prior_actual),
        "prior actual identities carried by exact rebuilt PNG and document geometry": len(carried),
        "required final actual identities": len(required), "required identities accounted for": len(required & covered),
        "identities directly matching current actual review record": len(directly_current),
        "planned source contexts": len(plan_leaves), "source contexts fully accounted for": len(complete),
        "pending contexts": pending, "unbound actual image records": unbound,
        "scope": "Only recorded actual views and their exact carries count. Generated-only regions add no reading or whole-page credit.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--refresh-reading-records", action="store_true",
                        help="bind completed actual views to the existing comparison without rendering again")
    args = parser.parse_args()
    out = args.root.resolve() / "out"
    folder = out / "reviews/VI/final_reconciliation"
    comparison_path = folder / "comparison.json"
    comparison_bytes = comparison_path.read_bytes()
    comparison = json.loads(comparison_bytes)
    baseline_path = out / comparison["baseline"]
    baseline_bytes = baseline_path.read_bytes()
    require(sha_bytes(baseline_bytes) == comparison["baseline SHA-256"], "inherited geometry baseline hash differs")
    baseline = json.loads(baseline_bytes)
    plan_path = out / comparison["final plan"]
    plan_bytes = plan_path.read_bytes()
    require(sha_bytes(plan_bytes) == comparison["final plan SHA-256"], "final review plan hash differs")
    plan = json.loads(plan_bytes)
    require(len(comparison["comparisons"]) == 2970, "expected all 2970 final C3 regions")
    require(len(set(row["image"] for row in comparison["comparisons"])) == 2970, "duplicated final region identity")
    require(len(plan["source_leaves"]) == 180, "expected the complete 180-context final plan")
    specs = {edition: [row for row in comparison["comparisons"] if row["edition"] == edition] for edition in EDITIONS}
    result_path = folder / "c4_rebuild_comparison.json"
    if args.refresh_reading_records:
        result = json.loads(result_path.read_bytes())
        require(result["C3 comparison SHA-256"] == sha_bytes(comparison_bytes), "comparison basis changed")
        for edition, report in result["editions"].items():
            require(sha_file(out / report["PDF"]) == report["new PDF SHA-256"], "rebuilt PDF changed since comparison")
            current = {row["image"]: {"SHA-256": row["new SHA-256"], "exact PNG and geometry match": True}
                       for row in specs[edition]}
            for row in report["changed regions"]:
                current[row["image"]] = {"SHA-256": row["new PNG SHA-256"], "exact PNG and geometry match": False}
            report["actual reading carry"] = reconcile_readings(
                out, edition, specs[edition], current, report["document geometry and anchors equal"], plan["source_leaves"])
        result["reading record reconciliation UTC"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        complete = all(report["actual reading carry"]["source contexts fully accounted for"] == 180
                       and not report["actual reading carry"]["unbound actual image records"]
                       for report in result["editions"].values())
        valid = not result["unexpected changed regions outside source16"] and all(
            report["document geometry and anchors equal"] for report in result["editions"].values())
        result["pending contexts outside source16"] = [dict(edition=edition, **row)
            for edition, report in result["editions"].items()
            for row in report["actual reading carry"]["pending contexts"] if row["source leaf"] != 16]
        result["status"] = ("All 180 source contexts in each edition are accounted for by exact carry and recorded current views; only the three source16 PNGs changed."
                            if complete and valid else "Actual-reading reconciliation remains incomplete; inspect the recorded pending contexts.")
        result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"result": str(result_path.relative_to(out)), "status": result["status"],
                          "contexts": {edition: report["actual reading carry"]["source contexts fully accounted for"]
                                       for edition, report in result["editions"].items()}, "rendered again": False}, indent=2))
        return 0 if complete and valid else 1
    jobs = [(str(out), edition, comparison["editions"][edition], baseline["editions"][edition], specs[edition])
            for edition in EDITIONS]
    reports = {}
    with ProcessPoolExecutor(max_workers=min(max(1, args.workers), 3)) as pool:
        for edition, report, current in pool.map(compare_edition, jobs):
            report["actual reading carry"] = reconcile_readings(
                out, edition, specs[edition], current, report["document geometry and anchors equal"], plan["source_leaves"])
            reports[edition] = report
    require(comparison_path.read_bytes() == comparison_bytes, "inherited comparison changed during this computation")
    unexpected = [dict(edition=edition, **row) for edition, report in reports.items()
                  for row in report["changed regions"] if row["source leaf"] != 16]
    non16_pending = [dict(edition=edition, **row) for edition, report in reports.items()
                     for row in report["actual reading carry"]["pending contexts"] if row["source leaf"] != 16]
    valid = not unexpected and not non16_pending and all(report["document geometry and anchors equal"] for report in reports.values())
    result = {
        "volume": "VI", "created UTC": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "worker": "GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker restore",
        "purpose": "Exact computational carry across the A0024 one-digit correction; no new native or rendered reading is claimed by this script.",
        "C3 comparison": str(comparison_path.relative_to(out)), "C3 comparison SHA-256": sha_bytes(comparison_bytes),
        "C3 baseline": comparison["baseline"], "C3 baseline SHA-256": sha_bytes(baseline_bytes),
        "final plan": comparison["final plan"], "final plan SHA-256": sha_bytes(plan_bytes),
        "renderer": {"PyMuPDF": fitz.VersionBind, "PNG settings": "Each region's recorded scale, clip, mode, alpha and PNG resolution; bytes rendered and hashed in memory."},
        "regions compared": sum(report["generated regions compared"] for report in reports.values()),
        "exact PNG and region geometry matches": sum(report["exact PNG and region geometry matches"] for report in reports.values()),
        "changed region count": sum(len(report["changed regions"]) for report in reports.values()),
        "editions": reports, "unexpected changed regions outside source16": unexpected,
        "pending contexts outside source16": non16_pending,
        "status": "Exact carry verified outside source16; consult actual-review records for source16's final view." if valid else "Unexpected difference or missing reading correspondence requires inspection.",
    }
    result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": str(result_path.relative_to(out)), "status": result["status"],
                      "compared": result["regions compared"], "unchanged": result["exact PNG and region geometry matches"],
                      "changed": result["changed region count"],
                      "changed images": {edition: [row["image"] for row in report["changed regions"]]
                                         for edition, report in reports.items()}}, indent=2), flush=True)
    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
