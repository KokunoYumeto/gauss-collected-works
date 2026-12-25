# -*- coding: utf-8 -*-
"""signs.py : last touches of the finished English, used by finalize.py and birck_en.py.
signs(t): the sign that ends a displayed sentence stands behind the formula and not in an empty last column (flalign, array, aligned); one sign, not two.
dash(t): ranges of numbers with the short dash. Claude Opus 5.6 at effort max, 24 Dec 2026"""
import re
END = re.compile(r'([.,;:]?)((?:\s*&)+)\s*([.,;:])(\s*\\end\{(flalign\*?|align\*?|alignat\*?|aligned|array)\})')
def signs(t):
    out = []; i = 0; n = 0; log = []
    for m in END.finditer(t):
        b = t[max(0, m.start() - 60):m.start()]; own, amp, s, end = m[1], m[2], m[3], m[4]
        if m[5] == 'array' and re.search(r'(?:&|\\\\)\s*$', b): new = own + amp + end                              # an empty cell before: nothing to end
        elif re.search(r'etc\.?,?\}?$', b + own): 
            x = t[i:m.start()] + own; x = re.sub(r'etc\.?,?(\}?)$', lambda q: 'etc.' + ('' if s == '.' else s) + q[1], x); out.append(x); new = amp + end; out.append(new); i = m.end(); n += 1; continue
        elif re.search(r'\\end\{array\}$|\\multicolumn\{\d\}\{[^{}]*\}\{\}$|\}\}$', b) and m[5] == 'array': new = own + amp + end
        else: new = s + amp + end
        out += [t[i:m.start()], new]; i = m.end(); n += 1; log.append((b[-30:], own, s))
    return ''.join(out) + t[i:], n, log
RANGE = re.compile(r'(?<=[\d\])])(?:---|—)(?=\d|\[\d|\(\d|\\\(\d|\\phantom\{[01]\}\d)|(?<=\b[IVX])(?:---|—)(?=[IVXL]+\b)|(?<=[IVX][IVX])(?:---|—)(?=[IVXL]+\b)|(?<=\d\\\))(?:---|—)(?=\\\(\d)|(?<=[\d\'0]\\\))(?:---|—)(?=\\\(\d)|(?<=\\phantom\{0\})(?:---|—)(?=\\\(\d)|(?<=superscript\{h\})(?:---|—)(?=\d)')   # no spaces: '49, 1 — 25, 25' is no range
def dash(t):
    k = [0]; ex = []
    def f(m):
        k[0] += 1; ex.append(t[max(0, m.start() - 14):m.end() + 12].replace('\n', ' ')); return '–'
    return RANGE.sub(f, t), k[0], ex
