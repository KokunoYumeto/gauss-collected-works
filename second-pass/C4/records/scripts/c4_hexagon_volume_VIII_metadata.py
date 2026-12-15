#!/usr/bin/env python3
"""Volume VIII Hexagon metadata, About and References from the current edition.

The nine native-leaf ranges follow the supplied work cuts.  The 1832
foundations opening is native227; the complete bracket-dated 1825 draft starts
at native415.  Native412--414 remains in Part 8.  Native461 contains local
corrections and additions, not corrections to Volumes I--VII (see the recorded
HEX-PARTS-VIII7-ENDMATTER-SCOPE decision and root's direct native confirmation).

Finalization changes only JSON comments after checking the actual PDF title and
language bookmarks.  It never changes a PDF or a selected edition body.
"""
import argparse
import copy
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve()
WORK = (SCRIPT.parents[2] if SCRIPT.parent.name == 'scripts'
        and SCRIPT.parent.parent.name == 'out' else SCRIPT.parent.parent)
ROOT = WORK / 'out/hexagon'
BASE = WORK / 'GAUSS_HEXAGON_FORM/metadata_v1/VIII.json'

PARTS = {1: {'title': 'Arithmetic, algebra and differential integration',
     'languages': 'Latin and German',
     'native_scope': [2, 71],
     'scope': 'the historical title pages and portrait, the supplementary arithmetic and algebra '
              'papers, and De integratione formulae differentialis with its editorial remarks',
     'scope_tex': 'the historical title pages and portrait; the supplementary arithmetic and '
                  'algebra notes and letters; and \\emph{De integratione formulae differentialis} '
                  'with its editorial remarks',
     'description': 'The arithmetic material includes cubic residues and quadratic forms. The '
                    'analytic memoir studies the integration of a trigonometric differential '
                    'expression. Its undated manuscript and the editors’ attribution remain '
                    'distinct.',
     'editors': 'Fricke for arithmetic, algebra and analysis',
     'editors_tex': 'Fricke in Braunschweig for arithmetic, algebra and analysis'},
 2: {'title': 'Analysis and numerical calculation',
     'languages': 'Latin and German',
     'native_scope': [72, 137],
     'scope': 'the notes on exact differentials, inversion of series and Lagrange’s theorem, '
              'cosine series, the definition of functions, elliptic integrals and modular '
              'functions, the Pentagramma mirificum, and numerical calculation',
     'scope_tex': 'the proof concerning Euler\\textquotesingle s theorem on exact differentials; '
                  'inversion of series and Lagrange\\textquotesingle s theorem; cosine series and '
                  'the definition of functions; inversion of the elliptic integral and fragments '
                  'on elliptic modular functions; the \\emph{Pentagramma mirificum}; and '
                  '\\emph{Numerisches Rechnen}',
     'description': 'These posthumous notes connect analytic identities and function theory with '
                    'methods for numerical computation. The editorial discussion retains its '
                    'qualifications about unfinished manuscripts and their dates.',
     'editors': 'Fricke for analysis, and Börsch and Krüger for numerical calculation',
     'editors_tex': 'Fricke in Braunschweig for analysis, and B\\"orsch and Kr\\"uger in Potsdam '
                    'for numerical calculation'},
 3: {'title': 'Probability and first principles of geometry',
     'languages': 'German',
     'native_scope': [138, 206],
     'scope': 'the probability material and the foundations-of-geometry writings from the 1799 '
              'letter to Wolfgang Bolyai through the notes and editorial remarks on triangles, '
              'straight lines and planes',
     'scope_tex': '\\emph{Wahrscheinlichkeitsrechnung}, including the correspondence and editorial '
                  'evidence concerning least squares; and the foundations-of-geometry writings '
                  'beginning with the letter to Wolfgang Bolyai of 16~December 1799, through the '
                  'notes and editorial remarks on triangles, straight lines and planes, before the '
                  'Bessel correspondence of 1829',
     'description': 'The geometrical selection combines correspondence, reviews and notes on the '
                    'assumptions of geometry. Several later or undated notes are arranged by '
                    'subject; their editorial dates remain qualified.',
     'editors': 'Börsch and Krüger for probability, and Stäckel for geometry',
     'editors_tex': 'B\\"orsch and Kr\\"uger in Potsdam for probability, and St\\"ackel in Kiel '
                    'for geometry'},
 4: {'title': 'Parallel-line theory and correspondence',
     'languages': 'German',
     'native_scope': [207, 226],
     'scope': 'the Bessel correspondence of 1829, the notes on parallels and corresponding points, '
              'and the Schumacher correspondence of 1831, ending before Johann Bolyais Appendix',
     'scope_tex': '\\emph{\\"Uber die ersten Gr\\"unde der Geometrie}, beginning with '
                  'Gauss\\textquotesingle s letter to Bessel of 27~January 1829 and '
                  'Bessel\\textquotesingle s reply of 10~February; the notes on parallels and '
                  'corresponding points; and the Schumacher correspondence of 1831, ending before '
                  '\\emph{Johann Bolyais Appendix}',
     'description': 'These writings examine parallel lines, corresponding points, angle sums and '
                    'the foundations of geometry. The figures, arguments, qualifications and '
                    'authorship of the exchanged letters remain in their historical order.',
     'editors': 'Stäckel for the geometrical divisions',
     'editors_tex': 'St\\"ackel in Kiel for the geometrical divisions'},
 5: {'title': 'Bolyai, parallels and congruence',
     'languages': 'German',
     'native_scope': [227, 261],
     'scope': 'Johann Bolyais Appendix and the letters of February and March 1832, the ensuing '
              'astral-geometry, parallel and volume discussions, the congruence and symmetry '
              'correspondence, and spherology with its editorial remark',
     'scope_tex': '\\emph{Johann Bolyais Appendix}, opening with the letter to Gerling of '
                  '14~February 1832 and the letter to Wolfgang Bolyai of 6~March 1832; the '
                  'astral-geometry, parallel and volume discussions; the congruence and symmetry '
                  'correspondence; and \\emph{Theorem aus der Sph\\"arologie}, with its concluding editorial '
                  'remark',
     'description': 'The selection keeps the source arrangement rather than imposing a uniform '
                    'chronology: earlier dated letters occur among the later foundations material. '
                    'The final spherology note is assigned to 1840–1846 by the editor, not by an '
                    'autograph date.',
     'editors': 'Stäckel for the geometrical divisions',
     'editors_tex': 'St\\"ackel in Kiel for the geometrical divisions'},
 6: {'title': 'Spherical and non-Euclidean geometry; Geometria situs',
     'languages': 'German',
     'native_scope': [262, 293],
     'scope': 'Die sphärische und die nicht-euklidische Geometrie, the polygon-angle letter to '
              'Gerling, the remarks on Gauss and metaphysics, and Geometria situs with its figures '
              'and editorial remarks',
     'scope_tex': '\\emph{Die sph\\"arische und die nicht-euklidische Geometrie}; the letter to '
                  'Gerling of 2~October 1846 on polygon angles; the remarks on Gauss and '
                  'metaphysics; and \\emph{Geometria situs}, with the diagrams and editorial '
                  'remarks belonging to those sections',
     'description': 'The geometry notes develop relations for circles and triangles. The '
                    'subsequent situs material treats curves, their crossings and knots. '
                    'Historical editorial additions and qualified manuscript dates remain '
                    'separately attributed.',
     'editors': 'Stäckel for the geometrical divisions',
     'editors_tex': 'St\\"ackel in Kiel for the geometrical divisions'},
 7: {'title': 'Elementary geometry and complex quantities',
     'languages': 'German',
     'native_scope': [294, 369],
     'scope': 'the problems and theorems of elementary geometry and the complete section on '
              'complex quantities in geometry, with their correspondence, diagrams and editorial '
              'remarks',
     'scope_tex': '\\emph{Aufgaben und Lehrs\\"atze der elementaren Geometrie angeh\\"orig} and '
                  '\\emph{Verwendung complexer Gr\\"ossen f\\"ur die Geometrie}, with the '
                  'correspondence, diagrams and editorial remarks belonging to those sections',
     'description': 'The material treats elementary constructions and triangle problems, then uses '
                    'complex quantities in plane and spherical geometry. The notes retain their '
                    'historical notation and the editors’ qualified dating and attribution.',
     'editors': 'Stäckel for the geometrical divisions',
     'editors_tex': 'St\\"ackel in Kiel for the geometrical divisions'},
 8: {'title': 'Early studies of curved surfaces',
     'languages': 'Latin and German',
     'native_scope': [370, 414],
     'scope': 'the early notes and correspondence on curved surfaces, from Praecepta generalissima '
              'on centres of osculating circles through the transformation note immediately before '
              'the draft headed 1825',
     'scope_tex': 'the opening of \\emph{Theorie der krummen Fl\\"achen}, beginning with '
                  '\\emph{Praecepta generalissima pro inveniendis centris circuli osculantis ad '
                  'quodvis curvae datae punctum datum}; the notes on curvature, normals and '
                  'mapping; the Copenhagen prize-question correspondence; and the transformation '
                  'note immediately before \\emph{Neue allgemeine Untersuchungen}',
     'description': 'The writings examine curvature and the mapping of surfaces, including '
                    'correspondence with Schumacher and Olbers. Editorial dates remain qualified: '
                    'the final transformation note is assigned only presumably to 1825.',
     'editors': 'Stäckel for the geometrical divisions',
     'editors_tex': 'St\\"ackel in Kiel for the geometrical divisions'},
 9: {'title': 'Curved surfaces: the 1825 draft, later papers and endmatter',
     'languages': 'German',
     'native_scope': [415, 467],
     'scope': 'the complete draft Neue allgemeine Untersuchungen über die krummen Flächen, headed '
              '[1825], the later surface papers, the volume’s closing editorial remarks, '
              'historical corrections and additions, contents and publisher’s advertisement',
     'scope_tex': 'the complete \\emph{Neue allgemeine Untersuchungen \\"uber die krummen '
                  'Fl\\"achen}, with the printed bracketed date [1825.]; the writings on '
                  'developable surfaces, the general development problem, shortest lines on '
                  'surfaces of revolution and Legendre\\textquotesingle s theorem; the closing '
                  'editorial remarks; historical corrections and additions; contents; and the '
                  'publisher\\textquotesingle s advertisement',
     'description': 'The draft precedes the published Disquisitiones generales of 1827. The '
                    'closing statement distinguishes the section editors and Brendel’s general '
                    'editorship; Weingarten’s contribution to the general development problem '
                    'keeps its separate attribution.',
     'editors': 'Stäckel for geometry, with Weingarten’s separately credited contribution',
     'editors_tex': 'St\\"ackel in Kiel for geometry, with Weingarten in Charlottenburg separately '
                    'credited for \\emph{Allgemeinste Aufl\\"osung des Problems der Abwickelung '
                    'der Fl\\"achen} (printed pp.~447--449)'}}


