#!/usr/bin/env python3
"""Draft Volume III part metadata/About/References; finalize metadata ranges only.

Reads only Volume III plan/current source information and the retained bibliography.
The finalization subcommand never changes a PDF or its upload sources.
"""
import argparse
import copy
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve()
WORK = SCRIPT.parents[2] if SCRIPT.parent.name == 'scripts' and SCRIPT.parent.parent.name == 'out' else SCRIPT.parent.parent
ROOT = WORK / 'out/hexagon'
BASE = WORK / 'GAUSS_HEXAGON_FORM/metadata_v1/III.json'
PARTS = {1: {'title': 'First and second proofs of the fundamental theorem of algebra (1799, 1816)',
     'languages': 'Latin',
     'scope': 'the doctoral dissertation Demonstratio nova theorematis (1799), Articles 1–24, and Demonstratio nova '
              'altera (1816), Articles 1–20',
     'scope_tex': '\\emph{Demonstratio nova theorematis omnem functionem algebraicam rationalem integram unius '
                  'variabilis in factores reales primi vel secundi gradus resolvi posse} (1799), Articles~1--24, and '
                  '\\emph{Demonstratio nova altera} (1816), Articles~1--20',
     'description': "The dissertation examines earlier attempts before presenting Gauss's first proof of real linear "
                    'and quadratic factorization. The second proof proceeds algebraically by induction on the power of '
                    'two in the degree; it was presented in 1815 and published in 1816.',
     'plan_tex': '\\emph{Demonstratio nova theorematis} (1799) and \\emph{Demonstratio nova altera} (1816).'},
 2: {'title': 'Third algebra proof (1816), papers of 1828 and 1849, and notices',
     'languages': 'Latin and German',
     'scope': 'Demonstratio tertia (1816), Articles 1–4; Beweis eines algebraischen Lehrsatzes (1828); Beiträge zur '
              'Theorie der algebraischen Gleichungen (1849), Articles 1–20; and the following notices and reviews',
     'scope_tex': '\\emph{Demonstratio tertia} (1816), Articles~1--4; \\emph{Beweis eines algebraischen Lehrsatzes} '
                  '(1828); \\emph{Beitr\\"age zur Theorie der algebraischen Gleichungen} (read in 1849, published in '
                  '1850), Articles~1--20; the notices of 1815, 1816 and 1849; and the reviews of Coytier and Fourier',
     'description': "The third proof uses a double integral. The 1828 paper treats Descartes's rule of signs; the "
                    'fourth proof was read in 1849 and published in 1850 and allows complex coefficients. The notices '
                    'and reviews retain their historical order.',
     'plan_tex': '\\emph{Demonstratio tertia} (1816), the algebraic papers of 1828 and 1849, and the notices.'},
 3: {'title': 'Hypergeometric series (1812) and approximate integration (1814)',
     'languages': 'Latin',
     'scope': 'Disquisitiones generales circa seriem infinitam, Part I, Articles 1–37, and Methodus nova integralium '
              'valores per approximationem inveniendi, Articles 1–23',
     'scope_tex': '\\emph{Disquisitiones generales circa seriem infinitam}, Part~I, Articles~1--37, and '
                  '\\emph{Methodus nova integralium valores per approximationem inveniendi}, Articles~1--23',
     'description': 'The series memoir treats the hypergeometric series, continued fractions and the value at unity. '
                    'The integration memoir develops the choice of nodes and weights for Gaussian quadrature, with '
                    'coefficient tables and seven numerical examples. The latter was presented in 1814 and published '
                    'in 1816.',
     'plan_tex': '\\emph{Disquisitiones generales circa seriem infinitam} (1812) and \\emph{Methodus nova integralium '
                 'valores per approximationem inveniendi} (1814).'},
 4: {'title': 'Hypergeometric continuation, notices and logarithm tables',
     'languages': 'Latin and German',
     'scope': 'the notices of 1812 and 1814; the posthumous Determinatio seriei nostrae per aequationem differentialem '
              'secundi ordinis, Articles 38–57, with remarks; the Pfaff review of 1815; and Bemerkungen über '
              'Logarithmentafeln',
     'scope_tex': 'the notices of 10~February 1812 and 26~September 1814; \\emph{Determinatio seriei nostrae per '
                  "aequationem differentialem secundi ordinis}, Articles~38--57, with Schering's remarks; the review "
                  'of Pfaff\'s \\emph{Methodus generalis} of 1~July 1815; and \\emph{Bemerkungen \\"uber '
                  'Logarithmentafeln}, including the notices, letter and remarks from 1802 to 1851',
     'description': 'The manuscript continuation treats the second-order differential equation and its solutions. The '
                    'logarithm-table material includes notices of Prasse, Pasquich, Matthiessen, Babbage and Hassler, '
                    'a letter to Schumacher, and remarks on Vega and Hülsse.',
     'plan_tex': 'The posthumous hypergeometric continuation, notices of 1812, 1814 and 1815, and remarks on logarithm '
                 'tables.'},
 5: {'title': 'Theoria interpolationis methodo nova tractata, Articles 1–20',
     'languages': 'Latin',
     'scope': 'Theoria interpolationis methodo nova tractata, Articles 1–20',
     'scope_tex': '\\emph{Theoria interpolationis methodo nova tractata}, Articles~1--20',
     'description': "This is the first half of Gauss's posthumous treatise on trigonometric interpolation, written "
                    'about 1805. It develops the interpolation formulas and the organization of their coefficient '
                    'calculations; the treatise continues in Part 6.',
     'plan_tex': '\\emph{Theoria interpolationis methodo nova tractata}, Articles~1--20.'},
 6: {'title': 'Interpolation, Articles 21–41, and editorial remarks',
     'languages': 'Latin and German',
     'scope': 'Theoria interpolationis methodo nova tractata, Articles 21–41, followed by the editorial remarks on '
              'interpolation',
     'scope_tex': '\\emph{Theoria interpolationis methodo nova tractata}, Articles~21--41, followed by '
                  '\\emph{Bemerkungen zur Interpolation}',
     'description': 'This part completes the posthumous treatise on trigonometric interpolation begun in Part 5. The '
                    'historical editorial remarks about its manuscript follow the mathematical text and retain their '
                    'attribution.',
     'plan_tex': '\\emph{Theoria interpolationis methodo nova tractata}, Articles~21--41, and the remarks on '
                 'interpolation.'},
 7: {'title': 'Attraction of a planetary orbit (1818) and its notice',
     'languages': 'Latin and German',
     'scope': 'Determinatio attractionis (1818), Articles 1–19, and the notice of 9 February 1818',
     'scope_tex': '\\emph{Determinatio attractionis quam in punctum quodvis positionis datae exerceret planeta si eius '
                  'massa per totam orbitam ratione temporis quo singulae partes describuntur uniformiter esset '
                  'dispertita} (1818), Articles~1--19, and its notice of 9~February 1818',
     'description': 'Gauss computes the attraction when planetary mass is distributed along its orbit in proportion to '
                    'time. He evaluates the resulting elliptic integrals by means of the arithmetic-geometric mean.',
     'plan_tex': '\\emph{Determinatio attractionis} (1818) and its notice.'},
 8: {'title': 'The arithmetic-geometric mean and its continuation',
     'languages': 'Latin and German',
     'scope': 'the posthumous Arithmetisch geometrisches Mittel, its Parts I and II and surviving opening of Article '
              '11, the continuation through Article 26, and the numerical table of means',
     'scope_tex': '\\emph{Arithmetisch geometrisches Mittel}, Part~I, Articles~1--8; Part~II, \\emph{De functionibus '
                  'transscendentibus}, Articles~9--10 and the surviving opening of Article~11; the historical '
                  'continuation, Articles~12--26; and the numerical table of arithmetic-geometric means',
     'description': 'The treatise and its continuation connect the arithmetic-geometric mean with elliptic integrals '
                    'and related series. The German editorial continuation, quoted remarks and numerical tables retain '
                    'their historical order.',
     'plan_tex': 'Posthumous papers: the arithmetic-geometric mean, its continuation and the table of means.'},
 9: {'title': 'Lemniscatic functions, calculations and transcendental functions',
     'languages': 'Latin and German',
     'scope': 'the lemniscatic papers, De curva lemniscata, Sammlung von Rechnungen, Varia imprimis de integrali, and '
              'Zur Theorie der transscendenten Functionen, Articles 1–9',
     'scope_tex': '\\emph{Elegantiores integralis proprietates}, Articles~1--4; \\emph{Einige neue Formeln die '
                  'Lemniscatischen Functionen betreffend}; \\emph{De curva lemniscata}, Articles~1--17 and the later '
                  'remarks; \\emph{Sammlung von Rechnungen}, all ten calculations; \\emph{Varia imprimis de '
                  'integrali}; and \\emph{Zur Theorie der transscendenten Functionen}, Articles~1--9',
     'description': 'These notes study the lemniscatic integral and its inverse functions, the curve itself, numerical '
                    'calculations and further transcendental functions. Latin and German passages, later remarks and '
                    'historical numbering are retained.',
     'plan_tex': 'Posthumous papers: lemniscatic functions, \\emph{De curva lemniscata}, calculations and the theory '
                 'of transcendental functions.'},
 10: {'title': 'The new transcendental functions: parts III–V',
      'languages': 'German',
      'scope': 'Zur Theorie der neuen Transscendenten III, Hundert Theoreme über die neuen Transscendenten IV, and Zur '
               'Theorie der neuen Transscendenten V',
      'scope_tex': '\\emph{Zur Theorie der neuen Transscendenten}~III, the numbered theorems~1--73 and subsequent '
                   'arguments; \\emph{Hundert Theoreme \\"uber die neuen Transscendenten}~[IV.], its six surviving '
                   'articles and numbered formulas through~25; and \\emph{Zur Theorie der neuen Transscendenten}~V, '
                   'Articles~1--17',
      'description': 'The unpublished texts concern elliptic and modular functions. The historical theorem numbering, '
                     'including 45b and repeated numbers 55 and 56, is preserved; the title One Hundred Theorems does '
                     'not imply that one hundred numbered theorems survive in that text.',
      'plan_tex': 'Posthumous papers: the new transcendental functions~III, the hundred theorems~[IV.], and~V.'},
 11: {'title': 'Pentagramma mirificum and closing editorial matter',
      'languages': 'German, Latin and French',
      'scope': 'Pentagramma mirificum, Articles 1–8, the final editorial Bemerkungen, the historical contents and '
               'printer’s imprint',
      'scope_tex': "\\emph{Pentagramma mirificum}, Articles~1--8; Schering's final \\emph{Bemerkungen}, including "
                   "quoted letters and Gauss's Note~31; the historical \\emph{Inhalt}; and the printer's imprint",
      'description': "Gauss's notes concern a star pentagon on the sphere and the relations among its parts. The "
                     'editorial remarks include Latin and French quotations within the German text. The historical '
                     'contents and imprint close the volume.',
      'plan_tex': '\\emph{Pentagramma mirificum}; final editorial remarks, historical contents and imprint.'}}


