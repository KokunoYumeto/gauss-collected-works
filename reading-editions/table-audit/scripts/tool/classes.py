# -*- coding: utf-8 -*-
"""classes.py [original|english|german] : Gauss's "Tafel der Anzahl der Classen binärer quadratischer Formen" (volume II, leaves 449 to 486), negative determinants: every determinant of the table tested by a new count of
   the classes of properly primitive forms (a, 2b, c) with b^2 - a c = -D and of the genera; -> what does not agree. Claude Opus 5.6 at effort max, 27 December 2026"""
import os
import re, sys, math, collections
W = os.environ.get('GAUSS_WORK', './'); q = sys.argv[1] if len(sys.argv) > 1 else 'original'
def h(D):
    "number of properly primitive positive classes of determinant -D: reduced forms a x^2 + 2 b x y + c y^2, a c - b^2 = D, 2|b| <= a <= c, gcd(a, 2b, c) = 1"
    n = 0; b = 0
    while 3 * b * b <= D:
        m = D + b * b; a = max(1, 2 * b)
        while a * a <= m:
            if m % a == 0:
                c = m // a
                if math.gcd(math.gcd(a, 2 * b), c) == 1: n += 1 if (b == 0 or 2 * b == a or a == c) else 2
            a += 1
        b += 1
    return n
