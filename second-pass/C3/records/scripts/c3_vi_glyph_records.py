#!/usr/bin/env python3
"""Record completed G031 readings and already-applied exact glyph edits."""
import collections,csv,hashlib,json,re
from pathlib import Path
from c3_records import ROOT,OUT,append_tsv,append_markdown,add_place,event,update_row,read_tsv
from c3_vi_glyphs_apply import ASTRO,ROW,PRIMARY,canonical
CASE=OUT/'knowledge/CHEATSHEET/cases/G031'
d=json.loads((CASE/'initial_glyph_inventory.json').read_text());app=json.loads((CASE/'glyph_applied_receipt.json').read_text());plan=json.loads((CASE/'section_native_plan.json').read_text());views=json.loads((CASE/'actual_native_views.json').read_text())
assert not any(r['id']in{p['id']for p in d['places']}for r in read_tsv('PLACES_DONE.tsv'))
quote="οὐ τύχης ἀλλ' ἀρετῆς εὐτυχούσης ἔργον"
shape={'β':'descending left stem and two right bowls','ϐ':'upper curl and closed lower loop','☊':'upper arch ending in two lower loops','☋':'lower arch ending in two upper loops','☍':'two open round ends linked by a rising diagonal','☽':'crescent body on the right, with both horns facing left','☿':'upper horns, middle loop and lower cross','♁':'circle below an upright cross','♃':'curved upper-left stroke meeting a crossed upright','♉':'circle with two upper horns','♍':'m-like upright group with a curled right tail','♒':'two horizontal zigzag rows','⚳':'upper curve opening left above a crossed stem at left','⚴':'pointed closed upper loop on a crossed upright stem','⚵':'star-shaped head on a crossed upright stem'}
witness={'β':[22,39,109],'ϐ':[12,22,39,93,112,125,253,271,345,351,449,493,630],'☊':[12,22,39,93,103,119,131,165,208,212,220,228,232,267,269,297,299,302,325,357,364,366,373,465,484],'☋':[93,220,366],'☍':[228,284,336,364],'☽':[504],'☿':[236],'♁':[208,215,224,238,349],'♃':[230,232,242,321,338,354],'♉':[407],'♍':[358,407],'♒':[358],'⚳':[167,212,230,232,233,234,242,254,284,338],'⚴':[167,227,232,254,284,286,302,319,326,354,356,373],'⚵':[255,264,265,269,307,376]}
primary_images={'β':['VI022-beta-definitions-native.png'],'ϐ':['VI022-beta-definitions-native.png'],'☊':['VI228-node-left-native.png'],'☋':['VI366-nodes-heading-native.png'],'☍':['VI228-opposition-complete-native.png'],'☽':['VI504-moon-complete-left-native.png'],'☿':['VI236-mercury-right-native.png'],'♁':['VI208-earth-table-right-native.png'],'♃':['VI230-ceres-jupiter-left-native.png'],'♉':['VI407-zodiac-right-native.png'],'♍':['VI358-zodiac-left-native.png'],'♒':['VI358-zodiac-left-native.png'],'⚳':['VI167-ceres-pallas-left-native.png','VI338-section-1-left-native.png','VI338-section-1-right-native.png'],'⚴':['VI167-ceres-pallas-left-native.png'],'⚵':['VI255-juno-complete-native.png']}
# Explicit second-read scope: root reported opening these exact native witnesses and specimens.
root_images=set(sum(primary_images.values(),[]))|{'VI167-ceres-pallas-right-native.png','VI515-greek-left-native.png','VI515-greek-right-native.png','VI109-all-beta-upper-left-native.png','VI109-all-beta-upper-right-native.png','VI109-all-beta-lower-left-native.png','VI109-all-beta-lower-right-native.png'}
root_receipt=[]
for n in sorted(root_images):
 f=CASE/n;assert f.exists();root_receipt.append({'image':str(f.relative_to(ROOT)),'SHA-256':hashlib.sha256(f.read_bytes()).hexdigest(),'second reader':'root','scope':'Actual native crop opening and contour reading reported directly to vi_glyphs in this session; no credit for other section witnesses.'})
