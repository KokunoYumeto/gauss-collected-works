#!/usr/bin/env python3
"""Draft Volume II part metadata/About/References; finalize metadata ranges only.

Reads only Volume II plan/current source information and the retained bibliography.
The finalization subcommand never changes a PDF or its upload sources.
"""
import argparse
import copy
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve()
WORK = SCRIPT.parents[2] if SCRIPT.parent.name == 'scripts' and SCRIPT.parent.parent.name == 'out' else SCRIPT.parent.parent
ROOT = WORK / 'out/hexagon'
BASE = WORK / 'GAUSS_HEXAGON_FORM/metadata_v1/II.json'
PARTS = {
  1: dict(title='Quadratic reciprocity and Gauss sums: memoirs of 1808, 1811 and 1818', languages='Latin', native='7–74',
    scope='Theorematis arithmetici demonstratio nova (1808), Summatio quarumdam serierum singularium (1811), and Theorematis fundamentalis in doctrina de residuis quadraticis demonstrationes et ampliationes novae (1818)',
    scope_tex=r'\emph{Theorematis arithmetici demonstratio nova} (1808), \emph{Summatio quarumdam serierum singularium} (1811), and \emph{Theorematis fundamentalis in doctrina de residuis quadraticis demonstrationes et ampliationes novae} (1818)',
    description="The first memoir gives Gauss's third proof of quadratic reciprocity through his lemma. The second determines the sign of the quadratic Gauss sum and obtains a fourth proof. The third gives two further proofs and extensions.",
    plan_tex=r'\emph{Theorematis arithmetici demonstratio nova} (1808), \emph{Summatio quarumdam serierum singularium} (1811), and the new proofs of the fundamental theorem of quadratic residues (1818).'),
  2: dict(title='Biquadratic residues: first (1828) and second (1832) memoirs', languages='Latin', native='75–158',
    scope='the first (1828) and second (1832) memoirs of Theoria residuorum biquadraticorum',
    scope_tex=r'the first (1828) and second (1832) memoirs of \emph{Theoria residuorum biquadraticorum}',
    description='The first memoir determines when two is a biquadratic residue of a prime. The second introduces Gaussian integers, their primes and units, and states the law of biquadratic reciprocity.',
    plan_tex=r'\emph{Theoria residuorum biquadraticorum}, first (1828) and second (1832) memoirs.'),
  3: dict(title='Notices and the posthumous Analysis residuorum', languages='Latin and German', native='159–252',
    scope="Gauss's notices of his own writings and reviews of other authors, followed by the posthumous Analysis residuorum and related drafts on congruences",
    scope_tex=r'\emph{Anzeigen eigner Schriften}, \emph{Anzeigen nicht eigner Schriften}, and the opening \emph{Handschriftlicher Nachlass}: \emph{Solutio congruentiae $X^m-1\equiv0$. Analysis residuorum}, \emph{Disquisitiones generales de congruentiis}, and the remarks on the \emph{Analysis residuorum}',
    description="The notices include his review of Seeber's book on ternary forms. The manuscript drafts treat congruences of higher degree and were intended for an eighth section of the Disquisitiones Arithmeticae.",
    plan_tex=r"Notices of his own writings and of others', and the posthumous \emph{Analysis residuorum}."),
  4: dict(title='Pure equations, periods of classes, class numbers and ternary forms', languages='Latin, French and German', native='253–322',
    scope='posthumous papers on pure equations, periods of classes, the connection of class numbers with the determinant, and the geometric side of ternary forms',
    scope_tex=r'\emph{Disquisitionum circa aequationes puras ulterior evolutio}, \emph{D\'emonstration de quelques th\'eor\`emes concernants les p\'eriodes}, \emph{De nexu inter multitudinem classium} and its fragments and remarks, and \emph{Geometrische Seite der tern\"aren Formen}',
    description="These unpublished papers connect equations for roots of unity and periods of classes with the arithmetic of quadratic forms. The part ends with Gauss's notes on the geometry of ternary forms.",
    plan_tex=r'Posthumous papers: pure equations, the periods of classes, \emph{De nexu inter multitudinem classium}, the geometric side of ternary forms.'),
  5: dict(title='Posthumous papers on biquadratic residues', languages='German', native='323–395',
    scope='the posthumous papers Zur Theorie der biquadratischen Reste, texts I–VI and the editorial remarks',
    scope_tex=r"\emph{Zur Theorie der biquadratischen Reste}, texts~I--VI, followed by Schering's remarks",
    description="These unpublished notes continue the two memoirs in Part 2 toward the law of biquadratic reciprocity, whose proof Gauss never published. Their grouping and editorial remarks are retained.",
    plan_tex=r'Posthumous papers: on the theory of biquadratic residues.'),
  6: dict(title='Complex numbers, numerical tables and the letter to Encke (1849)', languages='German', native='396–457',
    scope='posthumous papers on complex numbers, tables of quadratic character, decimal fractions and the frequency of primes, and the letter to Encke of 24 December 1849',
    scope_tex=r"\emph{Zur Theorie der complexen Zahlen}; the tables of quadratic character, decimal fractions and the frequency of primes; and Gauss's letter to Encke of 24~December 1849",
    description="The tables record quadratic characters, periods of decimals with prime denominators, and prime counts by thousands. The letter recalls Gauss's early observation about the density of primes.",
    plan_tex=r'Posthumous papers: complex numbers; tables of the quadratic character, of decimal fractions and of the frequency of primes; letter to Encke (1849).'),
  7: dict(title='Table of class numbers of binary quadratic forms', languages='German', native='459–486',
    scope='the posthumous table of class numbers of binary quadratic forms, arranged by determinant',
    scope_tex=r'the posthumous table of the number of classes of binary quadratic forms, arranged by determinant',
    description='This part consists almost entirely of numerical tables. The entries, headings and ordering are preserved in each of the three editions.',
    plan_tex=r'Posthumous papers: the table of the number of classes of binary quadratic forms.'),
  8: dict(title='Table for the division of the circle (cyclotechny)', languages='German', native='487–506',
    scope='the posthumous Tafel zur Cyklotechnie, a table for the division of the circle',
    scope_tex=r'the posthumous \emph{Tafel zur Cyklotechnie}',
    description='The table gives prime factors of a square plus one, providing numerical material for arctangent formulas for pi. It consists almost entirely of figures.',
    plan_tex=r'Posthumous papers: the table for the division of the circle (cyclotechny).'),
  9: dict(title='Computations and tables, Sectio octava, correspondence and editorial matter', languages='Latin and German', native='507–538',
    scope='a new quadrature of the circle, common logarithms, the first ten thousand squares, indices of primes, an auxiliary table, the fragment of an eighth section, the letter to Dirichlet, and the closing remarks and contents',
    scope_tex=r'\emph{Circuli quadratura nova}; \emph{Zur Berechnung der gemeinen Logarithmen}; \emph{Quadratorum myrias prima}; \emph{Indices der Primzahlen im h\"ohern Zahlenreiche}; the auxiliary table for an indeterminate equation; \emph{Sectio octava. Quarundam disquisitionum ad circuli sectionem pertinentium uberior consideratio}; \emph{Gauss an Dirichlet}; \emph{Bemerkungen}; and the historical \emph{Inhalt}',
    description='Computations of arccotangents and tables of logarithms, squares and indices precede the manuscript fragment and correspondence. The editorial remarks and historical contents complete the volume.',
    plan_tex=r'Posthumous papers: a new quadrature of the circle, common logarithms, the first ten thousand squares, indices of primes, an auxiliary table, the fragment of an eighth section, the letter to Dirichlet; remarks and contents.'),
}