def prose_tex(s):
    return s.replace('–', '--').replace('’', "'")


def sequence_text(n, tex=False):
    if n == 1:
        if tex:
            return (r'This is version~2 of Hexagon record \texttt{2612.00743}. Version~1 holds '
                    r'the whole volume as one document; Volume~VIII is now issued in nine parts '
                    r'in the \emph{Carl Friedrich Gauss, Collected Works (Werke)} series.')
        return ('This is version 2 of Hexagon record 2612.00743. Version 1 holds the whole volume '
                'as one document; Volume VIII is now issued in nine parts.')
    if tex:
        return (r'This is a new record in the nine-part Volume~VIII sequence of the '
                r'\emph{Carl Friedrich Gauss, Collected Works (Werke)} series.')
    return 'This is a new record in the nine-part Volume VIII sequence.'


def metadata(n):
    p = PARTS[n]
    d = copy.deepcopy(json.loads(BASE.read_text()))
    d['title'] = (f"Carl Friedrich Gauss, Collected Works (Werke), Volume VIII (1900), Part {n} of 9: "
                  f"{p['title']}, original {p['languages']} text with English and modern German translations")
    d['authorshipMode'] = 'mixed'
    d['abstract'] = (
        f"Part {n} of 9 of Carl Friedrich Gauss's Collected Works (Werke), Volume VIII, Göttingen 1900, "
        f"issued by the Göttingen Society of Sciences under Brendel’s general editorship; {p['editors']}. "
        f"It contains {p['scope']}. {p['description']} "
        f"The same selection appears as the original {p['languages']} text, an English translation "
        "and a modern German translation. The principal source is the Göttingen digitization, "
        "GDZ PPN236010751. The original is AI-transcribed by OpenAI Codex, GPT-6 Astra (6.0), "
        "reasoning effort max; the translations are AI-translated by OpenAI Codex, GPT-6.1 Sol, "
        "reasoning effort max. The recorded second pass and current part preparation are by "
        "GPT-6 Astra (OpenAI), ChatGPT Pro mode, using the current corrected editions. "
        "No human review. The historical writings and editorial matter are in the public domain; "
        "the AI-produced transcription, translations, corrections and typesetting are dedicated "
        "under CC0 1.0 wherever rights exist."
    )
    d['comments'] = (
        f"Carl Friedrich Gauss, Collected Works (Werke) series, Volume VIII (1900), Part {n} of 9: "
        f"{p['title']}. PDF language ranges are pending the stable build. {sequence_text(n)} "
        "Typeset with pdfLaTeX for Hexagon from the corrected XeLaTeX editions at "
        "https://github.com/KokunoYumeto/gauss-collected-works; the same selected works are "
        "preserved in all three languages. AI-transcribed original and AI-translated English "
        "and modern German. No human review. Corrections are welcome."
    )
    d['provenance'] = (
        f"The contribution of Part {n} of Volume VIII is the AI-produced transcription, translations, "
        f"corrections and part preparation. It contains {p['scope']}. Gauss’s writings, the letters "
        "of named correspondents and the historical editorial contributions keep their attribution. "
        "The closing statement signed F. Klein credits Fricke for arithmetic, algebra and analysis; "
        "Börsch and Krüger for numerical calculation and probability; Stäckel for geometry; "
        "Weingarten for the general development problem; and Brendel for general editorship. "
        "It also acknowledges Schering’s preparatory work.\n\n"
        "Who made it. Original-language transcription and editable figures: OpenAI Codex, "
        "GPT-6 Astra (6.0), reasoning effort max (October–November 2026). English and modern "
        "German translations: OpenAI Codex, GPT-6.1 Sol, reasoning effort max (October–November "
        "2026). The original combined pdfLaTeX form and its navigation: Claude Opus 5.5 "
        "(Anthropic), effort max (7 December 2026). Second-pass source checks, corrections "
        "and preparation of the present part: GPT-6 Astra (OpenAI), ChatGPT Pro mode. "
        "The earlier Volume VIII model and setting credits are retained.\n\n"
        "Sources and human credits. The principal witness is Werke, Band VIII, Göttingen 1900, "
        "issued by the Königliche Gesellschaft der Wissenschaften zu Göttingen, in commission "
        "with B. G. Teubner in Leipzig; GDZ PPN236010751. Matched photographs from Kyushu "
        "University Library, handle 2324/410995, support the documented damaged or cropped "
        "passages, including the right-hand text of printed page 95. Physical-copy independence "
        "is not assumed. The translation documentation credits H. Maser (1889), Morehead and "
        "Hiltebeitel (1902), Paul Taylor with Bernard Leak, Ulrich Görtz and Nikolay Moshchevitin "
        "for their stated terminology and usage. References retains their authorship and source "
        "locators; the AI-produced translations are not attributed to them.\n\n"
        "Check state. This part uses the current corrected Volume VIII editions and their "
        "recorded source decisions, including qualified readings and source slips retained "
        "as printed. The second pass addressed the marked places; changed rendered contexts "
        "were compared with the native source evidence. This does not claim a new reading "
        "of every historical page. Part-specific build, text-preservation and actual rendered "
        "checks are recorded with the part. No human review. The AI-produced transcription "
        "and translations have not been read in full by a human.\n\n"
        "Rights. The historical writings and editorial matter are in the public domain. The "
        "AI-produced transcription, translations, corrections and typesetting are dedicated "
        "under CC0 1.0 wherever rights exist. Cited human works retain their own authorship "
        "and rights.\n\n" + sequence_text(n)
    )
    if n == 1:
        d['provenance'] += (' The inherited historical title pages and edition notices describe '
                            'the whole volume; this part contains only the selection named above.')
    d['aiSystems'].append({
        'provider': 'OpenAI',
        'model': 'GPT-6 Astra (OpenAI), ChatGPT Pro mode: second-pass source checks, corrections and part preparation',
        'version': None,
    })
    validate(d)
    return d