for n in ['font_specimen/specimen.png','font_specimen/canonical.png']:
 f=CASE/n;root_receipt.append({'image':str(f.relative_to(ROOT)),'SHA-256':hashlib.sha256(f.read_bytes()).hexdigest(),'second reader':'root','scope':'Actual rendered font specimen opened; no native reading claim from this rendered image.'})
(CASE/'reported_root_second_readings.json').write_text(json.dumps(root_receipt,ensure_ascii=False,indent=2)+'\n')
# Complete the prepared-image flags from the explicit opened-image receipt.
opened={r['image']for r in views}
for name in ['native_crops.json','astro_native_crops.json','section_native_crops.json','late_section_crops.json','supplement_crops.json']:
 f=CASE/name;obj=json.loads(f.read_text())
 def walk(x):
  if isinstance(x,list):
   for y in x:walk(y)
  elif isinstance(x,dict):
   if 'image'in x:x['actually opened']=x['image']in opened
   for y in x.values():
    if isinstance(y,(dict,list)):walk(y)
 walk(obj);f.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
# Extend only the four actually newly distinguished VI glyph contracts.
fields=list(read_tsv('standards/NOTATION.tsv')[0]);existing={r['id']for r in read_tsv('standards/NOTATION.tsv')}
new=[('N319','Printed Taurus sign','Taurus','♉',4,'407'),('N320','Printed Virgo sign','Virgo','♍',2,'358;407'),('N321','Printed Aquarius sign','Aquarius','♒',1,'358'),('N322','Printed reflected Ceres sign','CeresReversed','⚳',13,'338')]
for sid,title,macro,c,count,leaves in new:
 assert sid not in existing
 r={k:''for k in fields};r.update({'id':sid,'sign as printed':title,'volumes with source encoding':'VI','one LaTeX form':'\\'+macro,'observed forms and body counts':json.dumps({'current VI \\'+macro:count}),'variants and lexical candidate counts':'{}','body counts by volume':json.dumps({'VI':{'\\'+macro:count}}),'deferred footnote definition counts':'{}','application condition':'Apply only to the actual native contour recorded in G031 and represented in the compiled font specimen.','print-verified example':('Scan338: upper curve opens right and crossed stem lies at right; all thirteen local Ceres signs were counted. The ordinary167/230 contour is mapped by exact horizontal reflection.'if sid=='N322'else'Scans '+leaves+': '+shape[c]+'. Actual primary and independent native/form readings are recorded in G031.'),'basis':'G031/case.md, actual_native_views.json, reported_root_second_readings.json and font_specimen/canonical.png; exact glyph_applied_receipt.json counterpart map.','example place':'VI native '+leaves,'distinctions preserved':('The reflected outline is obtained by the exact box map \\(x,y)\\mapsto(w-x,y)\\); its square is the identity and width, height and depth are unchanged.'if sid=='N322'else'The recorded contour and its orientation are retained by a semantic macro bound to the actually viewed DejaVu Sans glyph.'),'count meaning':'Current emitting VI body positions per edition under the bounded glyph transaction; definitions and unchanged quoted Greek are counted separately.'})
 # Use ordinary LaTeX delimiters for the reflection statement.
 if sid=='N322':r['distinctions preserved']=r'The reflected outline is obtained by the exact box map \((x,y)\mapsto(w-x,y)\); its square is the identity and width, height and depth are unchanged.'
 append_tsv('standards/NOTATION.tsv',r)
