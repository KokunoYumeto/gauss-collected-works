"""Close the nine VI contents flags after actual native/grey readings."""
from pathlib import Path
import csv, hashlib, json, os, re
from c3_records import active_path, append_tsv, append_markdown, add_place, event, places, update_row

case=Path('out/knowledge/CHEATSHEET/cases/G032')
base='original-language/volume-VI/edition-20261114/sections/'
sha=lambda b:hashlib.sha256(b).hexdigest()
edits=[
 ('P0173',666,'contents666.tex',r"[\textsc{Graham}'s Planet beobachtet]",r"[\textsc{Grahm}'s Planet beobachtet]",'The first native entry has G R A H M; the following entry separately has G R A H A M. Both targets already distinguish these names.'),
 ('P0173',666,'contents666.tex','Mag,netisme','Magnetisme','The principal has a detached low comma-like trace immediately before the line-opening netisme. The matched grey witness has clear unmarked space before n and plain netisme. The unpunctuated grey reading is selected; the visible witness difference is retained in VARIANTS.'),
 ('P0174',667,'contents667_668.tex','theoretića','theoretica','The principal has a detached rising trace above c. The matched grey witness has plain c and clear space above it. The plain grey reading is selected; the visible witness difference is retained in VARIANTS.'),
 ('P0174',667,'contents667_668.tex','1811 Decbr. r4','1811 Decbr. 14','Native scan 667 beside Connoissance for 1812 prints a numeral 1 followed by 4, agreeing with the existing date 14 in both targets.'),
]
plans={}; exact=[]
for pid,pg,name,before,after,ev in edits:
 rel=base+name
 if rel not in plans:
  raw=active_path(rel).read_bytes();plans[rel]=[raw,raw]
 raw=plans[rel][1];b=before.encode();a=after.encode();assert raw.count(b)==1,(rel,before)
 line=raw[:raw.index(b)].count(b'\n')+1
 plans[rel][1]=raw.replace(b,a,1)
 exact.append({'place':pid,'scan page':pg,'file':rel,'line':line,'before':before,'after':after,'finding':ev})
for rel,(before,after) in plans.items():assert active_path(rel).read_bytes()==before
for rel,(before,after) in plans.items():
 p=Path('out/repo')/rel;p.parent.mkdir(parents=True,exist_ok=True)
 q=p.with_name(p.name+'.contents.tmp');q.write_bytes(after);os.replace(q,p)
known={r['path'] for r in csv.DictReader(Path('out/CHANGED_FILES.tsv').open(),delimiter='\t')}
for r in exact:
 append_tsv('CHANGES_ORIGINAL.tsv',{'volume':'VI','scan page':str(r['scan page']),'file':'repo/'+r['file'],
  'line':str(r['line']),'before':r['before'],'after':r['after'],'kind':'bounded contents reading correction',
  'what the scan shows':r['finding']+' Independently opened by vi_pages and root.','place':r['place']})
for rel in plans:
 if 'repo/'+rel not in known:
  append_tsv('CHANGED_FILES.tsv',{'path':'repo/'+rel,'new or changed':'changed','why':'C3 VI contents names, date and two grey-witness reading corrections.'})
for pg,pid,part,native,grey in [(666,'P0173','Mag,netisme','Detached low comma-like trace immediately before the line-opening netisme.','Clear unmarked space before n; plain netisme.'),(667,'P0174','theoretića','Detached rising trace above c in theoretica.','Plain c with clear space above it.')]:
 append_tsv('VARIANTS.tsv',{'volume':'VI','scan page':str(pg),'place':part,'principal visible':native,
  'other witness':'IA:werkecarlf06gausrich, matched through scans_second/VI/GREY_MAP.tsv',
  'other reading':grey,'decision':'Select the exact plain grey reading in the original; both targets already have it. Root and vi_pages opened both tight images. No claim is made about the cause of the principal trace.','place id':pid})

# Literal one-to-one entry mapping, including every title/date/page-reference argument.
def entry_lines(rel):
 text=active_path(rel).read_text()
 return [(i,l) for i,l in enumerate(text.splitlines(),1) if l.startswith(r'\noindent\hangindent=1em') or l.startswith(r'\GaussContentsEntry{')]