MK = r'(?:\\(?:SourceLeaf|HistoricalHead|HistoricalFoot|Xleaf|ArithmeticHead)(?:\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\})+|\\setcounter\{footnote\}\{0\}|\\GaussNewcommand\{[^{}]*\}\{(?:[^{}]|\{[^{}]*\})*\}|\\begingroup(?![A-Za-z])|\\endgroup\{\}|\\leavevmode(?![A-Za-z])|\\nobreak\{\}|\\relax(?![A-Za-z])|\\noindent(?![A-Za-z]))'
WS = r'(?:[ \t]|\n(?![ \t]*\n))'
TWO = re.compile(r'(?<=[^\s%&])' + WS + r'+(' + MK + '(?:' + WS + '*' + MK + ')*)' + WS + r'*(?=\S)')
def onespace(t):
    """the mark of a new page inside a sentence: one space between the two words, not one before the mark and one behind it.
       Nothing is joined to a line with a comment (it would disappear in it)."""
    k = [0]
    def f(m):
        q = m[0]; a = t.rfind('\n', 0, m.start()) + 1; b = t[a:m.start()]
        text = re.match(r'[\w(\[$\u201c\u2018`\u2014]|\\(?:textsc|textit|emph|textbf|\()', t[m.end():m.end() + 12]); mark = re.search(r'\\(?:SourceLeaf|HistoricalHead|HistoricalFoot|Xleaf|ArithmeticHead)', q)
        if '%' in q: return q
        if mark and re.match(r'[),;:!?\]\u201d\u2019](?!\\?\s*\.)|\.(?![\s\\.]*\.)', t[m.end():m.end() + 6]) and re.search(r'\w$', b) and not re.search(r'(?<!\\)%', b) and re.search(r'\}\s*$', q):   # the mark before a bracket or a comma: no space at all
            k[0] += 1; return re.sub(r'(?<=\})\s+(?=\\)', '', q.strip())
        if re.search(r'(?<!\\)%', b):                                      # the line before ends in a comment: only the second space goes
            if text and mark and re.search(r'[\w.,;:)][ \t]+$', re.split(r'(?<!\\)%', b)[0]) and re.search(r'\}\s+$', q): k[0] += 1; return q.rstrip()
            return q
        if re.search(r'\\(?:leavevmode|noindent)$', b) and mark and text and re.search(r'\}\s+$', q): k[0] += 1; return q.rstrip()          # the first word of a paragraph
        if re.search(r'\\[A-Za-z@]+\*?$', b) or not re.search(r'\\(?:SourceLeaf|HistoricalHead|HistoricalFoot|Xleaf|ArithmeticHead)', q) or not re.search(r'(?:\}|\{\})[ \t]*\n?[ \t]*(?:\\noindent[ \t]*)?$', q) or not re.search(r'\s$', q): return q
        if not re.search(r'(?:[\w.,;:!?)\]\u2019\u201d$\'\u2014-]\}*|\\[A-Za-z]+\{\})$', b) or not re.match(r'[\w(\[$\u201c\u2018`\u2014]|\\(?:textsc|textit|emph|textbf|\()', t[m.end():m.end() + 12]): return q      # text on both sides
        if re.search(r'\\(?:par|clearpage|medskip|bigskip|smallskip|ClosingRule|begin|end)\b[^\n]*$', b[-60:]) and not re.search(r'\w[.,;:]?$', b): return q
        x = re.sub(r'(?<=\})\s+(?=\\)', '', m[1]); x = re.sub(r'(\\(?:relax|noindent))\s+', r'\1 ', x); k[0] += 1
        return ' ' + x + (' ' if re.search(r'\\(?:relax|noindent)$', x) else '')
    t = TWO.sub(f, t); i = 0                                                 # a figure that hangs on a line of the paragraph (\\vadjust): the end of its line in the source is no second space
    while True:
        i = t.find('\n\\vadjust{', i)
        if i < 0: break
        j = t.index('{', i); d = 0
        for e in range(j, len(t)):
            if t[e] == '{' and t[e - 1] != '\\': d += 1
            elif t[e] == '}' and t[e - 1] != '\\':
                d -= 1
                if not d: break
        if t[e + 1] == '\n' and t[e + 2].isalpha() and t[i - 1] not in '\n%': t = t[:e + 1] + '%' + t[e + 1:]; k[0] += 1
        i = e
    t, n = re.subn(r'(\\footnotemark(?:\[\d+\])?\\endgroup)(?:\{\})?[ \t]+(?=[,;:](?:\s|$))', r'\1{}', t); k[0] += n                     # no space between the figure of a note and a comma
    return t, k[0]
def inside(t):
    """the sign that ends a group of equations stands in its last line and not at half height beside the group (one pass over the ends of the groups)"""
    k = 0; out = []; i = 0
    for m in re.compile(r'(\\end\{(?:aligned|array)\}(?:\\right\.)?)(\s*(?:\\hspace\{[^{}]*\}\s*)?)([.,;])(?=\s*(?:&|\\\]|\\end\{(?:flalign|equation|align|gather)|\$))').finditer(t):
        e = m.start(); b = max(i, e - 400); row = t[b:e]; s = m[3]
        q = re.search(r'([.,;]?)(\}?)(\s*(?:&\s*)*)$', row); a, own, br, tail = row[:q.start()], q[1], q[2], q[3]
        if re.search(r'etc$', a) and own == '.': new = row if s == '.' else a + own + s + br + tail                       # "etc." keeps its point
        elif br and own: new = row if own in (s, '.') else a + s + br + tail
        else: new = a + br + s + tail
        out += [t[i:b], new, m[1], m[2].rstrip()]; i = m.end(); k += 1
    return ''.join(out) + t[i:], k
