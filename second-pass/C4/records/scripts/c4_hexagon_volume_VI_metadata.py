#!/usr/bin/env python3
"""Draft Volume VI part metadata/About/References; finalize metadata ranges only.

Reads only Volume VI plan/current source information and the retained bibliography.
The finalization subcommand never changes a PDF or its upload sources.
"""
import argparse
import copy
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve()
WORK = SCRIPT.parents[2] if SCRIPT.parent.name == 'scripts' and SCRIPT.parent.parent.name == 'out' else SCRIPT.parent.parent
ROOT = WORK / 'out/hexagon'
BASE = WORK / 'GAUSS_HEXAGON_FORM/metadata_v1/VI.json'
PARTS = {1: {'title': 'Pallas, the 1813 comet, pole elevation and calendars',
     'languages': 'Latin and German',
     'scope': 'the Pallas memoir (1810), the second comet of 1813, pole elevation (1808), the notices of '
              'these works and Theoria motus, and the Easter and Passover papers of 1800 and 1802',
     'scope_tex': '\\emph{Disquisitio de elementis ellipticis Palladis} (1810), Articles~1--15 and tables; '
                  '\\emph{Observationes cometae secundi a.~1813}; \\emph{Methodum peculiarem elevationem '
                  'poli determinandi} (1808), Articles~1--7; the notices of these works and \\emph{Theoria '
                  'motus}; and the Easter and Passover papers of 1800 and 1802',
     'description': 'The memoirs combine orbital determination and observation with methods of positional '
                    'astronomy. The calendar papers begin the volume’s miscellaneous writings.',
     'plan_tex': 'Pallas (1810), the second comet of 1813, pole elevation (1808), the notices and the first '
                 'calendar papers.'},
 2: {'title': 'Easter, planetary positions and orbit methods',
     'languages': 'German',
     'scope': 'Noch etwas über die Bestimmung des Osterfestes (1807), the rules for heliocentric and '
              'geocentric positions, observations on the new planets, the Juno zodiac, aberration and '
              'nutation tables, a spherical-astronomy problem and the orbit-method summary of 1809',
     'scope_tex': '\\emph{Noch etwas \\"uber die Bestimmung des Osterfestes} (12~September 1807); the rules '
                  'for heliocentric and geocentric positions; the observations and limits for the new '
                  'planets; \\emph{Zodiacus der Juno}; the aberration and nutation tables; the '
                  'spherical-astronomy problem; the Lindenau letters; and \\emph{Summarische Uebersicht} of '
                  'the orbit-determination method (1809)',
     'description': 'The selected miscellaneous writings retain their historical order, numerical tables and '
                    'correspondence. Their publication years span 1802–1809.',
     'plan_tex': 'Further Easter rules, planetary positions, the Juno zodiac, aberration and nutation, '
                 'spherical astronomy and orbit methods.'},
 3: {'title': 'Astronomical tables, Schumacher letters and early planetary reports',
     'languages': 'German',
     'scope': 'the noon-correction and solar-coordinate tables, Neue Aussicht zur Erweiterung des Gebietes '
              'der Astronomie, the refraction table, the Schumacher letters of 1843 and 1847, and the Ceres '
              'and Pallas reports from December 1801 through September 1802',
     'scope_tex': '\\emph{Tafel f\\"ur die Mittags-Verbesserung} (1811), the solar-coordinate tables, '
                  '\\emph{Neue Aussicht zur Erweiterung des Gebietes der Astronomie} (1813), the refraction '
                  'table, the letters to Schumacher of 1~April 1843 and 23~November 1847; and the Ceres and '
                  'Pallas reports from December 1801 through September 1802, ending before the October 1802 '
                  'Ceres report',
     'description': 'The tables and later letters conclude the miscellaneous writings. The chronological '
                    'series of shorter astronomical reports then begins with the recovery of Ceres and the '
                    'early Pallas observations.',
     'plan_tex': 'Astronomical tables, \\emph{Neue Aussicht}, Schumacher letters and the Ceres and Pallas '
                 'reports of December 1801--September 1802.'},
 4: {'title': 'Ceres, Pallas and Juno reports, October 1802–April 1805',
     'languages': 'German',
     'scope': 'the astronomical reports from the October 1802 Ceres report through the Pallas report of '
              'April 1805, including the Mercury transit of 1802, the Ceres perturbation tables and early '
              'Juno material',
     'scope_tex': 'the reports beginning with \\emph{Ceres} in October 1802 and continuing through '
                  '\\emph{Pallas VIII} in April 1805, including the Mercury transit of 1802, the Ceres '
                  'perturbation tables of 1803, the Pallas reports, and the discovery and early orbital '
                  'elements of Juno',
     'description': 'Observations, computed positions and orbital elements remain alongside the '
                    'correspondence and historical notes that accompanied their publication.',
     'plan_tex': 'Ceres, Pallas, the Mercury transit, perturbation tables and early Juno reports, October '
                 '1802--April 1805.'},
 5: {'title': 'Juno, comets, Pallas and Vesta reports, 1805–1808',
     'languages': 'German',
     'scope': 'the reports beginning with Juno in May 1805 and ending before Ceres Elemente XII of March '
              '1808, including the comets of 1805 and 1807 and the Pallas, Juno and Vesta observations and '
              'elements',
     'scope_tex': 'the reports from \\emph{Juno} in May 1805 through the Lindenau correspondence preceding '
                  '\\emph{Ceres Elemente XII} of 10~March 1808, including the comets of 1805 and 1807, '
                  'Pallas, Juno and the discovery and early orbital work on Vesta',
     'description': 'The sequence preserves correspondence with Bode, Zach and Lindenau, observational '
                    'tables and the successive orbital determinations.',
     'plan_tex': 'Juno, comets, Pallas and Vesta reports from May 1805 to early 1808.'},
 6: {'title': 'Orbital reports on Ceres, Juno, Pallas and Vesta, 1808–1811',
     'languages': 'German',
     'scope': 'the reports from Ceres Elemente XII of 10 March 1808 through the Juno report preceding the '
              'Pallas correspondence of February and August 1811, including the associated comet '
              'observations and Lindenau letters',
     'scope_tex': 'the reports from \\emph{Ceres Elemente XII} (10~March 1808) through the Juno report '
                  'immediately preceding the Pallas correspondence of 10~February and 29~August 1811, with '
                  'the Ceres, Juno, Pallas and Vesta elements, the associated comet material and Lindenau '
                  'letters',
     'description': 'Successive observations refine the minor-planet elements and expose the effects of '
                    'planetary perturbations. Numerical tables and correspondence remain in their printed '
                    'sequence.',
     'plan_tex': 'Orbital reports on Ceres, Juno, Pallas and Vesta, with associated correspondence and comet '
                 'material, 1808--1811.'},
 7: {'title': 'The great comet of 1811 and minor-planet reports',
     'languages': 'German',
     'scope': 'the reports beginning with the Pallas correspondence of February and August 1811 and '
              'continuing through the comet report of April 1813, including the great comet of 1811 and the '
              'Juno and Vesta reports',
     'scope_tex': 'the Pallas correspondence of 10~February and 29~August 1811, the reports and observations '
                  'of the great comet of 1811, and the Pallas, Juno and Vesta material through the comet '
                  'report of April 1813, immediately before \\emph{Instrumente} of 10~May 1813',
     'description': 'The selected series records the changing comet orbit and observations from several '
                    'stations together with continued work on the minor planets.',
     'plan_tex': 'The great comet of 1811 and reports on Pallas, Juno and Vesta through April 1813.'},
 8: {'title': 'Comets, minor planets and observatory instruments, 1813–1818',
     'languages': 'German',
     'scope': 'Instrumente of 10 May 1813 and the subsequent comet, minor-planet and instrument reports '
              'through the occultation observations sent to Bode on 8 March 1818',
     'scope_tex': '\\emph{Instrumente} of 10~May 1813 and the ensuing comet and minor-planet reports, the '
                  'observatory instruments and Polaris and solar observations of 1817, ending with the '
                  'occultation observations sent to Bode on 8~March 1818',
     'description': 'The reports connect the Göttingen observatory’s instruments and observing practices '
                    'with the positional measurements and orbital computations.',
     'plan_tex': 'Comets, minor planets, observatory instruments and observations, May 1813--March 1818.'},
 9: {'title': 'Comets, astronomical instruments and the moon, 1818–1822',
     'languages': 'German',
     'scope': 'the comet report of March and April 1818, the Borda repeating circle and later instrument '
              'reports, the comet observations of 1819–1821 and the lunar observations through February 1822',
     'scope_tex': 'the comet report of March and April 1818, the Borda repeating circle, the instrument and '
                  'meridian-circle reports, the comet observations of 1819--1821, the lunar bright-spot '
                  'report of 1821 and the lunar observations through February 1822, ending before the April '
                  '1822 lunar report',
     'description': 'The selected reports combine instrument construction and calibration with practical '
                    'observations of comets, the moon and stars.',
     'plan_tex': 'Comets, the Borda circle and other instruments, and lunar observations, March '
                 '1818--February 1822.'},
 10: {'title': 'Astronomical observations and reports, 1822–1844',
      'languages': 'German',
      'scope': 'the lunar observations published in April 1822 and the ensuing reports through the comet '
               'material of August 1844 before Gauss’s letter to Schumacher of 18 August',
      'scope_tex': 'the lunar observations published in April 1822 and the following reports on comets, '
                   'lunar stars, transit-wire intervals, occultations, the Hardy clock, chronometric '
                   'longitude, minor planets and eclipses, through the August 1844 comet material preceding '
                   'Gauss\\textquotesingle s letter to Schumacher of 18~August 1844',
      'description': 'The reports preserve observational tables, correspondence and numerical results on '
                     'astronomical measurement and time determination.',
      'plan_tex': 'Astronomical observations, instruments and reports, April 1822--August 1844.'},
 11: {'title': 'Late astronomical reports, 1844–1852, and Schering’s notice',
      'languages': 'German',
      'scope': 'the correspondence beginning with Gauss’s letter to Schumacher of 18 August 1844, the late '
               'comet and minor-planet observations through 1852 and Schering’s accompanying notice',
      'scope_tex': 'Gauss\\textquotesingle s letter to Schumacher of 18~August 1844 and the ensuing comet '
                   'and minor-planet reports through 1852, including de Vico\\textquotesingle s and '
                   'd\\textquotesingle Arrest\\textquotesingle s comets, Neptune, Iris, Flora, Parthenope, '
                   'Victoria and Psyche, with Schering\\textquotesingle s accompanying notice',
      'description': 'This part completes the chronological reports before the volume’s separate section of '
                     'reviews and notices of astronomical writings.',
      'plan_tex': 'Late comet and planetary reports, 1844--1852, with Schering\\textquotesingle s notice.'},
 12: {'title': 'Astronomical reviews I: Rohde to the Connoissance des tems',
      'languages': 'German',
      'scope': 'the opening reviews and notices of astronomical writings, from Rohde’s planetary masses in '
               'October 1805 through the review of the Connoissance des tems for 1810, published on 17 June '
               '1809',
      'scope_tex': 'the opening of \\emph{Beurtheilungen und Anzeigen nicht eigner Schriften}, from '
                   'Rohde\\textquotesingle s planetary masses (October 1805) through the \\emph{Connoissance '
                   'des tems} for 1810 (review of 17~June 1809), including the notices of Zach, Cagnoli, '
                   'Pasquich, Laplace, Bode, Bouvard, Humboldt and Harding',
      'description': 'The reviews discuss astronomical methods, observations, planetary masses, tables and '
                     'atlases. Their publication dates are distinguished from the years named in the '
                     'reviewed books.',
      'plan_tex': 'Astronomical reviews~I: Rohde through the \\emph{Connoissance des tems} for 1810.'},
 13: {'title': 'Astronomical reviews II: solar diameter, orbits and tables',
      'languages': 'German',
      'scope': 'the reviews from the Lindenau solar-diameter notice of 17 July 1809 through Bode’s yearbooks '
               'for 1814 and 1815, reviewed on 6 February 1813',
      'scope_tex': 'the reviews from the Lindenau solar-diameter notice of 17~July 1809 through '
                   'Bode\\textquotesingle s \\emph{Astronomisches Jahrbuch} for 1814 and 1815 (review of '
                   '6~February 1813), including solar parallax, planetary distances, Bessel\\textquotesingle '
                   's work on the comet of 1807, atlases, tables and ephemerides',
      'description': 'The retained notices consider the reliability of observations and calculations, '
                     'astronomical reference works and methods for determining celestial motions.',
      'plan_tex': 'Astronomical reviews~II: solar diameter, orbital work, atlases, tables and '
                  'Bode\\textquotesingle s yearbooks.'},
 14: {'title': 'Astronomical reviews III: lunar tables, precession and catalogues',
      'languages': 'German',
      'scope': 'the reviews from Burckhardt’s lunar tables on 8 March 1813 through Piazzi’s star catalogue, '
               'ending before Müller’s guide to the eclipse of 1816',
      'scope_tex': 'the reviews beginning with Burckhardt\\textquotesingle s lunar tables (8~March 1813), '
                   'including Mercury tables, precession, the Milan ephemerides, Bode\\textquotesingle s '
                   'yearbooks, mountain attraction and Piazzi\\textquotesingle s star catalogue, and ending '
                   'before M\\"uller\\textquotesingle s guide to the eclipse of 1816',
      'description': 'The selection retains Gauss’s numerical assessments and discussions of observational '
                     'and computational methods, along with the exact bibliographical notices.',
      'plan_tex': 'Astronomical reviews~III: lunar and planetary tables, precession, yearbooks and star '
                  'catalogues.'},
 15: {'title': 'Astronomical reviews IV: eclipse calculations and ephemerides',
      'languages': 'German',
      'scope': 'the reviews from Müller’s guide to the solar eclipse of 1816 through Bode’s yearbook for '
               '1823, reviewed on 8 January 1821',
      'scope_tex': 'the reviews from Johann Wolfgang M\\"uller\\textquotesingle s guide to the solar eclipse '
                   'of 1816 through Bode\\textquotesingle s \\emph{Astronomisches Jahrbuch} for 1823 (review '
                   'of 8~January 1821), including ephemerides, Delambre, Schumacher\\textquotesingle s '
                   'Mannheim latitude, Piazzi\\textquotesingle s lessons and the eclipse calculations of '
                   'Hallaschka and Gerling',
      'description': 'The reviewed books and tables concern eclipse prediction, observations, astronomical '
                     'teaching and the production of ephemerides and yearbooks.',
      'plan_tex': 'Astronomical reviews~IV: eclipse calculations, ephemerides and yearbooks through '
                  'Bode\\textquotesingle s yearbook for 1823.'},
 16: {'title': 'Later astronomical reviews, Schering’s remarks and contents',
      'languages': 'German',
      'scope': 'the reviews from Brambilla’s Milan ephemerides on 21 April 1823 through Beer and Mädler in '
               '1841 and Beima in 1842, Ehrenrettung, Schering’s final remarks, the historical contents and '
               'printer’s imprint',
      'scope_tex': 'the reviews beginning with Brambilla\\textquotesingle s Milan ephemerides (21~April '
                   '1823), including \\emph{Ehrenrettung} (1824), and continuing through Beer and M\\"adler '
                   '(30~August 1841) and Beima (5~December 1842); Schering\\textquotesingle s remarks of '
                   'November 1874; the historical contents and printer\\textquotesingle s imprint; and the '
                   'original edition\\textquotesingle s closing modern notice',
      'description': 'The concluding selection includes reviews of observatory results and lunar maps. '
                     'Historical editorial matter keeps its attribution and original references.',
      'plan_tex': 'Later astronomical reviews, \\emph{Ehrenrettung}, Schering\\textquotesingle s remarks and '
                  'the historical contents.'}}

