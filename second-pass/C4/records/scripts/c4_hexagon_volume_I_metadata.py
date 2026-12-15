#!/usr/bin/env python3
"""Prepare Volume I.2--I.7 front matter and finalize metadata from stable PDFs.

I.1 is an immutable template. This script neither builds editions nor reads other
volumes. Drafting writes only each part's metadata and its two front/end inputs.
Finalization changes metadata only and checks the stable PDF's title and anchors.
"""
import argparse
import copy
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT / "hexagon"
TEMPLATE = ROOT / "I.1"

PARTS = {
    2: {
        "title": "Disquisitiones Arithmeticae, Section IV (Art. 94–152) and Section V, Art. 153–181",
        "scope": "Section IV, Articles 94–152, and Section V, Articles 153–181, of the Disquisitiones Arithmeticae (1801)",
        "scope_tex": r"Section~IV, Articles~94--152, and Section~V, Articles~153--181, of the \emph{Disquisitiones Arithmeticae} (1801)",
        "locator": "Sections IV–V, Articles 94–181",
        "locator_tex": r"Section~IV, Articles~94--152, and Section~V, Articles~153--181",
        "description": "Section IV develops quadratic residues and gives Gauss's first proof of quadratic reciprocity. The opening of Section V defines binary quadratic forms, their equivalence and representations of numbers, and reduces forms of negative determinant.",
    },
    3: {
        "title": "Disquisitiones Arithmeticae, Section V, Art. 182–222",
        "scope": "Section V, Articles 182–222, of the Disquisitiones Arithmeticae (1801)",
        "scope_tex": r"Section~V, Articles~182--222, of the \emph{Disquisitiones Arithmeticae} (1801)",
        "locator": "Section V, Articles 182–222",
        "locator_tex": r"Section~V, Articles~182--222",
        "description": "These articles treat representations by particular positive binary quadratic forms, forms of positive nonsquare determinant and their periods, and forms of square determinant. They conclude with the general solution in integers of quadratic equations in two unknowns.",
    },
    4: {
        "title": "Disquisitiones Arithmeticae, Section V, Art. 223–265",
        "scope": "Section V, Articles 223–265, of the Disquisitiones Arithmeticae (1801)",
        "scope_tex": r"Section~V, Articles~223--265, of the \emph{Disquisitiones Arithmeticae} (1801)",
        "locator": "Section V, Articles 223–265",
        "locator_tex": r"Section~V, Articles~223--265",
        "description": "Gauss distributes binary quadratic forms into classes, orders and genera and develops the composition of forms. The part ends with ambiguous classes and his second proof of quadratic reciprocity through the theory of genera.",
    },
    5: {
        "title": "Disquisitiones Arithmeticae, Section V, Art. 266–285: the digression on ternary forms",
        "scope": "Section V, Articles 266–285, of the Disquisitiones Arithmeticae (1801), the digression on ternary quadratic forms",
        "scope_tex": r"Section~V, Articles~266--285, of the \emph{Disquisitiones Arithmeticae} (1801), the digression on ternary quadratic forms",
        "locator": "Section V, Articles 266–285",
        "locator_tex": r"Section~V, Articles~266--285",
        "description": "Gauss studies the determinants, adjoint forms, equivalence and reduction of ternary quadratic forms. This digression supplies the theory used in the subsequent applications to representations as sums of three squares.",
    },
    6: {
        "title": "Disquisitiones Arithmeticae, Section V, Art. 286–307, and Section VI (Art. 308–334)",
        "scope": "Section V, Articles 286–307, and Section VI, Articles 308–334, of the Disquisitiones Arithmeticae (1801)",
        "scope_tex": r"Section~V, Articles~286--307, and Section~VI, Articles~308--334, of the \emph{Disquisitiones Arithmeticae} (1801)",
        "locator": "Sections V–VI, Articles 286–334",
        "locator_tex": r"Section~V, Articles~286--307, and Section~VI, Articles~308--334",
        "description": "The applications of ternary forms include sums of three squares and observations on the mean number of classes. Section VI applies the preceding theory to partial fractions, periodic decimals, congruences solved by exclusion, and the distinction of primes from composite numbers.",
    },
    7: {
        "title": "Section VII (Art. 335–366), Additions, Tables I–III, Contents and editorial notes",
        "scope": "Section VII, Articles 335–366, of the Disquisitiones Arithmeticae (1801), followed by the additions, Tables I–III, historical contents, manuscript appendix and Schering's closing editorial note",
        "scope_tex": r"Section~VII, Articles~335--366, of the \emph{Disquisitiones Arithmeticae} (1801), followed by the additions, Tables~I--III, historical contents, manuscript appendix and Schering's closing editorial note",
        "locator": "Section VII, Articles 335–366; additions, Tables I–III, historical contents, manuscript appendix and closing editorial note",
        "locator_tex": r"Section~VII, Articles~335--366; the additions, Tables~I--III, historical contents, manuscript appendix and closing editorial note",
        "description": "Section VII treats division of the circle, constructs the regular polygon with seventeen sides, and identifies the regular polygons constructible with ruler and compass. The additions, tables, historical contents, manuscript appendix and editor's closing note complete the volume. The original includes Latin and German.",
        "original": "original Latin and German text",
    },
}


