"""Render only the six named III figure leaves into an isolated review tree."""
import argparse
import json
import fitz

from c3_records import OUT
from c3_pdf_leaf_review import sha

LEAVES = [36, 110, 486, 487, 490, 492]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--edition", choices=["original", "english", "german"], required=True)
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()
    pdf = OUT / "builds/III" / args.edition / ("III_" + args.edition + ".pdf")
    dest = OUT / "reviews/III/figures" / args.edition
    dest.mkdir(parents=True, exist_ok=True)
    manifest_path = dest / "render_manifest.json"
    assert not manifest_path.exists(), "Preserve the previous manifest before rendering another build."
    regions = []
    with fitz.open(pdf) as doc:
        names = doc.resolve_names()
        leaf_keys = {int(k.split("-")[1]): k for k in names if k.startswith("native-") and k.split("-")[1].isdigit()}
        available = sorted(leaf_keys)
        for leaf in LEAVES:
            start = doc.resolve_link("#" + leaf_keys[leaf])
            assert start and start[0] >= 0
            nxt = next((x for x in available if x > leaf), None)
            stop = doc.resolve_link("#" + leaf_keys[nxt]) if nxt else (len(doc)-1, 0, doc[-1].rect.height-45)
            for number in range(start[0], stop[0]+1):
                page = doc[number]
                top = max(40, start[2]-16 if number == start[0] else 40)
                bottom = min(page.rect.height-38, stop[2]+20 if number == stop[0] else page.rect.height-38)
                if bottom <= top:
                    continue
                left, right = 43, page.rect.width-43
                scale = args.dpi/72
                bandheight = 1150/scale
                offset, part = top, 0
                while offset < bottom:
                    part += 1
                    end = min(offset+bandheight, bottom)
                    clip = fitz.Rect(left, offset, right, end)
                    image = dest / f"s{leaf:04}_pdf{number+1:04}_band{part:02}.png"
                    assert not image.exists()
                    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, colorspace=fitz.csGRAY)
                    pix.save(image)
                    regions.append({"source leaf": leaf, "PDF page": number+1, "clip points": list(clip),
                                    "image": image.relative_to(OUT).as_posix(), "SHA-256": sha(image),
                                    "width": pix.width, "height": pix.height})
                    if end == bottom:
                        break
                    offset = end-12
        pages = len(doc)
    manifest_path.write_text(json.dumps({
        "PDF": pdf.relative_to(OUT).as_posix(), "PDF SHA-256": sha(pdf), "PDF pages": pages,
        "edition": args.edition, "source leaves": LEAVES, "dpi": args.dpi,
        "scope": "Generation manifest only; actual figure readings are recorded separately.", "regions": regions,
    }, indent=2) + "\n")
    print({"edition": args.edition, "PDF pages": pages, "bands": len(regions), "manifest": str(manifest_path)})


if __name__ == "__main__":
    main()