def prose_tex(s):
    return s.replace('–', '--')


def sequence_text(n, tex=False):
    if n == 1:
        return (r'Version~1 of Hexagon record 2612.00729 contains the whole volume as first posted. This version~2 contains Part~1 of~9; the remaining parts are prepared as separate records in the same \emph{Carl Friedrich Gauss, Collected Works (Werke)} series.' if tex else
                'Version 1 of Hexagon record 2612.00729 contains the whole volume as first posted. This version 2 contains Part 1 of 9; the remaining parts are prepared as separate records in the same series.')
    return (r'This is a new record in the nine-part Volume~II sequence of the \emph{Carl Friedrich Gauss, Collected Works (Werke)} series. The same work boundary is used in each language.' if tex else
            'This part is prepared as a new record in the nine-part Volume II series.')


def metadata(n):
    p = PARTS[n]
    d = copy.deepcopy(json.loads(BASE.read_text()))
    d['title'] = f"Carl Friedrich Gauss, Collected Works (Werke), Volume II (1876), Part {n} of 9: {p['title']}, original {p['languages']} text with English and modern German translations"
    d['authorshipMode'] = 'mixed'
    d['abstract'] = (
        f"Part {n} of 9 of Carl Friedrich Gauss's Collected Works (Werke), Volume II, edited by Ernst Schering for the Göttingen Society of Sciences, first printed in 1863 and here based on the 1876 second impression. "
        f"It contains {p['scope']}. {p['description']} "
        f"The same works appear as the original {p['languages']} text, an English translation and a modern German translation, with separate language openings and clickable navigation. "
        "The principal scan is the University of California Libraries copy, Internet Archive werkecarlf02gausrich; the 1863 printing, GDZ PPN23599524X, is a comparison witness. "
        "The original is AI-transcribed by OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max; the translations are AI-translated by OpenAI Codex, GPT-6.1 Sol, reasoning effort max. The recorded second pass and current part preparation are by GPT-6 Astra (OpenAI), ChatGPT Pro mode. The part uses the released corrected editions. "
        "No human review. The historical text is in the public domain; the AI-produced transcription, translations, corrections and typesetting are dedicated under CC0 1.0 wherever rights exist."
    )
    d['comments'] = (
        f"Carl Friedrich Gauss, Collected Works (Werke) series, Volume II (1876), Part {n} of 9: {p['title']}. "
        "PDF language ranges are pending the stable build. " + sequence_text(n) + ' '
        "Typeset with pdfLaTeX for Hexagon from the corrected XeLaTeX editions at https://github.com/KokunoYumeto/gauss-collected-works; the selected edition text is preserved at the same work boundaries in all three languages. "
        "AI-transcribed original and AI-translated English and modern German. No human review. Corrections are welcome."
    )
    d['provenance'] = (
        f"The contribution of Part {n} of Volume II is the AI-produced transcription, translations, corrections and part preparation. The mathematics and historical wording are Gauss's; the editorial matter is Ernst Schering's. The included works are {p['scope']}.\n\n"
        "Who made it. Original-language transcription and editable figures: OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max (October–November 2026). English and modern German translations: OpenAI Codex, GPT-6.1 Sol, reasoning effort max (October–November 2026). The original combined pdfLaTeX form and its navigation: Claude Opus 5.5 (Anthropic), effort max (7 December 2026). Second-pass source checks, corrections and preparation of the present part: GPT-6 Astra (OpenAI), ChatGPT Pro mode. These retain the models and settings credited in the posted Volume II record and add the current work.\n\n"
        "Sources and human credits. The principal witness is Werke, Band II, second impression, Göttingen 1876, edited by Ernst Schering, University of California Libraries copy, Internet Archive werkecarlf02gausrich. The first printing, Göttingen 1863, GDZ PPN23599524X, is the comparison witness. The translation documentation credits H. Maser (1889), Morehead and Hiltebeitel (1902), Paul Taylor with Bernard Leak, Ulrich Görtz and Nikolay Moshchevitin for the stated terminology and usage. The References identifies these human works; the AI-produced translations are not attributed to them.\n\n"
        "Check state. This part uses Volume II's released corrected editions and retains their recorded source decisions, qualified readings and editorial matter. The recorded second pass addressed the places marked for review; preparation of this part does not claim a fresh whole-page or word-by-word reading of every historical page. The part's build, text-preservation and actual rendered-page checks are recorded in its delivery files. No human review. The AI-produced transcription and translations have not been read in full by a human.\n\n"
        "Rights. Gauss's text and Schering's editorial matter are in the public domain. The AI-produced transcription, translations, corrections and typesetting are dedicated under CC0 1.0 wherever rights exist. Cited human works retain their own authorship and rights."
    )
    if n == 1:
        d['provenance'] += '\n\n' + sequence_text(n) + " The inherited title and edition notices describe the whole volume; this part includes only the three memoirs named here."
    d['aiSystems'].append({'provider':'OpenAI', 'model':'GPT-6 Astra (OpenAI), ChatGPT Pro mode: second-pass source checks, corrections and part preparation', 'version':None})
    validate(d)
    return d