std={r['id']:r for r in read_tsv('standards/NOTATION.tsv')}
for sid,addition in [('N101',r' C3 Volume VI: the existing 51 ordinary-beta body tokens and their binding remain unchanged. The native-approved canonical mapping adds 43 ApproxBeta uses and the sixteen ordinary printed betas on109, producing110 canonical body \beta atoms per edition. G031 preserves exact source mappings and actual specimens.'),('N102',r' C3 Volume VI:132 observed curled-head, closed-loop beta body positions per edition use \varbeta with the actually rendered FreeSerif glyph; the sixteen ordinary forms on109 map to \beta. G031 records selected native section witnesses and the exact132-position source map, without claiming native occurrence-by-occurrence reading of all132.')]:
 r=std[sid];updates={'basis':r['basis']+addition}
 if sid=='N102'and'VI'not in r['volumes with source encoding'].split('; '):updates['volumes with source encoding']=r['volumes with source encoding']+'; VI'
 update_row('standards/NOTATION.tsv','id',sid,updates)
# Link every notation row to its specific family IDs; body counts are exact changed source sites.
family_ids=collections.defaultdict(list)
for p in d['places']:
 cp=int(re.search(r'U\+([0-9A-F]+)',p['what the record says']).group(1),16);family_ids[chr(cp)].append(p['id'])
byorig={r['file']:r for r in plan}
leaf_orig={r['source leaf']:r['file']for r in d['original']['emitting locations']}
groups=collections.defaultdict(list)
for r in app['changes']:
 if r['kind']in('notation','glyph correction'):groups[(r['edition'],r['file'],r['payload'],r['after'])].append(r)
for (ed,file,c,newform),rows in groups.items():
 original_sections={leaf_orig[r['source leaf']]for r in rows}
 selected=sorted({n for s in original_sections for n in byorig.get(s,{'leaves':witness[c]})['leaves']})
 sid='N101'if newform==r'\beta'else'N322'if newform==r'\CeresReversed'else ROW[c]
 append_tsv('NOTATION_APPLIED.tsv',{'volume':'VI','edition':ed,'section':file+'; exact original section correspondence in G031','printed sign':('reflected Ceres: upper curve opens right, crossed stem right'if sid=='N322'else'ordinary beta: descending left stem and two right bowls'if sid=='N101'else shape[c]),'the scan pages looked at':';'.join(map(str,selected)),'the LaTeX form':newform,'the row of NOTATION.tsv':sid,'occurrences changed':str(len(rows)),'place ids':';'.join(family_ids[c])})
# Definitions are a separate physical scope from emitting body calls.
for ed in ['original','english','german']:
 for c in ROW:
  rows=[r for r in app['changes']if r['edition']==ed and r['payload']==c and r['kind']not in('notation','glyph correction')]
  if rows:
   append_tsv('NOTATION_APPLIED.tsv',{'volume':'VI','edition':ed,'section':'Shared/font and scoped alias definitions; exact physical files and fragments in G031/glyph_applied_receipt.json','printed sign':shape[c]+'; definitions counted separately from body uses','the scan pages looked at':';'.join(map(str,witness[c])),'the LaTeX form':r'\beta'if c=='β'else r'\varbeta'if c=='ϐ'else'\\'+ASTRO[c],'the row of NOTATION.tsv':ROW[c],'occurrences changed':str(len(rows)),'place ids':';'.join(family_ids[c])})