def prose_tex(s):
    return s.replace('–', '--')


def sequence_text(n, tex=False):
    return (r'This is a new record in the sixteen-part Volume~VI sequence of the \emph{Carl Friedrich Gauss, Collected Works (Werke)} series. The same selected boundary is used in each language.' if tex else
            'This part is prepared as a new record in the sixteen-part Volume VI series.')


def metadata(n):
    p=PARTS[n]
    d=copy.deepcopy(json.loads(BASE.read_text()))
    d['title']=f"Carl Friedrich Gauss, Collected Works (Werke), Volume VI (1874), Part {n} of 16: {p['title']}, original {p['languages']} text with English and modern German translations"
    d['authorshipMode']='mixed'
    d['abstract']=(
        f"Part {n} of 16 of Carl Friedrich Gauss's Collected Works (Werke), Volume VI, Göttingen 1874, edited by Ernst Schering for the Göttingen Society of Sciences. "
        f"It contains {p['scope']}. {p['description']} "
        f"The same selected material appears as the original {p['languages']} text, an English translation and a modern German translation, with separate language openings and clickable navigation. "
        "The principal source is the Göttingen digitization, GDZ PPN236007467. "
        "The original is AI-transcribed by OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max; the translations are AI-translated by OpenAI Codex, GPT-6.1 Sol, reasoning effort max. The recorded second pass and current part preparation are by GPT-6 Astra (OpenAI), ChatGPT Pro mode. The part uses the released corrected editions. "
        "No human review. The historical text is in the public domain; the AI-produced transcription, translations, corrections and typesetting are dedicated under CC0 1.0 wherever rights exist."
    )
    d['comments']=(
        f"Carl Friedrich Gauss, Collected Works (Werke) series, Volume VI (1874), Part {n} of 16: {p['title']}. "
        "PDF language ranges are pending the stable build. "+sequence_text(n)+' '
        "Typeset with pdfLaTeX for Hexagon from the corrected XeLaTeX editions at https://github.com/KokunoYumeto/gauss-collected-works; the selected edition text is preserved at the same selected boundaries in all three languages. "
        "AI-transcribed original and AI-translated English and modern German. No human review. Corrections are welcome."
    )
    d['provenance']=(
        f"The contribution of Part {n} of Volume VI is the AI-produced transcription, translations, corrections and part preparation. The mathematics and historical wording are Gauss's; the editorial matter is Ernst Schering's. The included works are {p['scope']}.\n\n"
        "Who made it. Original-language transcription and editable figures: OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max (October–November 2026). English and modern German translations: OpenAI Codex, GPT-6.1 Sol, reasoning effort max (October–November 2026). The original combined pdfLaTeX form and its navigation: Claude Opus 5.5 (Anthropic), effort max (7 December 2026). Second-pass source checks, corrections and preparation of the present part: GPT-6 Astra (OpenAI), ChatGPT Pro mode. These retain the models and settings credited in the earlier Volume VI form and add the current work.\n\n"
        "Sources and human credits. The principal witness is Werke, Band VI, Göttingen 1874, edited by Ernst Schering, Göttinger Digitalisierungszentrum PPN236007467; the University of California Libraries / Internet Archive copy is the secondary witness, werkecarlf06gausrich. The translation documentation credits H. Maser (1889), Morehead and Hiltebeitel (1902), Paul Taylor with Bernard Leak, Ulrich Görtz and Nikolay Moshchevitin for the stated terminology and usage. The References identifies these human works; the AI-produced translations are not attributed to them. Selected work-specific source notes retain the credited historical translations, journal witnesses and terminology sources with their authors and locators.\n\n"
        "Check state. This part uses Volume VI's released corrected editions and retains their recorded source decisions, qualified readings and editorial matter. The recorded second pass addressed the places marked for review; preparation of this part does not claim a fresh whole-page or word-by-word reading of every historical page. The part's build, text-preservation and actual rendered-page checks are recorded in its delivery files. No human review. The AI-produced transcription and translations have not been read in full by a human.\n\n"
        "Rights. Gauss's text and Schering's editorial matter are in the public domain. The AI-produced transcription, translations, corrections and typesetting are dedicated under CC0 1.0 wherever rights exist. Cited human works retain their own authorship and rights."
    )
    d['provenance']+='\n\n'+sequence_text(n)
    if n==1:
        d['provenance']+=" The historical title pages and inherited translation edition notices describe the whole volume; this part contains only the works named above."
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
    inherited = ("The historical volume title pages and inherited translation edition notices describe the whole volume. They are retained here once as selected front matter; the present part contains only the works named above. The original-language edition's closing modern notice remains with the closing material in Part~16.\n\n" if n == 1 else '')
    return (f'% VI.{n} front chapter. main.tex defines the chapter marker and title navigation.\n' + r'''\selectlanguage{english}
\chapter*{About this part}
\DepositChapterMarker{About this part}{deposit-about}
\markboth{About this part}{About this part}

\section*{This volume and this part}
Carl Friedrich Gauss's \emph{Werke}, Volume~VI, edited by Ernst Schering for the K\"onigliche Gesellschaft der Wissenschaften zu G\"ottingen, was published in 1874. It contains Gauss's astronomical papers, correspondence extracts, observations, numerical tables, instrument reports and reviews, with Schering's historical editorial matter. ''' + f'This is Part~{n} of~16. It contains ' + p['scope_tex'] + '. ' + prose_tex(p['description']) + '\n\n' +
        f"The original {p['languages']} text is followed by the English translation and then the modern German translation. " +
        "Each language keeps a separate opening and page numbering. The numbered Contents gives absolute PDF pages and links to the language openings and included sections. Source-page marks in the editable files retain the connection with the historical printing.\n\n" + inherited +
        f'The sixteen parts of Volume~VI have the following titles. Only the works named under Part~{n} are included here.\n' + r'\begin{enumerate}' + '\n' + '\n'.join(r'\item '+prose_tex(PARTS[k]['title']) for k in range(1,17)) + '\n' + r'\end{enumerate}' + '\n\n' + sequence_text(n,True) + '\n\n' + r'''\section*{Source}
The principal witness is the 1874 volume digitized by the G\"ottinger Digitalisierungszentrum as PPN236007467. The secondary witness is the University of California Libraries copy at the Internet Archive, \texttt{werkecarlf06gausrich}. The final References identifies these witnesses and the exact works included in this part. The running text, mathematical notation and numerical tables remain text.

\section*{Who made it}
The original is \textbf{AI-transcribed}; the English and modern German texts are \textbf{AI-translated}. Corrections, typesetting and this part's preparation are also AI-produced. \textbf{No human review.} The mathematics and historical wording are Gauss's; Schering's editorial contributions retain their authorship.
\begin{itemize}
\item Original-language transcription and editable figures: OpenAI Codex, GPT-6 Astra (6.0), reasoning effort max (October--November 2026).
\item English and modern German translations: OpenAI Codex, GPT-6.1 Sol, reasoning effort max (October--November 2026).
\item The original combined pdfLaTeX form and its navigation: Claude Opus~5.5 (Anthropic), effort max (7~December 2026).
\item Second-pass source checks and corrections, and preparation of the present part: GPT-6 Astra (OpenAI), ChatGPT Pro mode.
\end{itemize}
The first three entries retain the models and settings credited in the earlier Volume~VI form; the last records the current work.

\section*{How the editions were made}
The original-language text was transcribed from the scans in bounded assignments. Historical wording, spelling, numerical irregularities and printed references retain the source's sequence; the historical errata and editorial remarks remain separately attributed. The translations were made from this original-language text. Human translations and writings were used for the stated terminology and usage, not reproduced as the running text or credited with authorship of these AI-produced translations.

This part is generated from the current corrected LaTeX of all three editions, at the same selected boundary in each language. Its pdfLaTeX form changes the technical font setup, joining, page layout and navigation needed for this format. It preserves the selected edition text, including qualified source readings.

\section*{Check state}
This part uses Volume~VI's released corrected editions and retains their recorded source decisions. The recorded second pass addressed the places marked for review; preparation of this part does not claim a new whole-page or word-by-word reading of every historical page. The build, text-preservation and actual rendered-page checks of this part are recorded in its delivery files. The AI-produced transcription and translations have not been read in full by a human. Corrections are welcome.

\section*{Human work used}
The translation documentation retains credits to H.~Maser for corresponding arithmetical passages and German terminology; James Caddall Morehead and Adam Miller Hiltebeitel for English geometrical usage; Paul Taylor with Bernard Leak for related English algebraic usage; and Ulrich G\"ortz and Nikolay Moshchevitin for contemporary German terminology. The final References retains these credits and gives their source locators. Each selected work also retains its source notes, including credited journal witnesses, historical translations and modern terminology sources with their authorship and precise locators. These terminology sources do not supply replacement proofs for the works included here.

\section*{Rights}
Gauss's text and Schering's editorial matter are in the public domain. Where rights exist in the AI-produced transcription, translations, corrections and typesetting, they are dedicated to the public domain under CC0~1.0. Cited human works retain their own authorship and rights.

\section*{The XeLaTeX editions}
The three editions as separate editable XeLaTeX books, with their PDFs, are available at \nolinkurl{https://github.com/KokunoYumeto/gauss-collected-works}. ''' + f'This document is the trilingual pdfLaTeX form of Part~{n} of Volume~VI.\n')


