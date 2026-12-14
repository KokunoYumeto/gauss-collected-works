"""Record only the original-PDF figure images actually opened by iii_figures."""
import datetime
import hashlib
import json

from PIL import Image

from c3_records import OUT, event


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    folder = OUT / "reviews/III/figures/original"
    manifest_path = folder / "render_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    assert sha(OUT / manifest["PDF"]) == manifest["PDF SHA-256"]
    opened = {
        36: ["s0036_pdf0028_band01.png", "s0036_pdf0028_band02.png"],
        110: ["s0110_pdf0091_band01.png", "s0110_pdf0091_band02.png"],
        486: ["s0486_pdf0517_band02.png"],
        487: ["s0487_pdf0518_band01.png"],
        490: ["s0490_pdf0521_band01.png", "s0490_pdf0521_band02.png"],
        492: ["s0492_pdf0523_band01.png"],
    }
    natives = {
        36: ["III036_fig1_native.png", "III036_fig2_native.png", "III036_fig4_native.png", "III036_fig3_native.png"],
        110: ["III110_region_native.png"],
        486: ["III486_strip_native.png"],
        487: ["III487_strip_native.png"],
        490: ["III490_top_band_native.png", "III490_lower_left_native.png", "III490_lower_right_native.png", "III490_upper_left_native.png", "III490_upper_right_native.png"],
        492: ["III492_pentagon_native.png", "III492_cosines_native.png"],
    }
    findings = {
        36: r"Both opened bands contain all four figure regions. Figure 1 has the principal witness's two unprimed \(G\) labels and \(P,C\). Figure 2 contains the numbered boundary positions \(0\) through \(15\), centre \(C\), diameter, and the six inward curves at \(2,4,6,10,12,14\). Figure 4 has \(G,M,C,N,P\), its branches and separated vertical pieces; the close \(C,N\) labels remain legible. Figure 3 has \(0,1,2,3,4,C\), its circle, diameter, spiral and short branch at \(4\). The four captions retain the principal forms. The recorded qualifications about the detached stroke near \(7\), the figure-4 crescent, and modern curved contours remain in force; this review found no new mismatch in the recorded figure mapping.",
        110: r"The two opened bands together show the numbered labels \(0\) through \(13\), five \(+\) labels, five \(-\) labels, four open markers at \(0,11,12,13\), and the separate filled interior dot. The principal gaps and marker types are visible and legible. The additional dotted outer circle seen in the later witness is not introduced. This is the recorded principal-witness figure mapping, with its printing-intent qualification retained.",
        486: r"The actual figure band shows the repaired continuous lower horizontal boundary, the vertical boundary, the two separate curved bracket pieces, and the labels \(i,1+i,0,t,1/t\). The German words in the original figure, 'Raum für' and 'und', remain readable. The former lower-line gap is absent at the exact corrected site, agreeing with the continuous native ink.",
        487: r"The figure has \(\tfrac12 i,0,t\), the two continuous horizontal boundaries, the vertical boundary, and the separate curved brackets. These labels and paths agree with the opened native strip. The body prose and body formulas outside the figure have no reading credit from this receipt.",
        490: r"Both bands together retain the five interior labels, ten outer labels, ten \(R\)-labels and five paired crossing labels recorded in G023. The principal label \(R\;5\) retains its empty intervening space; the other recorded \(R-k\) labels retain their minuses. The upper pair of \(4\) labels, lower pairs of \(1\) and \(2\), and the remaining crossing labels are legible. The isolated short stroke above the broken outer arc is present. The native crops were reopened individually after a failed oversized image batch; no credit is assigned to that failed batch.",
        492: r"The single opened band contains the complete pentagon and the five cosine definitions. Clockwise from the upper ray, the ten products are \(\delta\varepsilon,\delta\varepsilon\alpha,\varepsilon\alpha,\varepsilon\alpha\varbeta,\alpha\varbeta,\alpha\varbeta\gamma,\varbeta\gamma,\varbeta\gamma\delta,\gamma\delta,\gamma\delta\varepsilon\). The ten Latin labels are \(C,A,D,B,E,C,A,D,B,E\). All five product beta signs and the sixth in \(\cos B=\varbeta\) visibly have the corrected looped form. The other four cosine labels \(\alpha,\gamma,\delta,\varepsilon\) and their Latin letters agree with the native cosine strip.",
    }
    native_dir = OUT / "knowledge/CHEATSHEET/cases/G023"
    regions_by_name = {r["image"].split("/")[-1]: r for r in manifest["regions"]}
    rows = []
    for leaf, image_names in opened.items():
        images = []
        for name in image_names:
            row = regions_by_name[name]
            assert row["source leaf"] == leaf and sha(OUT / row["image"]) == row["SHA-256"]
            images.append(row)
        native_rows = []
        for name in natives[leaf]:
            path = native_dir / name
            with Image.open(path) as im:
                size = list(im.size)
            native_rows.append({"image": path.relative_to(OUT).as_posix(), "SHA-256": sha(path), "dimensions": size})
        rows.append({"source leaf": leaf, "actually opened PDF images": images,
                     "actually reopened native images": native_rows, "finding": findings[leaf]})
    receipt = {
        "worker": "iii_figures", "date UTC": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "PDF": manifest["PDF"], "PDF SHA-256": manifest["PDF SHA-256"], "PDF pages": manifest["PDF pages"],
        "render manifest": manifest_path.relative_to(OUT).as_posix(), "manifest SHA-256": sha(manifest_path),
        "scope": "Actual visual comparison of six figure leaves only; nine PDF bands and fourteen reopened native crops. No whole-page certification. Reduced locators and thirteen other generated bands receive no reading credit.",
        "new mismatch found": False, "edition source edits": 0, "readings": rows,
    }
    path = folder / "ACTUAL_FIGURE_READ_iii_figures.json"
    assert not path.exists()
    path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    lines = ["# Original Volume III: actual figure PDF comparisons", "",
             f"Reader: `iii_figures`. PDF: `{receipt['PDF']}`; {receipt['PDF pages']} pages. SHA-256: `{receipt['PDF SHA-256']}`.", "",
             receipt["scope"], "", "All nine listed PDF bands were actually opened at their generated 300-dpi resolution and compared with the listed native crops. No new mismatch was found within these figure regions. No edition text was changed.", ""]
    for row in rows:
        lines += [f"## Source leaf {row['source leaf']}", "", row["finding"], "", "Opened PDF image hashes:", ""]
        for item in row["actually opened PDF images"]:
            lines.append(f"- `{item['image']}` — `{item['SHA-256']}`")
        lines += ["", "Reopened native image hashes:", ""]
        for item in row["actually reopened native images"]:
            lines.append(f"- `{item['image']}` — `{item['SHA-256']}`")
        lines.append("")
    (folder / "ACTUAL_FIGURE_READ_iii_figures.md").write_text("\n".join(lines) + "\n")
    event("C3-III-ORIGINAL-FIGURE-PDF-III-FIGURES", "iii_figures",
          "Actually opened nine original-PDF bands for source leaves 36, 110, 486, 487, 490, 492 and fourteen native crops; compared the recorded labels, marker types, qualified trace features, continuous repaired strip boundary and six looped beta signs. No new mismatch in these figure regions. PDF SHA-256 " + receipt["PDF SHA-256"] + "; exact opened-image hashes and findings in reviews/III/figures/original/ACTUAL_FIGURE_READ_iii_figures.json. No whole-page credit.",
          kind="used and rechecked in this run")
    print({"receipt": str(path), "opened PDF bands": sum(map(len, opened.values())), "native crops": sum(map(len, natives.values()))})


if __name__ == "__main__":
    main()
