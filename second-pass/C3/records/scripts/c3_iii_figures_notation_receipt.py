"""Record actual bounded original-PDF comparisons before the fifteen-beta repair."""
import datetime
import json

from PIL import Image

from c3_records import OUT, ROOT, event
from c3_iii_figure_original_receipt import sha


PDF_IMAGES = {
    306: ["s0306_pdf0289_band01.png", "s0306_pdf0289_band02.png"],
    308: ["s0308_pdf0292_band01.png"],
    333: ["s0333_pdf0318_band01.png", "s0333_pdf0319_band01.png", "s0333_pdf0319_band02.png"],
    369: ["s0369_pdf0356_band01.png", "s0369_pdf0356_band02.png"],
    424: ["s0424_pdf0434_band01.png", "s0424_pdf0435_band01.png"],
}
NATIVE_IMAGES = {
    306: ["III306-middle-left-iii-pages.png", "III306-middle-right-iii-pages.png"],
    308: ["III308-middle-left-iii-pages.png", "III308-middle-right-iii-pages.png"],
    333: ["III333-top-left-iii-pages.png", "III333-top-right-iii-pages.png", "III333-middle-left-iii-pages.png", "III333-middle-right-iii-pages.png", "III333-bottom-left-iii-pages.png", "III333-bottom-right-iii-pages.png"],
    369: ["III369-top-left-iii-pages.png", "III369-top-right-iii-pages.png", "III369-iii_figures-prime-left.png", "III369-iii_figures-prime-right.png"],
    424: ["III424-case1-left-iii-pages.png", "III424-case1-right-iii-pages.png", "III424-case2-left-iii-pages.png", "III424-case2-right-iii-pages.png"],
}
DETAILS = [
    ("detail_iii_figures_s0333_beta_power_3x.png", "out/reviews/III/original/s0333_pdf0319_band01.png", [135,805,400,900], 3, "PDF detail"),
    ("detail_iii_figures_s0333_native_beta_power_3x.png", "out/knowledge/CHEATSHEET/cases/G025/III333-middle-left-iii-pages.png", [290,315,750,410], 3, "native detail"),
    ("detail_iii_figures_s0333_prime_context_left.png", "scans/III/III_s0333.png", [100,900,1500,1510], 1, "native detail"),
    ("detail_iii_figures_s0333_prime_context_right.png", "scans/III/III_s0333.png", [1400,900,2768,1510], 1, "native detail"),
    ("detail_iii_figures_s0333_prime_continuation_left.png", "scans/III/III_s0333.png", [100,1900,1500,3180], 1, "native detail"),
    ("detail_iii_figures_s0333_prime_continuation_right.png", "scans/III/III_s0333.png", [1400,1900,2768,3180], 1, "native detail"),
]
FINDINGS = {
    306: r"The one assigned beta in \(\alpha^m\cos mx+\varbeta^m\sin mx\) has the native looped form in the PDF. The adjacent \(360^{0}\) has the same raised-zero atom. The first prime line clipped at the lower end of the second band belongs to the following source leaf \(307\), as the exact SourceLeaf boundary confirms; it receives no reading credit in this five-leaf review.",
    308: r"All three assigned looped beta signs match: the product coefficient \(\varbeta^m\sin\tfrac12s\), the following \(\varbeta^m\sin(ma+(2m-1)90^{0})\), and the terminal \(-\varbeta^m\cos ma\) inside its parenthesis. Both displayed \(90^{0}\) atoms remain raised zeros. No mismatch was found within this native product/transformation context.",
    333: r"The four previously corrected looped beta signs in \(\delta^m=\varbeta^m-\varbeta^{3m}+\varbeta^{5m}-\varbeta^{7m}+\mathrm{etc.}\) agree. An initial visual suspicion about the first exponent was withdrawn after opening the two tight details: both native and PDF show \(m\) alone, followed by \(3m\) on the second term, and the active source agrees. The three top angle values \(180^{0},360^{0},540^{0}\), and both instances of \(180^{0}/\mu\), retain the native raised-zero form. The one-, two-, and three-prime runs on the displayed \(\delta\) and \(\beta\), the one-/two-prime \(X\) and \(g\) forms, and the checked one-prime \(\lambda\) forms agree in count and placement. The new native prime-context crops show fifteen additional looped beta signs in the three Article 40 coefficient rows: five in each row, on the primed beta and the powers \(\mu-j,\mu+j,2\mu-j,2\mu+j\) for the three displayed values \(j=1,2,3\). This PDF renders all fifteen with conventional beta. Root independently opened the two new native crops and the PDF band and confirmed this bounded counterpart mismatch. A fifteen-token-per-edition repair is authorized under the existing notation place; no additional place is needed.",
    369: r"Both beta signs in \(m=\surd(\alpha+\varbeta)\) and \(n=\surd(\alpha-\varbeta)\) have the native looped form in the PDF; the adjacent \(360^{0}\) retains its raised zero. The perimeter expression agrees through the actual one-, two-, three-, and four-prime runs on its \(m\) and \(n\) factors. Those runs are shown across the two opened PDF bands and the native prime-left/right pair. No mismatch was found in the selected formulas.",
    424: r"Each of cases I and II has three correctly looped beta signs: one in the angle sum and two in the sine/cosine definitions. The sums retain \(180^{0}\) and \(90^{0}\) with raised-zero atoms. The assigned six signs and their immediately surrounding formula tokens agree with the four native case crops. Body material following these case definitions receives no credit from this receipt.",
}