REFERENCE_HEAD = '\\selectlanguage{english}\n\\chapter*{References}\n\\DepositChapterMarker{References}{deposit-references}\n\\markboth{References}{References}\n\\begingroup\n\\raggedright\nThe first entry identifies the historical witness and the selected works. The remaining scholarly entries retain the human-source credits in the volume\'s translation documentation; they were consulted for the stated terminology and usage. The AI-produced translations are not attributed to those translators or authors.\n\n\\begin{enumerate}\n\\item Carl Friedrich Gauss, \\emph{Werke}, Band~VI. Edited by Ernst Schering for the K\\"onigliche Gesellschaft der Wissenschaften zu G\\"ottingen. G\\"ottingen, 1874. This part: '
REFERENCE_WITNESS = '. Principal witness: G\\"ottinger Digitalisierungszentrum, PPN236007467. This historical printing is in the public domain.\\par\n\\nolinkurl{https://gdz.sub.uni-goettingen.de/id/PPN236007467}\\par\nSecondary witness: University of California Libraries / Internet Archive, \\texttt{werkecarlf06gausrich}.\\par\n\\nolinkurl{https://archive.org/details/werkecarlf06gausrich}\n\n'
REFERENCE_TAIL = '\\item Carl Friedrich Gauss, \\emph{Untersuchungen \\"uber h\\"ohere Arithmetik}. German translation and edition by H.~Maser. Berlin: Julius Springer, 1889. Retained source credit for corresponding arithmetical passages and German terminology in the translation documentation. Public-domain digitization: Internet Archive, \\texttt{carlfriedrichga00gausgoog}; also GDZ PPN373456743.\\par\n\\nolinkurl{https://archive.org/details/carlfriedrichga00gausgoog}\\par\n\\nolinkurl{https://gdz.sub.uni-goettingen.de/id/PPN373456743}\n\n\\item Carl Friedrich Gauss, \\emph{General Investigations of Curved Surfaces of 1827 and 1825}. Translated by James Caddall Morehead and Adam Miller Hiltebeitel. Princeton University Library, 1902. The translated memoirs and their notes are credited for related English geometrical terminology and usage. Public-domain TeX edition: Project Gutenberg, eBook~36856.\\par\n\\nolinkurl{https://www.gutenberg.org/ebooks/36856}\n\n\\item Carl Friedrich Gauss, \\emph{Another new proof of the theorem that every integral rational algebraic function of one variable can be resolved into real factors of the first or second degree} (1815). English translation by Paul Taylor, with corrections by Bernard Leak, December 1983; LaTeX version August 2003, underlying source dated 8~June 2007. Credited for related English algebraic terminology. Translator\'s own open edition:\\par\n\\nolinkurl{https://www.paultaylor.eu/misc/gauss.html}\n\n\\item Ulrich G\\"ortz, \\emph{Algebra}, Wintersemester 2021/22, Sections~3.1.1--3.1.3 and the opening of 3.1.4; and \\emph{Lineare Algebra~II}, Sommersemester 2021, Section~18.4, ``Quotienten von Ringen nach Idealen.\'\' Credited for contemporary German arithmetic and algebraic terminology. Author\'s course notes:\\par\n\\nolinkurl{https://math.ug/a-ws2122/sect0006.html}\\par\n\\nolinkurl{https://math.ug/la2-ss21/sec-quotient-ring.html}\n\n\\item Nikolay Moshchevitin, \\emph{Eine Bemerkung \\"uber positiv definite quadratische Formen und rationale Punkte}, arXiv:1510.06214v3, 9~January 2016. Credited for related contemporary German terminology for quadratic forms. Author-deposited version:\\par\n\\nolinkurl{https://arxiv.org/abs/1510.06214v3}\n\n\\item \\emph{Carl Friedrich Gauss, Collected Works (Werke)}, the AI-transcribed original-language editions and the AI-translated English and modern German editions. Volume~VI, corrected editable LaTeX and associated source and review documentation.\\par\n\\nolinkurl{https://github.com/KokunoYumeto/gauss-collected-works}\n\n\\item Creative Commons, \\emph{CC0~1.0 Universal}, public-domain dedication for the AI-produced transcription, translations, corrections and typesetting wherever rights exist.\\par\n\\nolinkurl{https://creativecommons.org/publicdomain/zero/1.0/}\n\\end{enumerate}\n\\endgroup\n'

