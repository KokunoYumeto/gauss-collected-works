"""Apply thirteen additionally read beta glyphs on the marked scan 457 once."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import active_path,append_tsv,append_markdown,update_row,read_tsv,event
import c3_i_late_context as c
ROOT=Path(__file__).resolve().parents[2]
def repair(s):
    return s.replace(r'^\beta',r'^{\varbeta}').replace(r'\beta',r'\varbeta')
for lang in ['original','english','german']:
    rel='original-language/volume-I/continuation_native362_483/body.tex' if lang=='original' else f'translations/volume_I/{lang}/sections/seventh_section_359_360.tex'
    t=active_path(rel).read_bytes().decode();s=t.index(r'\SourceLeaf{457}');e=t.index(r'\SourceLeaf{458}',s);scope=t[s:e]
    assert scope.count(r'\beta')==13 and scope.count(r'\varbeta')==16
    rows=[];ordinal=0
    for m in c.cp.MATH.finditer(scope):
        before=m.group();n=before.count(r'\beta')
        if not n:continue
        ordinal+=n;after=repair(before)
        why=f'Native scan 457, additional beta positions {ordinal-n+1}–{ordinal} of 13: the top two displays and point III show the small looped head and rounded closed lower bowl. Source and both counterparts were read. All prime counts, coefficients and period arguments remain; a bare superscript argument is braced around the same single glyph macro.'
        rows.append({'volume':'I','scan page':'457','file':rel,'line':str(t[:s+m.start()].count('\n')+1),'before':before,'after':after,'kind':'source glyph correction' if lang=='original' else 'source-reading counterpart',('what the scan shows' if lang=='original' else 'why'):why,'place':'P0876'})
    assert ordinal==13 and len(rows)==8
    p=ROOT/'out/repo'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((t[:s]+repair(scope)+t[e:]).encode())
    append_tsv({'original':'CHANGES_ORIGINAL.tsv','english':'CHANGES_EN.tsv','german':'CHANGES_DE.tsv'}[lang],rows)
    print(lang,'13 glyphs, 8 exact math-span edits')
addition=r' A subsequent native reading also establishes thirteen curled betas outside point II on this same marked page: three period labels and three coefficient exponents in the top displays, then seven point III positions (the initial count, the final substitution exponent, the two displayed exponents, the period label, the prior-power exponent and the product exponent). These thirteen are now corrected in all three texts, giving twenty-nine corrected beta glyphs on scan 457 including the earlier sixteen in point II.'
for pid in ['P0876','P0939']:
    r=next(r for r in read_tsv('PLACES_DONE.tsv') if r['id']==pid)
    update_row('PLACES_DONE.tsv','id',pid,{'what the scan shows':r['what the scan shows']+addition,'checked by':''})
event('P0876','i_flags_late',r'Read native s0457_top_left/right, s0457_iii_start_left/right and s0457_iii_left/right, including all thirteen additional beta positions and their original/EN/DE math spans. Eight exact math-span changes per edition carry the thirteen curled signs. Earlier sixteen point II repairs remain; total twenty-nine on this marked page. Existing prime encodings and every coefficient are retained, with braces around the two formerly bare superscript arguments.')
append_markdown('REPORT_EXCEPTIONS.md','\n### P0876 / P0939 — additional scan 457 beta counterparts\n\n'+addition.strip()+' Native crops: `knowledge/CHEATSHEET/cases/C3_I_late/s0457_top_left.png`, `s0457_top_right.png`, `s0457_iii_start_left.png`, `s0457_iii_start_right.png`, `s0457_iii_left.png`, `s0457_iii_right.png`. The earlier ordinal-ending and explanatory-abbreviation mappings remain.\n')
