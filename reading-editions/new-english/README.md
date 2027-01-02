# The new English of volumes IV and X to XII

On 24 December 2026 the English of six of the fourteen books was made anew from the original: volumes IV, X.1, X.2, XI.1, XI.2 and XII, 603,205 words of German, Latin and French in 9,852 paragraphs. This page says how it was done, so that others can do the same for another book or another language.

**Why.** Many people speak in these volumes: Gauss in a memoir, Gauss jotting something down for himself, letters to Olbers, Bessel and Schumacher, petitions to a ministry, the dry remark of an editor, long essays about Gauss's work. The first English often kept the sentences of the German and the Latin, and it made everybody sound alike. The new one is meant to be understood at the first reading and to let you hear who is speaking. [Eight passages](passages.md) show the original, the first English and the new one.

## The steps

1. **The original.** The LaTeX of the original text stayed the basis. A program set aside the displayed formulas, tables, drawings and headings and gave every paragraph a number.
2. **The translation.** GPT-6.2 Sol (OpenAI) at reasoning effort max translated the running text and the notes, in 84 requests of about 7,000 words each, over the Batch API. It read every formula in its place and returned only the words. This cost about 26 dollars. [instructions.txt](instructions.txt) has the whole of what it was asked. The main points: every sentence in full and nothing added; imagine the author speaking today; the English as formal as the author meant to sound, no more and no less; the author's images stay; a catchword stays a catchword; technical words follow the glossary.
3. **The glossary.** [glossary.tsv](glossary.tsv) has the words that had to be the same everywhere. The glossary at the end of each volume names the works that the terms come from.
4. **Back into the book.** A program put the formulas back and compared the formulas inside the sentences, the notes and the page marks with the original.
5. **The reading.** Forty readers, Claude Opus 5.6 (Anthropic) at effort high, read all of it beside the original, sentence by sentence, for changed meanings, wrong terms and sentences that one has to read twice. [readers.md](readers.md) is their brief.
6. **The corrections.** Claude Opus 5.6 at effort max prepared the volumes, decided on every remark of the readers, looked the doubtful places up in the scan and corrected about a thousand passages.

What stays from the first translation: headings, contents, title pages, tables, and the words inside displayed formulas. The opening pages of each volume say who made it.

## How much such a reading finds

Before the reading, a program had put 280 changes of meaning into the readers' copies: "always" had become "often", a "not" was gone, "before" had become "after". The readers knew that there were some, but not where. They found 262 of them. Half of the 18 that were missed were an "only" that had been left out. [planted.tsv](planted.tsv) lists all 280.

| Volume | Words | Changes planted | Found |
|---|---:|---:|---:|
| IV | 89,860 | 42 | 35 |
| X.1 | 92,347 | 49 | 47 |
| X.2 | 92,749 | 42 | 41 |
| XI.1 | 92,930 | 49 | 44 |
| XI.2 | 130,864 | 56 | 53 |
| XII | 104,455 | 42 | 42 |