def validate(d):
    assert 30 <= len(d['title']) <= 240, ('title',len(d['title']))
    assert len(d['abstract']) <= 1920, ('abstract',len(d['abstract']))
    assert len(d['comments']) <= 2000, ('comments',len(d['comments']))
    assert '\\' not in d['abstract'] and '$' not in d['abstract']
    assert d['authorshipMode'] == 'mixed' and d['license'] == 'CC0 1.0'
    assert len(d['tags']) <= 10 and len(d['mscCodes']) <= 5


def about(n):
    p = PARTS[n]
    inherited = ("The inherited title and edition notices in the three language blocks describe the whole volume. They are retained here once as part of the selected editions' front matter; the present part contains only the three memoirs named above.\n\n" if n == 1 else '')
    return (f'% II.{n} front chapter. main.tex defines the chapter marker and title navigation.\n' + r'''\selectlanguage{english}
\chapter*{About this part}
\DepositChapterMarker{About this part}{deposit-about}
\markboth{About this part}{About this part}

\section*{This volume and this part}
Carl Friedrich Gauss's \emph{Werke}, Volume~II, edited by Ernst Schering for the K\"onigliche Gesellschaft der Wissenschaften zu G\"ottingen, contains the papers on higher arithmetic, the arithmetical notices and reviews, and the posthumous papers and numerical tables. It first appeared in 1863; the principal witness here is the second impression of 1876. ''' + f'This is Part~{n} of~9. It contains ' + p['scope_tex'] + '. ' + prose_tex(p['description']) + '\n\n' +
        f"The original {p['languages']} text is followed by the English translation and then the modern German translation. " +
        "Each language keeps a separate opening and page numbering. The numbered Contents gives absolute PDF pages and links to the language openings and included sections. Source-page marks in the editable files retain the connection with the historical printing.\n\n" + inherited +
        f'The nine parts of Volume~II have the following titles. Only the works named under Part~{n} are included here.\n' + r'\begin{enumerate}' + '\n' + '\n'.join(r'\item '+PARTS[k]['plan_tex'] for k in range(1,10)) + '\n' + r'\end{enumerate}' + '\n\n' + sequence_text(n,True) + '\n\n' + r'''\section*{Source}
The principal witness is the University of California Libraries copy of the 1876 second impression, digitized by the Internet Archive as \texttt{werkecarlf02gausrich}. The first printing of 1863, digitized by the G\"ottinger Digitalisierungszentrum as PPN23599524X, is the separately identified comparison witness. The final References identifies both witnesses and the works included in this part. The running text, mathematical notation and numerical tables remain text.

\section*{Who made it}
The original is \textbf{AI-transcribed}; the English and modern German texts are \textbf{AI-translated}. Corrections, typesetting and this part's preparation are also AI-produced. \textbf{No human review.} The mathematics and historical wording are Gauss's; Schering's editorial contributions retain their authorship.
\begin{itemize}
\item Original-language transcription and editable figures: OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max (October--November 2026).
\item English and modern German translations: OpenAI Codex, GPT-6.1 Sol, reasoning effort max (October--November 2026).
\item The original combined pdfLaTeX form and its navigation: Claude Opus~5.5 (Anthropic), effort max (7~December 2026).
\item Second-pass source checks and corrections, and preparation of the present part: GPT-6 Astra (OpenAI), ChatGPT Pro mode.
\end{itemize}
The first three entries retain the models and settings credited in the posted Volume~II record; the last records the current work.

\section*{How the editions were made}
The original-language text was transcribed from the scans in bounded assignments. Historical wording, spelling, numerical irregularities and printed references retain the source's sequence; the historical corrections and editorial remarks remain separately attributed. The translations were made from this original-language text. Human translations and writings were used for the stated terminology and usage, not reproduced as the running text or credited with authorship of these AI-produced translations.

This part is generated from the current corrected LaTeX of all three editions, at the same work boundary in each language. Its pdfLaTeX form changes the technical font setup, joining, page layout and navigation needed for this format. It preserves the selected edition text, including qualified source readings.

\section*{Check state}
This part uses Volume~II's released corrected editions and retains their recorded source decisions. The recorded second pass addressed the places marked for review; preparation of this part does not claim a new whole-page or word-by-word reading of every historical page. The build, text-preservation and actual rendered-page checks of this part are recorded in its delivery files. The AI-produced transcription and translations have not been read in full by a human. Corrections are welcome.

\section*{Human work used}
The translation documentation credits H.~Maser for corresponding arithmetical passages and German terminology; James Caddall Morehead and Adam Miller Hiltebeitel for English geometrical usage; Paul Taylor with Bernard Leak for English algebraic usage; and Ulrich G\"ortz and Nikolay Moshchevitin for contemporary German terminology. The final References retains these credits and gives their source locators. These terminology sources do not supply replacement proofs for the works included here.

\section*{Rights}
Gauss's text and Schering's editorial matter are in the public domain. Where rights exist in the AI-produced transcription, translations, corrections and typesetting, they are dedicated to the public domain under CC0~1.0. Cited human works retain their own authorship and rights.

\section*{The XeLaTeX editions}
The three editions as separate editable XeLaTeX books, with their PDFs, are available at \nolinkurl{https://github.com/KokunoYumeto/gauss-collected-works}. ''' + f'This document is the trilingual pdfLaTeX form of Part~{n} of Volume~II.\n')