rows={ed:entry_lines((base if ed=='original' else f'translations/volume_VI/{ed}/sections/')+'contents669.tex') for ed in ['original','english','german']}
assert {len(x) for x in rows.values()}=={26}
mapping=[]
for i in range(26):
 row={'entry ordinal':i+1}
 for ed in rows:
  lineno,text=rows[ed][i]
  row[ed]={'line':lineno,'exact entry':text}
  refs=re.findall(r'\\mbox\{(?:--- |Seite |Page )([0-9]+)\}',text)
  row[ed]['page reference']=refs[-1] if refs else None
 assert len({row[ed]['page reference'] for ed in rows})==1,(i,row)
 mapping.append(row)
macro_map={}
for ed in ['english','german']:
 p=active_path(f'translations/volume_VI/{ed}/sections/contents660.tex')
 macro_map[ed]={'file':str(p),'SHA-256':sha(p.read_bytes()),'exact definitions':'\n'.join(p.read_text().splitlines()[4:19]),
  'argument emission':'GaussContentsEntry emits its complete #1 inside a vbox; GaussContentsLeaders emits #1 after nonbreaking spacing; GaussContentsReference emits #1 inside mbox after nonbreaking fill.'}

facts={
 'P0173':('english',666,'corrected','The first seven observed-planet/star entries and the following review titles were read on all six native crops. Native first Grahm differs from the next Graham; the first original name is corrected to the target spelling. French/Latin titles remain quoted titles. The final Voyage title uses the plain grey Magnetisme reading, already present in both targets.'),
 'P0187':('german',666,'right as it stands','The German counterpart contains the seven short observation entries, the review heading and every following title/date reference. It already distinguishes Grahm from Graham and already has Magnetisme. The two original repairs are recorded once under P0173; this counterpart has no additional edit.'),
 'P0174':('english',667,'corrected','The opening Connoissance title, Latin review titles, Pasquich two-part title, and the final De Zach title opening are present in English. Native Decbr. 14 replaces the original r4, and the grey plain theoretica replaces the original accented c; English and German already give both selected readings. The printed Connoissance 1811 reference 327 is retained.'),
 'P0188':('german',667,'right as it stands','The German counterpart retains the quoted French Connoissance, de Rossel and Nouet titles and the Latin Seyffer/Pasquich titles. It already has date 14 and plain theoretica. Its De Zach entry continues across SourceLeaf668 without dropping the native quatorze cent/quatre étoiles boundary; source repairs belong to P0174.'),
 'P0175':('english',668,'right as it stands','The flagged quatre étoiles phrase completes the De Zach title begun on native 667. The English entry joins both printed portions in order and carries its 1812 December 7/page546 reference. Native Carlini/Brioschi astronomische, Pond Jear and Mollweide 1813 followed by a raised apostrophe are retained in the corresponding title text; French, Italian and Latin quotations account for the language flag.'),
 'P0189':('german',668,'right as it stands','All six native contents crops were compared with the German entries, including the De Zach continuation, Carlini titles and final Carlini entry for1817/page601. The native quoted French astronomical-table wording is present intact; German descriptive entries and date words are translated. The paired English result introduces no edition change.'),
 'P0176':('english',669,'right as it stands','The six native crops contain 26 entries, from Delambre through Bemerkungen von Schering, and the Göttingen/Dieterich/W. Fr. Kaestner imprint. The English file has exactly26 ordered GaussContentsEntry arguments and all25 page references in matching order. The exact original-to-English-to-German entry map and argument-emitting macro definitions are recorded; no title or entry is missing.'),
 'P0190':('german',669,'right as it stands','Delambre’s Tables écliptiques des satellites de Jupiter and Prosperin’s Nova acta regiae societatis scientiarum Upsaliensis are quoted titles on the native leaf. German retains these, alongside Piazzi, Hallaschka, French Connaissance and the quoted English Herschel/South and Tobias Mayer titles. Its descriptive Gerling, Pasquich and final Schering entries and printer imprint are present.'),
 'P0191':('german',669,'right as it stands','The German file supplies all26 ordered entry arguments, all25 page-reference arguments, and the three-line printer imprint seen in the six native crops. Entry23 is the Beer/Mädler title without its own date/reference, followed by entry24 Fragments and its1841 August30/page652 reference, exactly preserving that association. The short-count flag does not identify a missing entry.'),
}
for pid,(ed,pg,outcome,ev) in facts.items():
 name='contents667_668.tex' if pg in (667,668) else f'contents{pg}.tex'
 rel=f'translations/volume_VI/{ed}/sections/{name}'
 kind='short' if pid in ('P0176','P0191') else 'not-translated'
 reason=ev+' Quoted book/paper titles retain their historical languages under translation rule4. Scope is the marked contents material; no whole-page reading credit is added.'
 if kind=='short':reason=ev+' The macro definitions explicitly emit each complete entry and reference argument; the literal26-row mapping is in G032/contents669_entry_mapping.json. No whole-page reading credit is added.'
 append_tsv('CHECK_PAGES_EXCEPTIONS.tsv',{'volume':'VI','edition':ed,'scan page':str(pg),'kind':kind,
  'text':places()[pid]['what the record says'],'reason':reason,'place id':pid})
 add_place(pid,pid+': '+ev,outcome,'Both active target counterparts and the exact original/native contexts were inspected; existing selected target readings are retained.','vi_pages',checked='root' if outcome=='corrected' else '',file=rel,line=1)
 append_markdown('REPORT_EXCEPTIONS.md',f'\n### {pid} — Volume VI contents, scan {pg}, {ed}\n\n{reason}\n')

