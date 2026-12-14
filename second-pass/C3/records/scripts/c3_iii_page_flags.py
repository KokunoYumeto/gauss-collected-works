"""Record the five Volume III page flags after actual native inspection."""
from pathlib import Path
import csv
import hashlib
import json
import sys

sys.path.insert(0, str(Path(__file__).parent))
from c3_records import OUT, active_path, add_place, append_tsv, event

D = OUT / 'knowledge/CHEATSHEET/cases/G024'
WORKER = 'iii_pages'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

portrait_rows = [
    ('P0137', 'original', 'original-language/volume-III/assets/portrait_native004_complete.png',
     'original-language/volume-III/sections/front_titles.tex',
     'The principal scan shows a complete left-facing engraved profile, including the crown, nose, chin and oblique lower neck edge, between DRITTER BAND and HERAUSGEGEBEN. The original image preserves that contour and contains no printed inscription; the adjacent title and 1866 imprint are separately typeset.'),
    ('P0138', 'english', 'translations/volume_III/english/assets/gauss_title_vignette_1870.jpg',
     'translations/volume_III/english/sections/front_titles.tex',
     'The marked title vignette is a left-facing engraved head without a caption inside the image. Its face, hair and cut neck correspond to the principal scan portrait. The English front title keeps CARL FRIEDRICH GAUSS and 1866 while setting THIRD VOLUME and the issuing society as text beside the portrait.'),
    ('P0140', 'german', 'translations/volume_III/german/assets/gauss_title_vignette_1870.jpg',
     'translations/volume_III/german/sections/front_titles.tex',
     'On scan 4, the portrait sits below DRITTER BAND and above the separate issuing-society imprint. The German portrait asset has exactly the same bytes as the inspected English asset, including the complete lower neck edge; its surrounding German title and 1866 date are typeset separately.'),
]
ending_rows = [
    ('P0139', 'english', 'translations/volume_III/english/sections/CURVA17_433_434.tex',
     'as above.',
     r'The bottom-left native crop reads uti supra. immediately after the displayed value \(=2\frac{\varpi\varpi}{\pi\pi}\). English line 98 reads as above., an exact counterpart of that printed concluding phrase; the preceding displayed value is present.'),
    ('P0141', 'german', 'translations/volume_III/german/sections/CURVA17_433_434.tex',
     'wie oben.',
     r'The native ending retains the two words uti supra and their final full stop below \(=2\frac{\varpi\varpi}{\pi\pi}\). German line 98 renders that reference as wie oben.; the preceding integral-bound sentence and displayed value remain explicitly supplied.'),
]

