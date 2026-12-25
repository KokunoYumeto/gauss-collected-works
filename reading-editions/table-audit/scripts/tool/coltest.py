# -*- coding: utf-8 -*-
"""coltest.py V [...] : tests the number tables of the originals column by column (all & environments).
 gap   a number with a gap where the others of the column have a decimal point
 sign  a decimal comma among points, or a point among commas
 len   a number with fewer or more decimals than all others of its column
 jump  an isolated value that does not fit its neighbours in a smooth column (second and fourth differences), also for angles in degrees, minutes, seconds
Each hit: volume, leaf, kind, the cell, its neighbours, the first cells of the row. Claude Opus 5.6 at effort max, 24 December 2026"""
import re, sys, glob, os, statistics as st
sys.stdout.reconfigure(encoding='utf-8'); W = os.environ.get('GAUSS_WORK', './')
ENV = r'(tabular|longtable|array|tabularx|align|aligned|alignat|alignedat|matrix|tabular\*|align\*|alignat\*|supertabular|xltabular|tabulary)'
def src(v):
    b = W + ('final/' if v in ('IV', 'X1', 'X2', 'XI1', 'XI2', 'XII') else 'rd/') + v + '/'; return sorted(glob.glob(b + '*_original*.tex'))
def split(t):
    "rows of cells, braces respected; keeps the position of each cell"
    R = [[]]; d = 0; i = a = 0; n = len(t)
    while i < n:
        c = t[i]
        if c == '\\':
            w = re.match(r'\\([A-Za-z]+|.)', t[i:], re.S)[0]
            if d == 0 and w in ('\\\\', '\\tabularnewline', '\\cr'): R[-1].append((a, t[a:i])); R.append([]); i += len(w); a = i; continue
            i += len(w); continue
        if c == '{': d += 1
        elif c == '}': d -= 1
        elif c == '&' and d == 0: R[-1].append((a, t[a:i])); a = i + 1
        elif c == '%':
            j = t.find('\n', i); i = n if j < 0 else j; continue
        i += 1
    R[-1].append((a, t[a:n])); return R
def clean(c):
    c = re.sub(r'(?<!\\)%.*', '', c); c = re.sub(r'\\(?:SourceLeaf|label|Pg|phantomsection|hypertarget|rule|vspace\*?|hspace\*?|cline|cmidrule(?:\([^)]*\))?|noalign|addlinespace|multicolumn\{\d+\}\{[^}]*\}|vphantom|hphantom|phantom)\s*(?:\[[^\]]*\])?\s*(?:\{(?:[^{}]|\{[^{}]*\})*\})?', '', c)
    c = re.sub(r'^\s*\[[\d.]+(?:pt|ex|em|mm|\\baselineskip)\]', '', c.strip()); c = re.sub(r'\\(?:hline|toprule|midrule|bottomrule|endhead|endfoot|endfirsthead|endlastfoot|hfill|raggedright|centering|raggedleft|quad|qquad|displaystyle|textstyle|strut|mathstrut|small|footnotesize|scriptsize|bfseries|itshape|boldmath|nopagebreak|pagebreak|allowbreak|relax)\b', '', c)
    c = re.sub(r'\\(?:mathit|textit|mathbf|textbf|boldsymbol|mathrm|text|emph|underline|ensuremath|mbox|phantom|llap|rlap|overline)\s*\{', '{', c); c = c.replace('$', '').replace('\\(', '').replace('\\)', '').replace('{', '').replace('}', '').replace('\u2212', '-').replace('\\textminus', '-').replace('\\pm', '')
    return re.sub(r'(?:\\[,;:! ]|~|\s|\\enspace|\\thinspace)+', ' ', c).strip()
deg = re.compile(r"\^?\s*(?:\\circ|\\prime\\prime|\\prime|\\degree)|\\(?:Deg|gr|Grad)\b|''|'|\^0(?!\d)|\u00b0|\\overset\S*")
def parse(s):
    "-> (kind, value, unit, decimals, sign) or None"
    s = s.strip().rstrip(' .').strip() if not re.search(r'\d\.$', s) else s.strip(); s = re.sub(r'^([+-])\s+', r'\1', s); m = re.fullmatch(r'([+-]?)(\d+(?: \d{3})*|\d*)(?:([.,])(\d+(?: \d+)*))?', s)
    if m and (m[2] or m[4]):
        a = m[2].replace(' ', ''); b = (m[4] or '').replace(' ', ''); 
        return ('num', (-1 if m[1] == '-' else 1) * float((a or '0') + '.' + (b or '0')), 10 ** -len(b), len(b), m[3])
    u = re.sub(r'\s+', ' ', deg.sub(' ', s)).strip(); m = re.fullmatch(r'([+-]?)(\d+) (\d{1,2})(?:([.,])(\d+))?', u)
    if m and int(m[3]) < 60: b = m[5] or ''; return ('sex2', (-1 if m[1] == '-' else 1) * (int(m[2]) * 60 + float(m[3] + '.' + (b or '0'))), 10 ** -len(b), len(b), m[4])
    m = re.fullmatch(r'([+-]?)(\d+) (\d{1,2}) (\d{1,2})(?:([.,])(\d+))?', u)
    if m and int(m[3]) < 60 and int(m[4]) < 60: b = m[6] or ''; return ('sex3', (-1 if m[1] == '-' else 1) * (int(m[2]) * 3600 + int(m[3]) * 60 + float(m[4] + '.' + (b or '0'))), 10 ** -len(b), len(b), m[5])