def prose_tex(s):
    return s.replace('–', '--')


def sequence_text(n, tex=False):
    if n == 1:
        return (r'Version~1 of Hexagon record 2612.00826 contains the whole volume as first posted. This version~2 contains Part~1 of~11; the remaining parts are prepared as separate records in the same \emph{Carl Friedrich Gauss, Collected Works (Werke)} series.' if tex else
                'Version 1 of Hexagon record 2612.00826 contains the whole volume as first posted. This version 2 contains Part 1 of 11; the remaining parts are prepared as separate records in the same series.')
    return (r'This is a new record in the eleven-part Volume~III sequence of the \emph{Carl Friedrich Gauss, Collected Works (Werke)} series. The same selected boundary is used in each language.' if tex else
            'This part is prepared as a new record in the eleven-part Volume III series.')


def metadata(n):
    p=PARTS[n]
    d=copy.deepcopy(json.loads(BASE.read_text()))
    d['title']=f"Carl Friedrich Gauss, Collected Works (Werke), Volume III (1866), Part {n} of 11: {p['title']}, original {p['languages']} text with English and modern German translations"
    d['authorshipMode']='mixed'
    d['abstract']=(
        f"Part {n} of 11 of Carl Friedrich Gauss's Collected Works (Werke), Volume III, Göttingen 1866, edited by Ernst Schering for the Göttingen Society of Sciences. "
        f"It contains {p['scope']}. {p['description']} "
        f"The same selected material appears as the original {p['languages']} text, an English translation and a modern German translation, with separate language openings and clickable navigation. "
        "The principal source is the Göttingen digitization, GDZ PPN235999628. "
        "The original is AI-transcribed by OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max; the translations are AI-translated by OpenAI Codex, GPT-6.1 Sol, reasoning effort max. The recorded second pass and current part preparation are by GPT-6 Astra (OpenAI), ChatGPT Pro mode. The part uses the released corrected editions. "
        "No human review. The historical text is in the public domain; the AI-produced transcription, translations, corrections and typesetting are dedicated under CC0 1.0 wherever rights exist."
    )
    d['comments']=(
        f"Carl Friedrich Gauss, Collected Works (Werke) series, Volume III (1866), Part {n} of 11: {p['title']}. "
        "PDF language ranges are pending the stable build. "+sequence_text(n)+' '
        "Typeset with pdfLaTeX for Hexagon from the corrected XeLaTeX editions at https://github.com/KokunoYumeto/gauss-collected-works; the selected edition text is preserved at the same selected boundaries in all three languages. "
        "AI-transcribed original and AI-translated English and modern German. No human review. Corrections are welcome."
    )
    d['provenance']=(
        f"The contribution of Part {n} of Volume III is the AI-produced transcription, translations, corrections and part preparation. The mathematics and historical wording are Gauss's; the editorial matter is Ernst Schering's. The included works are {p['scope']}.\n\n"
        "Who made it. Original-language transcription and editable figures: OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max (October–November 2026). English and modern German translations: OpenAI Codex, GPT-6.1 Sol, reasoning effort max (October–November 2026). The original combined pdfLaTeX form and its navigation: Claude Opus 5.5 (Anthropic), effort max (7 December 2026). Second-pass source checks, corrections and preparation of the present part: GPT-6 Astra (OpenAI), ChatGPT Pro mode. These retain the models and settings credited in the posted Volume III record and add the current work.\n\n"
        "Sources and human credits. The principal witness is Werke, Band III, Göttingen 1866, edited by Ernst Schering, Göttinger Digitalisierungszentrum PPN235999628. The translation documentation credits H. Maser (1889), Morehead and Hiltebeitel (1902), Paul Taylor with Bernard Leak, Ulrich Görtz and Nikolay Moshchevitin for the stated terminology and usage. The References identifies these human works; the AI-produced translations are not attributed to them.\n\n"
        "Check state. This part uses Volume III's released corrected editions and retains their recorded source decisions, qualified readings and editorial matter. The recorded second pass addressed the places marked for review; preparation of this part does not claim a fresh whole-page or word-by-word reading of every historical page. The part's build, text-preservation and actual rendered-page checks are recorded in its delivery files. No human review. The AI-produced transcription and translations have not been read in full by a human.\n\n"
        "Rights. Gauss's text and Schering's editorial matter are in the public domain. The AI-produced transcription, translations, corrections and typesetting are dedicated under CC0 1.0 wherever rights exist. Cited human works retain their own authorship and rights."
    )
    if n==1:
        d['provenance']+='\n\n'+sequence_text(n)+" The inherited title and edition notices describe the whole volume; this part includes only the first two algebra proofs named here."
    d['aiSystems'].append({'provider':'OpenAI','model':'GPT-6 Astra (OpenAI), ChatGPT Pro mode: second-pass source checks, corrections and part preparation','version':None})
    validate(d)
    return d


