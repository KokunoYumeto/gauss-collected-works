"""Apply the nine bounded, independently read VI qualified-place decisions."""
from pathlib import Path
import csv,json,sys
from c3_records import append_tsv,add_place,event,active_path
OUT=Path('out')
BASES={'original':'original-language/volume-VI/edition-20261114','english':'translations/volume_VI/english','german':'translations/volume_VI/german'}
# id, page, original/target filename, exact fragments, outcome, primary ink finding
DATA=[
('A0008',296,'vesta_comet_juno_295b_298a.tex','vesta_295b_297a_september.tex',r'\mathord{\raisebox{.65ex}{\ObservedTimeStroke}}',r'\mathord{\raisebox{.65ex}{\SourceUncertain{\ObservedTimeStroke}{\ensuremath{\mathrm{s}\text{ or }\prime\prime}}}}','doubt kept',r'Between \(6\) and \(2\) in the April 13 time, the principal preserves one raised oblique stroke; the grey copy preserves two staggered components. Neither supplies a complete character. The traced first argument remains displayed; a raised \(s\) and a double prime remain unselected identity alternatives.'),
('A0009',328,'pallas_lindenau_jan1811_327b_330a.tex','pallas_jan1811_327b_329.tex',r'\ObservedDeclinationMark\,$13$',r'\SourceUncertain{\ObservedDeclinationMark}{\ensuremath{+}}\,$13$','doubt kept',r'The December 27 declination sign before \(13\) has a vertical stem and right arm in both copies. Adjacent plus signs have left arms as well. The incomplete contour remains the displayed reading, with \(+\) recorded only as an unselected identity alternative.'),
('A0010',340,'comet_theoria1811_338b_340a.tex','comet_theoria1811_338b_340a.tex',r'\mathord{\raisebox{7bp}{\ObservedNumeratorMark}\,}2',r'\mathord{\raisebox{7bp}{\SourceUncertain{\ObservedNumeratorMark}{\text{unidentified raised mark}}}\,}2','doubt kept',r'Before numerator \(2\) above denominator \(35\) in the \(\xi\) formula, both copies preserve two detached raised traces. No complete numeral can be selected. The existing drawing remains displayed; the alternative argument records the unidentified character without supplying an invented digit.'),
('A0011',503,'review_seeberg_503b_504.tex','review_seeberg_503b_504.tex',r'$\SeebergResidualMark\,2.6$',r'$+\,2.6$','settled by the second witness',r'In the May 9 solar residual, the principal gives a horizontal stroke and detached lower remnant before \(2.6\). The grey copy shows a complete vertical stroke crossing the horizontal, resolving the cell as \(+2.6\).'),
('A0012',567,'review_philosophical_566b_568a.tex','review_philosophical_566b_568a.tex',r'$1\frac{1}{\ObservedWollastonDenominator}$',r'$1\frac{1}{3}$','settled by the second witness',r'The load carried by Wollaston’s platinum wire has a damaged denominator in the principal. The grey copy gives two complete right-facing lobes, resolving the mixed number as \(1\frac{1}{3}\) Gran.'),
('A0013',590,'review_connaissance1816_586b_591.tex','review_connaissance1816_586b_591.tex',r'$\ObservedVenusFraction$',r'$\frac{1}{9}$','settled by the second witness',r'The fraction for the decrease of Venus’s mass has a filled, incomplete lower glyph in the principal. The grey copy distinctly shows numerator \(1\) and denominator \(9\), resolving the whole fraction as \(\frac{1}{9}\).'),
('A0014',597,'review_carlini1816_597_598a.tex','review_carlini1816_597_598a.tex',r'$1\frac{2}{\ObservedLibelleDenominator}$',r'$1\frac{2}{3}$','settled by the second witness',r'In the spirit-level displacement, the principal denominator is incomplete; the grey copy shows the full two-lobed \(3\) below numerator \(2\). The reading is \(1\frac{2}{3}\) Linien.'),
('A0015',602,'review_connaissance1818_600b_602a.tex','review_connaissance1818_600b_602a.tex',r'$= \pm \frac{1}{72\ObservedJupiterErrorMark}$',r'$= \pm \frac{1}{723}$','settled by the second witness',r'The final denominator digit after \(72\) in the probable-error expression is damaged in the principal. The grey copy shows a complete \(3\), resolving the displayed expression as \(=\pm\frac{1}{723}\).'),
('A0016',452,'fadenintervalle1823_450b_453a.tex','fadenintervalle1823_450b_453a.tex',r'$10\quad24.86$',r'$\SourceUncertain{10\quad24.86}{10\quad24.06}$','doubt kept',r'In the second true-distance row for wire I on October 23, the first decimal digit after \(24.\) has separated curved remnants in both collected copies. Neither gives a closed outline or central join sufficient to select \(0\) or \(8\). The current \(10\quad24.86\) remains displayed, with \(10\quad24.06\) explicit as its alternative; the note’s first-print value is an attribution, not an actual first-print reading in this check.'),
]
append_tsv('PLACES_ADDED_BY_RUN.tsv',{'id':'A0016','volume':'VI','scan page':'452','file (under repo/)':BASES['original']+'/sections/fadenintervalle1823_450b_453a.tex','line':'143','kind':'damaged digit explicitly qualified by translation source note','what the note says':r'Both wire1823_sources notices describe the first decimal digit of the second true distance for wire I on October 23 as damaged, retaining \(10\quad24.86\) and attributing \(10\quad24.06\) to the first printing.','note file':'repo/translations/volume_VI/english/sections/wire1823_sources.tex'})
known={r['path'] for r in csv.DictReader((OUT/'CHANGED_FILES.tsv').open(),delimiter='\t')}
changes=[]
for pid,pg,orig,target,before,after,outcome,evidence in DATA:
 for ed,base in BASES.items():
  relative=base+'/sections/'+(orig if ed=='original' else target)
  active=active_path(relative);raw=active.read_bytes();old=before.encode();new=after.encode()
  assert raw.count(old)==1,(pid,ed,raw.count(old))
  line=raw[:raw.index(old)].count(b'\n')+1
  dest=OUT/'repo'/relative;dest.parent.mkdir(parents=True,exist_ok=True)
  dest.write_bytes(raw.replace(old,new,1))
  ledger='CHANGES_ORIGINAL.tsv' if ed=='original' else ('CHANGES_EN.tsv' if ed=='english' else 'CHANGES_DE.tsv')
  row={'volume':'VI','scan page':str(pg),'file':'repo/'+relative,'line':str(line),'before':before,'after':after,'kind':'second-witness resolution' if outcome.startswith('settled') else 'explicit retained reading doubt','place':pid}
  row['what the scan shows' if ed=='original' else 'why']=evidence
  append_tsv(ledger,row)
  if 'repo/'+relative not in known:
   append_tsv('CHANGED_FILES.tsv',{'path':'repo/'+relative,'new or changed':'changed','why':'C3 VI bounded native/grey qualified-reading decision '+pid});known.add('repo/'+relative)
  changes.append({'id':pid,'edition':ed,'file':'repo/'+relative,'line':line,'before':before,'after':after})
 if outcome=='doubt kept':
  append_tsv('DOUBTS.tsv',{'volume':'VI','scan page':str(pg),'place':orig,'the readings the ink allows':after,'why it does not decide':evidence+' Both copies were independently opened by vi_pages and root.','place id':pid})
 else:
  append_tsv('VARIANTS.tsv',{'volume':'VI','scan page':str(pg),'place':orig,'principal visible':evidence.split('The grey')[0],'other witness':'IA:werkecarlf06gausrich, matched by scans_second/VI/GREY_MAP.tsv','other reading':evidence,'decision':'Apply the exact local fragment '+after+' in all three editions. The corresponding scan '+str(pg)+' native and grey crops were independently read by vi_pages and root.','place id':pid})
 add_place(pid,evidence,outcome,'carried into English and German','vi_pages',checked='root')
add_place('A0007',r'The first April 6 observation has raised \(s\) after \(45\), with a detached trace below it: dot-like in the principal and short-horizontal in the grey copy. The existing lower-rule construction preserves the visible trace in all three editions. Its literal contour needs no replacement.','right as it stands','nothing changed','vi_pages',checked='root')
case=OUT/'knowledge/CHEATSHEET/cases/G032';case.mkdir(parents=True,exist_ok=True)
(case/'qualified_exact_changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2)+'\n')
mf=case/'qualified_crop_manifest.json';m=json.loads(mf.read_text())
for row in m:row['actually opened by']=['vi_pages','root']
mf.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
event('C3-VI-QUALIFIED-INDEPENDENT-READINGS','vi_pages','Root independently opened all 21 G032 native/grey crops for A0007–A0015 and both scan 452 wire crops for A0016, as its delivered reading messages specify. Five grey-resolved literals and four explicit retained doubts have 27 exact edition-fragment rows. A0007 preserves its observed lower trace without an edit. No whole-page credit; SourceUncertain definitions are coordinated with vi_glyphs.')
print('Applied',len(changes),'exact fragments; A0007–A0016 recorded.')
