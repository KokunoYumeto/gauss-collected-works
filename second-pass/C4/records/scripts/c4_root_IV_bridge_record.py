#!/usr/bin/env python3
"""Record root's completed 14 December IV bounded PDF comparisons.

This records already performed human-visible views; it is not a review engine.
PDF/render identities are checked before the record is written.
"""
from pathlib import Path
from collections import Counter
import json,hashlib,datetime
R=Path('/workspace/scratch/416287173397/work')
WHO='GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker root'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((R/'_hexagon_IV_coverage/root_bridge_render_manifest.json').read_text())
diagnostic=json.loads((R/'_hexagon_IV_coverage/whole_reference_diagnostic.json').read_text())
notes={
 'sixth_en':('superficies_227.tex',13,13,r'Both actual views show the intact expression \(\pm\tfrac16\Delta\), with numerator, denominator and bar distinct, in the sentence giving the pyramid volume. No number is missing.'),
 'sixth_de':('superficies_227.tex',13,13,r'Both actual views show \(\pm\tfrac16\Delta\), with the intact fraction bar, before the line-end break of allgemein. The slightly different surrounding text flow does not alter the formula.'),
 'half_en':('superficies_259.tex',10,16,r'Both actual views show the area expansion beginning \(\sigma=\tfrac12 p(q-q^{\prime})\{1-\tfrac16f^0(\cdots)\}\). The half, sixth and sixtieth fractions are visibly intact.'),
 'half_de':('superficies_257.tex',2,5,r'Both actual views show \(r\cos\psi=\tfrac12\mathord{.}\frac{\mathrm d rr}{\mathrm d q}\), and the following expansion has the same half coefficient. The fraction bar, numerator and denominator remain clear.'),
 'third_fifth_en':('superficies_261.tex',5,16,r'Both actual views show the expansions of \(\cos A^*-\cos A\) and \(A^*-A\). Their \(\tfrac13 f^0\) and \(\tfrac15h^0\) coefficients retain the same numerators, denominators and bars; the surrounding primes and other coefficients are distinct.'),
 'third_de':('superficies_261.tex',5,7,r'Both actual views show the beginning of \(\cos A^*-\cos A\), including the intact coefficient \(\tfrac13f^0\). Minor prose reflow changes the vertical position only.'),
 'ninth_en':('geodaesie1_274.tex',18,18,r'Both actual views show \(3600(\tfrac{\pi}{180})^2=\tfrac19\pi\pi\). The ninth is a stacked fraction in both, not the integer nineteen.'),
 'products_en':('geodaesie2_331.tex',5,5,r'Both actual views of the complete \(G\) row show the same three relevant numerators \(ff^{\prime}g^{\prime}\), \(fg^{\prime}g^{\prime\prime}\), and \(ffg^{\prime\prime\prime}\), over \(12g,12g,24g\), respectively. All primes, product letters and fraction bars remain visible.'),
 'products_de':('geodaesie2_331.tex',5,5,r'The whole-volume, independent reference and final part views all show the complete \(G\) row. In particular \(ff^{\prime}g^{\prime}/(12g)\), \(fg^{\prime}g^{\prime\prime}/(12g)\), and \(ffg^{\prime\prime\prime}/(24g)\) have the same factors and distinct primes. Joining or separating adjacent base-letter tokens explains the five-f/two-g counter class; no product factor disappears.'),
 'non_spherical_en':('superficies_262.tex',41,41,'Both actual views show non- at the end of one line and spherical at the beginning of the next. The whole-volume spelling lexicon contains nonspherical elsewhere and therefore joins these pieces; the IV.4 selected-source lexicon does not, so it leaves non and spherical as two tokens. The literal source and displayed wording are identical.'),
 'front_title_en':(None,None,None,'The two views show the inherited title Carl Friedrich Gauss above Works, Volume IV and the observation-theory title. This is a genuine edition title, not a removable running header; its words remain counted.'),
 'front_title_de':(None,None,None,'The paired views show the inherited German volume and observation-theory title. This top-of-page title belongs to retained edition front matter, not running furniture; its words remain counted.'),
}
for case in manifest:
 for v in case['views']:
  assert sha(R/v['PDF'])==v['PDF_sha256']
  assert sha(R/v['png'])==v['png_sha256']
 stem,start,end,description=notes[case['case']]
 case.update(actual_view=True,read_by=WHO,what_was_seen=description)
 if stem:
  path=R/'out/repo/translations/volume_IV'/case['language']/'sections'/stem
  case.update(source_file=str(path.relative_to(R)),source_file_sha256=sha(path),source_lines=[start,end],source_text='\n'.join(path.read_text().splitlines()[start-1:end]))
 sheet=R/f"_hexagon_IV_coverage/views/{case['case']}_paired.png"
 case['paired_comparison_sheet']={'path':str(sheet.relative_to(R)),'sha256':sha(sheet),'storage':'scratch only; reproducible from the two or three bounded views'}
