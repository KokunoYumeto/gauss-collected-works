"""Record six Volume IV page flags after actual native/asset readings."""
from pathlib import Path
import hashlib
import json
from c3_records import OUT, ROOT, add_place, append_markdown, append_tsv, active_path, event


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


d = OUT / 'knowledge/CHEATSHEET/cases/G029'
receipt_path = d / 'receipt.json'
assert not receipt_path.exists(), 'This six-place record transaction already ran.'
crops = json.loads((d / 'crop_manifest.json').read_text())
assert len(crops) == 16
for r in crops:
    assert sha(OUT / r['image']) == r['SHA-256']
    assert sha(ROOT / r['source']) == r['source SHA-256']
    r['status'] = 'actually opened by iv_pages at native resolution'

paths = {
    'original front': 'original-language/volume-IV/sections/front_titles_002_006.tex',
    'English front': 'translations/volume_IV/english/sections/title_prior1_3.tex',
    'German front': 'translations/volume_IV/german/sections/title_prior1_3.tex',
    'original title passage': 'original-language/volume-IV/sections/anzeigen_geodaesie_353.tex',
    'English title passage': 'translations/volume_IV/english/sections/anzeigen_geodaesie1_353.tex',
    'German title passage': 'translations/volume_IV/german/sections/anzeigen_geodaesie1_353.tex',
    'original place row': 'original-language/volume-IV/sections/coordinaten_verzeichniss_428.tex',
    'English place row': 'translations/volume_IV/english/sections/coordinate_register_428.tex',
    'German place row': 'translations/volume_IV/german/sections/coordinate_register_428.tex',
}
assets = {
    'original': 'original-language/volume-IV/assets/native004_original_portrait.png',
    'english': 'translations/volume_IV/english/assets/gauss_title_vignette_1870.jpg',
    'german': 'translations/volume_IV/german/assets/gauss_title_vignette_1870.jpg',
}
assert active_path(assets['english']).read_bytes() == active_path(assets['german']).read_bytes()
title = r'\textit{Allgemeine Auflösung der Aufgabe, die Theile einer gegebenen Fläche auf einer andern gegebenen Fläche so abzubilden, dass die Abbildung dem Abgebildeten in den kleinsten Theilen ähnlich wird.}'
for key in ('original title passage', 'English title passage', 'German title passage'):
    assert title in active_path(paths[key]).read_text()
place_row = r'\(-61592.1\)&\(+104841.6\)&Werther&\(5\)\\'
for key in ('original place row', 'English place row', 'German place row'):
    assert place_row in active_path(paths[key]).read_text()
assert r'\SourceLeaf{005}\SourceLeaf{006}' in active_path(paths['original front']).read_text()
page_record_hash = sha(OUT / 'PAGE_RECORD.tsv')

decisions = [
    dict(id='P0142', edition='original', page=4, kind='image-unlisted', text='assets/native004_original_portrait.png', file=paths['original front'], line=17,
         evidence='The native portrait crop shows the complete left-facing engraved head, hair, nose, chin and oblique lower neck edge, without inscription inside the engraving. The original asset preserves those features. Native title/imprint strips give VIERTER BAND. and Göttingen 1873; these words are set separately in the original front-title file. The exact portrait asset path is registered in ILLUSTRATIONS.tsv.',
         reason='The flagged original image is the engraved portrait permitted by transcription rule 7. Its title and issuing-society imprint are editable text in the front-title file; the illustration has now been registered under its exact path.'),
    dict(id='P0144', edition='english', page=4, kind='image-unlisted', text='assets/gauss_title_vignette_1870.jpg', file=paths['English front'], line=17,
         evidence='The English image shows the left-facing engraved profile represented on native scan 4, including the complete neck edge. The native upper strips read CARL FRIEDRICH GAUSS, WERKE and VIERTER BAND.; the English front file supplies CARL FRIEDRICH GAUSS, WORKS and FOURTH VOLUME. as text around its registered portrait. The imprint remains 1873.',
         reason='The English portrait asset is a literal illustration, with its surrounding title and imprint translated as text. It is now registered; the digits 1870 in its inherited filename are not used to date the native imprint, which reads 1873.'),
    dict(id='P0145', edition='german', page=4, kind='image-unlisted', text='assets/gauss_title_vignette_1870.jpg', file=paths['German front'], line=17,
         evidence='The German asset has exactly the same bytes as the inspected English portrait asset. The native lower strips give HERAUSGEGEBEN, VON DER, KÖNIGLICHEN GESELLSCHAFT DER WISSENSCHAFTEN, ZU GÖTTINGEN and 1873.; the German front file supplies that imprint separately from the image. Its own exact asset path is now registered.',
         reason='The German file is the permitted engraved portrait with no embedded text requiring transcription. The words surrounding it have their separate German LaTeX counterpart, and its own path is now included in the illustration registry.'),
    dict(id='P0143', edition='original', page=5, kind='no-text', text='nothing on the page but its marker', file=paths['original front'], line=35,
         evidence='All eight native tiles of scan 5 were opened. They show two oval library ownership stamps and otherwise empty paper with isolated specks; no text of the 1873 edition appears on this verso. The original already records this in its comment and retains the adjacent source anchors for scans 5 and 6.',
         reason='Scan 5 is blank of edition text. The two library ownership stamps do not supply a missing passage of the work. The original comment already records the blank verso, and its source marker remains present. This exception records that precise situation without changing earlier PAGE_RECORD entries.'),
    dict(id='P0146', edition='german', page=353, kind='not-translated', text='old spelling kept: Theile, Theilen', file=paths['German title passage'], line=4,
         evidence='The native context explicitly introduces a work with unter dem Titel: and prints its title in italic type. Within that title the letters read Theile and Theilen. The same complete italic title occurs literally in the original, English and German files; the German surrounding prose already uses Teilen and Teile outside the title.',
         reason='Translation rule 4 preserves quoted book and paper titles in their original language. Both detector words belong to the explicitly introduced historical title, whose complete string is identical in all three current counterparts. The ordinary German prose outside the quotation uses the modern spellings.'),
    dict(id='P0147', edition='german', page=428, kind='not-translated', text='old spelling kept: Werther', file=paths['German place row'], line=93,
         evidence=r'The native coordinate row reads \(-61592.1\), \(+104841.6\), Werther, \(5\), between Ofensburg Pavillon and Esbeck. Werther occupies the same place-name column as those neighbouring entries. The exact coordinate/name/number row is present in all three edition files.',
         reason=r'Translation rule 4 retains source place names. Werther is the name in this coordinate-register row, paired with \(-61592.1\), \(+104841.6\) and \(5\); the entire four-cell row is unchanged in the original, English and German. The flagged spelling therefore remains in the modern German edition.'),
]

