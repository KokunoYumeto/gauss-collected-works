"""Record the figure images actually opened by ii_figures; no inferred viewing."""
import csv
import datetime
import hashlib
import json
from pathlib import Path

from PIL import Image
from c3_records import event

OUT = Path(__file__).resolve().parents[1]
DEST = OUT / "reviews/II/figures"
CASE = OUT / "knowledge/CHEATSHEET/cases/G019"
LEAVES = [320, 326, 327, 328, 332, 334, 369]
BT = chr(96)

VIEWED = {
    "english": [
        ("s0320_pdf0304_band01.png", "Both figures, equation and seven-beta scope"),
        ("s0326_pdf0310_band01.png", "Both boundary diamonds"),
        ("s0327_pdf0311_band01.png", "Class diamond"),
        ("s0328_pdf0311_band01.png", "Upper class-diamond boundary and labels"),
        ("s0328_pdf0311_band02.png", "Class diamond remainder and fractional triangle"),
        ("s0332_pdf0316_band01.png", "All three schemata"),
        ("s0334_pdf0318_band01.png", "Locator/context only; triangle not present"),
        ("s0334_pdf0318_band02.png", "Triangle"),
        ("s0369_pdf0356_band01.png", "Lattice upper region"),
        ("s0369_pdf0356_band02.png", "Lattice lower region"),
    ],
    "original": [
        ("s0320_pdf0273_band01.png", "Triangle and adjacent equation"),
        ("s0320_pdf0274_band01.png", "Hexakis figure and seven-beta scope"),
        ("s0326_pdf0280_band01.png", "Both boundary diamonds"),
        ("s0327_pdf0281_band01.png", "Upper class-diamond boundary and labels"),
        ("s0327_pdf0281_band02.png", "Class diamond remainder"),
        ("s0328_pdf0282_band01.png", "Class diamond and fractional triangle"),
        ("s0332_pdf0286_band01.png", "Locator/context only; schemata not present"),
        ("s0332_pdf0286_band02.png", "All three schemata"),
        ("s0334_pdf0288_band02.png", "Locator/context only; triangle not present"),
        ("s0334_pdf0288_band03.png", "Triangle"),
        ("s0369_pdf0321_band01.png", "Lattice upper region"),
        ("s0369_pdf0321_band02.png", "Lattice middle and lower regions"),
        ("s0369_pdf0321_band03.png", "Lattice final row and immediate below-row band"),
    ],
    "german": [
        ("s0320_pdf0311_band01.png", "Both figures, equation and seven-beta scope"),
        ("s0326_pdf0317_band01.png", "Both boundary diamonds"),
        ("s0327_pdf0318_band01.png", "Upper class-diamond boundary and labels"),
        ("s0327_pdf0318_band02.png", "Class diamond remainder"),
        ("s0328_pdf0319_band01.png", "Class diamond and fractional triangle"),
        ("s0332_pdf0323_band02.png", "All three schemata"),
        ("s0334_pdf0325_band03.png", "Triangle"),
        ("s0369_pdf0363_band02.png", "Blank locator; no figure reading credit"),
        ("s0369_pdf0364_band01.png", "Lattice upper region"),
        ("s0369_pdf0364_band02.png", "Lattice lower region and immediate below-row band"),
    ],
}
SOURCES = {
    320: ["II320_triangle_native2x.png", "II320_hexakis_native2x.png", "II320_inequality_native4x.png"],
    326: ["II326_boundaries_native.png"],
    327: ["II327_diamond_native.png", "II1863_p317_right_label12x.png"],
    328: ["II328_figures_native.png"],
    332: ["II332_schemata_left_native2x.png", "II332_schemata_middle_native2x.png", "II332_schemata_right_native2x.png"],
    334: ["II334_triangle_native2x.png"],
    369: ["II369_lattice_rows1_left_native2x.png", "II369_lattice_rows1_right_native2x.png",
          "II369_lattice_rows2_left_native2x.png", "II369_lattice_rows2_right_native2x.png",
          "II369_lattice_rows3_left_native2x.png", "II369_lattice_rows3_right_native2x.png",
          "II369_upper_label_native4x.png"],
}
ASSETS = {
    320: ["native320_triangle.tex", "native320_hexakis.tex"],
    326: ["native326_boundaries.tex"], 327: ["native327_classes.tex"],
    328: ["native328_classes.tex"], 332: ["native332_schemata.tex"],
    334: ["native334_triangle.tex"], 369: ["native369_lattice.tex"],
}
FINDINGS = {
    320: r"The triangle has its three edges and interior \(pqr\); the adjacent equation is \(px+qy+rz=1\). The Hexakis figure has all six boundary sides, three opposite diagonals, and the same corner/centre labels. In upper-left, upper-right, middle-left, middle-right, lower-left and lower-right order, its six regions render \(\varbeta\alpha\gamma,\alpha\varbeta\gamma,\gamma\alpha\varbeta,\alpha\gamma\varbeta,\gamma\varbeta\alpha,\varbeta\gamma\alpha\). The seventh looped beta remains in \(\alpha<\varbeta<\gamma\). Each rendered beta occupies the same variable position as the native crop. The bent branch remains omitted under the qualified D0052 decision. The coordinate table and other surrounding body formulas receive no reading credit from this figure review.",
    326: r"Both boundary diamonds retain \(m,(1+i)m,im,0\) at their four corners. The left has four rings and the right thirteen rings, including its bottom-vertex ring. Their recorded major line gaps match the native figure.",
    327: r"The regions render two primes above, one at the left, three at the right and zero below. The right-hand count was compared to the complete 1863 crop: two descending feet separated within the joined left pair plus the separate right stroke. The principal's locally joined patch remains the qualified source observation in G019. Eight outer rings, four paired ticks, the interior cross, corner labels and recorded major gaps remain in their corresponding positions.",
    328: r"The class diamond retains upper-left one, upper-right two, lower-left zero and lower-right three primes, with eight outer rings, four inner rings and four boundary ticks. The adjacent triangle retains the literal labels \((\frac14+\frac34 i)m\), \(m\), \((\frac12+\frac12 i)m\), \(\frac12m\), \((\frac14+\frac14i)m\), and \(0\). Both small filled points on the top and right sides are present. The English 600 dpi detail supplies the closer view of those two points; both are directly visible in the original and German shared bands.",
    332: r"The left and middle arrangements each retain sixteen positions. The left region labels are \(2,3,2\), \(1,0,1\), \(2,3,2\) by rows; the middle upper labels are \(1,2,2,3\) and its lower labels \(-1,-2,-2,-3\). Each of the two small right rectangles has six points and labels \(1,2,2,3\), with a minus for the upper and a plus for the lower. The lower small rectangle retains the literal \(\frac12\) alone below its left corner. The recorded major gaps remain visible.",
    334: r"The three triangle edges and labels \(\frac12(1+i)m\), \((-1+i)m\), and \(0\) agree with the native crop.",
    369: r"All fifteen rows of eleven positions were compared across the listed bands, accounting for 165 grid positions. Stars remain at row/column \((1,4),(7,10),(9,10),(13,4)\); rings remain at \((3,2),(5,4),(5,8),(7,2),(11,4),(13,8)\). All four parallelograms and the two recorded major edge gaps remain. The first theta is plain; the upper label has two primes, the next lower-left label one, and the bottom label three. The detached below-row dot remains omitted under the qualified D0052 decision. The final row and immediate below-row band were viewed in each edition.",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    result = {
        "volume": "II", "worker": "ii_figures",
        "completed UTC": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "scope": "Eight figure assets on seven source leaves in all three editions; exact adjacent seven-beta scope on 320.",
        "extent": "Targeted figures and named labels only. Locator and blank bands are recorded without figure credit. No whole-source-page or whole-PDF certification.",
        "source leaf set": LEAVES, "editions": {}, "source images actually reopened": [],
        "findings": [],
        "outcome": "All 24 asset/edition comparisons completed; no discrepancy found in the named figure scopes.",
    }
    native_receipt = {r["image"]: r for r in csv.DictReader((CASE / "native_crop_receipt.tsv").open(), delimiter="\t")}
    for leaf, names in SOURCES.items():
        for name in names:
            path = CASE / name
            row = native_receipt[name]
            dimensions = list(Image.open(path).size)
            assert sha(path) == row["SHA-256"]
            assert dimensions == [int(row["width"]), int(row["height"])]
            result["source images actually reopened"].append({
                "source leaf": leaf, "image": str(path.relative_to(OUT)),
                "SHA-256": sha(path), "width": dimensions[0], "height": dimensions[1],
                "witness": row["witness"], "read by": "ii_figures",
            })
    for edition, views in VIEWED.items():
        manifest_path = OUT / "reviews/II" / edition / "render_manifest.json"
        manifest = json.loads(manifest_path.read_text())
        assert sha(OUT / manifest["PDF"]) == manifest["PDF SHA-256"]
        by_name = {Path(row["image"]).name: row for row in manifest["regions"]}
        actual = []
        for name, scope in views:
            row = dict(by_name[name])
            assert row["source leaf"] in LEAVES
            path = OUT / row["image"]
            assert sha(path) == row["SHA-256"]
            assert list(Image.open(path).size) == [row["width"], row["height"]]
            row.update({"reading scope": scope, "read by": "ii_figures", "actually viewed": True})
            actual.append(row)
        result["editions"][edition] = {
            "PDF": manifest["PDF"], "PDF SHA-256": manifest["PDF SHA-256"],
            "shared manifest": str(manifest_path.relative_to(OUT)),
            "shared manifest SHA-256": sha(manifest_path),
            "shared bands actually viewed": actual, "supplemental images actually viewed": [],
            "findings": [{"source leaf": leaf, "result": "reviewed; no figure discrepancy",
                          "finding": FINDINGS[leaf]} for leaf in LEAVES],
        }
    detail = OUT / "reviews/II/english/figures/s0328_triangle_detail_600dpi.png"
    dimensions = list(Image.open(detail).size)
    result["editions"]["english"]["supplemental images actually viewed"].append({
        "source leaf": 328, "PDF page": 311, "clip points": [285, 540, 415, 625],
        "dpi": 600, "image": str(detail.relative_to(OUT)), "SHA-256": sha(detail),
        "width": dimensions[0], "height": dimensions[1], "read by": "ii_figures",
        "reading scope": "Both small filled points and the literal triangle labels",
        "actually viewed": True,
    })
    for leaf in LEAVES:
        result["findings"].append({
            "source leaf": leaf, "assets": ASSETS[leaf], "finding": FINDINGS[leaf],
            "source crops actually reopened": SOURCES[leaf],
            "editions reviewed": ["original", "english", "german"],
        })
    result["counts"] = {
        "figure assets": sum(map(len, ASSETS.values())), "asset/edition comparisons": 24,
        "source leaves": 7, "source images actually reopened": 18,
        "shared PDF bands actually viewed": sum(map(len, VIEWED.values())),
        "supplemental PDF images actually viewed": 1,
        "edition files changed during PDF review": 0,
    }
    assert result["counts"]["shared PDF bands actually viewed"] == 33
    (DEST / "ii_figures_review.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    lines = [
        "# Volume II figure PDF review — ii_figures", "", result["outcome"], "",
        result["scope"], "", result["extent"], "",
        "The original, English and German builds are bound to their exact PDF hashes below. The shared render manifests were read without modification. The 18 source crops were actually reopened once for these comparisons and reused across the three editions; they are not counted as 54 separate openings. G019 supplies the earlier independent source readings and qualified decisions.", "",
        "## Build and image binding", "",
        "| Edition | PDF SHA-256 | Shared bands opened | Supplemental images |",
        "| --- | --- | ---: | ---: |",
    ]
    for edition, data in result["editions"].items():
        lines.append(f"| {edition} | {BT}{data['PDF SHA-256']}{BT} | {len(data['shared bands actually viewed'])} | {len(data['supplemental images actually viewed'])} |")
    lines += ["", "## Figure findings", ""]
    for entry in result["findings"]:
        lines += [f"### Source leaf {entry['source leaf']}", "",
                  "Assets: " + ", ".join(f"{BT}{x}{BT}" for x in entry["assets"]) + ".", "",
                  entry["finding"], "", "Completed in original, English and German.", ""]
    lines += [
        "## Actually viewed PDF images", "",
        "Context-only and blank images below record navigation; the named figures receive credit only from the bands containing them. An earlier two-image call for original leaves 326/327 returned a truncated tool result; both images were subsequently opened individually, and only those successful openings supply their credit.", "",
    ]
    for edition, data in result["editions"].items():
        lines += [f"### {edition}", "",
                  f"Shared manifest SHA-256: {BT}{data['shared manifest SHA-256']}{BT}.", "",
                  "| Image | SHA-256 | Dimensions | Actual reading scope |",
                  "| --- | --- | --- | --- |"]
        for row in data["shared bands actually viewed"] + data["supplemental images actually viewed"]:
            name = Path(row["image"]).name
            link = "../" + edition + "/" + (("figures/" + name) if "/figures/" in row["image"] else name)
            lines.append(f"| [{name}]({link}) | {BT}{row['SHA-256']}{BT} | {row['width']}×{row['height']} | {row['reading scope']} |")
        lines.append("")
    lines += ["## Source images actually reopened", "",
              "Their prior witness provenance and complete source-reading receipt remain in [G019](../../../knowledge/CHEATSHEET/cases/G019/case.md). Only the following 18 current reopenings are asserted here.", "",
              "| Leaf | Source image | SHA-256 | Dimensions |", "| ---: | --- | --- | --- |"]
    for row in result["source images actually reopened"]:
        name = Path(row["image"]).name
        lines.append(f"| {row['source leaf']} | [{name}](../../../knowledge/CHEATSHEET/cases/G019/{name}) | {BT}{row['SHA-256']}{BT} | {row['width']}×{row['height']} |")
    lines += ["", "The machine record [ii_figures_review.json](ii_figures_review.json) retains all PDF pages, crop rectangles, image hashes and per-edition findings. No edition file was changed during this PDF review.", ""]
    (DEST / "ii_figures_receipt.md").write_text("\n".join(lines))
    event(
        "C3-II-FIGURE-PDF-REVIEW", "ii_figures",
        "Completed all eight figure assets on source leaves 320,326,327,328,332,334,369 in original, English and German: 24 asset/edition comparisons. Actual views: 33 shared PDF bands plus one English 600 dpi detail, against 18 actually reopened G019 source crops. Seven looped beta positions, literal fractions, one/two/three prime counts, all 165 lattice positions, four stars, six rings, four parallelograms and recorded major gaps agree in the named scopes. Qualified D0052 omissions remain. Exact PDF/image hashes and per-image extent are in reviews/II/figures/ii_figures_review.json and ii_figures_receipt.md. No discrepancy found; no edition changes; no whole-page reading credit.",
        kind="targeted PDF figure check",
    )
    print(json.dumps(result["counts"], indent=2))


if __name__ == "__main__":
    main()
