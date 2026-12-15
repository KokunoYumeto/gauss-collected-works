#!/usr/bin/env python3
"""Draft Volume IV part metadata/About/References; finalize metadata ranges only.

Reads only Volume IV plan/current source information and the retained bibliography.
The finalization subcommand never changes a PDF or its upload sources.
"""
import argparse
import copy
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve()
WORK = SCRIPT.parents[2] if SCRIPT.parent.name == 'scripts' and SCRIPT.parent.parent.name == 'out' else SCRIPT.parent.parent
ROOT = WORK / 'out/hexagon'
BASE = WORK / 'GAUSS_HEXAGON_FORM/metadata_v1/IV.json'
PARTS = {1: {'title': 'Theory of observations, first and second parts (1821, 1823)',
     'languages': 'Latin',
     'scope': 'Theoria combinationis observationum erroribus minimis obnoxiae, First Part, Articles 1–22, '
              'and Second Part, Articles 23–40',
     'scope_tex': '\\emph{Theoria combinationis observationum erroribus minimis obnoxiae}, \\emph{Pars '
                  'prior}, Articles~1--22, and \\emph{Pars posterior}, Articles~23--40',
     'description': 'The first part develops least squares through the precision of linear estimates; the '
                    'second treats computation and the estimation of precision from residuals. The two parts '
                    'were presented in 1821 and 1823 respectively and both published in 1823.',
     'plan_tex': '\\emph{Theoria combinationis observationum erroribus minimis obnoxiae}, first (1821) and '
                 'second (1823) parts.'},
 2: {'title': 'Supplement on observations (1826), notices and precision (1816)',
     'languages': 'Latin and German',
     'scope': 'Supplementum theoriae combinationis observationum erroribus minimis obnoxiae, Articles 1–25; '
              'the notices of 1821, 1823 and 1826; and Bestimmung der Genauigkeit der Beobachtungen (1816), '
              'Articles 1–8',
     'scope_tex': '\\emph{Supplementum theoriae combinationis observationum erroribus minimis obnoxiae}, '
                  'Articles~1--25; the notices of 26~February 1821, 24~February 1823 and 25~September 1826; '
                  'and \\emph{Bestimmung der Genauigkeit der Beobachtungen} (1816), Articles~1--8, with its '
                  'handwritten note and tables',
     'description': 'The supplement treats observations subject to conditions, including adjustment problems '
                    'in surveying. Presented in 1826 and published in 1828, it is followed by the three '
                    'notices and the earlier comparison of ways to estimate observational precision.',
     'plan_tex': 'The \\emph{Supplementum} (1826), the three notices, and \\emph{Bestimmung der Genauigkeit '
                 'der Beobachtungen} (1816).'},
 3: {'title': 'Probability and the Göttingen professors’ widows’ fund',
     'languages': 'German',
     'scope': 'Anwendung der Wahrscheinlichkeitsrechnung auf die Bestimmung der Bilanz für Witwenkassen, '
              'Sections I–IV, the accompanying notes and the computation of mean contributions and pensions '
              'with its membership table',
     'scope_tex': '\\emph{Anwendung der Wahrscheinlichkeitsrechnung auf die Bestimmung der Bilanz f\\"ur '
                  'Witwenkassen}, Sections~I--IV: the general overview, the investigation of the '
                  'G\\"ottingen professors\\textquotesingle\\ widows\\textquotesingle\\ fund, the commission '
                  'report and accompanying note, and the balance report of 1851; followed by the computation '
                  'of mean contributions and pensions and its membership table',
     'description': 'The posthumous reports apply probability to mortality, marriage, contributions and '
                    'pensions. They compare the resources of the fund with its present and future '
                    'obligations, retaining the numerical balances and historical editorial material.',
     'plan_tex': 'Posthumous papers: probability applied to the balance of the G\\"ottingen '
                 'professors\\textquotesingle\\ widows\\textquotesingle\\ fund.'},
 4: {'title': 'Life-annuity tables, conformal mapping (1825) and curved surfaces (1827)',
     'languages': 'Latin and German',
     'scope': 'the tables of single and joint life annuities with their instructions and examples; the '
              'general solution of the surface-mapping problem (1825), Articles 1–14; and Disquisitiones '
              'generales circa superficies curvas (1827), Articles 1–29',
     'scope_tex': '\\emph{Tafeln zur Bestimmung des Zeitwerthes von einfachen Leibrenten und von '
                  'Verbindungsrenten}, all ten tables, instructions, examples and Schering\\textquotesingle '
                  's remarks; \\emph{Allgemeine Aufl\\"osung der Aufgabe, die Theile einer gegebnen '
                  'Fl\\"ache auf einer andern abzubilden} (1825), Articles~1--14; and \\emph{Disquisitiones '
                  'generales circa superficies curvas} (1827), Articles~1--29',
     'description': 'The annuity tables are followed by the Copenhagen prize memoir on conformal mapping and '
                    'the treatise on the intrinsic geometry of surfaces. The latter was presented in 1827 '
                    'and published in 1828; it contains the Theorema egregium.',
     'plan_tex': 'Tables of life annuities; the general solution of surface mapping (1825); and '
                 '\\emph{Disquisitiones generales circa superficies curvas} (1827).'},
 5: {'title': 'Higher geodesy, first and second memoirs (1843, 1846)',
     'languages': 'German',
     'scope': 'Untersuchungen über Gegenstände der höhern Geodaesie, First Memoir, Articles 1–17, and Second '
              'Memoir, Articles 18–35, with their appended tables',
     'scope_tex': '\\emph{Untersuchungen \\"uber Gegenst\\"ande der h\\"ohern Geodaesie}, first memoir, '
                  'Articles~1--17, and second memoir, Articles~18--35, with their prefaces, author notes and '
                  'appended tables',
     'description': 'The memoirs treat conformal mapping of the ellipsoid onto the sphere and the '
                    'computation of large triangles on the ellipsoid. Presented in 1843 and 1846, they were '
                    'published in 1844 and 1847 respectively.',
     'plan_tex': '\\emph{Untersuchungen \\"uber Gegenst\\"ande der h\\"ohern Geodaesie}, first (1843) and '
                 'second (1846) memoirs, with tables.'},
 6: {'title': 'Geometrical and geodetic notices, reviews and miscellaneous papers',
     'languages': 'German',
     'scope': 'the notices and reviews in geometry and geodesy of 1808–1846 and Verschiedene Aufsätze of '
              '1810–1850, including the ellipse problem, additions to Carnot, and the geometrical and '
              'navigation problems',
     'scope_tex': 'the notices and reviews in geometry and geodesy from 1808 to 1846; and '
                  '\\emph{Verschiedene Aufs\\"atze} from 1810 to 1850, including the largest ellipse in a '
                  'quadrilateral, the additions to Carnot\\textquotesingle s geometry of position, the '
                  'geometrical solution of 1823 and the solution of R\\"umker\\textquotesingle s navigation '
                  'problem of 1850',
     'description': 'The notices cover curved surfaces and higher geodesy. The reviews include the books on '
                    'parallel lines of 1816 and 1822, and the miscellaneous writings preserve their '
                    'historical order and attributions.',
     'plan_tex': 'Notices and reviews in geometry and geodesy (1808--1846), and miscellaneous papers '
                 '(1810--1850).'},
 7: {'title': 'The coordinate register of the Hanover survey',
     'languages': 'German',
     'scope': 'Allgemeines Coordinaten-Verzeichniss, the coordinates in the partial registers, and the '
              'accompanying editorial Bemerkungen',
     'scope_tex': '\\emph{Allgemeines Coordinaten-Verzeichniss}, the \\emph{Coordinaten in den partiellen '
                  'Verzeichnissen}, and the accompanying editorial \\emph{Bemerkungen}',
     'description': 'This part gives the register of coordinates for the Hanover triangulation and the '
                    "partial registers, followed by the editors' remarks. It consists chiefly of numerical "
                    'tables with station names and coordinate data.',
     'plan_tex': 'The general register of coordinates of the Hanover survey, the partial registers and '
                 'editorial remarks.'},
 8: {'title': 'Hanover triangulation: the Abrisse, first part',
     'languages': 'German',
     'scope': 'the first part of the Abrisse, recording directions at the stations of the degree measurement '
              'of 1821–1823 and its continuation to Jever in 1824–1825, including the appended Danish-link '
              'station tables',
     'scope_tex': 'the first part of the \\emph{Abrisse}: directions at the stations of the degree '
                  'measurement in 1821--1823 and its continuation to Jever in 1824--1825, including the '
                  'station tables used to join the Hanoverian and Danish triangles and locate the Altona '
                  'observatory',
     'description': 'The Abrisse summarize the directions observed at each station in the historical '
                    'editorial arrangement. This part consists almost entirely of station tables; the later '
                    'survey seasons continue in Part 9.',
     'plan_tex': 'The \\emph{Abrisse} of the Hanover triangulation, first part, including the Danish-link '
                 'station tables.'},
 9: {'title': 'Later Abrisse, degree-measurement plans, errata and contents',
     'languages': 'German',
     'scope': 'the Abrisse of the survey seasons 1828–1844; the report on the trigonometric measurements of '
              '1848; the plans, notice and memoranda of 1819–1821; the errata, historical contents and '
              'printer’s imprint',
     'scope_tex': 'the \\emph{Abrisse} of the survey seasons 1828--1844, beginning with the Eichsfeld '
                  'observations; the \\emph{Bericht \\"uber die Resultate der trigonometrischen Messungen} '
                  'of 15~March 1848; the plans for the degree measurement of 1819, the Danish-survey notice '
                  'and memorandum of 1820, and the Hanoverian-survey memorandum of 20~March 1821; followed '
                  'by the \\emph{Druckfehler}, historical \\emph{Inhalt} and printer\\textquotesingle s '
                  'imprint',
     'description': 'The later station summaries include measurements by Müller, Hartmann and Joseph Gauss. '
                    'The closing reports and memoranda explain the survey and its link with the Danish '
                    'measurement; the historical errata and contents retain their original references.',
     'plan_tex': 'The \\emph{Abrisse} of 1828--1844; reports, plans and memoranda of the degree measurement; '
                 'errata and historical contents.'}}