for ed, asset in assets.items():
    front = paths[{'original':'original front','english':'English front','german':'German front'}[ed]]
    append_tsv('ILLUSTRATIONS.tsv', {
        'file': asset, 'volume':'IV', 'scan page':'4', 'kind':'portrait',
        'what it shows':'Left-facing engraved profile of Carl Friedrich Gauss, with full hair, facial contour and oblique lower neck edge; no inscription within the portrait.',
        'why LaTeX cannot reproduce it':'The original engraved linework and shading are retained as the literal portrait illustration allowed by transcription rule 7; printed words are typeset separately.',
        'where its printed text is transcribed':front+':11-30, including author, work title, volume line, issuing society, Göttingen and the 1873 imprint.',
    })

for q in decisions:
    append_tsv('CHECK_PAGES_EXCEPTIONS.tsv', {'volume':'IV','edition':q['edition'],'scan page':str(q['page']),
        'kind':q['kind'],'text':q['text'],'reason':q['reason'],'place id':q['id']})
    append_markdown('REPORT_EXCEPTIONS.md', '\n### '+q['id']+' — IV scan '+str(q['page'])+' ('+q['edition']+')\n\n'+q['reason']+' Evidence and exact current file hashes: `knowledge/CHEATSHEET/cases/G029/receipt.json`.\n')
    add_place(q['id'],q['evidence'],'exception recorded','nothing changed','iv_pages',file=q['file'],line=q['line'])

assert sha(OUT/'PAGE_RECORD.tsv') == page_record_hash
receipt = {
    'case':'G029', 'worker':'iv_pages', 'volume':'IV',
    'status':'six page flags settled by actual native reading; no edition mutation',
    'actually opened native images':crops,
    'asset evidence':[{ 'edition':ed, 'file':p, 'SHA-256':sha(active_path(p)),
                       'basis':'Actual visual comparison with the native portrait' if ed != 'german' else 'Exact byte identity with the English asset actually inspected'} for ed,p in assets.items()],
    'edition source inputs':[{'scope':key,'file':p,'SHA-256':sha(active_path(p))} for key,p in paths.items()],
    'decisions':decisions,
    'quoted title exact string':title,
    'coordinate row exact string':place_row,
    'PAGE_RECORD unchanged SHA-256':page_record_hash,
    'note inventory':'ASTRA_NOTE_FILES_C3 has no IV rows. No standalone translation-note files were confirmed; sections/edition_title.tex was read in both targets as edition text. Original READ_ME.md and RIGHTS_AND_CREDITS.md were read completely. No additional unlisted bounded reading was found in these files.',
    'reading scope':'Cropped place evidence only. The eight scan-5 tiles cover its blank verso for this marker-only flag; no new whole-page credit is added to PAGE_RECORD.',
}
receipt_path.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
(d/'crop_manifest.json').write_text(json.dumps(crops,indent=2)+'\n')
event('C3-IV-PAGE-FLAGS-RECEIPT','iv_pages',
      'Six flags P0142, P0144, P0145, P0143, P0146 and P0147 settled after sixteen actual native-crop openings and inspection of the original/target portrait assets and exact text counterparts. Three exact asset paths registered. Scan 5 is recorded as blank of edition text with two ownership stamps; quoted title words and the coordinate-register place name are preserved under translation rule 4. No edition bytes or PAGE_RECORD bytes changed. G029/receipt.json contains source/asset/crop hashes and per-place evidence.',
      kind='targeted proof check')
print('Recorded six IV exceptions and three portrait registry entries; no edition mutation.')