def tex_words(text):
    """Descriptions contain ordinary prose only, with no mathematical variables."""
    return text.replace("–", "--")


def metadata(n):
    part = PARTS[n]
    d = json.loads((TEMPLATE / "HEXAGON_METADATA.json").read_text())
    original = part.get("original", "original Latin text")
    d["title"] = (
        f"Carl Friedrich Gauss, Collected Works (Werke), Volume I (1863), Part {n} of 7: "
        + part["title"] + f", {original} with English and modern German translations"
    )
    d["abstract"] = (
        f"Part {n} of 7 of Carl Friedrich Gauss's Collected Works (Werke), Volume I, edited by Ernst Schering for the Göttingen Society of Sciences in 1863. "
        f"It contains {part['scope']}. {part['description']} "
        f"The same works appear as the {original}, an English translation and a modern German translation, with separate language openings and clickable navigation. "
        "The principal source is GDZ PPN235993352; the 1870 second printing supplies comparative evidence for damaged impressions. "
        "The original is AI-transcribed by OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max; the translations are AI-translated by OpenAI Codex, GPT-6.1 Sol, reasoning effort max. "
        "The recorded second pass and current part preparation are by GPT-6 Astra (OpenAI), ChatGPT Pro mode. The volume's marked source-review places have been settled; this part uses its corrected LaTeX. "
        "No human review. Gauss's text and Schering's editorial matter are in the public domain; the AI-produced transcription, translations, corrections and typesetting are dedicated under CC0 1.0 wherever rights exist."
    )
    d["comments"] = (
        f"Carl Friedrich Gauss, Collected Works (Werke) series, Volume I (1863), Part {n} of 7: {part['locator']}. "
        "PDF language ranges are pending the stable build. "
        "This part is prepared as a new record in the seven-part Volume I series. "
        "The recorded Volume I second pass made 4,460 changes in the original and 4,484 in each translation across the whole volume; this part includes the corrections in its stated scope. "
        "Typeset with pdfLaTeX for Hexagon from the corrected XeLaTeX editions at https://github.com/KokunoYumeto/gauss-collected-works; the selected edition text is preserved. "
        "AI-transcribed original and AI-translated English and modern German. No human review. Corrections are welcome."
    )
    d["provenance"] = d["provenance"].replace("Part 1 of Volume I", f"Part {n} of Volume I").replace(
        "The included works are the dedication, preface and Sections I–III, Articles 1–93, of the Disquisitiones Arithmeticae.",
        f"The included works are {part['scope']}.",
    )
    if n == 7:
        d["provenance"] += "\n\nOriginal languages. The final part includes Latin mathematical text and German manuscript-appendix framing and editorial matter. The English renders both; the modern German renders the historical German in modern German while preserving its attribution."
    validate(d)
    return d


def validate(d):
    assert 30 <= len(d["title"]) <= 240, len(d["title"])
    assert len(d["abstract"]) <= 1920, len(d["abstract"])
    assert len(d["comments"]) <= 2000, len(d["comments"])
    assert "\\" not in d["abstract"] and "$" not in d["abstract"]
    assert d["authorshipMode"] == "mixed" and d["license"] == "CC0 1.0"
    assert len(d["tags"]) <= 10 and len(d["mscCodes"]) <= 5


