"""Reconcile prior actual images and the two freshly viewed final III333 bands.

No source transaction or mathematical proof is rerun.  The historical review
tree remains immutable.  Current receipts point to the final PDFs and spell out
which images are supported by exact byte identity and which were reopened.
"""
import copy
import datetime
import json
from pathlib import PurePosixPath

from c3_records import OUT, event
from c3_iii_figure_original_receipt import sha


BASE = OUT / "reviews/III"
ARCHIVE = BASE / "before_333_fix/reviews"
COMPARISON = BASE / "post_333_render_comparison.json"
CERT = BASE / "iii_figures_final_reconciliation.json"
FINAL_HASHES = {
    "original": "e2a031f493b433465829fdcd4e062b71456987f6224e8df80750e4f529b20131",
    "english": "4542cddab08318b62678f2ffc786996461f0673a0dfa2feffa4295a583087bcb",
    "german": "a87916ea6c7444df749699ae4b80604e28c88d96933bc2b4b0fd24fd797b0058",
}
REOPENED = {
    "reviews/III/original/s0333_pdf0319_band01.png",
    "reviews/III/original/s0333_pdf0319_band02.png",
}
FINAL_333 = (
    r"The two rebuilt PDF bands were actually reopened. All fifteen newly corrected beta signs in the three Article 40 coefficient rows now have the native looped form: five per row, retaining the one-/two-/three-prime coefficient and powers \(\mu-j,\mu+j,2\mu-j,2\mu+j\) in the displayed rows \(j=1,2,3\). "
    r"The four earlier looped signs remain in \(\delta^m=\varbeta^m-\varbeta^{3m}+\varbeta^{5m}-\varbeta^{7m}+\mathrm{etc.}\); the first exponent is visibly \(m\), the second \(3m\). "
    r"The one-, two-, and three-prime runs on the displayed \(\delta\) and looped beta retain their native counts and placement. The one-/two-prime \(X\) and \(g\) forms, one-prime \(\lambda\) forms, both \(180^{0}/\mu\) expressions, and all displayed operators remain legible and agree with the prior actual native readings. "
    r"The separate top-angle band containing \(180^{0},360^{0},540^{0}\) is byte-identical to its prior actual reading. The prior fifteen-glyph counterpart mismatch is resolved. No further mismatch was found within this assigned notation scope."
)


def archived_image(relative):
    assert relative.startswith("reviews/III/")
    return ARCHIVE / relative[len("reviews/III/"):]


def current_manifest(relative):
    path = OUT / relative
    data = json.loads(path.read_text())
    return path, data, {r["image"]:r for r in data["regions"]}


