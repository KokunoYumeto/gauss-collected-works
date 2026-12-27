# -*- coding: utf-8 -*-
"""cyclo.py [original|english|german] : Gauss's "Tafel zur Cyklotechnie" (volume II, leaves 488 to 506) tested by calculation. Factor tables of aa+bb: the product of the primes of a row, times a power of 2, is aa+bb;
   index lists: p is the greatest prime factor of aa+bb, the number stands in the factor table, and every number of the factor table stands in the list of its greatest prime. Claude Opus 5.6 at effort max, 27 December 2026"""
import os
import re, sys, collections
from sympy import factorint
W = os.environ.get('GAUSS_WORK', './'); q = sys.argv[1] if len(sys.argv) > 1 else 'original'
t = open(W + 'rd/II/gauss_werke_02_%s.tex' % q, encoding='utf-8').read(); a0 = re.search(r'\\SourceLeaf\{488\}', t).start(); a1 = re.search(r'\\SourceLeaf\{507\}', t).start(); s = t[a0:a1]
leaf = lambda p: re.findall(r'\\SourceLeaf\{(\d+)\}', s[:p + 20])[-1]
HEAD = [(m.start(), m.group(1)) for m in re.finditer(r'pdfbookmark\[\d\]\{[^{}]*?aa ?\+ ?(\d+)', s)]
def bb(p): return int([x for a, x in HEAD if a <= p][-1])
F = collections.defaultdict(dict); IX = collections.defaultdict(lambda: collections.defaultdict(list)); nf = ni = 0; bad = []
for m in re.finditer(r'\\begin\{(longtable|tabular)\}(.*?)\\end\{\1\}', s, re.S):
    p0 = m.start(2); body = m.group(2); index = '\\linewidth' in body[:80]; pos = 0; last = None
    for r in re.split(r'(\\\\(?:\[[^\]]*\])?)', body):
        p = p0 + pos; pos += len(r)
        if r.startswith('\\\\'): continue
        lf = leaf(p + len(r) // 2); b = bb(p); r1 = re.sub(r'^\s*\{@\{\}.*?@\{\}\}', '', r.strip(), flags=re.S); r1 = re.sub(r'\\SourceLeaf\{\d+\}|%[^\n]*\n', '', r1); c = r1.split('&')
        if index:
            if len(c) == 2 and re.search(r'\d', c[0]): last = int(re.sub(r'\D', '', c[0])); x = c[1]
            elif len(c) == 1 and last: x = c[0]
            else: continue
            x = re.sub(r'\^\{?\*\}?', '', x); L = [int(y) for y in re.findall(r'\d+', re.sub(r'\\[a-zA-Z]+(\[[^\]]*\])?(\{[^{}]*\})?', '', x))]
            for y in L: IX[b][last].append((y, lf)); ni += 1
        else:
            for k in range(0, len(c) - 1, 2):
                if not re.search(r'\d', c[k]): continue
                a = int(re.sub(r'\D', '', c[k])); f = [int(y) for y in re.findall(r'\d+', c[k + 1])]; nf += 1; P = 1
                for y in f: P *= y
                n = a * a + b; ok = f and P and n % P == 0 and bin(n // P).count('1') == 1
                if a in F[b]: bad.append((lf, b, a, 'twice', ''))
                F[b][a] = (f, lf)
                if not ok: bad.append((lf, 'aa+%d' % b, a, '.'.join(map(str, f)), 'is ' + '.'.join(str(z) for z, e in factorint(n).items() for _ in range(e))))
                elif f != sorted(f): bad.append((lf, 'aa+%d' % b, a, '.'.join(map(str, f)), 'order'))
print(q, 'rows of factors', nf, 'numbers in index lists', ni, {b: (len(F[b]), sum(len(v) for v in IX[b].values())) for b in sorted(F)})
for b in sorted(IX):
    seen = {}
    for p, L in IX[b].items():
        for a, lf in L:
            n = a * a + b; g = max(factorint(n)); seen[a] = p
            if g != p: bad.append((lf, 'aa+%d index' % b, a, 'under %d' % p, 'greatest prime factor %d%s' % (g, '' if a in F[b] else ', not in the factor table')))
            elif a not in F[b]: bad.append((lf, 'aa+%d index' % b, a, 'under %d' % p, 'right, but not in the factor table'))
        o = [a for a, _ in L]
        for i in range(1, len(o)):
            if o[i] <= o[i - 1]: bad.append((L[i][1], 'aa+%d index' % b, o[i], 'under %d after %d' % (p, o[i - 1]), 'order'))
    for a, (f, lf) in F[b].items():
        if a not in seen: bad.append((lf, 'aa+%d' % b, a, '.'.join(map(str, f)), 'in no index list'))
for x in sorted(bad, key=lambda x: (int(x[0]), str(x[1]), x[2])): print('\t'.join(map(str, x)))