def group(reason,vector,cases):return dict(reason=reason,reference_minus_whole_tokens=vector,evidence_cases=cases)
groups={
 'original':[],
 'english':[
  group(r'Net five split half-fraction aliases: \(\tfrac12\); this coefficient is a net counter balance, not a count of physical changed occurrences.',{'12':-5,'1':5,'2':5},['half_en']),
  group(r'Net one split ninth-fraction alias: \(\tfrac19\).',{'19':-1,'1':1,'9':1},['ninth_en']),
  group(r'Net one joined sixth-fraction alias: \(\tfrac16\).',{'1':-1,'6':-1,'16':1},['sixth_en']),
  group(r'Net one joined third-fraction alias: \(\tfrac13\).',{'1':-1,'3':-1,'13':1},['third_fifth_en']),
  group(r'Net one joined fifth-fraction alias: \(\tfrac15\).',{'1':-1,'5':-1,'15':1},['third_fifth_en']),
  group('Selected-source lexicon difference when normalizing the identical printed non-/spherical line break.',{'nonspherical':-1,'non':1,'spherical':1},['non_spherical_en']),
  group(r'Adjacent base-letter extraction joins in the three displayed products \(ff^{\prime}g^{\prime}\), \(fg^{\prime}g^{\prime\prime}\), \(ffg^{\prime\prime\prime}\).',{'ff':-1,'fg':-1,'ffg':-1,'f':5,'g':2},['products_en'])],
 'german':[
  group(r'Net twelve split half-fraction aliases: \(\tfrac12\); net balance only, not a physical occurrence count.',{'12':-12,'1':12,'2':12},['half_de']),
  group(r'Net one joined sixth-fraction alias: \(\tfrac16\).',{'1':-1,'6':-1,'16':1},['sixth_de']),
  group(r'Net one split third-fraction alias: \(\tfrac13\).',{'13':-1,'1':1,'3':1},['third_de']),
  group(r'Adjacent base-letter extraction joins in the three displayed products \(ff^{\prime}g^{\prime}\), \(fg^{\prime}g^{\prime\prime}\), \(ffg^{\prime\prime\prime}\).',{'ff':1,'fg':1,'ffg':1,'f':-5,'g':-2},['products_de'])]
}
whole_reference={}
clean=lambda c:{k:v for k,v in c.items() if v}
for lang,d in diagnostic.items():
 expected=Counter()
 for g in groups[lang]:expected.update(g['reference_minus_whole_tokens'])
 actual=Counter(d['references_only']);actual.subtract(d['whole_only'])
 assert clean(expected)==clean(actual),(lang,expected,actual)
 assert sum(expected.values())==d['reference_words']-d['whole_words']
 whole_reference[lang]={'whole_PDF_SHA256':d['whole_PDF_SHA256'],'whole_words':d['whole_words'],'reference_words':d['reference_words'],'groups':groups[lang],'unexplained_residuals':[],'exact_balance_verified':True}
out={'volume':'IV','UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'reviewer':WHO,
 'scope':'Whole-volume to independent source-only references. Twenty-five actual bounded PDF views across twelve cases, including one final-part product comparison. These are final-PDF/formula-layout readings, not native scans or whole-source-page credit. Net fraction-class coefficients describe exact signed token residuals, not physical occurrence counts. Exact printed-TeX partition proofs independently protect body preservation.',
 'status':'pass','cases':manifest,'whole_reference':whole_reference,
 'non_spherical_normalization_detail':{'whole':'The explicit line-end hyphen at whole English267 joins non and spherical because the whole-source lexicon includes nonspherical in anzeigen_curvas_351.tex:12.','reference':'The IV.4 selected source contains non-spherical but no unhyphenated nonspherical, so the same line-end pieces at reference78 remain two tokens.','body_change':False},
 'limits':'No mathematical correctness or native-ink reading is asserted by these PDF comparisons; no edition source or PDF was changed.'}
dst=R/'out/hexagon/IV_evidence/root_bridge_findings.json';dst.parent.mkdir(exist_ok=True)
dst.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(str(dst.relative_to(R)),sha(dst),'bytes',dst.stat().st_size)