def prose_tex(s):
    return s.replace('–', '--')


def sequence_text(n, tex=False):
    if n == 1:
        return (r'Version~1 of Hexagon record 2612.00742 contains the whole volume as first posted. This version~2 contains Part~1 of~9; the remaining parts are prepared as separate records in the same \emph{Carl Friedrich Gauss, Collected Works (Werke)} series.' if tex else
                'Version 1 of Hexagon record 2612.00742 contains the whole volume as first posted. This version 2 contains Part 1 of 9; the remaining parts are prepared as separate records in the same series.')
    return (r'This is a new record in the nine-part Volume~IV sequence of the \emph{Carl Friedrich Gauss, Collected Works (Werke)} series. The same selected boundary is used in each language.' if tex else
            'This part is prepared as a new record in the nine-part Volume IV series.')


def metadata(n):
    p=PARTS[n]
    d=copy.deepcopy(json.loads(BASE.read_text()))
    d['title']=f"Carl Friedrich Gauss, Collected Works (Werke), Volume IV (1873), Part {n} of 9: {p['title']}, original {p['languages']} text with English and modern German translations"
    d['authorshipMode']='mixed'
    d['abstract']=(
        f"Part {n} of 9 of Carl Friedrich Gauss's Collected Works (Werke), Volume IV, Göttingen 1873, edited by Ernst Schering for the Göttingen Society of Sciences. "
        f"It contains {p['scope']}. {p['description']} "
        f"The same selected material appears as the original {p['languages']} text, an English translation and a modern German translation, with separate language openings and clickable navigation. "
        "The principal source is the Göttingen digitization, GDZ PPN236005081. "
        "The original is AI-transcribed by OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max; the translations are AI-translated by OpenAI Codex, GPT-6.1 Sol, reasoning effort max. The recorded second pass and current part preparation are by GPT-6 Astra (OpenAI), ChatGPT Pro mode. The part uses the released corrected editions. "
        "No human review. The historical text is in the public domain; the AI-produced transcription, translations, corrections and typesetting are dedicated under CC0 1.0 wherever rights exist."
    )
    d['comments']=(
        f"Carl Friedrich Gauss, Collected Works (Werke) series, Volume IV (1873), Part {n} of 9: {p['title']}. "
        "PDF language ranges are pending the stable build. "+sequence_text(n)+' '
        "Typeset with pdfLaTeX for Hexagon from the corrected XeLaTeX editions at https://github.com/KokunoYumeto/gauss-collected-works; the selected edition text is preserved at the same selected boundaries in all three languages. "
        "AI-transcribed original and AI-translated English and modern German. No human review. Corrections are welcome."
    )
    d['provenance']=(
        f"The contribution of Part {n} of Volume IV is the AI-produced transcription, translations, corrections and part preparation. The mathematics and historical wording are Gauss's; the editorial matter is Ernst Schering's. The included works are {p['scope']}.\n\n"
        "Who made it. Original-language transcription and editable figures: OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max (October–November 2026). English and modern German translations: OpenAI Codex, GPT-6.1 Sol, reasoning effort max (October–November 2026). The original combined pdfLaTeX form and its navigation: Claude Opus 5.5 (Anthropic), effort max (7 December 2026). Second-pass source checks, corrections and preparation of the present part: GPT-6 Astra (OpenAI), ChatGPT Pro mode. These retain the models and settings credited in the posted Volume IV record and add the current work.\n\n"
        "Sources and human credits. The principal witness is Werke, Band IV, Göttingen 1873, edited by Ernst Schering, Göttinger Digitalisierungszentrum PPN236005081. The translation documentation credits H. Maser (1889), Morehead and Hiltebeitel (1902), Paul Taylor with Bernard Leak, Ulrich Görtz and Nikolay Moshchevitin for the stated terminology and usage. The References identifies these human works; the AI-produced translations are not attributed to them.\n\n"
        "Check state. This part uses Volume IV's released corrected editions and retains their recorded source decisions, qualified readings and editorial matter. The recorded second pass addressed the places marked for review; preparation of this part does not claim a fresh whole-page or word-by-word reading of every historical page. The part's build, text-preservation and actual rendered-page checks are recorded in its delivery files. No human review. The AI-produced transcription and translations have not been read in full by a human.\n\n"
        "Rights. Gauss's text and Schering's editorial matter are in the public domain. The AI-produced transcription, translations, corrections and typesetting are dedicated under CC0 1.0 wherever rights exist. Cited human works retain their own authorship and rights."
    )
    if n==1:
        d['provenance']+='\n\n'+sequence_text(n)+" The inherited title and edition notices describe the whole volume; this part includes only the first and second parts of the theory of observations named here."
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