def jumps(X, U):
    "indices of isolated values that do not fit; X values, U unit of the last digit"
    n = len(X); H = []
    if n < 9: return H
    d2 = [X[i - 1] - 2 * X[i] + X[i + 1] if 0 < i < n - 1 else None for i in range(n)]
    for i in range(2, n - 2):
        a, b, c = d2[i - 1], d2[i], d2[i + 1]; O = [abs(d2[j]) for j in range(max(1, i - 7), min(n - 1, i + 8)) if abs(j - i) > 1]
        if len(O) < 4: continue
        m = max(st.median(O), U); q = sorted(O)[int(len(O) * .8)]
        if abs(b) > 10 * m and abs(b) > 3.2 * max(q, U) and abs(a + b / 2) < .3 * abs(b) and abs(c + b / 2) < .3 * abs(b): H.append((i, -b / 2))
    if n >= 13:
        d4 = [X[i - 2] - 4 * X[i - 1] + 6 * X[i] - 4 * X[i + 1] + X[i + 2] if 1 < i < n - 2 else None for i in range(n)]; C = (1, -4, 6, -4, 1)
        for i in range(4, n - 4):
            D = d4[i - 2:i + 3]; e = sum(x * y for x, y in zip(C, D)) / 70; r = max(abs(x - e * y) for x, y in zip(D, C)); O = [abs(d4[j]) for j in range(max(2, i - 10), min(n - 2, i + 11)) if abs(j - i) > 2]
            if len(O) < 5: continue
            m = max(st.median(O), 2 * U); q = sorted(O)[int(len(O) * .8)]
            if abs(e) * 6 > 9 * m and abs(e) * 6 > 3 * q and abs(e) > 4 * U and r < .4 * abs(e) * 6 and i not in [h[0] for h in H]: H.append((i, e))
    return H
def tables(t):
    for m in re.finditer(r'\\begin\{' + ENV + r'\}', t):
        e = '\\end{' + m[1] + '}'; d = 1; j = m.end(); b = '\\begin{' + m[1] + '}'
        while d:
            x = t.find(e, j); y = t.find(b, j)
            if x < 0: break
            if 0 <= y < x: d += 1; j = y + len(b)
            else: d -= 1; j = x + len(e)
        if d == 0:
            body = t[m.end():j - len(e)]
            if body.count('&') > 5: yield m.end(), body
def leafof(t, p):
    L = re.findall(r'\\SourceLeaf\{([^}]*)\}|\\Xleaf\{[^}]*\}\{[^}]*\}\{(\d+)\}|\\Pg\{(\w+)\}', t[max(0, p - 60000):p]); return next((x for x in L[-1] if x), '?') if L else '?'
def run(v):
    N = {'gap': 0, 'sign': 0, 'len': 0, 'jump': 0}; cells = cols = 0; seen = set()
    for f in src(v):
        t = open(f, encoding='utf-8').read()
        for p, body in tables(t):
            R = split(body); k = max(len(r) for r in R)
            for c in range(k):
                Q = [(i, r[c][0], clean(r[c][1])) for i, r in enumerate(R) if len(r) > c]; Q = [(i, a, s, parse(s)) for i, a, s in Q if s]; P = [q for q in Q if q[3]]
                if len(P) < 5: continue
                cells += len(P); cols += 1; kind = max(('num', 'sex2', 'sex3'), key=lambda z: sum(q[3][0] == z for q in P)); K = [q for q in P if q[3][0] == kind]; dec = [q for q in K if q[3][3]]
                def out(w, q, extra=''):
                    key = (f, p + q[1], w)
                    if key in seen: return
                    seen.add(key); N[w] += 1; j = [z[0] for z in Q].index(q[0]); near = [z[2][:16] for z in Q[max(0, j - 2):j]] + ['>' + q[2][:24] + '<'] + [z[2][:16] for z in Q[j + 1:j + 3]]
                    print(v, 'leaf', leafof(t, p + q[1]), w, extra, '|', '  '.join(near), '| row:', ' & '.join(clean(z[1])[:14] for z in R[q[0]][:7])[:100], '| at', p + q[1])
                if len(dec) >= 4 and len(dec) >= .7 * len(K):
                    for q in Q:
                        g = re.fullmatch(r'[+-]? ?\d+ \d+', q[2])
                        if g and kind == 'num' and not re.search('[.,]', q[2]): out('gap', q)
                    S = [q[3][4] for q in dec]; a = max('.,', key=S.count)
                    if len(dec) >= 5 and S.count(a) >= .8 * len(S):
                        for q in dec:
                            if q[3][4] != a: out('sign', q)
                    D = [q[3][3] for q in dec]; d = max(set(D), key=D.count)
                    if len(dec) >= 6 and D.count(d) >= .88 * len(D):
                        for q in K:
                            if q[3][3] != d and not (q[3][3] == 0 and q[3][1] == 0): out('len', q, 'usual %d' % d)
                if len(K) >= 9:
                    for i, e in jumps([q[3][1] for q in K], min(q[3][2] for q in K)): out('jump', K[i], 'off by %.6g' % e)
    print('==', v, cols, 'columns', cells, 'cells', N)
if __name__ == '__main__':
    for v in sys.argv[1:]: run(v)