# One exact, distinct evidence statement for every provided place.
for p in d['places']:
 file=p['file (under repo/)'];ed='original'if'original-language'in file else'English'if'/english/'in file else'German';c=chr(int(re.search(r'U\+([0-9A-F]+)',p['what the record says']).group(1),16))
 if c not in ROW:
  positions=[i+1 for i,ch in enumerate(quote)if ch==c];words=[w for w in quote.split()if c in w]
  evidence=f"The {ed} quotation on515 retains the textual letter {c} at character positions {','.join(map(str,positions))} in the exact displayed Greek phrase; its local words are {'; '.join(words)}. Both actual native quotation halves show the accents and apostrophe in context. This census entry refers to line{p['line']} of {Path(file).name}; no mathematical replacement is made. The shared font switch is recorded once under P0329."
  add_place(p['id'],evidence,'right as it stands','nothing changed','vi_glyphs',checked='root')
 else:
  counts=d['original']['emitting counts by payload'][c];location=('the source definition at line'+p['line']+' of '+Path(file).name)if not p['scan page']or p['scan page']in('226','229','249')else('the listed scan'+p['scan page']+' source location, line'+p['line']+' of '+Path(file).name)
  evidence=f"For the {ed} entry at {location}, actual native form witnesses {','.join(map(str,witness[c]))} show {shape[c]}. The family has{counts} emitting positions per edition in the exact active input graph; selected section readings are recorded in G031, with no whole-page or unviewed occurrence credit. "
  if c=='ϐ':evidence+=r'The sixteen native109 positions have descending-stem ordinary beta and now use \beta; the remaining132 selected-family positions use the rendered FreeSerif \varbeta. '
  elif c=='⚳':evidence+=r'Thirteen native338 signs have the reflected orientation and use \CeresReversed under the exact horizontal box reflection; the remaining140 positions use \Ceres. '
  elif c=='β':evidence+=r'The43 inherited ApproxBeta uses map to canonical \beta while its existing binding and51 earlier direct uses remain unchanged. '
  else:evidence+='The exact counterpart map uses \\'+ASTRO[c]+'. '
  primary=PRIMARY[c];evidence+=f"Physical edits for this family are accounted once under {primary}; this entry is the individual census locator {p['id']}. Root independently read the recorded representative form witnesses and the rendered font structure."
  translations='carried into English and German'if p['id']==primary else'nothing changed'
  add_place(p['id'],evidence,'notation applied',translations,'vi_glyphs',checked='root')