def validate(d):
    assert 30 <= len(d['title']) <= 240, ('title', len(d['title']))
    assert len(d['abstract']) <= 1920, ('abstract', len(d['abstract']))
    assert len(d['comments']) <= 2000, ('comments', len(d['comments']))
    assert '\\' not in d['abstract'] and '$' not in d['abstract']
    assert d['authorshipMode'] == 'mixed' and d['license'] == 'CC0 1.0'
    assert len(d['tags']) <= 10 and len(d['mscCodes']) <= 5
    assert 'AI-created' not in json.dumps(d) and 'AI-assisted' not in json.dumps(d)


def source_locator(n, tex=False):
    locators = {
        1: 'unnumbered title leaves and pp.~1--64',
        2: 'pp.~65--130', 3: 'pp.~131--199', 4: 'pp.~200--219',
        5: 'pp.~220--254', 6: 'pp.~255--286', 7: 'pp.~287--362',
        8: 'pp.~363--407', 9: 'pp.~408--458 and the following unnumbered publisher notice',
    }
    value = 'Historical source: [W8, ' + locators[n] + '].'
    return value if tex else value.replace('~', ' ').replace('--', '–')


def about(n):
    p = PARTS[n]
    inherited = ("The inherited historical title pages, portrait and edition notices are retained "
                 "once, in this first part. They describe the whole volume; the present part "
                 "contains only the works named above. The inherited translation notices identify "
                 "their unsigned title vignette with the title leaf of the 1870 second printing "
                 "of Volume~I [W1] and record Public Domain Mark~1.0 [PDM].\n\n" if n == 1 else '')
    return (f'% VIII.{n}. Generated from the current source scope; chapter markers are defined in main.tex.\n'
            + r'''\selectlanguage{english}
\chapter*{About this part}
\DepositChapterMarker{About this part}{deposit-about}
\markboth{About this part}{About this part}

\section*{This volume and this part}
Carl Friedrich Gauss's \emph{Werke}, Volume~VIII, was issued in G\"ottingen in 1900 by the K\"onigliche Gesellschaft der Wissenschaften zu G\"ottingen, in commission with B.~G. Teubner in Leipzig. It supplements the first three volumes and Volume~IV apart from its geodetic division [W8, title leaf and p.~453]. Its nine divisions contain arithmetic and algebra; analysis and function theory; numerical calculation; probability; the foundations of geometry; \emph{Geometria situs}; elementary geometry; complex quantities in geometry; and curved surfaces, followed by editorial remarks, corrections and additions, contents and the publisher's advertisement.

The closing editorial statement, signed F.~Klein [W8, p.~453], credits Fricke in Braunschweig for arithmetic, algebra and analysis; B\"orsch and Kr\"uger in Potsdam for numerical calculation and probability; St\"ackel in Kiel for the geometrical divisions; and Weingarten in Charlottenburg for \emph{Allgemeinste Aufl\"osung des Problems der Abwickelung der Fl\"achen}. Brendel in G\"ottingen performed the general editorship. Schering's preparatory copies and other earlier work are also acknowledged.

''' + f'This is Part~{n} of~9. It contains ' + p['scope_tex'] + '. '
            + prose_tex(p['description']) + ' ' + source_locator(n, tex=True) + '\n\n'
            + f"The original {p['languages']} text is followed by the English translation and then "
              "the modern German translation. Each language has its own opening. The numbered "
              "Contents gives absolute PDF pages and links to the included sections. Source-page "
              "marks in the editable files retain the connection with the historical printing.\n\n"
            + inherited
            + f'The nine parts of Volume~VIII have the following titles. Only the works named under Part~{n} are included here.\n'
            + r'\begin{enumerate}' + '\n'
            + '\n'.join(r'\item ' + prose_tex(PARTS[k]['title']) for k in range(1, 10))
            + '\n' + r'\end{enumerate}' + '\n\n' + sequence_text(n, True) + '\n\n'
            + r'''\section*{Source}
The principal witness is the 1900 volume digitized by the G\"ottinger Digitalisierungszentrum as PPN236010751. The source work also uses matched Kyushu University Library photographs at documented damaged or cropped passages, including the right-hand text of printed page~95. Both digital witnesses are identified in [W8]; physical-copy independence is not assumed. Mathematical text, tables and editable figures retain the selected edition's readings.

\section*{Who made it}
The original is \textbf{AI-transcribed}; the English and modern German texts are \textbf{AI-translated}. Corrections, typesetting and this part's preparation are also AI-produced. \textbf{\mbox{No human review.}} Gauss's writings, the letters of named correspondents and the historical editorial contributions retain their attribution.
\begin{itemize}
\item Original-language transcription and editable figures: OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max (October--November 2026).
\item English and modern German translations: OpenAI Codex, GPT-6.1 Sol, reasoning effort max (October--November 2026).
\item The original combined pdfLaTeX form and its navigation: Claude Opus~5.5 (Anthropic), effort max (7~December 2026).
\item Second-pass source checks and corrections, and preparation of the present part: GPT-6 Astra (OpenAI), ChatGPT Pro mode.
\end{itemize}
The first three entries retain the earlier Volume~VIII model and setting credits; the last records the current work.

\section*{How the editions were made}
The original-language text and editable figures were transcribed from the scans in bounded assignments. Historical wording, spelling, numerical irregularities and printed references keep their source order. The historical errata stay separate from the passages they correct; editorial remarks keep their authorship and signatures.

The translations were made from Gauss's original-language text. Human translations and writings supplied the stated terminology and usage, not replacement running text. Historical German prose is rendered in modern German in the German translation, with the original retained in the original-language section. Titles, quotations, mathematical notation and qualified readings follow the edition's recorded rules and source decisions.

This part is generated from the current corrected LaTeX of all three editions at the same work boundaries. Its pdfLaTeX form adapts the font setup, page layout and navigation for Hexagon while preserving the selected edition text. The inherited combined form uses Latin Modern; historical Russian spellings use the AMS Washington Cyrillic fonts. The publisher's table, where present, retains its complete content in the available line width.

\section*{Check state}
The current Volume~VIII editions incorporate the recorded second pass of the marked places and the actual comparison of changed rendered contexts with native source evidence. Source slips that are retained as printed and unresolved readings remain explicitly qualified. This does not claim a new reading of every historical page. The part's own build, source-text comparison and actual rendered-page checks are recorded with its delivery files. The AI-produced transcription and translations have not been read in full by a human. Corrections are welcome.

\section*{Human work used}
The translation documentation credits H.~Maser for corresponding arithmetical passages and German terminology [M1889]; James Caddall Morehead and Adam Miller Hiltebeitel for English geometrical terminology and usage [MH1902]; and Paul Taylor, whose translation was corrected by Bernard Leak, for related English algebraic usage [TL1983]. Ulrich G\"ortz's ring-theoretic units supply contemporary German terminology [GA2025, Section~3.1; GL2025, Section~18.4], as does Nikolay Moshchevitin's paper for quadratic forms [M2016]. These are the stated terminology credits, not attributions of the present translations to those human authors. The geometrical and algebraic references serve their respective subjects and do not supply replacement proofs for the selected writings.

\section*{Rights}
The historical writings and editorial matter are in the public domain. Where rights exist in the AI-produced transcription, translations, corrections and typesetting, they are dedicated to the public domain under CC0~1.0 [CC0]. Cited human works retain their own authorship and rights.

\section*{The XeLaTeX editions}
The three editions as separate editable books, with their PDFs, are available with the other volumes at \nolinkurl{https://github.com/KokunoYumeto/gauss-collected-works}. '''
            + f'This document is the trilingual pdfLaTeX form of Part~{n} of Volume~VIII.\n')


