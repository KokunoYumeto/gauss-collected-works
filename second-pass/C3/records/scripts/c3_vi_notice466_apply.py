"""Apply the independently read, bounded A0017 notice restoration once."""
from pathlib import Path
import csv, hashlib, json, os, re
from c3_records import active_path, append_tsv, add_place, event

case = Path('out/knowledge/CHEATSHEET/cases/G032')
sha = lambda b: hashlib.sha256(b).hexdigest()
original = 'original-language/volume-VI/edition-20261114/sections/observations1827_1830_466b_467.tex'
prep = json.loads((case/'A0017_preparation.json').read_text())
raw = active_path(original).read_bytes()
assert sha(raw) == prep['source SHA-256']
changes = []
new = raw
for r in prep['proposed original corrections']:
    old, after = r['before'].encode(), r['after'].encode()
    assert new.count(old) == 1
    line = new[:new.index(old)].count(b'\n')+1
    assert line == r['line']
    new = new.replace(old, after, 1)
    changes.append(dict(edition='original', file=original, line=line,
                        before=r['before'], after=r['after'], kind='missing printed minus sign'))
assert new.replace(b'$-13\\;41\\;34.8$', b'$13\\;41\\;34.8$', 1).replace(b'$-13\\;45\\;6.0$', b'$13\\;45\\;6.0$', 1) == raw
plans = [(original, raw, new)]
source_body = new.decode().split('\\GaussVIGathering', 1)[0].rstrip()+'\n'
source_math = re.findall(r'\$([^$]*)\$', source_body)
assert len(source_math) == 59
expected = {'english':'38f484e703dc96e2485d2acdaf956fa7219c1f485b88b1d7ce69d191c04c79dd',
            'german':'cbfe12760f04d1480ce154240ad65f25b26a76d2c63164aea716b4e608bb00c8'}
for ed in ['english','german']:
    relative = f'translations/volume_VI/{ed}/sections/solar_ceres1827_466b.tex'
    assert not active_path(relative).exists()
    draft = (case/f'A0017_{ed}_draft.tex').read_bytes()
    assert sha(draft) == expected[ed]
    assert len(draft.decode().splitlines()) == 44
    assert re.findall(r'\$([^$]*)\$', draft.decode()) == source_math
    # New target files use their surrounding edition's established CRLF convention.
    target = draft.replace(b'\n', b'\r\n')
    plans.append((relative, None, target))
    changes.append(dict(edition=ed, file=relative, line=1, before='', after=draft.decode(),
                        kind='restore complete missing translated notice'))
    main = f'translations/volume_VI/{ed}/main.tex'
    before = active_path(main).read_bytes()
    anchor = b'\\input{sections/sunheight1827_465b_466a.tex}%\r\n'
    assert before.count(anchor) == 1
    insertion = b'\\input{sections/solar_ceres1827_466b.tex}%\r\n'
    assert insertion not in before
    after = before.replace(anchor, anchor+insertion, 1)
    assert after.replace(insertion, b'', 1) == before
    plans.append((main, before, after))
    changes.append(dict(edition=ed, file=main, line=before[:before.index(anchor)].count(b'\n')+1,
                        before=anchor.decode().rstrip(), after=(anchor+insertion).decode().rstrip(),
                        kind='reach restored notice before existing page break'))

# Every preimage and proposed new file is checked before any edition write.
for relative, before, after in plans:
    p = active_path(relative)
    assert (not p.exists()) if before is None else p.read_bytes() == before
for relative, before, after in plans:
    dest = Path('out/repo')/relative
    dest.parent.mkdir(parents=True, exist_ok=True)
    temp = dest.with_name(dest.name+'.a0017.tmp')
    temp.write_bytes(after)
    os.replace(temp, dest)
    assert dest.read_bytes() == after

evidence = (r'The notice on scan 466 is dated 1827 Oct. 11 and contains its full '
            r'Astronomische Nachrichten VII, No. 145, p. 15, September 1828 citation, '
            r'eight solar-observation rows, two explanatory paragraphs, and five Ceres rows. '
            r'The Ceres October 3 and 4 declinations visibly begin with minus signs: '
            r'\(-13\;41\;34.8\) and \(-13\;45\;6.0\). '
            r'All five Ceres declinations are negative. The printed solar September 15 '
            r'final value \(+2.60\) and Ceres October 6 right ascension '
            r'\(9\;56\;52.9\) are retained exactly. The next notice begins on scan 467.')
append_tsv('PLACES_ADDED_BY_RUN.tsv', {'id':'A0017','volume':'VI','scan page':'466',
    'file (under repo/)':original,'line':'1–44','kind':'complete translated notice omitted; two source minus signs missing',
    'what the note says':'The exact active target input graphs skip the complete 1827 October 11 notice between sunheight1827 and ceres1829. The original Ceres October 3 and 4 cells also omit the printed minus signs.',
    'note file':'out/knowledge/CHEATSHEET/cases/G032/A0017_preparation.json'})
known = {r['path'] for r in csv.DictReader(Path('out/CHANGED_FILES.tsv').open(),delimiter='\t')}
for r in changes:
    row = {'volume':'VI','scan page':'466','file':'repo/'+r['file'],'line':str(r['line']),
           'before':r['before'],'after':r['after'],'kind':r['kind'],'place':'A0017'}
    ledger = 'CHANGES_ORIGINAL.tsv' if r['edition']=='original' else ('CHANGES_EN.tsv' if r['edition']=='english' else 'CHANGES_DE.tsv')
    row['what the scan shows' if r['edition']=='original' else 'why'] = evidence
    append_tsv(ledger,row)
for relative, before, after in plans:
    if 'repo/'+relative not in known:
        append_tsv('CHANGED_FILES.tsv',{'path':'repo/'+relative,'new or changed':'new' if before is None else 'changed',
                   'why':'A0017: independently read missing 1827 notice restoration and exact counterpart/minus correction'})
        known.add('repo/'+relative)
receipt = {'place':'A0017','read by':'vi_pages','checked by':'root',
           'independent scope':'Root actually opened native regions 03–06 and read original lines 1–55 plus both complete 44-line drafts before application.',
           'source images':prep['native images actually opened'],
           'math spans per target':59,'line count per target':44,
           'edition files':[{'file':r,'before SHA-256':None if b is None else sha(b),'after SHA-256':sha(a),
                             'before bytes':None if b is None else len(b),'after bytes':len(a),
                             'CRLF before':None if b is None else b.count(b'\r\n'),'CRLF after':a.count(b'\r\n')}
                            for r,b,a in plans], 'exact changes':changes}
(case/'A0017_applied_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
add_place('A0017',evidence,'corrected','carried into English and German','vi_pages',checked='root')
event('C3-VI-A0017-EXACT-RESTORATION','vi_pages',
      'Applied five current-byte file plans: two original minus signs; one new 44-line notice per target; one input insertion per target immediately after sunheight1827 and before its existing clearpage. Each target has exactly the corrected original’s 59 mathematical spans, in order. All preimage hashes, postimage hashes, exact fragments and CRLF counts are in G032/A0017_applied_receipt.json. Root independently read the complete notice/drafts; no whole-page reading credit.')
print('Applied A0017: five files; six exact ledger changes; 59 matching mathematical spans per target.')