def image_info(path):
    with Image.open(path) as im:
        size = list(im.size)
    return {"image": path.relative_to(OUT).as_posix(), "SHA-256": sha(path), "dimensions": size}


def main():
    folder = OUT / "reviews/III/original"
    manifest_path = folder / "render_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    assert manifest["PDF SHA-256"] == "dec71a035af9c21c2a8187803d45b86e8411289071601f23447a91071c10df1d"
    assert sha(OUT / manifest["PDF"]) == manifest["PDF SHA-256"]
    region_map = {r["image"].split("/")[-1]:r for r in manifest["regions"]}
    readings = []
    for leaf, names in PDF_IMAGES.items():
        images = [region_map[n] for n in names]
        for item in images:
            assert sha(OUT / item["image"]) == item["SHA-256"]
        natives = [image_info(OUT / "knowledge/CHEATSHEET/cases/G025" / n) for n in NATIVE_IMAGES[leaf]]
        readings.append({"source leaf": leaf, "actually opened PDF bands": images,
                         "actually opened existing native crops": natives, "finding": FINDINGS[leaf]})
    details = []
    for name, source, box, scale, kind in DETAILS:
        row = image_info(folder / name)
        row.update({"source": source, "source SHA-256": sha(ROOT / source), "source pixel box": box,
                    "scale": scale, "resampling": "NEAREST", "kind": kind, "actually opened": True})
        details.append(row)
    receipt = {"worker": "iii_figures", "date UTC": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               "PDF": manifest["PDF"], "PDF SHA-256": manifest["PDF SHA-256"], "PDF pages": 542,
               "manifest": manifest_path.relative_to(OUT).as_posix(), "manifest SHA-256": sha(manifest_path),
               "scope": "Five assigned notation regions; ten actually opened original-PDF bands plus one PDF detail, eighteen existing native crops plus five native details. No whole-page certification. Navigation locators receive no reading credit.",
               "new mismatch": "Fifteen conventional-beta PDF counterparts of native looped beta signs in the three Article 40 rows on source leaf 333.",
               "status": "Current-build comparison completed; bounded fifteen-beta repair authorized and pending when this receipt was written.",
               "initial exponent suspicion": r"Withdrawn after the actual tight comparison: first exponent \(m\) in both witnesses, second \(3m\). No exponent correction.",
               "edition source edits by this receipt": 0, "readings": readings, "actually opened extra details": details}
    path = folder / "original_iii_figures_notation_review.json"
    assert not path.exists()
    path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    lines = ["# Original Volume III: five bounded notation comparisons", "",
             f"Reader: `iii_figures`. PDF: `{receipt['PDF']}`, 542 pages, SHA-256 `{receipt['PDF SHA-256']}`.", "",
             receipt["scope"], "", receipt["status"], ""]
    for row in readings:
        lines += [f"## Source leaf {row['source leaf']}", "", row["finding"], "", "Actually opened image hashes:", ""]
        for item in row["actually opened PDF bands"] + row["actually opened existing native crops"]:
            lines.append(f"- `{item['image']}` — `{item['SHA-256']}`")
        lines.append("")
    lines += ["## Extra details actually opened", ""]
    for row in details:
        lines.append(f"- `{row['image']}` — `{row['SHA-256']}`; source `{row['source']}`, pixel box `{row['source pixel box']}`, scale {row['scale']}.")
    (folder / "original_iii_figures_notation_review.md").write_text("\n".join(lines) + "\n")
    event("C3-III-ORIGINAL-FIVE-NOTATION-PDF-III-FIGURES", "iii_figures",
          "Actually compared ten PDF bands on source leaves 306, 308, 333, 369, 424 against eighteen existing native crops and five additional native details. The sixteen previously assigned looped beta signs and selected prime/raised-zero runs agree. The additional native Article 40 rows on 333 show fifteen looped beta signs whose current PDF counterparts remain conventional beta; root independently confirmed both new native crops and the PDF band. The initial first-exponent suspicion was resolved by tight details: both print and PDF have m. Exact hashes and bounded findings in reviews/III/original/original_iii_figures_notation_review.json. No whole-page credit; source repair follows separately.",
          kind="used and rechecked in this run")
    print({"receipt": str(path), "PDF bands": 10, "native crops and details": 23, "new glyph positions": 15})


if __name__ == "__main__":
    main()