def reference_entries(n=None):
    shared = json.loads((WORK / 'out/bibliography/common_verified.json').read_text())['entries']
    historical = json.loads((WORK / 'out/bibliography/VIII_historical_verified.json').read_text())['entries']
    by_label = {e['label']: e for e in historical + shared}
    order = ['W8', 'M1889', 'MH1902', 'TL1983', 'GA2025', 'GL2025', 'M2016', 'CC0']
    if n is None or n == 1:
        order += ['W1', 'PDM']
    return [by_label[label] for label in order]


def reference_list(entries, language='english'):
    lines = [r'\begin{description}']
    for e in entries:
        text = e['tex']
        assert '\n' not in text and '\r' not in text and r'\nolinkurl{' in text
        if language != 'english':
            for before, after in [
                ('German translation and edition by', 'Deutsch herausgegeben von'),
                ('Translated with notes and a bibliography by', 'Ins Englische übersetzt, mit Anmerkungen und einer Bibliographie, von'),
                ('English translation by', 'Englische Übersetzung von'),
                ('corrected by', 'berichtigt von'),
                ('Lecture notes,', 'Vorlesungsskript,'),
                ('Online edition:', 'Online-Ausgabe:'),
                ('revision 8~June 2007', 'Fassung vom 8.~Juni 2007'),
                ('December 1983', 'Dezember 1983'),
                ('20~February 2025', '20.~Februar 2025'),
                ('21~February 2025', '21.~Februar 2025'),
                ('9~January 2016', '9.~Januar 2016'),
                ('Section~', 'Abschnitt~'),
            ]:
                text = text.replace(before, after)
        lines.append(r'\item[{' + '[' + e['label'] + ']' + r'}] ' + text)
    lines.append(r'\end{description}')
    return '\n\n'.join(lines) + '\n'