for mf in ['contents_crop_manifest.json','contents_trace_crop_manifest.json']:
 p=case/mf;m=json.loads(p.read_text())
 for r in m:r.update({'actually opened':True,'read by':'vi_pages','scope':'marked contents text and precise trace comparisons; no whole-page credit'})
 p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
(case/'contents669_entry_mapping.json').write_text(json.dumps({'entries':mapping,'macro definitions':macro_map},ensure_ascii=False,indent=2)+'\n')
(case/'contents_flag_receipt.json').write_text(json.dumps({'worker':'vi_pages','places':facts,'original changes':exact,
 'edition file hashes':[{'file':r,'before SHA-256':sha(b),'after SHA-256':sha(a)} for r,(b,a) in plans.items()],
 'native images actually opened':24,'tight principal/grey images actually opened':4,
 'independent reading':'Root opened the Grahm and date14 contexts and all four tight trace images; each exact original edit was approved from those actual views.',
 'target mutations':0},ensure_ascii=False,indent=2)+'\n')
event('C3-VI-CONTENTS-FLAGS','vi_pages','All nine contents flags are settled after24 actual native crop views and four tight native/grey trace views. Four exact original fragments changed in two files, independently read by root; selected target readings already match. The26-row669 entry mapping retains every exact original/target argument and page reference, with actual emitting macro definitions. No whole-page credit.')

# Clarify the earlier rule citation without altering its recorded observation or outcome.
for pid in ['P0184','P0185','P0186']:
 rows=list(csv.DictReader(Path('out/CHECK_PAGES_EXCEPTIONS.tsv').open(),delimiter='\t'))
 old=next(r for r in rows if r['place id']==pid)['reason']
 revised=old.replace('Translation rule 4 preserves quoted historical titles and attributions.',
 'Translation rule4 explicitly preserves quoted book/paper titles. The attributed historical wording here is also retained as an explicit editorial comparison quotation; no claim of a new first-print reading is made.')
 update_row('CHECK_PAGES_EXCEPTIONS.tsv','place id',pid,{'reason':revised})
append_markdown('REPORT_EXCEPTIONS.md','\n#### Clarification of P0184–P0186 rule citation\n\nTranslation rule4 explicitly preserves quoted book/paper titles. P0185’s quoted rank attribution is retained as explicit historical comparison metadata, supported by the complete editorial-note context; the rule does not itself enumerate every attribution. The recorded native views and outcomes are unchanged, and no first-print image reading is claimed.\n')
event('C3-VI-TITLE-RULE-CITATION','vi_pages','Clarified the P0184–P0186 exception reasons: rule4 explicitly covers quoted titles, while P0185’s rank attribution is an explicit editorial comparison quotation. No new source-reading claim, edition mutation or outcome change.')
print('Settled9 contents flags; four exact original changes;26-row669 map saved.')