def about(n):
    p = PARTS[n]
    inherited = ("The inherited title and edition notices in the three language blocks describe the whole volume. They are retained here once as part of the selected editions' front matter; the present part contains only the first and second parts of the theory of observations named above.\n\n" if n == 1 else '')
    return (f'% IV.{n} front chapter. main.tex defines the chapter marker and title navigation.\n' + r'''\selectlanguage{english}
\chapter*{About this part}
\DepositChapterMarker{About this part}{deposit-about}
\markboth{About this part}{About this part}

\section*{This volume and this part}
Carl Friedrich Gauss's \emph{Werke}, Volume~IV, edited by Ernst Schering for the K\"onigliche Gesellschaft der Wissenschaften zu G\"ottingen, was published in 1873. It contains the writings on probability and geometry: the theory of observations, widows' funds and annuities, conformal mapping, curved surfaces, higher geodesy, geometrical notices and papers, and the records of the Hanover survey, together with historical editorial matter. ''' + f'This is Part~{n} of~9. It contains ' + p['scope_tex'] + '. ' + prose_tex(p['description']) + '\n\n' +
        f"The original {p['languages']} text is followed by the English translation and then the modern German translation. " +
        "Each language keeps a separate opening and page numbering. The numbered Contents gives absolute PDF pages and links to the language openings and included sections. Source-page marks in the editable files retain the connection with the historical printing.\n\n" + inherited +
        f'The nine parts of Volume~IV have the following titles. Only the works named under Part~{n} are included here.\n' + r'\begin{enumerate}' + '\n' + '\n'.join(r'\item '+PARTS[k]['plan_tex'] for k in range(1,10)) + '\n' + r'\end{enumerate}' + '\n\n' + sequence_text(n,True) + '\n\n' + r'''\section*{Source}
The principal witness is the 1873 volume digitized by the G\"ottinger Digitalisierungszentrum as PPN236005081. The final References identifies this witness and the exact works and articles included in this part. The running text, mathematical notation and numerical tables remain text.

\section*{Who made it}
The original is \textbf{AI-transcribed}; the English and modern German texts are \textbf{AI-translated}. Corrections, typesetting and this part's preparation are also AI-produced. \textbf{No human review.} The mathematics and historical wording are Gauss's; Schering's editorial contributions retain their authorship.
\begin{itemize}
\item Original-language transcription and editable figures: OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max (October--November 2026).
\item English and modern German translations: OpenAI Codex, GPT-6.1 Sol, reasoning effort max (October--November 2026).
\item The original combined pdfLaTeX form and its navigation: Claude Opus~5.5 (Anthropic), effort max (7~December 2026).
\item Second-pass source checks and corrections, and preparation of the present part: GPT-6 Astra (OpenAI), ChatGPT Pro mode.
\end{itemize}
The first three entries retain the models and settings credited in the posted Volume~IV record; the last records the current work.

\section*{How the editions were made}
The original-language text was transcribed from the scans in bounded assignments. Historical wording, spelling, numerical irregularities and printed references retain the source's sequence; the historical errata and editorial remarks remain separately attributed. The translations were made from this original-language text. Human translations and writings were used for the stated terminology and usage, not reproduced as the running text or credited with authorship of these AI-produced translations.

This part is generated from the current corrected LaTeX of all three editions, at the same selected boundary in each language. Its pdfLaTeX form changes the technical font setup, joining, page layout and navigation needed for this format. It preserves the selected edition text, including qualified source readings.

\section*{Check state}
This part uses Volume~IV's released corrected editions and retains their recorded source decisions. The recorded second pass addressed the places marked for review; preparation of this part does not claim a new whole-page or word-by-word reading of every historical page. The build, text-preservation and actual rendered-page checks of this part are recorded in its delivery files. The AI-produced transcription and translations have not been read in full by a human. Corrections are welcome.

\section*{Human work used}
The translation documentation retains credits to H.~Maser for corresponding arithmetical passages and German terminology; James Caddall Morehead and Adam Miller Hiltebeitel for English geometrical usage; Paul Taylor with Bernard Leak for related English algebraic usage; and Ulrich G\"ortz and Nikolay Moshchevitin for contemporary German terminology. The final References retains these credits and gives their source locators. These terminology sources do not supply replacement proofs for the works included here.

\section*{Rights}
Gauss's text and Schering's editorial matter are in the public domain. Where rights exist in the AI-produced transcription, translations, corrections and typesetting, they are dedicated to the public domain under CC0~1.0. Cited human works retain their own authorship and rights.

\section*{The XeLaTeX editions}
The three editions as separate editable XeLaTeX books, with their PDFs, are available at \nolinkurl{https://github.com/KokunoYumeto/gauss-collected-works}. ''' + f'This document is the trilingual pdfLaTeX form of Part~{n} of Volume~IV.\n')


