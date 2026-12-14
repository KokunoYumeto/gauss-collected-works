"""Rebind prior actual readings to byte-identical images from the 353 rebuild."""
import copy
import datetime
import hashlib
import json
from pathlib import Path

import fitz
from c3_records import event

OUT = Path(__file__).resolve().parents[1]
REV = OUT / "reviews/II"
BEFORE = REV / "before_353_fix"
BT = chr(96)
EXPECTED = {
    "original": "eebaedb99e38962fe682dbcc8f5fb46dc661ec2048c76e89a24e02e8c8ce56eb",
    "english": "14c6e1ad4eee0f021d9b0b6d379effa4acf2ad50c840f2878cafa50e5e847825",
    "german": "c0a9f71e934c4fa3c49949299dccc97e1c30e2c7c46285db02980bb69161e880",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reconcile(folder, json_name, md_name, event_id):
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    current_json = REV / folder / json_name
    current_md = REV / folder / md_name
    prior_json = BEFORE / folder / json_name
    prior_md = BEFORE / folder / md_name
    assert prior_json.read_bytes() == current_json.read_bytes()
    assert prior_md.read_bytes() == current_md.read_bytes()
    prior = json.loads(prior_json.read_text())
    current = copy.deepcopy(prior)
    certificate_path = REV / folder / "post_353_hash_certificate.json"
    assert not certificate_path.exists()
    certificate = {
        "type": "formal certificate", "worker": "ii_figures", "UTC": now,
        "scope": folder,
        "method": "Read both retained and current PNG byte strings and assert exact equality, then verify both SHA-256 values against their manifests and prior visual receipt. Verify PDF hashes separately. No new visual reading is asserted.",
        "prior JSON receipt": str(prior_json.relative_to(OUT)),
        "prior JSON receipt SHA-256": sha(prior_json),
        "prior Markdown receipt": str(prior_md.relative_to(OUT)),
        "prior Markdown receipt SHA-256": sha(prior_md),
        "editions": {}, "source hash checks": [], "new image views": 0,
    }
    md = prior_md.read_text()
    for edition, old_data in prior["editions"].items():
        old_manifest_path = BEFORE / edition / "render_manifest.json"
        new_manifest_path = REV / edition / "render_manifest.json"
        old_manifest = json.loads(old_manifest_path.read_text())
        new_manifest = json.loads(new_manifest_path.read_text())
        old_pdf = BEFORE / edition / Path(old_data["PDF"]).name
        new_pdf = OUT / new_manifest["PDF"]
        assert sha(old_pdf) == old_data["PDF SHA-256"] == old_manifest["PDF SHA-256"]
        assert sha(new_pdf) == new_manifest["PDF SHA-256"] == EXPECTED[edition]
        old_rows = {Path(x["image"]).name: x for x in old_manifest["regions"]}
        new_rows = {Path(x["image"]).name: x for x in new_manifest["regions"]}
        old_views = (old_data["shared bands actually viewed"] if folder == "figures"
                     else [old_data["actually viewed band"]])
        checks = []
        for old_view in old_views:
            name = Path(old_view["image"]).name
            old_row, new_row = old_rows[name], new_rows[name]
            old_image = BEFORE / edition / name
            new_image = OUT / new_row["image"]
            assert old_image.read_bytes() == new_image.read_bytes()
            old_hash, new_hash = sha(old_image), sha(new_image)
            assert old_hash == new_hash == old_row["SHA-256"] == new_row["SHA-256"] == old_view["SHA-256"]
            for key in ["source leaf", "PDF page", "clip points", "width", "height"]:
                assert old_row[key] == new_row[key] == old_view[key]
            checks.append({
                "previous image": str(old_image.relative_to(OUT)),
                "current image": str(new_image.relative_to(OUT)),
                "previous SHA-256": old_hash, "current SHA-256": new_hash,
                "byte strings identical": True, "manifest location identical": True,
                "source leaf": new_row["source leaf"], "PDF page": new_row["PDF page"],
                "clip points": new_row["clip points"], "width": new_row["width"],
                "height": new_row["height"],
            })
        edition_cert = {
            "previous PDF": str(old_pdf.relative_to(OUT)),
            "previous PDF SHA-256": old_data["PDF SHA-256"],
            "current PDF": str(new_pdf.relative_to(OUT)),
            "current PDF SHA-256": EXPECTED[edition],
            "previous manifest SHA-256": sha(old_manifest_path),
            "current manifest SHA-256": sha(new_manifest_path),
            "band equality checks": checks,
        }
        if folder == "figures":
            supplements = old_data["supplemental images actually viewed"]
            edition_cert["supplemental equality checks"] = []
            for supplement in supplements:
                old_detail = BEFORE / edition / "figures" / Path(supplement["image"]).name
                current_detail = OUT / supplement["image"]
                assert old_detail.read_bytes() == current_detail.read_bytes()
                assert sha(old_detail) == supplement["SHA-256"]
                with fitz.open(new_pdf) as doc:
                    pix = doc[supplement["PDF page"] - 1].get_pixmap(
                        matrix=fitz.Matrix(600 / 72, 600 / 72),
                        clip=fitz.Rect(*supplement["clip points"]),
                        colorspace=fitz.csGRAY, alpha=False)
                    png = pix.tobytes("png")
                assert png == old_detail.read_bytes()
                edition_cert["supplemental equality checks"].append({
                    "prior opened detail": str(old_detail.relative_to(OUT)),
                    "current detail": str(current_detail.relative_to(OUT)),
                    "current PDF": str(new_pdf.relative_to(OUT)),
                    "current PDF page": supplement["PDF page"],
                    "clip points": supplement["clip points"],
                    "render method": "PyMuPDF Matrix(600/72,600/72), csGRAY, alpha=False, PNG",
                    "prior SHA-256": supplement["SHA-256"],
                    "current PDF rerender SHA-256": hashlib.sha256(png).hexdigest(),
                    "byte strings identical": True,
                    "new image views": 0,
                })
        else:
            retained = OUT / old_data["retained image"]
            assert retained.read_bytes() == (OUT / new_rows[Path(old_views[0]["image"]).name]["image"]).read_bytes()
            edition_cert["retained snapshot also byte-identical"] = True
        certificate["editions"][edition] = edition_cert
        updated = current["editions"][edition]
        updated["PDF SHA-256 at actual visual opening"] = old_data["PDF SHA-256"]
        updated["PDF SHA-256"] = EXPECTED[edition]
        updated["shared manifest SHA-256"] = sha(new_manifest_path)
        updated["current build binding"] = "Exact PNG byte equality to the prior actually opened images; no additional visual opening."
        md = md.replace(old_data["PDF SHA-256"], EXPECTED[edition])
        if "shared manifest SHA-256" in old_data:
            md = md.replace(old_data["shared manifest SHA-256"], sha(new_manifest_path))
    for source in prior["source images actually reopened"]:
        actual = sha(OUT / source["image"])
        assert actual == source["SHA-256"]
        certificate["source hash checks"].append({
            "image": source["image"], "prior SHA-256": source["SHA-256"],
            "current SHA-256": actual, "same bytes identified by SHA-256": True,
            "new image views": 0,
        })
    count = sum(len(x["band equality checks"]) for x in certificate["editions"].values())
    assert count == (33 if folder == "figures" else 3)
    certificate["shared band equality check count"] = count
    certificate["result"] = "Every previously reviewed band in this receipt is byte-identical in the current build; the prior exact source comparison applies to those identical rendered image bytes."
    certificate_path.write_text(json.dumps(certificate, indent=2, ensure_ascii=False) + "\n")
    current["hash reconciliation UTC"] = now
    current["prior visual receipt"] = str(prior_json.relative_to(OUT))
    current["hash reconciliation certificate"] = str(certificate_path.relative_to(OUT))
    current["hash reconciliation certificate SHA-256"] = sha(certificate_path)
    current["new visual readings during reconciliation"] = 0
    if folder == "A0002":
        current["status"] = "Complete for the current PDF hashes by the exact prior visual comparison and the byte-equality certificate."
    current_json.write_text(json.dumps(current, indent=2, ensure_ascii=False) + "\n")
    heading, rest = md.split("\n", 1)
    supplement_note = (" The English 600 dpi triangle detail was also regenerated in memory from the current PDF and was byte-identical to the earlier opened PNG." if folder == "figures" else "")
    section = [
        "", "## Reconciliation after the leaf-353 rebuild", "",
        f"The prior actual visual readings are preserved in [before_353_fix](../before_353_fix/{folder}/{md_name}). This current receipt binds those same readings to the rebuilt PDFs through {count} exact shared-band byte comparisons.{supplement_note} No additional image viewing or source reading was claimed during reconciliation.", "",
        "The source-crop hashes remain unchanged. Current PDF hashes are shown below; the full old-to-current PDF and image mapping is in [post_353_hash_certificate.json](post_353_hash_certificate.json).", "",
        "| Edition | PDF hash at actual visual opening | Current PDF hash |",
        "| --- | --- | --- |",
    ]
    for edition, data in certificate["editions"].items():
        section.append(f"| {edition} | {BT}{data['previous PDF SHA-256']}{BT} | {BT}{data['current PDF SHA-256']}{BT} |")
    current_md.write_text(heading + "\n" + "\n".join(section) + "\n" + rest)
    event(
        event_id, "ii_figures",
        f"Reconciled {folder} visual receipt to the post-353 current PDFs by {count} exact retained/current PNG byte-string equalities, SHA-256 and manifest-coordinate checks. "
        + ("The additional English 600 dpi triangle detail regenerates byte-identically from the new PDF. " if folder == "figures" else "")
        + f"Prior receipts remain byte-for-byte under reviews/II/before_353_fix/{folder}; source-crop hashes are unchanged. Certificate: {certificate_path.relative_to(OUT)}. Zero new image views, zero source edits.",
        kind="computation or formal certificate",
    )
    return {"scope": folder, "band equality checks": count, "certificate": str(certificate_path.relative_to(OUT))}


if __name__ == "__main__":
    print(json.dumps([
        reconcile("figures", "ii_figures_review.json", "ii_figures_receipt.md", "C3-II-FIGURE-PDF-REBIND-353"),
        reconcile("A0002", "review.json", "receipt.md", "C3-II-A0002-PDF-REBIND-353"),
    ], indent=2))