def main():
    with (OUT / 'PLACES_DONE.tsv').open(newline='') as f:
        done = {r['id'] for r in csv.DictReader(f, delimiter='\t')}
    ids = {x[0] for x in portrait_rows + ending_rows}
    assert not (ids & done), 'Do not append these places twice'
    en = active_path(portrait_rows[1][2]); de = active_path(portrait_rows[2][2])
    assert en.read_bytes() == de.read_bytes()
    original_end = active_path('original-language/volume-III/sections/lemn_432_441.tex')
    assert 'uti supra.' in original_end.read_text()
    assets = []
    for pid, edition, image, tex, evidence in portrait_rows:
        assert image.split('/assets/')[1] in active_path(tex).read_text()
        assets.append({'file': image, 'SHA-256': sha(active_path(image))})
        append_tsv('ILLUSTRATIONS.tsv', {
            'file': image, 'volume': 'III', 'scan page': '4', 'kind': 'portrait',
            'what it shows': 'Left-facing engraved profile of Carl Friedrich Gauss, with hair, facial contour and complete oblique cut neck edge; no inscription within the image.',
            'why LaTeX cannot reproduce it': 'The engraved linework and shading are retained as the literal portrait illustration allowed by transcription rule 7. Printed words are supplied separately as text.',
            'where its printed text is transcribed': tex + ':12-20, including the title, volume line, issuing society, Göttingen and the 1866 imprint.'
        })
        append_tsv('CHECK_PAGES_EXCEPTIONS.tsv', {
            'volume': 'III', 'edition': edition, 'scan page': '4', 'kind': 'image-unlisted',
            'text': 'assets/' + image.split('/assets/')[1],
            'reason': evidence + ' The exact asset now has its portrait row in ILLUSTRATIONS.tsv; no image or edition text was changed.',
            'place id': pid
        })
        add_place(pid, evidence, 'exception recorded', 'nothing changed', WORKER,
                  file=tex, line=15)
    for pid, edition, tex, phrase, evidence in ending_rows:
        assert active_path(tex).read_text().splitlines()[97] == phrase
        append_tsv('CHECK_PAGES_EXCEPTIONS.tsv', {
            'volume': 'III', 'edition': edition, 'scan page': '434', 'kind': 'placeholder',
            'text': phrase,
            'reason': evidence + ' This literal source reference supplies the flagged phrase; no replacement text is required.',
            'place id': pid
        })
        add_place(pid, evidence, 'exception recorded', 'nothing changed', WORKER,
                  file=tex, line=98)
    manifest = json.loads((D / 'crop_manifest.json').read_text())
    receipt = {
        'worker': WORKER, 'volume': 'III', 'places': sorted(ids),
        'actually opened native crops': manifest,
        'edition image assets inspected': assets,
        'translation asset byte equality': {'English SHA-256': sha(en), 'German SHA-256': sha(de), 'byte for byte': True},
        'edition source paths read': [r[3] for r in portrait_rows] + [str(original_end)] + [r[2] for r in ending_rows],
        'result': 'Five precise page-check exceptions; three portrait registry entries; no edition mutations.',
        'reading scope': 'The seven named native crops and the marked image assets. No whole-source-page reading credit.'
    }
    (D / 'receipt.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    (D / 'case.md').write_text('''# G024 — Volume III portrait and the printed closing reference

## Scope and actual evidence

Worker iii_pages read the seven native crops listed with source boxes and SHA-256 hashes in [crop_manifest.json](crop_manifest.json). The original portrait asset and the two translation asset paths were inspected; the English and German files additionally have verified identical bytes. Exact asset hashes and the edition source paths appear in [receipt.json](receipt.json). This is a bounded place comparison, with no whole-source-page reading credit.

## Scan 4: P0137, P0138, P0140

[III004-portrait.png](III004-portrait.png) shows the complete left-facing engraved profile, including its crown, facial contour, chin and lower neck edge. The original asset and the target assets preserve that subject without an embedded word, formula or caption. The target filename contains 1870, while the actual title imprint read in the principal scan is 1866; the filename is not used as evidence for the imprint date.

The paired [title-left](III004-title-left.png) and [title-right](III004-title-right.png) crops read CARL FRIEDRICH GAUSS, WERKE and DRITTER BAND. The paired [imprint-left](III004-imprint-left.png) and [imprint-right](III004-imprint-right.png) crops give HERAUSGEGEBEN, VON DER, KÖNIGLICHEN GESELLSCHAFT DER WISSENSCHAFTEN, ZU GÖTTINGEN and 1866. All three front-title files set their title and imprint words separately. The three exact asset paths are now registered in ILLUSTRATIONS.tsv. No portrait replacement or text change was made.

## Scan 434: P0139, P0141

The paired [ending-left](III434-ending-left.png) and [ending-right](III434-ending-right.png) crops show the complete last integral-bound sentence, the resulting value \\(=2\\frac{\\varpi\\varpi}{\\pi\\pi}\\), and the literal closing words *uti supra.* The original file carries that phrase on line 158. The English and German counterpart files carry *as above.* and *wie oben.* on line 98, respectively. Their preceding bound sentence and displayed value are explicitly present. Each flag therefore receives its own source-grounded placeholder exception with distinct evidence text; no replacement passage is needed.

## Reusable decision

An image flag is settled against the actual illustration and its surrounding typeset words, with each exact asset path registered. A placeholder detector hit is settled against the exact printed words and their adjacent expression. The filename or detector phrase alone supplies no source reading.
''')
    case = {
        'case': 'G024', 'volume': 'III', 'scan page': '4;434', 'printed page': 'title leaf; folio outside the bounded ending crop',
        'kind': 'Portrait registry; literal concluding reference flagged as placeholder',
        'files': '; '.join(['cases/G024/case.md', 'cases/G024/receipt.json', 'cases/G024/crop_manifest.json'] + ['cases/G024/' + Path(x['crop']).name for x in manifest]),
        'decision': 'Five source-grounded page-check exceptions; three portrait registry entries; no edition text or image changes',
        'checked by': 'iii_pages (single actual reading; no changing outcome)',
        'written by': 'GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C3, worker iii_pages'
    }
    (D / 'CASES_row.json').write_text(json.dumps(case, ensure_ascii=False, indent=2) + '\n')
    event('C3-III-G024-PAGE-FLAGS', WORKER,
          'Actually opened the seven native G024 crops and compared the exact front-title and scan434 counterpart files. '
          'Registered three portrait asset paths and recorded five unique page-check exceptions. English and German portrait '
          'assets have identical bytes, SHA-256 ' + sha(en) + '. Native image bounds and hashes are in G024/crop_manifest.json. '
          'The printed uti supra. supports both flagged target phrases. No edition mutation or whole-source-page credit.')
    print('Five flags recorded; G024 case and row ready for root indexing.')

if __name__ == '__main__':
    main()