def validate(d):
    assert 30 <= len(d['title']) <= 240, ('title',len(d['title']))
    assert len(d['abstract']) <= 1920, ('abstract',len(d['abstract']))
    assert len(d['comments']) <= 2000, ('comments',len(d['comments']))
    assert '\\' not in d['abstract'] and '$' not in d['abstract']
    assert d['authorshipMode'] == 'mixed' and d['license'] == 'CC0 1.0'
    assert len(d['tags']) <= 10 and len(d['mscCodes']) <= 5


def about_without_reference_labels(n):
    p = PARTS[n]
    inherited = ("The inherited title and edition notices in the three language blocks describe the whole volume. They are retained here once as part of the selected editions' front matter; the present part contains only the first two algebra proofs named above.\n\n" if n == 1 else '')
    return (f'% III.{n} front chapter. main.tex defines the chapter marker and title navigation.\n' + r'''\selectlanguage{english}
\chapter*{About this part}
\DepositChapterMarker{About this part}{deposit-about}
\markboth{About this part}{About this part}

\section*{This volume and this part}
Carl Friedrich Gauss's \emph{Werke}, Volume~III, edited by Ernst Schering for the K\"onigliche Gesellschaft der Wissenschaften zu G\"ottingen, was published in 1866. It contains the writings on algebra and analysis, including the proofs of the fundamental theorem of algebra, infinite series, approximate integration, attraction, interpolation, the arithmetic-geometric mean and transcendental functions, together with notices and editorial matter. ''' + f'This is Part~{n} of~11. It contains ' + p['scope_tex'] + '. ' + prose_tex(p['description']) + '\n\n' +
        f"The original {p['languages']} text is followed by the English translation and then the modern German translation. " +
        "Each language keeps a separate opening and page numbering. The numbered Contents gives absolute PDF pages and links to the language openings and included sections. Source-page marks in the editable files retain the connection with the historical printing.\n\n" + inherited +
        f'The eleven parts of Volume~III have the following titles. Only the works named under Part~{n} are included here.\n' + r'\begin{enumerate}' + '\n' + '\n'.join(r'\item '+PARTS[k]['plan_tex'] for k in range(1,12)) + '\n' + r'\end{enumerate}' + '\n\n' + sequence_text(n,True) + '\n\n' + r'''\section*{Source}
The principal witness is the 1866 volume digitized by the G\"ottinger Digitalisierungszentrum as PPN235999628. The final References identifies this witness and the exact works and articles included in this part. The running text, mathematical notation and numerical tables remain text.

\section*{Who made it}
The original is \textbf{AI-transcribed}; the English and modern German texts are \textbf{AI-translated}. Corrections, typesetting and this part's preparation are also AI-produced. \textbf{No human review.} The mathematics and historical wording are Gauss's; Schering's editorial contributions retain their authorship.
\begin{itemize}
\item Original-language transcription and editable figures: OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max (October--November 2026).
\item English and modern German translations: OpenAI Codex, GPT-6.1 Sol, reasoning effort max (October--November 2026).
\item The original combined pdfLaTeX form and its navigation: Claude Opus~5.5 (Anthropic), effort max (7~December 2026).
\item Second-pass source checks and corrections, and preparation of the present part: GPT-6 Astra (OpenAI), ChatGPT Pro mode.
\end{itemize}
The first three entries retain the models and settings credited in the posted Volume~III record; the last records the current work.

\section*{How the editions were made}
The original-language text was transcribed from the scans in bounded assignments. Historical wording, spelling, numerical irregularities and printed references retain the source's sequence; the historical corrections and editorial remarks remain separately attributed. The translations were made from this original-language text. Human translations and writings were used for the stated terminology and usage, not reproduced as the running text or credited with authorship of these AI-produced translations.

This part is generated from the current corrected LaTeX of all three editions, at the same selected boundary in each language. Its pdfLaTeX form changes the technical font setup, joining, page layout and navigation needed for this format. It preserves the selected edition text, including qualified source readings.

\section*{Check state}
This part uses Volume~III's released corrected editions and retains their recorded source decisions. The recorded second pass addressed the places marked for review; preparation of this part does not claim a new whole-page or word-by-word reading of every historical page. The build, text-preservation and actual rendered-page checks of this part are recorded in its delivery files. The AI-produced transcription and translations have not been read in full by a human. Corrections are welcome.

\section*{Human work used}
The translation documentation retains credits to H.~Maser for corresponding arithmetical passages and German terminology; James Caddall Morehead and Adam Miller Hiltebeitel for English geometrical usage; Paul Taylor with Bernard Leak for English algebraic usage and the corresponding second proof of the fundamental theorem of algebra; and Ulrich G\"ortz and Nikolay Moshchevitin for contemporary German terminology. The final References retains these credits and gives their source locators. These terminology sources do not supply replacement proofs for the works included here.

\section*{Rights}
Gauss's text and Schering's editorial matter are in the public domain. Where rights exist in the AI-produced transcription, translations, corrections and typesetting, they are dedicated to the public domain under CC0~1.0. Cited human works retain their own authorship and rights.

\section*{The XeLaTeX editions}
The three editions as separate editable XeLaTeX books, with their PDFs, are available at \nolinkurl{https://github.com/KokunoYumeto/gauss-collected-works}. ''' + f'This document is the trilingual pdfLaTeX form of Part~{n} of Volume~III.\n')