def main():
    assert not CERT.exists(), "Preserve the previous final certificate before another reconciliation."
    comparison = json.loads(COMPARISON.read_text())
    comparisons = {}
    for manifest in comparison["manifests"]:
        for row in manifest["comparisons"]:
            assert row["image"] not in comparisons
            comparisons[row["image"]] = row
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    pdfs = {}
    for edition, expected in FINAL_HASHES.items():
        row = comparison["editions"][edition]
        final_pdf = OUT / "builds/III" / edition / ("III_" + edition + ".pdf")
        old_pdf = BASE / "before_333_fix/builds" / edition / ("III_" + edition + ".pdf")
        assert sha(final_pdf) == row["new PDF SHA-256"] == expected
        assert sha(old_pdf) == row["old PDF SHA-256"]
        pdfs[edition] = {"PDF": final_pdf.relative_to(OUT).as_posix(), "SHA-256": expected,
                         "pages": row["pages"], "prior PDF": old_pdf.relative_to(OUT).as_posix(),
                         "prior PDF SHA-256": row["old PDF SHA-256"]}

    certificate_rows = []

    def reconcile_images(old_images, regions, group):
        result = []
        for old in old_images:
            image = old["image"]
            comp = comparisons[image]
            new = regions[image]
            old_path = archived_image(image)
            new_path = OUT / image
            assert sha(old_path) == old["SHA-256"] == comp["old SHA-256"]
            assert sha(new_path) == new["SHA-256"] == comp["new SHA-256"]
            same_coordinates = old["clip points"] == new["clip points"]
            if not same_coordinates:
                assert image == "reviews/III/original/s0333_pdf0319_band02.png"
                assert old["clip points"][:3] == new["clip points"][:3]
                anchor_change = comparison["editions"]["original"]["changed native anchor coordinates"]
                assert len(anchor_change) == 1 and anchor_change[0]["name"] == "native-334"
                assert old["clip points"][3] - 20 == anchor_change[0]["old"][2]
                assert new["clip points"][3] - 20 == anchor_change[0]["new"][2]
            identical = old_path.read_bytes() == new_path.read_bytes()
            assert identical == comp["identical"]
            if not identical:
                assert group == "five original notation leaves" and image in REOPENED
            else:
                assert image not in REOPENED
            certificate_rows.append({"group": group, "image": image,
                                     "prior image": old_path.relative_to(OUT).as_posix(),
                                     "source leaf": old["source leaf"], "PDF page": old["PDF page"],
                                     "prior clip points": old["clip points"], "final clip points": new["clip points"],
                                     "clip coordinates identical": same_coordinates,
                                     "prior image dimensions": [old["width"], old["height"]],
                                     "final image dimensions": [new["width"], new["height"]],
                                     "prior SHA-256": old["SHA-256"], "final SHA-256": new["SHA-256"],
                                     "actual bytes identical": identical,
                                     "reading basis": "prior actual opening plus exact byte identity" if identical else "new final image actually reopened by iii_figures"})
            result.append(new)
        return result

    original_native_archive = ARCHIVE / "figures/original/ACTUAL_FIGURE_READ_iii_figures.json"
    for edition in ["original", "english", "german"]:
        archive_path = ARCHIVE / "figures" / edition / "ACTUAL_FIGURE_READ_iii_figures.json"
        previous = json.loads(archive_path.read_text())
        current = copy.deepcopy(previous)
        manifest_path, manifest, regions = current_manifest(f"reviews/III/figures/{edition}/render_manifest.json")
        assert manifest["PDF SHA-256"] == FINAL_HASHES[edition]
        for reading in current["readings"]:
            reading["actually opened PDF images"] = reconcile_images(reading["actually opened PDF images"], regions, "figure " + edition)
            native_key = "actually reopened native images" if edition == "original" else "native comparison images previously opened"
            for native in reading[native_key]:
                assert sha(OUT / native["image"]) == native["SHA-256"]
            if edition != "original":
                reading["native reading provenance"] = original_native_archive.relative_to(OUT).as_posix()
        current["PDF SHA-256"] = manifest["PDF SHA-256"]
        current["manifest SHA-256"] = sha(manifest_path)
        current["reconciled UTC"] = now
        current["historical actual-reading receipt"] = archive_path.relative_to(OUT).as_posix()
        current["historical actual-reading receipt SHA-256"] = sha(archive_path)
        current["final-build reconciliation"] = "Every listed figure band has exactly the same bytes as its historically recorded actual opening. No additional visual reading is claimed for this reconciliation. The original source-reading scope and qualifications remain unchanged."
        current["reconciliation certificate"] = CERT.relative_to(OUT).as_posix()
        if edition != "original":
            current["native reading receipt"] = original_native_archive.relative_to(OUT).as_posix()
            current["native reading receipt SHA-256"] = sha(original_native_archive)
        destination = BASE / "figures" / edition / "ACTUAL_FIGURE_READ_iii_figures.json"
        destination.write_text(json.dumps(current, ensure_ascii=False, indent=2) + "\n")
        lines = [f"# Final {edition} Volume III: figure comparison receipt", "",
                 f"Final PDF: `{current['PDF']}`; {current['PDF pages']} pages; SHA-256 `{current['PDF SHA-256']}`.", "",
                 current["scope"], "", current["final-build reconciliation"], "",
                 f"Historical actual-reading receipt: `{current['historical actual-reading receipt']}`; SHA-256 `{current['historical actual-reading receipt SHA-256']}`.", "",
                 f"Exact reconciliation: `{current['reconciliation certificate']}`.", ""]
        for reading in current["readings"]:
            lines += [f"## Source leaf {reading['source leaf']}", "", reading["finding"], "", "Previously opened figure images, now verified byte-identical:", ""]
            for image in reading["actually opened PDF images"]:
                lines.append(f"- `{image['image']}` — `{image['SHA-256']}`")
            lines.append("")
        destination.with_suffix(".md").write_text("\n".join(lines) + "\n")

    archive_path = ARCHIVE / "original/original_iii_figures_notation_review.json"
    previous = json.loads(archive_path.read_text())
    current = copy.deepcopy(previous)
    manifest_path, manifest, regions = current_manifest("reviews/III/original/render_manifest.json")
    assert manifest["PDF SHA-256"] == FINAL_HASHES["original"]
    for reading in current["readings"]:
        reading["actually opened PDF bands"] = reconcile_images(reading["actually opened PDF bands"], regions, "five original notation leaves")
        for image in reading["actually opened existing native crops"]:
            assert sha(OUT / image["image"]) == image["SHA-256"]
        if reading["source leaf"] == 333:
            reading["pre-repair finding"] = reading["finding"]
            reading["finding"] = FINAL_333
    for detail in current["actually opened extra details"]:
        if detail["kind"] == "PDF detail":
            old_image = archived_image(detail["image"])
            assert sha(old_image) == detail["SHA-256"]
            detail["image"] = old_image.relative_to(OUT).as_posix()
            old_source = archived_image(detail["source"][len("out/"):])
            assert sha(old_source) == detail["source SHA-256"]
            detail["source"] = "out/" + old_source.relative_to(OUT).as_posix()
            detail["scope"] = "Historical detail retained solely for the resolved initial exponent suspicion; the final full PDF bands were actually reopened."
        else:
            assert sha(OUT / detail["image"]) == detail["SHA-256"]
    current["PDF SHA-256"] = FINAL_HASHES["original"]
    current["manifest SHA-256"] = sha(manifest_path)
    current["reconciled UTC"] = now
    current["historical actual-reading receipt"] = archive_path.relative_to(OUT).as_posix()
    current["historical actual-reading receipt SHA-256"] = sha(archive_path)
    current["new mismatch"] = None
    current["status"] = "Final-build comparison complete. The two changed original III333 bands were actually reopened; all fifteen new looped beta signs, four earlier ones, selected prime counts and raised-zero forms agree. Eight other previously opened notation bands have exactly identical bytes. No unresolved mismatch in this assigned scope."
    current["reconciliation certificate"] = CERT.relative_to(OUT).as_posix()
    current["final images actually reopened"] = [regions[p] for p in sorted(REOPENED)]
    current["source repair receipt"] = "knowledge/CHEATSHEET/cases/G025/beta333_article40_receipt.json"
    current["source repair receipt SHA-256"] = sha(OUT / current["source repair receipt"])
    destination = BASE / "original/original_iii_figures_notation_review.json"
    destination.write_text(json.dumps(current, ensure_ascii=False, indent=2) + "\n")
    lines = ["# Final original Volume III: five bounded notation comparisons", "",
             f"Final PDF: `{current['PDF']}`, 542 pages, SHA-256 `{current['PDF SHA-256']}`.", "",
             current["scope"], "", current["status"], "",
             f"Historical receipt: `{current['historical actual-reading receipt']}`; SHA-256 `{current['historical actual-reading receipt SHA-256']}`.", "",
             f"Exact reconciliation: `{current['reconciliation certificate']}`. The historical exponent-detail image remains explicitly attached to the superseded build; it receives no final-build opening claim.", ""]
    for reading in current["readings"]:
        lines += [f"## Source leaf {reading['source leaf']}", "", reading["finding"], "", "Final image hashes:", ""]
        for image in reading["actually opened PDF bands"]:
            basis = "actually reopened final image" if image["image"] in REOPENED else "prior actual opening; bytes identical"
            lines.append(f"- `{image['image']}` — `{image['SHA-256']}` ({basis}).")
        lines.append("")
    destination.with_suffix(".md").write_text("\n".join(lines) + "\n")

    figures = [r for r in certificate_rows if r["group"].startswith("figure ")]
    notation = [r for r in certificate_rows if r["group"] == "five original notation leaves"]
    assert len(figures) == 31 and all(r["actual bytes identical"] for r in figures)
    assert len(notation) == 10 and sum(r["actual bytes identical"] for r in notation) == 8
    assert {r["image"] for r in notation if not r["actual bytes identical"]} == REOPENED
    certificate = {"worker": "iii_figures", "date UTC": now, "final PDFs": pdfs,
                   "root render comparison": COMPARISON.relative_to(OUT).as_posix(), "root comparison SHA-256": sha(COMPARISON),
                   "scope": "Only this worker's thirty-one prior figure bands across all three editions and ten prior original notation bands. Thirty-nine byte-identical images carry their historical actual-reading evidence; the two changed original III333 bands were actually reopened.",
                   "figure bands identical": 31, "notation bands identical": 8, "changed notation bands actually reopened": 2,
                   "final III333 actual reading": FINAL_333,
                   "one clip adjustment": "The actually reread original333 band02 lower edge follows the changed native-334 anchor: 517.5700073242188 to517.7899780273438 points, with image height891 to892 pixels. Both exact rectangles are retained; all other selected rectangles are identical.",
                   "source edits": 0, "proof reruns": 0,
                   "image correspondences": certificate_rows}
    CERT.write_text(json.dumps(certificate, ensure_ascii=False, indent=2) + "\n")
    lines = ["# Final Volume III figure and notation review reconciliation", "", certificate["scope"], "",
             "| Edition | Pages | Final PDF SHA-256 |", "|---|---:|---|",
             *[f"| {e} | {r['pages']} | `{r['SHA-256']}` |" for e,r in pdfs.items()], "",
             "## Actual rereading of the changed bands", "", FINAL_333, "",
             "## Exact image correspondence", "", certificate["one clip adjustment"], "",
             "All 31 previously opened figure bands and eight of the ten previously opened original notation bands have identical old/current bytes. The two remaining original notation bands were actually reopened. Every entry below records that precise basis; generated but previously unviewed images receive no credit.", "",
             "| Group | Image | Basis | Final SHA-256 |", "|---|---|---|---|"]
    for r in certificate_rows:
        lines.append(f"| {r['group']} | `{r['image']}` | {r['reading basis']} | `{r['final SHA-256']}` |")
    CERT.with_suffix(".md").write_text("\n".join(lines) + "\n")
    event("C3-III333-FINAL-PDF-III-FIGURES", "iii_figures",
          "Actually reopened final original source333 PDF page319 bands01 and02. The fifteen new looped beta signs, four earlier looped signs, selected one-/two-/three-prime counts and raised-zero forms agree with the prior actual native readings. The initial first-exponent suspicion remains resolved without an exponent edit. Final PDF SHA-256 " + FINAL_HASHES["original"] + "; current findings and exact hashes in reviews/III/original/original_iii_figures_notation_review.json.",
          kind="used and rechecked in this run")
    event("C3-III-FIGURES-NOTATION-FINAL-HASH-RECONCILIATION", "iii_figures",
          "Verified exact old/current byte equality for all31 previously opened figure bands across original/English/German and8 of10 previously opened original notation bands. Only the2 changed original333 bands required and received actual fresh opening. Historical receipts and PDF bytes remain under reviews/III/before_333_fix; all41 image mappings, both hashes, exact prior/final clip coordinates and final PDF hashes are certified in reviews/III/iii_figures_final_reconciliation.json. The second reread band has the separately recorded lower-edge adjustment from the native-334 anchor; the other40 clip rectangles are identical. No additional visual-reading credit for identical images, no whole-page claim, no source changes or proof reruns.",
          kind="computation or formal certificate")
    print({"figure bands identical": 31, "notation bands identical": 8, "changed bands actually reopened": 2,
           "certificate": str(CERT)})


if __name__ == "__main__":
    main()
