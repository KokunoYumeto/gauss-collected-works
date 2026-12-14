"""Record actual G023 readings and their bounded dispositions once."""
import hashlib
import json
from pathlib import Path
from PIL import Image

from c3_records import OUT, ROOT, active_path, add_place, append_markdown, append_tsv, event, read_tsv

CASE = OUT / "knowledge/CHEATSHEET/cases/G023"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert not (CASE / "native_read_receipt.json").exists()
    provenance = {}
    for name in ["initial_crop_provenance.json", "comparison_crop_provenance.json", "remaining_crop_provenance.json", "strip_crop_provenance.json", "pentagram_detail_provenance.json"]:
        for r in json.loads((CASE / name).read_text()):
            key = r.get("image", r.get("file"))
            provenance[key] = r
    scopes = {
        "III036_fig1_native.png": "Caption, G/G/P/C labels and principal baseline/PC contour.",
        "III036_fig2_native.png": "Caption; labels0 through15 andC; six inward curves, diameter and detached mark near7.",
        "III036_fig3_native.png": "Caption; labels0 through4 andC; circle, diameter and visible branches.",
        "III036_fig4_native.png": "Caption; G/M/C/N/P; main curves, separated vertical pieces and isolated lower-right crescent.",
        "III036_rightG_native4x.png": "Principal rightG has no raised prime in the upper-right field.",
        "III036_rightG_1876_4x.png": "Matched 1876 rightG has one detached oblique prime.",
        "III036_seven_mark_native4x.png": "Detached short curved stroke outward below7; no printing-intent conclusion.",
        "III036_seven_mark_1876_4x.png": "Matched region has faint dotted radial continuation; no inferred intent for the principal mark.",
        "III036_fig4_1876.png": "Matched figure4 has additional faint dotted curves; comparison remains qualified.",
        "III110_region_native.png": "Labels0 through13; five plus/five minus; four open markers; separate filled dot near crop(744,567); visible curve gaps.",
        "III110_region_1876.png": "Matched numbered/signed region; corresponding filled-dot site is empty; additional dotted outer boundary is witness-specific.",
        "III486_strip_native.png": "All strip labels, two horizontal boundaries and separated curved brackets; lower line is continuous.",
        "III486_lower_boundary_native4x.png": "Uninterrupted black connection across the former TikZ gap's exact matched principal region.",
        "III486_strip_grey_native.png": "Matched grey strip has continuous lower boundary; all shown mathematical labels correspond.",
        "III487_strip_native.png": "Half-i, zero,t; continuous horizontal boundaries and separated curved brackets.",
        "III490_upper_left_native.png": "Upper outer5/2, R-minus2 and upper crossing context; no credit for cropped labels.",
        "III490_upper_right_native.png": "Upper outer3, R-minus1 and right outer1 context; no credit for clipped lower labels.",
        "III490_lower_left_native.png": "Left/lower principal interior, outer, R and paired-junction labels, including blank betweenR and5.",
        "III490_lower_right_native.png": "Right/lower principal interior, outer, R and paired-junction labels.",
        "III490_top_band_native.png": "Completes top outer labels, R-minus2/R-minus1 and both crossing4 labels; isolated short outer-arc stroke is visible.",
        "III490_Rgap5_native4x.png": "Tight principalR and5 with empty intervening field.",
        "III490_Rminus5_grey4x.png": "Matched greyR and5 have a distinct intervening minus.",
        "III492_pentagon_native.png": "All ten Greek products and ten Latin angle labels; five curled-head closed-bowl beta glyphs.",
        "III492_cosines_native.png": "All five cosine identities; sixth looped beta in cosB equality.",
    }
    assert set(scopes) == {p.name for p in CASE.glob("*.png")}
    images = []
    for name, finding in scopes.items():
        p = CASE / name
        r = provenance[name]
        assert sha(p) == r["SHA-256"]
        source = ROOT / r["source"]
        images.append({
            "image": name, "SHA-256": sha(p), "dimensions": list(Image.open(p).size),
            "source": r["source"], "source SHA-256": sha(source),
            "native box": r.get("native box", r.get("box")),
            "nearest enlargement": r.get("nearest enlargement", r.get("nearest scale", 1)),
            "actually opened by": "iii_figures", "finding": finding,
        })
    diagram_receipts = []
    for basename in ["native036_figures.tex", "native110_figure.tex", "native486_strip.tex", "native487_strip.tex", "native490_pentagramma.tex", "native492_pentagon.tex"]:
        paths = {e: active_path(pre + "/diagrams/" + basename) for e, pre in {
            "original": "original-language/volume-III", "english": "translations/volume_III/english", "german": "translations/volume_III/german"
        }.items()}
        blobs = {e: p.read_bytes() for e, p in paths.items()}
        if basename == "native486_strip.tex":
            en = blobs["english"].replace(rb"\textbf{Region for }", "\\textbf{Raum für }".encode()).replace(rb"\textbf{ and }", rb"\textbf{ und }")
            de = blobs["german"].replace("\\textbf{Bereich für }".encode(), "\\textbf{Raum für }".encode())
            assert en == blobs["original"] == de
            relation = "Exact bytes agree after the explicitly listed strip prose substitution: English Region for/and; German Bereich für; original Raum für/und. Every remaining byte agrees."
        else:
            assert len(set(blobs.values())) == 1
            relation = "All three complete diagram files have identical bytes."
        diagram_receipts.append({"asset": basename, "current SHA-256": {e: sha(p) for e, p in paths.items()}, "counterpart relation": relation})
    (CASE / "native_read_receipt.json").write_text(json.dumps({
        "worker": "iii_figures", "places": ["D0056", "D0057", "D0058", "D0059", "D0060", "D0061"],
        "scope": "Only the24 actually opened bounded crops listed here; no whole-page reading credit.",
        "images": images, "current diagram counterpart checks": diagram_receipts,
    }, ensure_ascii=False, indent=2) + "\n")
    entries = [
        ("D0056", r"On scan36 the four principal figures have captions Fig1., Fig.2., Fig4 and Fig3. The right-hand \(G\) has an empty upper-right field; the matched1876 image has one detached prime there. All principal numbered/lettered labels were read in four native crops. The separate stroke below7 and the figure4 crescent remain qualified observations; the compared impression has faint dotted continuations. G023 retains the principal forms in all three identical editable drawings.", "right as it stands", "nothing changed", "36", ""),
        ("D0057", r"The signed-region native110 figure has labels0–13, five plus/five minus, four open markers and a separate principal filled dot; the corresponding1876 dot site is empty. The native486 lower strip boundary is uninterrupted across the former gap, confirmed by its tight crop and matched grey. Its two lower TikZ segments were replaced by one continuous segment in all three editions. Native487 retains \(\tfrac12 i,0,t\), the continuous boundaries and separated brackets. G023 records the exact three-file patch and principal-dot qualification.", "corrected", "carried into English and German", "110;486;487", ""),
        ("D0058", r"All35 native490 labels were individually read: five interior, ten outer, ten intermediate and ten paired-junction entries. The principal upper-left \(R\;5\) has no intervening minus; the matched grey reads \(R-5\), so the principal blank remains. Native492 has five looped beta glyphs in the ten products and a sixth in \(\cos B=\varbeta\); these six exact positions were mapped to \(\varbeta\) in each edition. Root independently read both beta crops and replayed all21 byte fragments. G023 preserves the qualified isolated outer-arc stroke.", "corrected", "carried into English and German", "490;492", "root"),
        ("D0059", "The complete final DIAGRAM_NOTES paragraph states the limits of modern curve reconstruction, concealed-contour readings and printing-intent judgments. Its qualified scope is retained alongside the specific native36/110/490 comparisons in G023; it introduces no additional historical sign requiring an edition-text change.", "not about the text", "nothing changed", None, ""),
        ("D0060", "README paragraph5 describes editable fonts/vector paths and historical source-page references. Comparing all six original diagram sources with both target copies gives exact byte identity except the explicitly mapped prose labels in strip486. G023 records that relation; this representation note marks no further unresolved historical expression.", "not about the text", "nothing changed", None, ""),
        ("D0061", "README paragraph9 contains the historical author credit, modern transcription/reconstruction provenance and a qualification of damaged contours and typeface identity. The whole README was read. This production-credit statement requests no additional source-glyph repair and supplies no whole-volume reading certificate.", "not about the text", "nothing changed", None, ""),
    ]
    for pid, evidence, outcome, translations, page, checked in entries:
        add_place(pid, evidence, outcome, translations, "iii_figures", checked=checked, page=page)
    append_tsv("VARIANTS.tsv", [
        {"volume": "III", "scan page": "36", "place": "Figure1 right-hand G", "principal visible": r"\(G\), with empty upper-right field", "other witness": "IA werkecarlf03gausrich, actual matching unpaginated plate at manifest canvas40 / JP2leaf0041; exactURL/hash in G023/comparator_sources.json", "other reading": r"\(G^{\prime}\), one separate oblique stroke", "decision": "Retain the principal unprimed form; both tight source regions actually read.", "place id": "D0056"},
        {"volume": "III", "scan page": "110", "place": "Signed-region figure, separate interior dot near principal crop(744,567)", "principal visible": "One filled dot apart from the four open markers", "other witness": "IA werkecarlf03gausrich, actual matching unpaginated plate at manifest canvas114 / JP2leaf0115; exactURL/hash in G023/comparator_sources.json", "other reading": "The corresponding interior site has no filled dot; a dotted outer boundary is additionally visible in this impression", "decision": "Retain the principal dot and qualified intent statement. No other-impression boundary is supplied to principal contours.", "place id": "D0057"},
        {"volume": "III", "scan page": "490", "place": "Upper-left intermediate label on the curved pentagram", "principal visible": r"\(R\;5\), blank between the characters", "other witness": "Supplied1876 grey witness, III_grey_leaf0495_p481.jpg; matched tight crop and sourceSHA in G023/native_read_receipt.json", "other reading": r"\(R-5\), distinct intervening minus", "decision": "Retain the principal blank in all three drawings; the variant is recorded separately.", "place id": "D0058"},
    ])
    append_tsv("knowledge/CHEATSHEET/CASES.tsv", {
        "case": "G023", "volume": "III", "scan page": "36;110;486;487;490;492", "printed page": "two unpaginated plates;477;478;481;483",
        "kind": "Six editable figure sources; witnessed boundary and looped-beta corrections; qualified plate variants",
        "files": "cases/G023/case.md; cases/G023/native_read_receipt.json; cases/G023/comparator_sources.json; cases/G023/beta_edit_receipt.json; cases/G023/strip486_edit_receipt.json",
        "decision": "D0056–D0061: retain principal G/dot/R-gap variants and qualified printing intent; join the continuous native486 lower boundary; map six native492 looped betas in each edition. All24 opened crops are individually hashed.",
        "checked by": "root: actual bounded plate/strip/beta native readings and the exact six-beta counterpart transaction; see separate final strip/variant receipts",
        "written by": "GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C3, worker iii_figures",
    })
    append_markdown("knowledge/CHEATSHEET/INDEX.md", "\n- [G023 — Volume III editable figures](cases/G023/case.md): six figure sources;24 actual native/comparator crops; continuous strip-boundary and six looped-beta corrections in each edition; principal variants retained with qualified intent.\n")
    append_markdown("OPEN_DECISIONS.md", "\n\n## C3 Volume III — G023 actual plate sources and qualified variants\n\nThe supplied grey archive omits both unpaginated plates. The matching1876 plate images were retrieved from the official Internet Archive item https://archive.org/details/werkecarlf03gausrich through https://iiif.archive.org/iiif/werkecarlf03gausrich/manifest.json. Actual visible content matches identify manifest canvas40/JP2leaf0041 as the four-figure plate and canvas114/JP2leaf0115 as the signed-region plate. G023/comparator_sources.json records the exact full IIIF URLs,2860×3886 source dimensions and SHA-256 values; its crop receipt gives the actual viewed native coordinates. The item copyright-evidence field explicitly reports a stated1876 date. No unlocated GDZ1876 catalogue is asserted.\n\nD0056 retains the principal unprimed right-hand \\(G\\), its detached mark below7 and the qualified figure4 crescent reading. D0057 retains the principal filled dot; its printing intent remains open. The matched impression's additional dotted contours are recorded only for that impression. D0058 retains principal \\(R\\;5\\) against the matched grey \\(R-5\\), and the isolated outer-arc stroke has no asserted intended meaning. The exact continuous486 boundary and six492 looped-beta counterparts are separately corrected with byte receipts.\n")
    event("C3-III-FIGURE-NATIVE-RECEIPT", "iii_figures",
          "Completed all six marked note places using the six native figure assets and24 actually opened bounded crops. Full note-file reads are recorded once. G023/native_read_receipt.json binds each image's source coordinates, hash and actual finding; the exact three-edition diagram relation is recorded, including only the explicit strip prose mapping. Principal variants and qualified mark interpretations remain visible. Stable-PDF figure comparisons are still a separate later step.",
          kind="used and rechecked in this run")
    print({"places": len(entries), "actually opened crops": len(images), "diagram sources": len(diagram_receipts)})


if __name__ == "__main__":
    main()
