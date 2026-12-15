"""Register the two bounded native130 findings; preserve every printed form."""
from pathlib import Path
import collections,hashlib,json
import c3_records as r

ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'out'
CASE=OUT/'knowledge/CHEATSHEET/cases/G035'
r.WHO='GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 for name in ['root_read.json','native130_independent.json','root_two_year_read.json','two_year_independent.md','exact_checks.json','counterparts.json','case.md']:
  assert (CASE/name).is_file(),name
 assert json.loads((CASE/'exact_checks.json').read_text())['all_assertions_passed']
 for row in json.loads((CASE/'counterparts.json').read_text()):
  assert sha(OUT/'repo'/row['source'])==row['sha256']
 specs=[
  dict(id='A0033',statement='C4-IV130-BOND-YIELD',checker='restore',kind='printed denominator error in annual coupon rate',
   reading=r'The principal native leaf130, printed page125, gives coupon \(4\tfrac12\), explicitly chooses purchase amount \(104\), and prints the resulting rate as \(4\tfrac{17}{32}\), followed by nicht ganz \(4\tfrac13\) percent. Root and restore independently read the clear denominator \(32\). The original and both translations faithfully retain the printed fraction.',
   claim=r'At the expressly selected price \(104\) per face value \(100\), an annual coupon \(4\tfrac12\) is said to yield \(4\tfrac{17}{32}\) percent, or not quite \(4\tfrac13\).',
   evidence=r'Exact arithmetic gives \(100(9/2)/104=225/52=4+17/52\). The adjacent bound is consistent with that rate because \(13/3-225/52=1/156>0\), while the printed rate instead satisfies \(145/32-13/3=19/96>0\). Root and restore independently checked the native ink and exact fractions; G035 retains both readings.',
   repair=r'The mathematical correction is \(4\tfrac{17}{52}\) percent for the chosen price. This correction belongs only to the finding; keep the printed denominator \(32\) in all three texts. The calculation concerns the annual coupon-to-purchase-price rate only.'),
  dict(id='A0034',statement='C4-IV130-TWO-YEAR-RETURN',checker='vi_english',kind='printed two-year return inconsistent with the stated price model',
   reading=r'The native sentence says redemption at par after \(2\) years leaves in der Wirklichkeit nur zusammen \(4\tfrac23\) percent, or \(2\tfrac13\) for one year, explicitly excluding collection costs. Root and vi_english independently read both clear fraction denominators \(3\); no approximation marker appears in the sentence. Its preceding text explicitly selects \(104\) and the annual coupon \(4\tfrac12\). All three editions retain these printed figures.',
   claim=r'For the chosen purchase \(104\), annual coupon \(4\tfrac12\) and par redemption after two years, the text gives only \(4\tfrac23\) percent total and \(2\tfrac13\) for one year, excluding collection costs.',
   evidence=r'For two complete coupons and redemption \(100\), the simple total is \(100(100+2(9/2)-104)/104=125/26\) percent, and its annual arithmetic average is \(125/52\) percent. They exceed the printed numbers by \(11/78\) and \(11/156\) percentage points. Even the admissible cost \(104.01>104\) gives \(49900/10401=14/3+454/3467>14/3\). For these cash flows the printed upper total requires \(C\ge16350/157\), a threshold not given. The shortcut \(2(4+1/3)-4=4+2/3\) reproduces the print but rounds the coupon rate and mixes percentage denominators; it is a possible explanation, not a source-stated convention.',
   repair=r'Under the expressly selected \(104\) model, the exact simple total is \(4\tfrac{21}{26}\) percent and its annual arithmetic average is \(2\tfrac{21}{52}\) percent. Preserve both printed fractions. This finding is conditional on two complete coupons and par redemption, without collection costs; it does not assert authorial intent, unspecified historical cost/payment-date arrangements or a compound annual yield.')]
 already={row['id'] for row in r.read_tsv('PLACES_ADDED_BY_RUN.tsv')}
 assert not already.intersection(s['id'] for s in specs),'Already recorded'
 source='original-language/volume-IV/sections/witwen_130.tex'
 evidence_files='knowledge/CHEATSHEET/cases/G035/case.md; root_read.json; native130_independent.json; root_two_year_read.json; two_year_independent.md; verify.py; exact_checks.json; counterparts.json'
 for s in specs:
  r.append_tsv('PLACES_ADDED_BY_RUN.tsv',{'id':s['id'],'volume':'IV','scan page':'130','file (under repo/)':source,'line':'4','kind':'printed numerical finding discovered during Hexagon review','what the note says':s['reading'],'note file':'out/knowledge/CHEATSHEET/cases/G035/case.md'})
  r.append_tsv('PLACES_DONE.tsv',{'id':s['id'],'volume':'IV','scan page':'130','file (under repo/)':source,'line':'4','what the scan shows':s['reading'],'outcome':'source slip kept as printed','translations':'nothing changed','read by':'root','checked by':s['checker']})
  r.append_tsv('SOURCE_SLIPS.tsv',{'volume':'IV','scan page':'130','line':'4','what is printed':s['claim'],'what the context requires':s['repair'],'why':s['evidence'],'file':source,'evidence':evidence_files,'checked by':'root; '+s['checker'],'place id':s['id']})
  ev=[s['statement']+'-NATIVE-root',s['statement']+'-NATIVE-'+s['checker'],s['statement']+'-EXACT-root',s['statement']+'-EXACT-'+s['checker']]
  r.append_tsv('SOURCE_FINDINGS.tsv',{'id':s['statement'],'source and version':'C. F. Gauss, Werke IV, Göttingen1873, edited by Ernst Schering; principal GDZ PPN236005081; supplied native archive SHA-25621058456f765502c250b7f1c5e526a4b390177b2fce6e8da73bbbb30c0cf8590','locator':f"Native leaf130, printed page125; {source}:4; English witwen_I_B.tex:44; German witwen_I_B.tex:43; place {s['id']}",'claim':s['claim'],'kind':s['kind'],'evidence':s['evidence'],'repair and scope':s['repair'],'check events':'; '.join(ev)})
  r.event(ev[0],'root',s['reading']+' Bounded native reading only; no whole-page credit.')
  second='native130_independent.json' if s['id']=='A0033' else 'two_year_independent.md'
  r.event(ev[1],s['checker'],'Independent actual native reading confirms the printed figures and immediate context. Exact source, image, crop and locator evidence is retained in G035/'+second+'. No whole-page credit.')
  r.event(ev[2],'root',s['evidence']+' Reproducible exact Fraction certificate: G035/verify.py and exact_checks.json.','computation or formal certificate')
  r.event(ev[3],s['checker'],'Independent exact arithmetic and qualified scope are retained in G035/'+second+'. The printed values are preserved.','independent re-proof')
 done=r.read_tsv('PLACES_DONE.tsv');iv=[row for row in done if row['volume']=='IV'];counts=collections.Counter(row['outcome'] for row in iv)
 r.update_row('PROGRESS_C3.tsv','volume','IV',{'places':str(len(iv)),'outcomes with their counts':'; '.join(f'{k}: {v}' for k,v in sorted(counts.items())),'checkpoint':'C3 checkpoint10 contains the released three editions. C4 checkpoint05 is the next scheduled archive of two new native130 findings and the nine reviewed Hexagon parts.'})
 r.append_tsv('knowledge/CHEATSHEET/CASES.tsv',{'case':'G035','volume':'IV','scan page':'130','printed page':'125','kind':'annual-rate denominator slip and bounded two-year-return mismatch','files':'cases/G035/case.md; cases/G035/root_read.json; cases/G035/native130_independent.json; cases/G035/root_two_year_read.json; cases/G035/two_year_independent.md; cases/G035/exact_checks.json','decision':'Retain A0033/A0034 as printed. Exact coupon and simple redemption calculations are qualified by the stated price/cash-flow assumptions; an inferred shortcut is explicitly distinguished from the source wording.','checked by':'root and restore (first native/arithmetic); root and vi_english (second native/arithmetic)','written by':'root'})
 r.append_markdown('knowledge/CHEATSHEET/INDEX.md','\n- [G035 — Volume IV widows’ fund rate and redemption calculation](cases/G035/case.md): A0033/A0034, independent native readings and exact rational checks under explicit assumptions; every printed figure retained.\n')
 r.append_markdown('OPEN_DECISIONS.md','\n### C4 Volume IV additional native130 findings, 2026-12-14\nA0033 and A0034 arose from the required Hexagon review. Root/restore independently read the printed annual coupon rate; root/vi_english independently read the two-year redemption sentence. The principal ink is clear. G035 proves the denominator slip and the separate qualified numerical mismatch under the chosen104 price and two-coupon/par-redemption model. It gives a strict-cost counterexample and labels the possible mixed-denominator shortcut as an inference. All three current editions faithfully preserve the print, so no artificial source or translation change is made. The findings and exact evidence are registered. No whole-page credit is added.\n')
 p=OUT/'README.md';text=p.read_text();text=text.replace('473 recorded decisions among 2253 provided and added places (2221 provided, 32 added)','475 recorded decisions among 2255 provided and added places (2221 provided, 34 added)')
 text=text.replace('The two inherited VI target-preservation cases','Volume IV now has 28 settled places: A0033/A0034 retain the native130 printed annual-rate and redemption figures, with independent native readings and carefully bounded exact arithmetic in G035. The two inherited VI target-preservation cases',1);p.write_text(text)
 print(json.dumps({'new_places':[s['id'] for s in specs],'IV_places':len(iv),'all_recorded':len(done),'total_places':2221+len(r.read_tsv('PLACES_ADDED_BY_RUN.tsv'))}))

if __name__=='__main__':main()
