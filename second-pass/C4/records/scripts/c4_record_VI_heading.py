"""Register the independently confirmed VI native44 lexical printing slip."""
from pathlib import Path
import collections, hashlib, json, datetime, re
import c3_records as r

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'out'
CASE=OUT/'knowledge/CHEATSHEET/cases/G036'
r.WHO='GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    for name in ['root_read.json','independent_reading.md','case.md','counterparts.json','source_provenance.json']:
        assert (CASE/name).is_file(),name
    for row in json.loads((CASE/'counterparts.json').read_text()):
        assert sha(OUT/'repo'/row['source'])==row['sha256']
    pid='A0035';statement='C4-VI044-HEADING'
    assert pid not in {x['id']for x in r.read_tsv('PLACES_ADDED_BY_RUN.tsv')},'Already registered'
    source='original-language/volume-VI/edition-20261114/sections/poli_044_051.tex'
    reading=('The repeated heading at native44, printed39, clearly prints ELPVATIONEM POLI DETERMINANDI. '
             'The third letter has the closed upper bowl and vertical stem of P, matching POLI, '
             'without an E lower arm. Root and vi_english independently read it. Both also read '
             'ELEVATIONEM in the formal title on native42, printed37, whose corresponding third '
             'letter has the horizontal arms of E. The original faithfully retains the printed '
             'ELPVATIONEM; both translation source notes already record the two spellings explicitly.')
    repair=('The intended repeated title word is ELEVATIONEM, as the formal title itself prints. '
            'Keep ELPVATIONEM in the original repeated heading. Both translated headings retain '
            'their existing same-meaning wording and their explicit source-note explanation. '
            'This is a lexical slip only; no mathematical claim or body change.')
    r.append_tsv('PLACES_ADDED_BY_RUN.tsv',{'id':pid,'volume':'VI','scan page':'44','file (under repo/)':source,
        'line':'22','kind':'printed lexical heading slip confirmed during Hexagon review',
        'what the note says':reading,'note file':'out/knowledge/CHEATSHEET/cases/G036/case.md'})
    r.append_tsv('PLACES_DONE.tsv',{'id':pid,'volume':'VI','scan page':'44','file (under repo/)':source,
        'line':'22','what the scan shows':reading,'outcome':'source slip kept as printed',
        'translations':'nothing changed','read by':'root','checked by':'vi_english'})
    r.append_tsv('SOURCE_SLIPS.tsv',{'volume':'VI','scan page':'44','line':'22',
        'what is printed':'METHODUS PECULIARIS / ELPVATIONEM POLI DETERMINANDI.',
        'what the context requires':repair,'why':'The formal title on native42 prints ELEVATIONEM; '
        'two independent actual native readings distinguish the P/E shapes. G036 retains both '
        'readings, native-pixel crops, source/counterpart locations and hashes.',
        'file':source,'evidence':'knowledge/CHEATSHEET/cases/G036/case.md; root_read.json; '
        'independent_reading.md; counterparts.json; source_provenance.json',
        'checked by':'root; vi_english','place id':pid})
    r.event(statement+'-NATIVE-root','root',reading+' Bounded title readings only; no whole-page credit.')
    r.event(statement+'-NATIVE-vi_english','vi_english',
        'Independent actual native42/native44 closeups confirm ELEVATIONEM versus ELPVATIONEM. '
        'The exact glyph observations and source/crop hashes are in G036/independent_reading.md. '
        'No source or PDF change.')
    r.event(statement+'-COUNTERPARTS-root','root',
        'Both existing translation source notes explicitly distinguish the two Latin spellings '
        'and preserve the same translated meaning. Six original/translation file hashes and exact '
        'excerpts are in G036/counterparts.json. No artificial CHANGES record or retranslation.')
    done=r.read_tsv('PLACES_DONE.tsv');vi=[x for x in done if x['volume']=='VI']
    counts=collections.Counter(x['outcome']for x in vi)
    r.update_row('PROGRESS_C3.tsv','volume','VI',{'places':str(len(vi)),
        'outcomes with their counts':'; '.join(f'{k}: {v}'for k,v in sorted(counts.items())),
        'checkpoint':'C4 checkpoint01 holds the completed inherited release and A0024 correction; '
        'C4 checkpoint06 will first hold the sixteen VI Hexagon PDFs and A0035 lexical heading '
        'finding, with its independent native readings. The VI Hexagon review is still in progress.'})
    r.append_tsv('knowledge/CHEATSHEET/CASES.tsv',{'case':'G036','volume':'VI','scan page':'42;44',
        'printed page':'37;39','kind':'lexical P/E printing slip in repeated Latin heading',
        'files':'cases/G036/case.md; cases/G036/root_read.json; cases/G036/independent_reading.md; '
        'cases/G036/counterparts.json; cases/G036/source_provenance.json',
        'decision':'Keep ELPVATIONEM as printed in the repeated original heading; formal title '
        'ELEVATIONEM and both translation source-note explanations remain unchanged.',
        'checked by':'root and vi_english','written by':'root'})
    r.append_markdown('knowledge/CHEATSHEET/INDEX.md',
        '\n- [G036 — Volume VI repeated pole-elevation heading](cases/G036/case.md): '
        'A0035, independent native P/E readings and unchanged explicit translation notes.\n')
    r.append_markdown('OPEN_DECISIONS.md',
        '\n### C4 VI native44 repeated-heading slip — settled\n'
        'A0035 confirms the already transcribed ELPVATIONEM on native44 against ELEVATIONEM '
        'on the formal title native42. Root and vi_english independently opened native-pixel '
        'closeups; the principal ink is clear. Both inherited translation notes already explain '
        'the two spellings and their same translated meaning. Preserve all original and '
        'translation text; no CHANGES rows and no mathematical SOURCE_FINDINGS row are needed '
        'for this lexical slip. G036 retains the full bounded evidence; no whole-page credit.\n')
    p=OUT/'README.md';s=p.read_text()
    s=s.replace('475 recorded decisions among 2255 provided and added places (2221 provided, 34 added)',
                '476 recorded decisions among 2256 provided and added places (2221 provided, 35 added)')
    s=s.replace('Volume VI was released in C4 with 187 places settled,',
                'Volume VI was released in C4 with 187 places settled; A0035 now adds a confirmed lexical heading slip for 188 settled places,')
    s=re.sub(r'^Updated [^\n]+', 'Updated '+datetime.datetime.now(datetime.timezone.utc).isoformat()+'. '
             'This section supersedes the historical C3 snapshot retained below.',s,count=1,flags=re.M)
    p.write_text(s)
    print(json.dumps({'new_place':pid,'VI_places':len(vi),'all_recorded':len(done),
                      'total_places':2221+len(r.read_tsv('PLACES_ADDED_BY_RUN.tsv'))}))

if __name__=='__main__':
    main()