def draft(n):
    part = PARTS[n]
    dest = ROOT / f"I.{n}"
    (dest / "upload").mkdir(parents=True, exist_ok=True)
    about = (TEMPLATE / "upload/gauss_werke_01_about.tex").read_text()
    begin = about.index("Carl Friedrich Gauss's")
    end = about.index("The seven parts of Volume~I")
    original = "original Latin and German texts" if n == 7 else "original Latin text"
    opening = (
        "Carl Friedrich Gauss's \\emph{Werke}, Volume~I (G\\\"ottingen, 1863), edited by Ernst Schering for the K\\\"onigliche Gesellschaft der Wissenschaften zu G\\\"ottingen, contains the \\emph{Disquisitiones Arithmeticae} (Leipzig, 1801), with additions, tables, manuscript notes and editorial matter. "
        f"This is Part~{n} of~7 of the volume. It contains {part['scope_tex']}. {tex_words(part['description'])}\n\n"
        f"The {original} {'are' if n == 7 else 'is'} followed by the English translation and then the modern German translation. "
        "Each language has its own title page and page numbering. The numbered Contents gives absolute PDF pages and links to the language openings and the sections included here. The current edition's source-page marks record the connection with the historical printing.\n\n"
    )
    about = about[:begin] + opening + about[end:]
    about = about.replace("Only the works named under Part~1 are included in this document.", f"Only the works named under Part~{n} are included in this document.")
    start = about.index("Version~1 of Hexagon record")
    end = about.index("\\section*{Source}", start)
    about = about[:start] + f"This is a new record in the seven-part Volume~I sequence of the \\emph{{Carl Friedrich Gauss, Collected Works (Werke)}} series. The same cut is used in each language.\n\n" + about[end:]
    about = about.replace("The historical portrait and title vignette are illustrations; the running text and mathematical notation remain text.", "The running text, mathematical notation and tables in this part remain text.")
    about = about.replace("The Latin text was transcribed", "The original-language text was transcribed")
    about = about.replace("for Articles~1--93", "for the works included here")
    about = about.replace("The historical illustrations retain their source attribution. ", "")
    about = about.replace("form of Part~1 of Volume~I.", f"form of Part~{n} of Volume~I.")
    about = about.replace("% I.1 front chapter.", f"% I.{n} front chapter.")
    refs = (TEMPLATE / "upload/gauss_werke_01_references.tex").read_text()
    refs = refs.replace("% Final references for I.1.", f"% Final references for I.{n}.")
    refs = refs.replace("dedication, preface, Sections~I--III, Articles~1--93, with the historical title material", part["locator_tex"])
    refs = refs.replace("Corresponding dedication, preface and Sections~I--III, Articles~1--93; title leaf for the unsigned vignette used in the translations", "Corresponding " + part["locator_tex"])
    maser = r"Section~VII, Articles~335--366" if n == 7 else part["locator_tex"]
    refs = refs.replace("dedication, preface and Sections~I--III, Articles~1--93", maser)
    (dest / "upload/gauss_werke_01_about.tex").write_text(about)
    (dest / "upload/gauss_werke_01_references.tex").write_text(refs)
    d = metadata(n)
    (dest / "HEXAGON_METADATA.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    print(f"I.{n}: draft; title {len(d['title'])}; abstract {len(d['abstract'])}; comments {len(d['comments'])}")


def finalize(n):
    import fitz
    dest = ROOT / f"I.{n}"
    p = dest / "HEXAGON_METADATA.json"
    d = json.loads(p.read_text())
    pdf = fitz.open(dest / f"I.{n}.pdf")
    assert pdf.metadata["title"] == d["title"], "PDF title is not the current metadata title"
    toc = pdf.get_toc()
    starts = {}
    for level, title, page in toc:
        if level != 1:
            continue
        if title.startswith("Original "):
            starts["original"] = page
        elif title in ("English translation", "Modern German translation", "About this part", "References"):
            starts[title] = page
    o, e, g, a, r = (starts[k] for k in ("original", "English translation", "Modern German translation", "About this part", "References"))
    assert a < o < e < g < r <= len(pdf)
    original = PARTS[n].get("original", "original Latin text")
    ranges = f"{len(pdf)} PDF pages: {original}, pages {o}–{e-1}; English translation, pages {e}–{g-1}; modern German translation, pages {g}–{r-1}. About this part is on pages {a}–{o-1}; References are on pages {r}–{len(pdf)}."
    fresh = metadata(n)
    d["comments"] = fresh["comments"].replace("PDF language ranges are pending the stable build.", ranges)
    validate(d)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    print(f"I.{n}: finalized {o}–{e-1}, {e}–{g-1}, {g}–{r-1}; {len(pdf)} pages; comments {len(d['comments'])}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, choices=range(2, 8), action="append")
    ap.add_argument("--finalize", action="store_true", help="update metadata ranges only from stable existing PDFs")
    args = ap.parse_args()
    for n in args.part or range(2, 8):
        (finalize if args.finalize else draft)(n)