def references(n):
    return (f'% Final references for VIII.{n}; verified bibliographic data only.\n'
            + r'''\selectlanguage{english}
\chapter*{References}
\DepositChapterMarker{References}{deposit-references}
\markboth{References}{References}
\begingroup
\raggedright
'''
            + reference_list(reference_entries(n)) + '\\endgroup\n')


def whole_references(language):
    if language == 'english':
        intro = r'''The historical edition is identified in [W8]; its printed references and editorial attributions remain in their original places. The inherited translation notices identify the unsigned title vignette with the title leaf of the second printing of Volume~I [W1] and Public Domain Mark~1.0 [PDM].

The translation documentation credits Maser for corresponding arithmetical passages and German terminology [M1889], Morehead and Hiltebeitel for English geometrical terminology [MH1902], and Taylor, with corrections by Leak, for related English algebraic usage [TL1983]. Contemporary German terminology is credited to Görtz's ring-theoretic units [GA2025, Section~3.1; GL2025, Section~18.4] and Moshchevitin's paper on quadratic forms [M2016]. These credits concern terminology and usage; the present translations are not attributed to these human authors, and their texts do not replace the historical arguments. The AI-produced editorial work uses CC0~1.0 [CC0].
'''
    else:
        intro = r'''Die historische Ausgabe ist unter [W8] nachgewiesen; ihre gedruckten Literaturverweise und redaktionellen Zuschreibungen bleiben an ihrem ursprünglichen Ort. Die übernommenen Übersetzungshinweise nennen als Quelle der unsignierten Titelvignette das Titelblatt des zweiten Abdrucks von Band~I [W1] und Public Domain Mark~1.0 [PDM].

Die Übersetzungsdokumentation würdigt Maser für entsprechende arithmetische Stellen und deutschen Sprachgebrauch [M1889], Morehead und Hiltebeitel für englische geometrische Terminologie [MH1902] sowie Taylor, dessen Übersetzung Leak berichtigte, für verwandten englischen algebraischen Sprachgebrauch [TL1983]. Für heutige deutsche Terminologie werden Görtz' ringtheoretische Abschnitte [GA2025, Abschnitt~3.1; GL2025, Abschnitt~18.4] und Moshchevitins Arbeit über quadratische Formen [M2016] genannt. Diese Nachweise betreffen Terminologie und Sprachgebrauch; die vorliegenden Übersetzungen werden diesen menschlichen Autoren nicht zugeschrieben, und ihre Texte ersetzen die historischen Beweise nicht. Für die KI-erstellte redaktionelle Arbeit gilt CC0~1.0 [CC0].
'''
    return (r'\begingroup\raggedright' + '\n' + intro + '\n'
            + reference_list(reference_entries(), language) + '\\endgroup\n')


