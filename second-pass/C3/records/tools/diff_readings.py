"""Compare two readings of the same page (or part) token by token and list every difference.

   python diff_readings.py A.tex B.tex [OUT.tsv] [--spacing]

Both readings are LaTeX. Comments are dropped, runs of white space count as one space, a blank line (paragraph break) is a token,
inline math written as \\( \\) or as $ $ counts the same, and display math written as \\[ \\] or as $$ $$ counts the same. Every other
character matters: each digit is its own token, each letter of a word is compared, and every control sequence, brace, bracket,
prime, comma and point is a token. Spacing commands (\\, \\; \\: \\! ~ and "\\ ") are left out of the comparison unless --spacing is
given.

Output (OUT.tsv, or the screen): one row for each difference: number, kind (changed, only in A, only in B), what A has, what B has,
the text around it in A, and the line of A and of B where it is. Decide each row on a close-up of the scan (TRANSCRIPTION_RULES.md,
rule 11). Written for the Gauss finishing task by Claude Opus 5.5 (Anthropic) at effort max, 7 Dec 2026."""
import difflib
import re
import sys

SPACING = {r"\,", r"\;", r"\:", r"\!", "~", "\\ ", r"\quad", r"\qquad", r"\enspace", r"\thinspace", r"\allowbreak"}
TOK = re.compile(r"\\[A-Za-z@]+\*?|\\.|\n\s*\n|\s+|[0-9]|[A-Za-zÀ-ÖØ-öø-ÿĀ-ſ]+|.", re.S)


def normalize(t):
    t = re.sub(r"(?<!\\)%[^\n]*", "", t)
    t = t.replace("\r\n", "\n")
    t = re.sub(r"\\\[", "$$", t)
    t = re.sub(r"\\\]", "$$", t)
    t = re.sub(r"\\\(", "$", t)
    t = re.sub(r"\\\)", "$", t)
    return t


def tokens(t, spacing):
    out = []   # (token, line)
    line = 1
    for m in TOK.finditer(t):
        s = m.group(0)
        n = s.count("\n")
        if re.fullmatch(r"\n\s*\n", s):
            out.append(("<par>", line))
        elif s.isspace():
            if out and out[-1][0] != " ":
                out.append((" ", line))
        elif not spacing and s in SPACING:
            pass
        elif re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿĀ-ſ]+", s):
            # letters of a word compared one by one, the word kept together for display
            for ch in s:
                out.append((ch, line))
            out.append(("\x00", line))   # word end marker
        else:
            out.append((s, line))
        line += n
    # a word end marker before a space or punctuation carries no information of its own
    return [(t, l) for i, (t, l) in enumerate(out) if t != "\x00" or (i + 1 < len(out) and out[i + 1][0] not in (" ", "<par>"))]


def show(toks):
    return "".join(t for t, _ in toks).replace("\x00", "").replace("<par>", "¶")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    spacing = "--spacing" in sys.argv
    a_path, b_path = args[0], args[1]
    out = args[2] if len(args) > 2 else None
    a = tokens(normalize(open(a_path, encoding="utf-8").read()), spacing)
    b = tokens(normalize(open(b_path, encoding="utf-8").read()), spacing)
    sm = difflib.SequenceMatcher(None, [t for t, _ in a], [t for t, _ in b], autojunk=False)
    rows = ["n\tkind\tA has\tB has\tin A, around it\tline in A\tline in B"]
    k = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        ta, tb = show(a[i1:i2]), show(b[j1:j2])
        if ta.strip() == tb.strip():
            continue
        k += 1
        kind = {"replace": "changed", "delete": "only in A", "insert": "only in B"}[op]
        ctx = show(a[max(0, i1 - 12):i1]) + "[" + ta + "]" + show(a[i2:i2 + 12])
        la = a[i1][1] if i1 < len(a) else (a[-1][1] if a else 0)
        lb = b[j1][1] if j1 < len(b) else (b[-1][1] if b else 0)
        rows.append("\t".join([str(k), kind, ta.replace("\t", " "), tb.replace("\t", " "), ctx.replace("\t", " ").replace("\n", " "),
                               str(la), str(lb)]))
    text = "\n".join(rows) + "\n"
    if out:
        open(out, "w", encoding="utf-8").write(text)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(text)
    print("%d differences (%d tokens in A, %d in B)" % (k, len(a), len(b)), file=sys.stderr)


if __name__ == "__main__":
    main()