from c4_bibliography_III import render_references

def references(n):
    return render_references(part=n)


def about(n):
    text = about_without_reference_labels(n)
    replacements = {
        'was published in 1866.': 'was published in 1866 [WIII].',
        'PPN235999628.': 'PPN235999628 [WIII].',
        r'H.~Maser for': r'H.~Maser [M1889] for',
        'Morehead and Adam Miller Hiltebeitel for': 'Morehead and Adam Miller Hiltebeitel [MH1902] for',
        'Paul Taylor with Bernard Leak for': 'Paul Taylor with Bernard Leak [TL1983] for',
        r'Ulrich G\"ortz and Nikolay Moshchevitin for': r'Ulrich G\"ortz [GA2025; GL2025] and Nikolay Moshchevitin [M2016] for',
        'under CC0~1.0.': 'under CC0~1.0 [CC0].',
        'The final References retains these credits and gives their source locators.': 'The final References gives the complete bibliographic entries for these citations.',
    }
    for old, new in replacements.items():
        assert old in text, old
        text = text.replace(old, new)
    if n == 3:
        text = text.replace('Articles~1--23. ', 'Articles~1--23 [DG1866; MN1866]. ', 1)
    return text


def draft(n, root=ROOT):
    d=metadata(n)
    dest=root/f'III.{n}'
    (dest/'upload').mkdir(parents=True,exist_ok=True)
    (dest/'HEXAGON_METADATA.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    (dest/'upload/gauss_werke_03_about.tex').write_text(about(n))
    (dest/'upload/gauss_werke_03_references.tex').write_text(references(n))
    print(f"III.{n}: draft; title {len(d['title'])}; abstract {len(d['abstract'])}; comments {len(d['comments'])}")


def finalize(n):
    import fitz
    dest=ROOT/f'III.{n}'
    p=dest/'HEXAGON_METADATA.json'
    d=json.loads(p.read_text())
    pdf=fitz.open(dest/f'III.{n}.pdf')
    assert pdf.metadata['title']==d['title'], 'PDF title does not match metadata'
    starts={}
    for level,title,page in pdf.get_toc():
        if level!=1: continue
        if title.startswith('Original '): starts['original']=page
        elif title in ('English translation','Modern German translation','About this part','References'): starts[title]=page
    o,e,g,a,r=(starts[k] for k in ('original','English translation','Modern German translation','About this part','References'))
    assert a<o<e<g<r<=len(pdf)
    ranges=f"{len(pdf)} PDF pages: original {PARTS[n]['languages']} text, pages {o}–{e-1}; English translation, pages {e}–{g-1}; modern German translation, pages {g}–{r-1}. About this part is on pages {a}–{o-1}; References are on pages {r}–{len(pdf)}."
    d['comments']=metadata(n)['comments'].replace('PDF language ranges are pending the stable build.',ranges)
    validate(d)
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    print(f'III.{n}: finalized {o}–{e-1}, {e}–{g-1}, {g}–{r-1}; {len(pdf)} pages; comments {len(d["comments"])}')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--part',type=int,choices=range(1,12),action='append')
    ap.add_argument('--finalize',action='store_true')
    ap.add_argument('--draft-root',type=Path,default=ROOT)
    args=ap.parse_args()
    for n in args.part or range(1,12):
        if args.finalize: finalize(n)
        else: draft(n,args.draft_root)
