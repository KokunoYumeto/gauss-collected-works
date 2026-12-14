"""Record the eleven actually viewed figure bands in each III translation."""
import datetime
import json

from c3_records import OUT, event
from c3_iii_figure_original_receipt import sha


OPENED = {
    "english": {
        36: ["s0036_pdf0041_band01.png", "s0036_pdf0041_band02.png"],
        110: ["s0110_pdf0103_band01.png", "s0110_pdf0103_band02.png"],
        486: ["s0486_pdf0671_band01.png"],
        487: ["s0487_pdf0672_band01.png", "s0487_pdf0672_band02.png"],
        490: ["s0490_pdf0677_band01.png", "s0490_pdf0677_band02.png"],
        492: ["s0492_pdf0680_band01.png", "s0492_pdf0680_band02.png"],
    },
    "german": {
        36: ["s0036_pdf0043_band01.png", "s0036_pdf0043_band02.png"],
        110: ["s0110_pdf0108_band01.png", "s0110_pdf0108_band02.png"],
        486: ["s0486_pdf0686_band01.png"],
        487: ["s0487_pdf0687_band01.png", "s0487_pdf0687_band02.png"],
        490: ["s0490_pdf0692_band01.png", "s0490_pdf0692_band02.png"],
        492: ["s0492_pdf0695_band01.png", "s0492_pdf0695_band02.png"],
    },
}


def main():
    native_receipt_path = OUT / "reviews/III/figures/original/ACTUAL_FIGURE_READ_iii_figures.json"
    original = json.loads(native_receipt_path.read_text())
    prior = {r["source leaf"]: r for r in original["readings"]}
    for edition, opened in OPENED.items():
        folder = OUT / "reviews/III/figures" / edition
        manifest_path = folder / "render_manifest.json"
        manifest = json.loads(manifest_path.read_text())
        assert sha(OUT / manifest["PDF"]) == manifest["PDF SHA-256"]
        region_map = {r["image"].split("/")[-1]: r for r in manifest["regions"]}
        rows = []
        for leaf, names in opened.items():
            images = []
            for name in names:
                row = region_map[name]
                assert row["source leaf"] == leaf and sha(OUT / row["image"]) == row["SHA-256"]
                images.append(row)
            native_images = prior[leaf]["actually reopened native images"]
            for item in native_images:
                assert sha(OUT / item["image"]) == item["SHA-256"]
            finding = prior[leaf]["finding"]
            if leaf == 486:
                caption = "'Region for' and 'and'" if edition == "english" else "'Bereich für' and 'und'"
                finding = (r"The opened figure band shows the continuous repaired lower horizontal boundary, vertical boundary, separate curved bracket pieces, and labels \(i,1+i,0,t,1/t\). The translated words " + caption + r" are legible. The exact lower-line correction agrees with the uninterrupted principal and grey native line previously read; this target has no residual gap at that site.")
            if leaf == 490:
                finding = finding.split(" The native crops were reopened individually")[0] + " The comparison uses the native images actually reopened during the immediately preceding original-PDF review, whose unchanged hashes are listed here."
            if leaf == 492:
                finding = finding.replace("The single opened band contains the complete pentagon and the five cosine definitions.", "The two opened bands together contain the complete pentagon and all five cosine definitions; the second band supplies the last two cosine definitions.")
            rows.append({"source leaf": leaf, "actually opened PDF images": images,
                         "native comparison images previously opened": native_images,
                         "native reading provenance": native_receipt_path.relative_to(OUT).as_posix(),
                         "finding": finding})
        receipt = {
            "worker": "iii_figures", "date UTC": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "edition": edition, "PDF": manifest["PDF"], "PDF SHA-256": manifest["PDF SHA-256"], "PDF pages": manifest["PDF pages"],
            "render manifest": manifest_path.relative_to(OUT).as_posix(), "manifest SHA-256": sha(manifest_path),
            "native reading receipt": native_receipt_path.relative_to(OUT).as_posix(), "native reading receipt SHA-256": sha(native_receipt_path),
            "scope": "Actual visual comparison of six figure leaves only; eleven PDF bands. The fourteen native crops had been actually reopened immediately beforehand for the original comparison and were reused here. No new native-opening claim is made for these target reviews. Reduced locators and seventeen other generated bands receive no reading credit. Surrounding body text and formulas outside the figure/cosine-definition scope receive no credit.",
            "new mismatch found": False, "edition source edits": 0, "readings": rows,
        }
        path = folder / "ACTUAL_FIGURE_READ_iii_figures.json"
        assert not path.exists()
        path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
        lines = [f"# {edition.title()} Volume III: actual figure PDF comparisons", "",
                 f"Reader: `iii_figures`. PDF: `{receipt['PDF']}`; {receipt['PDF pages']} pages. SHA-256: `{receipt['PDF SHA-256']}`.", "",
                 receipt["scope"], "", "All eleven listed PDF bands were actually opened at their generated 300-dpi resolution. The six figure regions agree with the recorded native label/path mappings and their existing qualifications. No new mismatch was found; no edition source was changed.", "",
                 f"The immediately preceding native reading is preserved in `{receipt['native reading receipt']}` (SHA-256 `{receipt['native reading receipt SHA-256']}`).", ""]
        for row in rows:
            lines += [f"## Source leaf {row['source leaf']}", "", row["finding"], "", "Opened PDF image hashes:", ""]
            for item in row["actually opened PDF images"]:
                lines.append(f"- `{item['image']}` — `{item['SHA-256']}`")
            lines += ["", "Native comparison image hashes (prior actual opening):", ""]
            for item in row["native comparison images previously opened"]:
                lines.append(f"- `{item['image']}` — `{item['SHA-256']}`")
            lines.append("")
        (folder / "ACTUAL_FIGURE_READ_iii_figures.md").write_text("\n".join(lines) + "\n")
        event("C3-III-" + edition.upper() + "-FIGURE-PDF-III-FIGURES", "iii_figures",
              "Actually opened eleven " + edition + " PDF bands for source leaves 36, 110, 486, 487, 490, 492, compared with fourteen native crops actually opened immediately beforehand. All recorded figure labels, four open markers and filled dot, repaired continuous boundary, principal R-gap-5 spacing and six corrected looped beta signs agree. No new mismatch in this bounded scope. PDF SHA-256 " + receipt["PDF SHA-256"] + "; exact opened-image hashes and findings in reviews/III/figures/" + edition + "/ACTUAL_FIGURE_READ_iii_figures.json. No whole-page credit.",
              kind="used and rechecked in this run")
        print({"edition": edition, "receipt": str(path), "opened PDF bands": sum(map(len, opened.values()))})


if __name__ == "__main__":
    main()