(CASE/'case.md').write_text(r'''# G031 — Volume VI printed glyphs and free font bindings

## Scope and actual readings

This case settles the93 provided literal-glyph notation places in Volume VI. The original source graph contains859 emitting glyph sites, with the same counterpart count in each translation. The exact31 letters in the Greek quotation on515 remain textual Greek, with their accents and apostrophe preserved. The other828 sites carry the beta or astronomical forms listed in the exact inventory.

The native decision is section by section:47 original physical section files, with63 selected source leaves. Two further table leaves233–234 were opened to verify their printed column order and glyph contours while constructing the exact counterpart permutation. `actual_native_views.json` records111 actual native image openings, including explicit failed locator crops that receive no target-glyph credit. The selected native witnesses establish the section form. Only the sixteen beta positions on109 and thirteen reflected-Ceres positions on338 are described as complete bounded occurrence readings. No whole page receives reading credit.

## Bounded corrections

On109 every one of the sixteen specified beta signs has a descending left stem and two right bowls. The four complete native bands were read by vi_glyphs and independently by root. The prior `ObservedBeta` calls at exactly these sites become \(\beta\).

On338 thirteen Ceres signs have an upper curve opening right and a crossed stem on the right. Both full native halves were read by vi_glyphs and root. The normal167/230 form opens left and has its crossed stem at left. The reflected font outline is defined by the exact map \((x,y)\mapsto(w-x,y)\) in a box of width\(w\). Applying it twice gives\((x,y)\); width, height and depth are unchanged. The actual compiled specimen was opened by both readers before application.

## Fonts and canonical source map

The astronomical font is DejaVu Sans, whose thirteen actual rendered forms were compared with native forms. The latitude font is GNU FreeSerif. Its variant beta has an upper curl and closed lower loop; the actual rendered ordinary and variant forms were viewed separately. The existing mathematical \(\beta\) binding is preserved and was also rendered and compared. The43 inherited `ApproxBeta` sites and the sixteen ordinary109 sites use canonical \(\beta\);132 remaining `ObservedBeta` sites use \(\varbeta\). The51 earlier direct \(\beta\) atoms remain outside every changed source span.

The exact astronomical controls are \(\AscendingNode\), \(\DescendingNode\), \(\Opposition\), \(\MoonLeft\), \(\Mercury\), \(\Earth\), \(\Jupiter\), \(\Taurus\), \(\Virgo\), \(\Aquarius\), \(\Ceres\), \(\Pallas\), \(\Juno\), plus the scoped \(\CeresReversed\). New standard rowsN319–N322 record Taurus, Virgo, Aquarius and the reflected Ceres form. Unicode names are locators; the native contours and actual font specimens supply the form evidence.

Each edition receives554 body token/wrapper changes. Existing canonical node calls remain in place and receive the shared glyph/font binding. Across all three editions the transaction has1768 physical source fragments in153 files:1662 body fragments,99 scoped aliases/definitions,4 font switches and3 shared support blocks. Those blocks also define `SourceUncertain` with the exact displayed-first-argument contract needed by the already completed G032 qualified marks.

The counterpoint mapping contains1718 original-to-target site pairs. On233–234 the original stores table cells by row, and the targets store the two columns in separate minipages. The explicit216-entry pair receipt maps each glyph to its exact cell and atom index. Its projection deletes only whitespace and explicit horizontal-glue commands, preserving every numeral, operator, prime, superscript and glyph atom; raw strings are retained. The source layout itself is not altered by this glyph transaction.

## Evidence and bounds

- `initial_glyph_inventory.json`: original/target physical definitions and emitting sites before the bounded glyph pass.
- `section_native_plan.json`, `actual_native_views.json`: selected sections and actual image/hash findings.
- `reported_root_second_readings.json`: only the native and rendered images root actually reported opening.
- `font_glyph_census.json`, `font_specimen/specimen.png`, `font_specimen/canonical.png`: font-file identity and actual rendered glyphs.
- `glyph_applied_receipt.json`: every exact old/new source fragment, live output hash, inverse, and counterpart pair.
- `tables233_234_counterpart_map.json`: explicit table-cell permutation.

The free font archive is GNU's `https://ftp.gnu.org/gnu/freefont/freefont-ttf-20120503.zip` (SHA-256 `7c85baf1bf82a1a1845d1322112bc6ca982221b484e3b3925022e25b5cae89af`). The used FreeSerif.ttf has SHA-256 `658563c732eafdc851de2b3f38b27d0afcde5674b2f93440971b9693438c6494`. The full source archive remains outside the deliverable crops. Actual font rendering is part of this case; the final volume build and marked-region PDF comparisons remain the release step.
'''.replace('counterpoint mapping','counterpart mapping'),encoding='utf-8')
append_tsv('knowledge/CHEATSHEET/CASES.tsv',{'case':'G031','volume':'VI','scan page':'12–630 selected glyph witnesses; exact63-leaf plan plus233–234 tables','printed page':'native scan provenance in manifests','kind':'literal glyphs, fonts, ordinary/variant beta and reflected Ceres','files':'cases/G031/case.md; cases/G031/actual_native_views.json; cases/G031/glyph_applied_receipt.json','decision':'Canonical section form mapping; sixteen ordinary betas on109 and thirteen reflected Ceres signs on338 per edition; exact Greek quotation preserved; free vector fonts actually rendered','checked by':'root: specified representative native forms, complete109 scope,338 halves and font specimens','written by':'vi_glyphs'})
append_markdown('knowledge/CHEATSHEET/INDEX.md','\n- [G031 — Volume VI printed glyphs and free fonts](cases/G031/case.md):93 literal-glyph places; selected section witnesses, sixteen ordinary-beta corrections, thirteen reflected Ceres signs and exact original/target atom maps.\n')
event('C3-VI-G031-NATIVE-DECISIONS','vi_glyphs','Completed93 individual literal-glyph place records from the actual native form readings and already-applied exact source map. The native receipt lists111 actual images, including explicitly unsuccessful locators;63 selected section leaves plus233/234 table contexts. Root second-read scope is precisely listed, with no unviewed occurrence or whole-page credit.','targeted proof check')
print('recorded',len(d['places']),'places; new standards N319–N322')
