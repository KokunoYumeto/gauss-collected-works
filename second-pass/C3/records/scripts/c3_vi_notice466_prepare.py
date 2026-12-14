import sys,re,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from c3_records import active_path
case=Path('out/knowledge/CHEATSHEET/cases/G032')
p=active_path('original-language/volume-VI/edition-20261114/sections/observations1827_1830_466b_467.tex');s=p.read_text();body=s[:s.index('\\GaussVIGathering')].rstrip()+'\n'
body=body.replace('$13\\;41\\;34.8$','$-13\\;41\\;34.8$').replace('$13\\;45\\;6.0$','$-13\\;45\\;6.0$')
oldparagraph=next(l for l in body.splitlines() if l.startswith('Hier meine bisherigen'))
oldafter=next(l for l in body.splitlines() if l.startswith('Die $0'))
oldintro='Ich übersende Ihnen ferner hier meine Ceresbeobachtungen.'
new={
 'english':{
 'heading':'OBSERVATIONS.',
 'citation':'Astronomische Nachrichten Vol. VII. No. 145. p. 15. September 1828.',
 'date':'[\\textsc{Gauss} to \\textsc{Schumacher.}]\\quad 1827 Oct. 11.',
 'paragraph':r'Here are the \emph{solar zenith distances} I have obtained so far, corrected only for refraction. The next column gives the parallax (calculated for the center, or rather taken from the completed column in the Hülfstafeln for 1821; it is more accurate to take it for the limb observed, but the difference is only $\pm0\'\'03$ and cancels out), then the declination computed using the altitude of the pole $51^\circ31\'48\'\'$ and the solar semidiameter from the Hülfstafeln for 1821, then the difference from the Hülfstafeln, and finally the difference on setting $\mathrm{d}r=-0\'\'77$, as all the observations indicate.',
 'after':r'The $0\'\'77$ by which I must reduce the solar semidiameter may perhaps depend in part on an individual element in judging the bisection of the interval between the wires, where one half is bright and the other dark.',
 'intro':'I also send you my observations of Ceres here.',
 },
 'german':{
 'heading':'BEOBACHTUNGEN.',
 'citation':'Astronomische Nachrichten Band VII. Nr. 145. Seite 15. September 1828.',
 'date':'[\\textsc{Gauss} an \\textsc{Schumacher.}]\\quad 1827 Oct. 11.',
 'paragraph':r'Hier sind meine bisherigen \emph{Sonnenzenitdistanzen}, die nur um die Refraktion korrigiert sind. In der nächsten Spalte steht die Parallaxe (sie ist für das Zentrum berechnet, genauer gesagt der ausgefüllten Spalte der Hülfstafeln 1821 entnommen; es ist genauer, sie für den beobachteten Rand zu nehmen, doch der Unterschied beträgt nur $\pm0\'\'03$ und gleicht sich aus), dann die Deklination, die mit der Polhöhe $51^\circ31\'48\'\'$ und dem Sonnenhalbmesser aus den Hülfstafeln von 1821 berechnet ist, dann die Differenz zu den Hülfstafeln und schließlich die Differenz, wenn man, wie sich aus allen Beobachtungen ergibt, $\mathrm{d}r=-0\'\'77$ setzt.',
 'after':r'Die $0\'\'77$, um die ich den Sonnenhalbmesser vermindern muss, hängen vielleicht zum Teil davon ab, dass beim Urteil über die Halbierung des Fadenintervalls, bei dem eine Hälfte hell und die andere dunkel ist, etwas Individuelles einfließt.',
 'intro':'Ich übersende Ihnen hier außerdem meine Ceresbeobachtungen.',
 }}
# Strings above use escaped apostrophes solely for Python source readability.
for ed,d in new.items():
 for k in ['paragraph','after']:d[k]=d[k].replace("\\'","'")
 result=body
 result=result.replace('Astronomische Nachrichten Band VII. Nr. 145. Seite 15. 1828 September.',d['citation']).replace('[\\textsc{Gauss} an \\textsc{Schumacher.}]\\quad 1827 Oct. 11.',d['date'])
 result=result.replace(oldparagraph,d['paragraph']).replace(oldafter,d['after']).replace(oldintro,d['intro'])
 if ed=='english':result=result.replace(' M. Z.',' M. T.')

 maths=lambda t:re.findall(r'\$([^$]*)\$',t)
 assert len(result.splitlines())==len(body.splitlines())
 assert maths(result)==maths(body),(ed,maths(result),maths(body))
 out=case/f'A0017_{ed}_draft.tex';out.write_text(result)
 print(ed,len(result),len(maths(result)),hashlib.sha256(out.read_bytes()).hexdigest())
manifest=json.loads((case/'A0017_crop_manifest.json').read_text())
for r in manifest:r['actually opened']=True;r['read by']='vi_pages'
(case/'A0017_crop_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
# Inspect active and inherited target files for exact distinctive source-table anchors.
needles=[r'48\;32\;42.39',r'55\;33\;0.97',r'11\;28\;31.9',r'native-466-letter','Sonnenzenithdistanzen']
search=[]
for ed in ['english','german']:
 base=Path('repo/translations/volume_VI')/ed;overlay=Path('out/repo/translations/volume_VI')/ed
 names={str(f.relative_to(base)) for f in base.rglob('*.tex')}
 if overlay.exists():names|={str(f.relative_to(overlay)) for f in overlay.rglob('*.tex')}
 for rel in sorted(names):
  q=overlay/rel if (overlay/rel).exists() else base/rel;t=q.read_text()
  hit=[n for n in needles if n in t]
  if hit:search.append({'file':str(q),'needles':hit})
 print(ed,'active files searched',len(names))
assert not search,search
(case/'A0017_preparation.json').write_text(json.dumps({'source':str(p),'source SHA-256':hashlib.sha256(p.read_bytes()).hexdigest(),'missing original scope':'lines 1–44; the complete notice is on scan 466; scan 467 begins the separate 1829 Ceres notice','native images actually opened':manifest,'distinctive search needles':needles,'active target hits':search,'math spans per restored target':len(maths(body)),'proposed original corrections':[{'line':39,'before':r'$13\;41\;34.8$','after':r'$-13\;41\;34.8$'},{'line':40,'before':r'$13\;45\;6.0$','after':r'$-13\;45\;6.0$'}],'drafts':{'english':str(case/'A0017_english_draft.tex'),'german':str(case/'A0017_german_draft.tex')}},indent=2,ensure_ascii=False)+'\n')