REFERENCE_HEAD = '\\selectlanguage{english}\n\\chapter*{References}\n\\DepositChapterMarker{References}{deposit-references}\n\\markboth{References}{References}\n\\begingroup\n\\raggedright\nThe first entry identifies the historical witness and the selected works. The remaining scholarly entries retain the human-source credits in the volume\'s translation documentation; they were consulted for the stated terminology and usage. The AI-produced translations are not attributed to those translators or authors.\n\n\\begin{enumerate}\n\\item Carl Friedrich Gauss, \\emph{Werke}, Band~IV. Edited by Ernst Schering for the K\\"onigliche Gesellschaft der Wissenschaften zu G\\"ottingen. G\\"ottingen, 1873. This part: '
REFERENCE_WITNESS = '. Principal witness: G\\"ottinger Digitalisierungszentrum, PPN236005081. This historical printing is in the public domain.\\par\n\\nolinkurl{https://gdz.sub.uni-goettingen.de/id/PPN236005081}\n\n'
REFERENCE_TAIL = '\\item Carl Friedrich Gauss, \\emph{Untersuchungen \\"uber h\\"ohere Arithmetik}. German translation and edition by H.~Maser. Berlin: Julius Springer, 1889. Retained source credit for corresponding arithmetical passages and German terminology in the translation documentation. Public-domain digitization: Internet Archive, \\texttt{carlfriedrichga00gausgoog}; also GDZ PPN373456743.\\par\n\\nolinkurl{https://archive.org/details/carlfriedrichga00gausgoog}\\par\n\\nolinkurl{https://gdz.sub.uni-goettingen.de/id/PPN373456743}\n\n\\item Carl Friedrich Gauss, \\emph{General Investigations of Curved Surfaces of 1827 and 1825}. Translated by James Caddall Morehead and Adam Miller Hiltebeitel. Princeton University Library, 1902. The translated memoirs and their notes are credited for related English geometrical terminology and usage. Public-domain TeX edition: Project Gutenberg, eBook~36856.\\par\n\\nolinkurl{https://www.gutenberg.org/ebooks/36856}\n\n\\item Carl Friedrich Gauss, \\emph{Another new proof of the theorem that every integral rational algebraic function of one variable can be resolved into real factors of the first or second degree} (1815). English translation by Paul Taylor, with corrections by Bernard Leak, December 1983; LaTeX version August 2003, underlying source dated 8~June 2007. Credited for related English algebraic terminology. Translator\'s own open edition:\\par\n\\nolinkurl{https://www.paultaylor.eu/misc/gauss.html}\n\n\\item Ulrich G\\"ortz, \\emph{Algebra}, Wintersemester 2021/22, Sections~3.1.1--3.1.3 and the opening of 3.1.4; and \\emph{Lineare Algebra~II}, Sommersemester 2021, Section~18.4, ``Quotienten von Ringen nach Idealen.\'\' Credited for contemporary German arithmetic and algebraic terminology. Author\'s course notes:\\par\n\\nolinkurl{https://math.ug/a-ws2122/sect0006.html}\\par\n\\nolinkurl{https://math.ug/la2-ss21/sec-quotient-ring.html}\n\n\\item Nikolay Moshchevitin, \\emph{Eine Bemerkung \\"uber positiv definite quadratische Formen und rationale Punkte}, arXiv:1510.06214v3, 9~January 2016. Credited for related contemporary German terminology for quadratic forms. Author-deposited version:\\par\n\\nolinkurl{https://arxiv.org/abs/1510.06214v3}\n\n\\item \\emph{Carl Friedrich Gauss, Collected Works (Werke)}, the AI-transcribed original-language editions and the AI-translated English and modern German editions. Volume~IV, corrected editable LaTeX and associated source and review documentation.\\par\n\\nolinkurl{https://github.com/KokunoYumeto/gauss-collected-works}\n\n\\item Creative Commons, \\emph{CC0~1.0 Universal}, public-domain dedication for the AI-produced transcription, translations, corrections and typesetting wherever rights exist.\\par\n\\nolinkurl{https://creativecommons.org/publicdomain/zero/1.0/}\n\\end{enumerate}\n\\endgroup\n'