So a mistake can still be there. If you find one, please open an [issue](https://github.com/KokunoYumeto/gauss-collected-works/issues), with the volume and the page.

## The original texts and the scans

On the same day the original texts of all fourteen books were compared with the scans of the print. A program for the recognition of printed text (Tesseract) read every page, and its words were compared with ours, 1.96 million in all. Where the two differed by more than the letters that such programs commonly confuse, Claude Opus 5.6 looked at the scan. In this way 973 words and signs were corrected, mostly older spellings, endings and misprints that the transcription had smoothed over (*einmal* for *einmahl*, *gegebenen* for *gegebnen*).

The translator and the readers had also marked places in formulas, numbers and words that looked wrong to them. In the six volumes above, 1,717 such places were looked up in the scan: 239 were mistakes of the transcription and are corrected; the others stand in the print as we have them. Formulas that nobody marked were not compared again; the numbers in the tables were, see below.

| Volume | Words compared | Words corrected | Marked places looked up | Of these corrected |
|---|---:|---:|---:|---:|
| I | 122,084 | 60 | | |
| II | 127,650 | 68 | | |
| III | 82,966 | 75 | | |
| IV | 145,633 | 160 | 305 | 103 |
| V | 165,454 | 81 | | |
| VI | 281,826 | 130 | | |
| VII | 171,387 | 10 | | |
| VIII | 75,970 | 28 | | |
| IX | 110,416 | 27 | | |
| X.1 | 129,144 | 81 | 470 | 36 |
| X.2 | 109,936 | 79 | 238 | 40 |
| XI.1 | 147,724 | 133 | 249 | 30 |
| XI.2 | 146,598 | 28 | 247 | 19 |
| XII | 142,802 | 13 | 208 | 11 |

Misprints of the edition stay in the original as they are printed. The English has what is meant where a word is misprinted and in a few plain cases of dates and numbers; its formulas, and most of its dates and numbers, are those of the print. Worn commas, specks of dust and lost dots over letters are not copied.

## The numbers in the tables

A program written for this work, two small neural networks trained on the figures of these very volumes, read about 178,600 numbers of the tables in the scans, and its reading was compared with our texts number by number. About 95 percent agreed. Wherever the program clearly read another number, Claude Opus 5.6 at effort max looked at the scan. Columns that run smoothly, add up or are the differences of others were also tested by calculation: that is how three broken zeros in volume VII came out that look like a 6. In volume IV the directions on pp. 451 to 480 were computed again from the coordinates on pp. 415 to 445, and every number that the program had not confirmed was looked at. In the other volumes about 7,500 numbers were neither confirmed by the program nor all looked at.

**Correction of 27 December 2026.** This page used to say that all tables had been compared. That was wrong: the program had left out the widest ones, 77,102 figures on 37 pages of the scans. They are tested now, most of them by calculation: in volume II the classes and genera of the quadratic forms (pp. 449 to 476) and the factors of the numbers *aa* + 1 to *aa* + 81 (pp. 479 to 496); in VI the tables for the noon (pp. 169 to 171) and for Ceres (p. 237); in VII the table for Pallas on p. 577; in XI.1 the star tables on pp. 469, 471 and 479; in XII the four plates of numbers in the atlas of terrestrial magnetism, 10,656 values that follow from Gauss's 24 coefficients (volume V, p. 150). The wide tables of IV, between pp. 449 and 464, were compared with the scan. [The account of the check](../table-audit/) has the programs and every single correction.

Altogether 134 misread numbers were corrected, most of them in volume IV, and 95 lost decimal points set; in XI.1 also 31 commas that stand for points. The original keeps the wrong numbers of the print. Those of volumes IV and X.1 to XII are in the lists described below. The other volumes have no list; in II, V, VI, VII and IX the German and the English have the right figures in brackets at 42 places where the misprint is beyond doubt, for example 1.[3]2840. The tables of volume II have so many errors that they got a file of their own: [table-errors.tsv](../volume-II/table-errors.tsv), 392 entries with the right values. Likewise [atlas-deviations.tsv](../volume-XII/atlas-deviations.tsv) has the 515 values of the atlas that differ from the calculation.

| Volume | Numbers compared by the program | Figures left out at first, tested on 27 December | Misread numbers corrected | Lost points set | Misprints with the right figures in brackets |
|---|---:|---:|---:|---:|---:|
| I | 1,589 |  |  |  |  |
| II | 30,241 | 13,222 | 11 |  | 1 |
| III | 3,200 |  | 3 | 2 |  |
| IV | 26,156 | 5,210 | 103 | 15 |  |
| V | 10,143 |  | 3 | 23 | 15 |
| VI | 25,534 | 6,012 |  | 18 | 8 |
| VII | 37,557 | 1,848 | 7 | 3 | 17 |
| VIII | 914 |  |  |  |  |
| IX | 20,322 |  | 5 | 1 | 1 |
| X.1 | 2,073 |  |  |  |  |
| X.2 | 704 |  |  |  |  |
| XI.1 | 15,564 | 3,679 | 2 | 33 |  |
| XI.2 | 865 |  |  |  |  |
| XII | 3,783 | 47,131 |  |  |  |

## The formulas

On 28 and 29 December 2026 the signs of the fourteen volumes, the formulas included, were compared with the scans by a small neural network. It learns the type of the volumes from their own pages: our page, on which every letter is known, and the scan are taken apart by the same rules into signs in reading order; the two rows are laid beside each other, and the pairs that fit teach the network what the printed letters look like. Nobody has to mark examples, and it runs on one desktop computer in about five minutes a volume. It confirmed 95.7 percent of 12.6 million signs. Pages 271 to 299 of I and the maps and number tables of the atlas in XII were left out.

The places where it clearly read another sign were looked at by Claude Opus 5.6 at effort max. In II, VIII and X.1 Claude Sonnet 5.6 at effort low judged them, on pictures that show the place in the print and on our page; of 72 errors planted among them it found 63, and it called one of 72 right places wrong. What it called wrong was looked at a second time. Places that the network could not decide are checked only in part. Volume II is compared with the printing of 1876, which our text follows; its number tables were tested by calculation.

The words of all originals were then compared once more with a text recognition of the scans. Where the two differed by a letter or two, Claude Sonnet 5.6 typed the printed word from a picture without knowing our text, 1,184 words in all. Most of the 64 words corrected are Latin, where the transcription had changed a tense: *habebitur* for the printed *habetur*, *transit* for *transibit*.

917 misreadings were corrected. Most are letters in formulas: a Latin a for a printed α, a small θ for the capital Θ, an x for κ (volume III). Among the numbers are 15 small fractions in the letters of volume VI. Many tables were also calculated anew, among them the decimal fractions of volume II (56,277 figures), the tables for widows' pensions and for geodesy in IV and the perturbations of Pallas in VII.

| Volume | Signs confirmed, percent | Letters and signs in formulas | Commas taken for full stops | Names of places | Other numbers and signs | Words, 29 December |
|---|---:|---:|---:|---:|---:|---:|
| I | 96.3 | 8 | 57 |  | 3 | 13 |
| II | 92.3 | 7 | 6 |  | 3 | 10 |
| III | 95.2 | 129 | 22 |  | 9 | 10 |
| IV | 93.5 | 22 | 1 | 63 | 2 | 8 |
| V | 97.2 | 8 | 5 |  | 2 | 1 |
| VI | 96.9 | 4 |  |  | 18 | 3 |
| VII | 94.6 | 188 |  |  | 7 | 1 |
| VIII | 94.8 | 29 |  |  | 2 | 4 |
| IX | 96.2 | 76 |  |  | 9 | 2 |
| X.1 | 95.0 | 2 |  |  | 1 | 11 |
| X.2 | 97.1 | 17 |  |  | 2 |  |
| XI.1 | 95.5 |  |  |  | 2 | 1 |
| XI.2 | 96.6 | 147 |  |  | 1 |  |
| XII | 96.2 |  |  |  | 1 |  |

In the volumes that have no list of misprints, the English and the German give the right sign in brackets where a misprint of a formula or a word is beyond doubt: in III 29 times, 21 of them after the list that Heinrich Simon published in 1887 (*Zeitschrift für Mathematik und Physik* 32, Historisch-literarische Abtheilung, pp. 99–101); in V four times (pp. 605 and 639), in VI four times (pp. 23, 79, 85 and 163), in VIII twice (the essay of 1825 on curved surfaces, Art. 8 and 11) and in IX once (p. 173).

## The misprints of the print

Of the marked places in the six volumes, 1,474 really stand in the print so. Whether something is wrong there, and what is meant, was worked out a second time by ten helpers (Claude Opus 5.6 at effort high): numbers were computed again, formulas derived from the lines around them or tested with numbers, words judged from the sentence. [misprints.md](misprints.md) is their brief. We had mixed 88 invented places into their lists to see whether every line is really worked through; none of these inventions was accepted.

833 of the places are misprints or slips. In 535 the print is right or the matter misleads nobody, 83 need more than a changed sign, and 23 stayed open. Places that belong together were joined, so each volume now ends with a list: the page, what is printed, what is meant and, where it is not plain, the reason. An M in the margin leads to it. The same lists are tables beside the sources, tab-separated: `misprints.tsv`, and `remarks.tsv` for statements that need a condition or a further step. The checks of the numbers added 61 entries afterwards: 20 in IV, 11 in XI.1 and 30 in XII. The comparison sign by sign added 9 more, and the search for earlier translations one in X.2.

| Volume | Misprints and slips | Remarks |
|---|---:|---:|
| IV | 120 | 8 |
| X.1 | 201 | 25 |
| X.2 | 102 | 19 |
| XI.1 | 103 | 11 |
| XI.2 | 129 | 14 |
| XII | 130 | 5 |

Among them are a few with consequences: the table of forces on p. 188 of XI.1, which rests on a slip in an integral (p. 185); the example of an achromatic double lens in XI.1, pp. 137–138; four values of the Swiss triangle in IV, p. 284, that have changed places; and in X.1 two corrections by the editor where Gauss's own figures are right (pp. 262 and 502). No person has checked these lists. If an entry is wrong, please open an [issue](https://github.com/KokunoYumeto/gauss-collected-works/issues).

## Rights

Our part of all this is dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
