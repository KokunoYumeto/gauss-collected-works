# Slips in the printed book: a second check

The brief of the helpers (Claude Opus 5.6 at effort high), without the lines about files and folders.

We publish the misprints and slips of Gauss's *Werke* (Göttingen, 1863 to 1933) as a table beside our edition, for people who use the print. The translator and the readers of our new English marked the places, and a helper has looked at the scan: the book really has what stands under "AS PRINTED". What nobody has checked yet is the other half: is it a slip, and is the reading under "MEANT" the right one? That is your work.

The helpers had a list, one place in a line (number, scan leaf and page of the print, what is printed, what the reader thought was meant, the reason), and the original text in LaTeX, the whole volume, to read each place with the text around it. Two lines can be about the same place, because the translator and a reader both marked it; such lines are put together.

## For every line

Work it out. A number is computed again (use Python); a formula is derived from the lines around it or tested with numbers; a word is judged from the sentence. The reasons in the list were written quickly, and some are wrong. Some lines we made up, to see whether every place is really worked through. So do not take over a claim because it sounds right, and do not reject one because it is dull.

Give one of these verdicts:

- `slip`: the print has a misprint, a slip of the pen or a slip in a calculation, and you are sure of it and of the right reading.
- `remark`: a statement or a step that does not hold as it stands, or needs a condition, where changing a sign or a word is not enough. Only where it matters to a reader who relies on it; then give the complete reason, so that a mathematician can check it from your sentence alone.
- `no`: the print is right, or the point is taste, an old spelling or usage, a missing plus sign before "etc.", a missing comma, or another accident of the type that misleads nobody.
- `open`: it cannot be decided; say in a few words why.

An opinion of Gauss or of an editor is no slip, nor is a looser way of speaking that was usual then (a mean error without its absolute value, "smaller" where equality can occur, a square root without a word on its sign).

## What you write

One file, tab-separated, UTF-8, no header, one row for each line of the list or for several lines put together:

number(s), such as `17` or `17,18` | verdict | printed | read | note

- `printed` and `read`: only for `slip`: as short as possible, but enough to find the place on the page and to see the difference; formulas in LaTeX between dollar signs, in plain standard LaTeX (`\sqrt`, `\frac`, `\cdot`; not the macros of our files), decimal commas as `{,}`; words as they are printed.
- `note`: for `slip` how one sees it, in a few words, or empty if it is plain ("as in art. 9"; "$4{,}5/1{,}04=4{,}3269$"; "the angles of the triangle then add up to $180^\circ$"). For `remark` the whole reason in one to three sentences. For `no` and `open` a few words.
- English, plain and short. Say what is meant, without judging the author.