REFERENCE_PALLAS = r"""\item Carl Friedrich Gauss, \emph{Abhandlungen zur Methode der kleinsten Quadrate}. Translated and edited by Anton B\"orsch and Paul Simon, with a foreword by Helmert. Berlin: P.~Stankiewicz' Buchdruckerei, 1887, pp.~118--128, the partial German translation of the Pallas memoir, Articles~10--15. Credited in the inherited Pallas source note. Public-domain digitization:\par
\nolinkurl{https://gdz.sub.uni-goettingen.de/id/PPN615897215}

\item Carl Friedrich Gauss, excerpt from the Pallas memoir, English translation by Hale F.~Trotter through Joseph Bertrand's French version. Princeton Technical Report No.~5, 1957. The inherited source note records the intermediate French version and the limits of the excerpt. University-hosted edition:\par
\nolinkurl{https://www.york.ac.uk/depts/maths/histstat/gausspallas.htm}

\item Ernst Friedrich Maria Jochim, \emph{Satellitenbewegung}, Volume~III, \emph{Nat\"urliche und gesteuerte Bewegung}, DLR-FB-2014-36, 2014, version of 9~February 2022, pp.~60 and 63 and the orbit-determination discussion on pp.~342 and 363--364. Credited for modern German astronomical terminology in the inherited notes. Institutional repository:\par
\nolinkurl{https://elib.dlr.de/94028/}

"""