def references(n):
    p=PARTS[n]
    refs=(ROOT/'I.1/upload/gauss_werke_01_references.tex').read_text()
    intro_end=refs.index('\\begin{enumerate}')
    retained_start=refs.index('\\item Carl Friedrich Gauss, \\emph{Untersuchungen')
    head=refs[:intro_end].replace('% Final references for I.1.','% Final references for II.'+str(n)+'.')
    selected = p['scope_tex'] + (r', with the inherited title and edition notices' if n == 1 else '')
    historical = (r'''\begin{enumerate}
\item Carl Friedrich Gauss, \emph{Werke}, Band~II, zweiter Abdruck. Edited by Ernst Schering for the K\"onigliche Gesellschaft der Wissenschaften zu G\"ottingen. G\"ottingen, 1876. This part: '''+selected+r'''. Principal witness: University of California Libraries copy, Internet Archive identifier \texttt{werkecarlf02gausrich}. This historical printing is in the public domain.\par
\nolinkurl{https://archive.org/details/werkecarlf02gausrich}

\item Carl Friedrich Gauss, \emph{Werke}, Band~II. Edited by Ernst Schering. G\"ottingen, 1863. Corresponding works identified in the preceding entry. First-printing comparison witness: G\"ottinger Digitalisierungszentrum, PPN23599524X.\par
\nolinkurl{https://gdz.sub.uni-goettingen.de/id/PPN23599524X}

''')
    tail=refs[retained_start:]
    tail=tail.replace(r'\emph{Arithmetische Untersuchungen}, dedication, preface and Sections~I--III, Articles~1--93, for the corresponding arithmetical passages and German terminology.', 'Retained source credit for corresponding arithmetical passages and German terminology in the translation documentation.')
    tail=tail.replace('Volume~I, corrected editable LaTeX','Volume~II, corrected editable LaTeX')
    return head+historical+tail


def draft(n, root=ROOT):
    d=metadata(n)
    dest=root/f'II.{n}'
    (dest/'upload').mkdir(parents=True,exist_ok=True)
    (dest/'HEXAGON_METADATA.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    (dest/'upload/gauss_werke_02_about.tex').write_text(about(n))
    (dest/'upload/gauss_werke_02_references.tex').write_text(references(n))
    print(f"II.{n}: draft; title {len(d['title'])}; abstract {len(d['abstract'])}; comments {len(d['comments'])}")


def finalize(n):
    import fitz
    dest=ROOT/f'II.{n}'
    p=dest/'HEXAGON_METADATA.json'
    d=json.loads(p.read_text())
    pdf=fitz.open(dest/f'II.{n}.pdf')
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
    print(f'II.{n}: finalized {o}–{e-1}, {e}–{g-1}, {g}–{r-1}; {len(pdf)} pages; comments {len(d["comments"])}')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--part',type=int,choices=range(1,10),action='append')
    ap.add_argument('--finalize',action='store_true')
    ap.add_argument('--draft-root',type=Path,default=ROOT)
    args=ap.parse_args()
    for n in args.part or range(1,10):
        if args.finalize: finalize(n)
        else: draft(n,args.draft_root)