def references(n):
    selected=PARTS[n]['scope_tex']+(r', with the inherited title and edition notices' if n==1 else '')
    return f'% Final references for IV.{n}.\n'+REFERENCE_HEAD+selected+REFERENCE_WITNESS+REFERENCE_TAIL


def draft(n, root=ROOT):
    d=metadata(n)
    dest=root/f'IV.{n}'
    (dest/'upload').mkdir(parents=True,exist_ok=True)
    (dest/'HEXAGON_METADATA.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    (dest/'upload/gauss_werke_04_about.tex').write_text(about(n))
    (dest/'upload/gauss_werke_04_references.tex').write_text(references(n))
    print(f"IV.{n}: draft; title {len(d['title'])}; abstract {len(d['abstract'])}; comments {len(d['comments'])}")


def finalize(n):
    import fitz
    dest=ROOT/f'IV.{n}'
    p=dest/'HEXAGON_METADATA.json'
    d=json.loads(p.read_text())
    pdf=fitz.open(dest/f'IV.{n}.pdf')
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
    print(f'IV.{n}: finalized {o}–{e-1}, {e}–{g-1}, {g}–{r-1}; {len(pdf)} pages; comments {len(d["comments"])}')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--part',type=int,choices=range(1,10),action='append')
    ap.add_argument('--finalize',action='store_true')
    ap.add_argument('--draft-root',type=Path,default=ROOT)
    args=ap.parse_args()
    for n in args.part or range(1,10):
        if args.finalize: finalize(n)
        else: draft(n,args.draft_root)
