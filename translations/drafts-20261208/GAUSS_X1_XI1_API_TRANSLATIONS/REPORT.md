# Gauss, *Werke* X.1 and XI.1: English and present-day German over the OpenAI Batch API (8 December 2026)

Fork 2 (session dd887cb0, Claude Opus 5.5 at effort max), at the user's word of 8 Dec ~15:1x UTC: a new OpenAI key whose credit (about
$58) expired within hours, "Use it all to translate what isn't translated yet for Gauss", with the instructions of our earlier Gauss
translations, a glossary, a style guide and example passages; then, relayed by main, "With that 6.2 Sol"; then "Send everything. The
credit will run out when it runs out."

## What was translated

The transcribed part files of Volumes X.1 (284) and XI.1 (176) of the gauss-collected-works repository (main 83fd3592,
`original-language/volume-X1|XI1/source-20261114/parts`), 31,559 lines, packed into 289 requests a language (up to 11,000 characters
each). Every request: numbered LaTeX lines in, the same numbered lines translated out, plus a notes section.

| | English | present-day German |
|---|---:|---:|
| part files with a translation (of 460) | 418 | 416 |
| part files still to translate | 42 (`MISSING_en.txt`) | 44 (`MISSING_de.txt`) |

## Models

- **GPT-6.2 Sol at reasoning effort max (OpenAI, Batch API):** every chunk but the 29 below.
- **GPT-6.1 Sol at reasoning effort max (OpenAI, Batch API):** 29 English chunks. A first submission on 6.1 Sol (15:22 UTC) was cancelled at
  15:25 UTC when main relayed the user's choice of 6.2 Sol. These 29 requests finished before the cancellation took effect. The user:
  "6.1 is fine"; relayed by main, "6.1 is also competent". Their answers stand where they pass the checks, and all 29 do.
- `USED.tsv` names the model used for each chunk; `CHECK.tsv` lists every answer with its checks.

The instructions of every request (`INSTRUCTIONS_en.txt`, `INSTRUCTIONS_de.txt`) are:
- the rules of our translations of Volumes I-IX (`gauss_pro_prompts_20261207/terms/TRANSLATION_RULES.md`), set out for one request;
- a style guide: English in American spelling, close to the wording; German in present-day spelling and forms, line for line;
- a glossary of Latin, German, and physics and astronomy terms, in the forms of our published volumes;
- three passages of our published Volume VIII with our English or German: Fricke's remarks, a German fragment of Gauss with formulas,
  and a Latin preface.

## Checks

`gauss_batch.py check` tests every answer:
- its numbering: one line for each source line;
- per line: the LaTeX commands, the `$` signs and the braces;
- source language left in place;
- placeholders.

A source line without words to translate (a formula, a row of dots, a layout command) is taken from the source itself, so that nothing
in it can drift.

Results:
- **Flagged for source language:** the flagged answers are mostly quoted German book titles, which stay in German by the rules.
- **Hard flags (before the wordless-line rule):** 6 English and 8 German chunks, mostly a dropped `{.}` in a row of dots, which the
  wordless-line rule now takes from the source.

## What failed, and why

- **Withheld by GPT-6.2 Sol: Encke's letters to Gauss of 1842 on the statistical treatment of artillery test results (XI.1, letters D3 and
  D4; chunks XI1_073 and XI1_074).** In both languages the model replaced words by "[withheld]" or "[ausgelassen]" and deleted the numbers
  of the firing tables. It also wrote "[Weitere praktische Vorschläge zur Artillerieerprobung nicht wiedergegeben.]". These answers are not
  used; the two chunks are in the missing lists. No other answer omits anything that the source does not omit (every "omitted" or
  "weggelassen" was checked against its source line).
- **Refused as an invalid prompt by OpenAI's filter (5 requests):**
  - English: X1_158 (reihen_VI_1_3), XI1_015 (chronology_II), X1_104 (later answered in another batch);
  - German: XI1_044 (elliptische_II_2), X1_115 (lemniscatic_II).
- **Not reached: 36 requests,** stopped by "credit_balance_exhausted" at about 16:05 UTC, when the credit ran out.

## Tokens

- GPT-6.2 Sol, 569 answers: 4,338,668 input and 13,519,272 output tokens, of which 11,336,168 were reasoning.
- GPT-6.1 Sol, 29 answers: 215,218 input (98,969 cached) and 713,821 output tokens, of which 613,848 were reasoning.
- The credit was used up; the exact charge is on the OpenAI dashboard.
- Duplicates:
  - 44 English requests were paid twice: two 6.2 batches I cancelled at 15:43 UTC (to leave out the 6.1 chunks) finished 44 requests
    before the cancellation took effect, and their resubmission ran them again.
  - Cancelling an OpenAI batch does not stop the requests already dispatched.

## Batches

The batch ids are in `runs/state.json`. Raw answers are in `runs/raw/`, `out/` (6.2) and `out_gpt61/` (6.1).

## How these translations are to be used

They are draft translations in the edition's form: one translated line for each source line, the LaTeX unchanged, under the source file's
name. Before they count as checked, each needs the line-by-line comparison with its source that our edition requires. The missing part
files need translating:
- Encke's letters D3 and D4;
- the five refused chunks;
- the chunks the credit did not reach.