def draft(n, root=ROOT):
    d = metadata(n)
    dest = root / f'VIII.{n}'
    (dest / 'upload').mkdir(parents=True, exist_ok=True)
    (dest / 'HEXAGON_METADATA.json').write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    (dest / 'upload/gauss_werke_08_about.tex').write_text(about(n))
    (dest / 'upload/gauss_werke_08_references.tex').write_text(references(n))
    print(f"VIII.{n}: draft; title {len(d['title'])}; abstract {len(d['abstract'])}; comments {len(d['comments'])}")


def finalize(n):
    import fitz
    dest = ROOT / f'VIII.{n}'
    path = dest / 'HEXAGON_METADATA.json'
    d = json.loads(path.read_text())
    with fitz.open(dest / f'VIII.{n}.pdf') as pdf:
        assert pdf.metadata['title'] == d['title'], 'PDF title does not match metadata'
        starts = {}
        for level, title, page in pdf.get_toc():
            if level != 1:
                continue
            if title.startswith('Original '):
                starts['original'] = page
            elif title in ('English translation', 'Modern German translation', 'About this part', 'References'):
                starts[title] = page
        o, e, g, a, r = (starts[k] for k in
                         ('original', 'English translation', 'Modern German translation', 'About this part', 'References'))
        assert a < o < e < g < r <= len(pdf)
        count = len(pdf)
    ranges = (f"{count} PDF pages: original {PARTS[n]['languages']} text, pages {o}–{e-1}; "
              f"English translation, pages {e}–{g-1}; modern German translation, pages {g}–{r-1}. "
              f"About this part is on pages {a}–{o-1}; References are on pages {r}–{count}.")
    d['comments'] = metadata(n)['comments'].replace('PDF language ranges are pending the stable build.', ranges)
    validate(d)
    path.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    print(f'VIII.{n}: finalized {o}–{e-1}, {e}–{g-1}, {g}–{r-1}; {count} pages; comments {len(d["comments"])}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--part', type=int, choices=range(1, 10), action='append')
    ap.add_argument('--finalize', action='store_true')
    ap.add_argument('--draft-root', type=Path, default=ROOT)
    args = ap.parse_args()
    for n in args.part or range(1, 10):
        if args.finalize:
            finalize(n)
        else:
            draft(n, args.draft_root)