DB = re.compile(r'(?<!\\)\\\[|\\begin\{((?:flalign|align|equation|gather|multline)\*?)\}')
TAIL = re.compile(r'(?:\s|&|\\hspace\*?\{[^{}]*\}|\\q?quad(?![A-Za-z])|\\phantom\{[^{}]*\}|\\tag\*?\{(?:[^{}]|\{[^{}]*\})*\}|\\nonumber|\\notag|\\relax(?![A-Za-z]))*$')
SHUT = re.compile(r'(?:\s|\}|\\[,;! ]|\\right(?![A-Za-z])\.?|\\end\{(?:aligned|alignedat|gathered|array|matrix|split|cases)\})*$')
ABB = re.compile(r'(?<![A-Za-z])(?:etc|[Cc]onst|inf|resp|[Nn]um|[Dd]enom|[Dd]en|cit|vol|sin|cos|sec|min|cf|e\.\s?g|i\.\s?e)\.$')
DOTS = re.compile(r'(?:\.|dotp|dots[a-z]?|\\cdot)(?:\\[,;! ]|[\s{}]|\\mathord|\\ldotp|\\mathpunct)*\.$')
NULL = re.compile(r'\\(?:left|right|middle|[bB]igg?[lrm]?)\s*\.$')
def last(c):
    """where the last printed sign of a formula stands: (its place, 'sign' | 'abbreviation' | 'dots' | '')"""
    a = SHUT.search(c).start(); h = c[:a]; z = h[-1:]
    if not z or z not in '.,;:' or h[-2:-1] == '\\': return a, ''
    if z == '.' and ABB.search(h[-12:]): return a, 'abbreviation'
    if z == '.' and (DOTS.search(h[-40:]) or re.search(r'[+\-=]\s*\.$', h[-6:])): return a, 'dots'
    return a, 'sign'
def seal(c, s):
    """the end of a formula with the sign s: a sign that stands there gives way, an abbreviation needs no second point, a row of dots keeps its own"""
    a, k = last(c)
    if k == 'sign': return c[:a - 1] + s + c[a:]
    if k == 'abbreviation' and s == '.': return c
    return c.rstrip() + s
def closing(t, log=None):
    """the sign that closes a display stands in the display: not behind the group around it on a line of its own, and not twice"""
    out = []; i = 0; k = 0
    while True:
        m = DB.search(t, i)
        if not m: break
        z = '\\]' if not m[1] else '\\end{%s}' % m[1]; e = t.find(z, m.end())
        if e < 0: break
        body = t[m.end():e]; f = e + len(z); new = None; rest = ''; j = f
        x = re.search(r'(?:\\phantom\{[^{}]*\}|\\hspace\*?\{[^{}]*\}|&)\s*([.,;])\s*$', body)
        n = re.match(r'((?:\s|\})*\}(?:\s|\})*)([.,;:])(?=\s|\})(?!\s*(?:\\[, ])?\s*\.)', t[f:f + 40])
        if x: b = body[:x.start(1)]; a = TAIL.search(b).start(); new = seal(b[:a], x[1]) + b[a:] + '\n'
        elif n: a = TAIL.search(body).start(); new = seal(body[:a], n[2]) + body[a:]; rest = n[1].rstrip(); j = f + n.end()
        else:
            a = TAIL.search(body).start(); c = body[:a]
            if c and c[-1] in '.,;:' and c[-2:-1] != '\\' and not NULL.search(c[-12:]):
                b, q = last(c[:-1])
                if q == 'sign' or (q == 'abbreviation' and c[-1] == '.'): new = seal(c[:-1], c[-1]) + body[a:]
        if new is None or (new == body and not n): out.append(t[i:f]); i = f; continue
        out.append(t[i:m.end()] + new + z + rest)
        if log: log((body[-70:] + z + t[f:f + 25]).replace('\n', '⏎'), '  ->  ', (new[-70:] + z + rest + t[j:j + 20]).replace('\n', '⏎'))
        i = j; k += 1
    t = ''.join(out) + t[i:]; t, n = re.subn(r'((?<![A-Za-z])etc\.\}*\s*(?:\\\)|\$))\.(?!\s*\.)(?=\s)', r'\1', t)                 # a sentence that ends in a formula with "etc.": one point
    return t, k + n