def references(n):
    selected=PARTS[n]['scope_tex']+(r', with the inherited volume title pages and translation edition notices' if n==1 else '')
    return f'% Final references for VI.{n}.\n'+REFERENCE_HEAD+selected+REFERENCE_WITNESS+(REFERENCE_PALLAS if n==1 else '')+REFERENCE_TAIL


def draft(n, root=ROOT):
    d=metadata(n)
    dest=root/f'VI.{n}'
    (dest/'upload').mkdir(parents=True,exist_ok=True)
    (dest/'HEXAGON_METADATA.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    (dest/'upload/gauss_werke_06_about.tex').write_text(about(n))
    (dest/'upload/gauss_werke_06_references.tex').write_text(references(n))
    print(f"VI.{n}: draft; title {len(d['title'])}; abstract {len(d['abstract'])}; comments {len(d['comments'])}")


def finalize(n):
    import fitz
    dest=ROOT/f'VI.{n}'
    p=dest/'HEXAGON_METADATA.json'
    d=json.loads(p.read_text())
    pdf=fitz.open(dest/f'VI.{n}.pdf')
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
    print(f'VI.{n}: finalized {o}–{e-1}, {e}–{g-1}, {g}–{r-1}; {len(pdf)} pages; comments {len(d["comments"])}')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--part',type=int,choices=range(1,17),action='append')
    ap.add_argument('--finalize',action='store_true')
    ap.add_argument('--draft-root',type=Path,default=ROOT)
    args=ap.parse_args()
    for n in args.part or range(1,17):
        if args.finalize: finalize(n)
        else: draft(n,args.draft_root)