def sweep(N):
    "the same number for all D up to N at once"
    H = [0] * (N + 1); I = [0] * (N + 1)            # I: improperly primitive classes (a, c even, b odd), counted as positive forms
    for b in range(0, int(math.isqrt(N // 3)) + 1):
        for a in range(max(1, 2 * b), math.isqrt(N + b * b) + 1):
            g0 = math.gcd(a, 2 * b); g1 = math.gcd(a, b); e = 1 if (b == 0 or 2 * b == a) else 2
            for c in range(a, (N + b * b) // a + 1):
                D = a * c - b * b
                if D < 1: continue
                k = 1 if (e == 1 or a == c) else 2
                if math.gcd(g0, c) == 1: H[D] += k
                elif math.gcd(g1, c) == 1: I[D] += k
    return H, I
def genera(D):
    "number of genera of the properly primitive order of determinant -D"
    r = 0; m = D
    while m % 2 == 0: m //= 2
    p = 3
    while p * p <= m:
        if m % p == 0:
            r += 1
            while m % p == 0: m //= p
        p += 2
    if m > 1: r += 1
    k = D % 8          # characters at 2, for b^2 - ac = -D (art. 229 to 231)
    mu = r + (0 if D % 4 == 3 else 2 if k == 0 else 1); return 2 ** (mu - 1)
if __name__ == '__main__': print([(D, genera(D), h(D)) for D in (1, 5, 6, 14, 21, 89, 163, 194, 2141, 2143)])
R = {'I': 1, 'II': 2, 'IV': 4, 'VIII': 8, 'XVI': 16, 'XXXII': 32}
def dots(x): return re.sub(r'\\mathinner\{[^{}]*\}', ' ', x)
def blocks(t):
    A = [(m.start(), m.group(1), int(m.group(2)) if m.group(2).isdigit() else {'i': 1, 'iii': 3, 'x': 10}.get(m.group(2), m.group(2))) for m in re.finditer(r'\\pdfbookmark\[\d\]\{[^{}]*\}\{\w+-class-count-(centas|millias|octingenti|cent10000)-(\w+)\}', t)]
    end = re.search(r'\\SourceLeaf\{487\}', t).start(); neg = [m.start() for m in re.finditer(r'\\begin\{center\}[^\n]{0,60}[Dd]eterminant', t) if A[-1][0] < m.start() < end]
    A.append((neg[0] if neg else end, '', 0)); return [(A[i][1], A[i][2], A[i][0], t[A[i][0]:A[i + 1][0]]) for i in range(len(A) - 1)]
def strip(r):
    "without page marks, comments and the openings and ends of tables with their column descriptions"
    r = re.sub(r'\\(?:setlength|fontsize|GaussNewcommand|renewcommand|hypertarget)\{[^{}]*\}\{[^{}]*\}|\\pdfbookmark\[\d\]\{[^{}]*\}\{[^{}]*\}|\\textsuperscript\{\.\}', ' ', r)
    r = re.sub(r'\\SourceLeaf\{\d+\}|%[^\n]*\n|\\end\{(?:longtable|tabular|minipage)\}', ' ', r); o = ''; i = 0
    for m in re.finditer(r'\\begin\{(?:longtable|tabular|minipage)\}(?:\[[^\]]*\])?', r):
        if m.start() < i: continue
        o += r[i:m.start()] + ' '; i = m.end()
        while i < len(r) and r[i] == '{':
            d = 0
            while i < len(r):
                d += (r[i] == '{') - (r[i] == '}'); i += 1
                if d == 0: break
    return o + r[i:]
def parse(b, leaf0):
    g = k = None; out = []; heads = []; other = []; leaf = leaf0; b = b.replace('(${}^{*}3$)', '(${}^{*}3^{*}$)').replace('(${}^{*}2$)', '(${}^{*}2^{*}$)').replace('(${}^{*}.3^{*}$)', '(${}^{*}3^{*}$)')      # marks printed with one star, or with a dot
    for r in re.split(r'\\\\(?:\*)?(?:\[[^\]]*\])?', b):
        for m in re.finditer(r'\\SourceLeaf\{(\d+)\}', r): leaf = int(m.group(1))
        r = strip(r); x = dots(r)
        m = re.search(r'(?:Genera|Geschlechter)\s+([IVX]+)()()\.', x)
        if m: g = R[m.group(1)]; k = None; heads.append((g, None, None, leaf)); continue
        m = re.search(r'G\.\s*([IVX]+)\s*(?:\\\(|\$)?\s*(?:\\\))?\s*\(?\s*(\d+)?\)?\s*(?:\\\(|\\\)|\s)*\(?(\d+)?\)?', x)
        if m and m.group(1) in R: g = R[m.group(1)]; k = None; heads.append((g, m.group(2), m.group(3), leaf)); continue
        c = x.split('&')
        if g is None or len(c) < 2 or 'Summa' in x: continue
        a = re.sub(r'\\Needspace\{[^{}]*\}|\$\{\}\^\{\*\}\$|\\noalign\{(?:[^{}]|\{[^{}]*\})*\}|\\cline\{[^{}]*\}|\\(?:endgroup|begingroup|small|par|medskip|smallskip|hline|noindent)(?![a-z])|\\\(|\\\)|[.\s]', '', c[0])
        if a and not a.isdigit(): g = None; other.append((leaf, a[:40])); continue        # a row of another table: the class list has ended
        if a: k = int(a)
        y = re.sub(r'\(?\$?\{?\}?\^\{?\*\}?\s*(\d+)\s*\^\{?\*\}?\$?\)?', r'<\1>', c[1]); y = re.sub(r'\\[a-zA-Z]+(\[[^\]]*\])?', '', y)
        for z in re.finditer(r'(\d+)\s*(?:\(?<(\d+)>\)?)?', y): out.append((g, k, int(z.group(1)), z.group(2), leaf))
        if len(c) > 2:
            n = re.sub(r'\D', '', re.sub(r'\\[a-z]+', '', c[2])); out.append((g, k, 'count', n, leaf)) if n else None
    return out, heads, other
if __name__ == '__main__' and len(sys.argv) > 1:
    t = open(W + 'rd/II/gauss_werke_02_%s.tex' % q, encoding='utf-8').read(); SW, IM = sweep(12100); HC = {}; tot = 0; LIST = []
    for kind, n, pos, b in blocks(t):
        lf = int(re.findall(r'\\SourceLeaf\{(\d+)\}', t[:pos + 5])[-1]); L, heads, other = parse(b, lf); size = 100 if kind == 'centas' else 1000; want = set(range(size * (n - 1) + 1, size * n + 1)) if kind in ('centas', 'millias') else set(range(int(re.search(r'15n(\d+)', str(n)).group(1)), 12001, 15)) if kind == 'octingenti' else set(range(999915, 1000000, 15)) | {999900}; seen = collections.Counter(); per = collections.defaultdict(list); msg = []
        for g, k, D, irr, l in L:
            if D == 'count': continue
            tot += 1
            if not 0 < D <= 1000000: msg.append((l, D, 'read as one number')); continue
            if D not in HC: HC[D] = (genera(D), SW[D] if D < len(SW) else h(D))
            G, H = HC[D]; seen[D] += 1; per[g].append((D, k))
            if D not in want: msg.append((l, D, 'does not belong here'))
            if G != g or H != g * k: msg.append((l, D, 'stands under G. %d, %d; is G. %d, %s' % (g, k, G, H / G)))
        if other and kind == 'centas': print('   rows not read', n, other)
        miss = sorted(D for D in want if not seen[D]); two = [D for D in seen if seen[D] > 1]
        for D in miss: HC.setdefault(D, (genera(D), SW[D] if D < len(SW) else h(D)))
        hd = [(g, a, len(per[g]), c, sum(g * k for D, k in per[g])) for g, a, c, l in heads if (a and int(a) != len(per[g])) or (c and int(c) != sum(g * k for D, k in per[g]))]
        if msg or miss or two or hd: print(kind, n, 'leaf', lf, '| determinants', sum(seen.values()), '| wrong place', msg[:999], '| missing', [(D, HC[D][0], HC[D][1] // HC[D][0]) for D in miss], '| twice', two, '| heads (genus, printed, counted, printed classes, counted)', hd)
        for l, D, w in msg: LIST.append((l, D, w, kind, n))
        for D in miss: LIST.append((lf, D, 'missing; belongs under G. %d, %d' % (HC[D][0], HC[D][1] // HC[D][0]), kind, n))
    print(q, 'entries', tot)
    open(W + 'look/classes_%s.tsv' % q, 'w', encoding='utf-8').write('\n'.join('\t'.join(map(str, x)) for x in LIST))
