#!/usr/bin/env python3
"""Describe the actual VI notation transaction without changing edition files."""
import argparse, collections, csv, fcntl, hashlib, json
from pathlib import Path
from c3_records import OUT, append_markdown, append_tsv, read_tsv, update_row

D = OUT/'knowledge/CHEATSHEET/cases/G030'

def load(name):
    return json.loads((D/name).read_text())

def build(publish=False):
    applied=(D/'notation_applied_receipt.json').exists()
    receipt=load('notation_applied_receipt.json' if applied else 'notation_dry_run.json')
    decisions=load('notation_source_decisions.json')
    physical=decisions['decisions']
    raised=[r for r in physical if r['current physical candidate']['family'].startswith(('zero','ring'))]
    source_counts=collections.Counter(r['desired'] for r in raised)
    hidden=[r for r in physical if not r['source physically emits']]
    atom_maps=collections.Counter((r['current physical candidate']['old'],r['desired']) for r in raised)
    phases=load('notation_dry_run.json')['phases']
    status=('The physical transaction has been applied. Its current source files pass the exact inverse and forward certificates. PDF comparisons and the volume release gate are recorded separately.'
            if applied else 'This case records the completed mapping design and current exact preview. The physical notation transaction is still pending the remaining assigned independent native readings. No projected change is described here as an applied source edit.')
    lines=[
        '# G030 — Volume VI prime atoms, raised contours and quoted-source provenance',
        '',status,'',
        '## Scope and evidence',
        '',
        'The assigned census contains 39 prime and superscript places. The original source graph, both target graphs, eight deferred mathematical-note definitions and their actual emitting calls were traced. The source decision file separates a physical occurrence from an actual native reading and from an article-wide application. Its 253 notation-bearing article scopes retain the printed article boundaries; for example, the Palladis discussion remains one article spanning source leaves 8–29.',
        '',
        'The principal Volume VI bundle contains 669 scan files and has SHA-256 `5122c52f06e44ecfa4a8124f63d5afc2b7ee2dc998955615aaedf33f3ffd635c`. The actual opened native crops, their parent scans, hashes, candidate ordinals and reader names are in [native_readings.json](native_readings.json). Prepared locator tiles supply no reading credit. A uniform article rule names its actual representative pages. A mixed article receives occurrence-specific assignments.',
        '',
        'The reading division is explicit: root supplied early primary witnesses; vi_notation supplied the 312–447 primary article witnesses and bounded early independent readings; vi_pages supplied 449–655 primary witnesses and the 252–311 independent set; vi_glyphs supplied the finite early rare-prime set and the stated complementary independent sets. The central records preserve every actual scope. They do not claim whole-page reading.',
        '',
        '## Exact prime morphism',
        '',
        r'The current TeX kernel makes a math-active apostrophe open a superscript list. Its `prim@s` continuation adds one `\prime` atom for each adjacent apostrophe. Its `pr@@@t` continuation appends a directly following explicit superscript argument to that same list. Thus the actual `h\' ^2` form is represented as `h^{\prime2}`; the equivalent exact source spellings are listed below. The base, side, count and order of all atoms are retained.',
        '',
        '| Actual source form | Selected form | Actual current proof |',
        '| --- | --- | --- |',
        r"| `h'^2` | `h^{\prime2}` | Identical inner node list and dimensions |",
        r"| `r'^3` | `r^{\prime3}` | Identical inner node list and dimensions |",
        r"| `R'^3` | `R^{\prime3}` | Identical inner node list and dimensions |",
        r"| `\beta'^2` | `\beta^{\prime2}` | Identical inner node list and dimensions |",
        r"| `\theta'^3` | `\theta^{\prime3}` | Identical inner node list and dimensions |",
        r'| `\phantom{13^\circ\ }` | `\phantom{13^{\circ}\ }` | One empty box with identical width, height and depth |',
        '',
        'Root independently checked these six concrete pairs, the unchanged kernel hash and 16 live meanings, codes and math-font bindings in all three current VI preambles. [root_vi_binding_receipt.json](root_vi_binding_receipt.json) contains the actual node lines, dimensions and artifact hashes. The ordinary one-, two- and three-prime maps use the same checked primitive expansion. There are 12 combined prime/power occurrences in each edition. The full set of 118 original triple-prime runs receives exact rare-position native readings in addition to the article witnesses.',
        '',
        'Literal local order is retained. The December 15 declination on source326 has two strokes after 21 and one after 37. Source327 retains its observed prime/ring placement. The joined native seconds group on566 was excluded from individual count credit; a separately resolved group on567 supplies the article’s double-prime witness. No angular-unit inference changes a prime count.',
        '',
        '## Raised contours and hidden source atoms',
        '',
        r'The selected atoms are `^{0}` for the narrow vertical oval zero and `^{\circ}` for the small round ring. Their function in an angle, enumeration, index or quoted value does not determine the contour. Source88’s enumerators 1–5 visibly carry narrow zeros; source129’s first table carries round rings. The mixed scopes VI-S020, VI-S021, VI-S022 and VI-S030 use exact individual readings. The other article applications use the stated uniform section witnesses.',
        '',
        '| Initial physical raised spelling | Selected form | Original occurrences |',
        '| --- | --- | ---: |',
    ]
    for (old,new),count in sorted(atom_maps.items()):
        lines.append(f'| `{old}` | `{new}` | {count} |')
    lines.extend([
        '',
        f'The original has {len(raised)} physical raised-sign tokens: {source_counts.get(r"^{0}",0)} selected zero atoms and {source_counts.get(r"^{\circ}",0)} selected circle atoms. The latter include the two hidden circle atoms inside the source476 phantom argument. Their printed-glyph count is therefore 1,313 rings, with 333 zeros. Article-wide counts do not claim individual native views of every occurrence.',
        '',
        'Twelve original physical candidates occur in phantom arguments: two double-prime runs on28; one single-prime run on273; two circle atoms on476; three single-prime runs on576; and four single-prime runs on580. They retain their exact atoms and dimensions and receive no native-ink credit. The current proof checks the actual476 wrapper; the binding receipt preserves the matching phantom semantics. Visible `smash` contents are not classified as hidden.',
        '',
        '## Deferred notes, mathematical argument emitters and editorial quotations',
        '',
        'The eight deferred mathematical-note definitions emit on source leaves53,148,152,163,207,224,228 and642. They contain 11 single-prime runs,15 double-prime runs,3 initially unbraced-zero tokens and2 initially unbraced-circle tokens per edition. Each definition is counted physically once; its actual call supplies the native locator. The note17 zero spelling on207 maps to the observed round ring after23. The two other unbraced-zero note positions retain narrow zeros.',
        '',
        'The inventory also follows the explicitly read math-emitting macros. The original has72 additional candidate tokens in those arguments, including the source23/24 and67/68 raised-sign supplement. A ledger fragment for an emitting argument includes the exact whole macro invocation. Only the selected argument-token interval changes; the other arguments remain byte-identical. This preserves unambiguous replay when neighboring arguments contain one and two apostrophes.',
        '',
        'All54 relevant target editorial-note files were read in full. [EDITORIAL_NOTE_READINGS_vi_pages.json](EDITORIAL_NOTE_READINGS_vi_pages.json) maps50 files; [EDITORIAL_NOTE_READINGS_vi_notation.json](EDITORIAL_NOTE_READINGS_vi_notation.json) maps the remaining four. Collected-source quotations are tied to the exact original component, even when their note-emission leaf differs. Separately attributed first-print or comparator quotations retain their currently quoted atoms under the proved TeX encoding identity. No external first-print image reading is claimed by those textual maps. Decimal points, numeral order and cited provenance are retained.',
        '',
        'The full body counterpart map contains14,742 exact pairs,7,371 for each target. It records whole math-span matches, the explicit source-row/target-column cell permutation on233/234 and the bounded declared component maps. The A0017 restored source466 notice contributes its16 prime runs and5 raised signs to the active graph. Original and target quotation totals differ because the target editorial notes contain additional quoted expressions.',
        '',
        '## Added place A0018',
        '',
        r'The principal source302 motion value shows a small detached high trace. The grey witness clearly resolves two oblique strokes at staggered heights. Root and vi_notation actually opened both crops. The original `$770\'\'2143$` retains its two-prime count; the two targets were locally changed from `$770^{.}2143$` to `$770^{\prime\prime}2143$` before the global transaction. The exact two target fragments, native hashes and raw-byte inverse checks are in [a0018_receipt.json](a0018_receipt.json).',
        '',
        '## Physical transaction and current totals',
        '',
        'Each original-family operation owns its physical source and target edits once. Its related English/German census rows are inspected afterward as already repaired counterparts; they perform no second physical edit. The phase order and all related identifiers are in OPEN_DECISIONS.md and the application script. The canonical braced-zero and braced-circle families retain their existing atoms after the native contour decision.',
        '',
        '| Edition | Initial physical candidates | Apostrophe characters mapped one-for-one to prime atoms | Combined forms | Selected zero atoms | Selected circle atoms |',
        '| --- | ---: | ---: | ---: | ---: | ---: |',
    ])
    for ed,t in receipt['actual edition totals'].items():
        residual=t['current residual raised atoms']
        lines.append(f"| {ed} | {t['initial physical candidates']} | {t['added explicit prime atoms']} | {t['combined superscript occurrences']} | {residual['zero-retained']} | {residual['ring-retained']} |")
    fragments=sum(sum(p['exact fragments'].values()) for p in phases)
    lines.extend([
        '',
        f'The exact {"applied" if applied else "projected"} transaction has {receipt["unique changed files"]} changed paths and {fragments:,} phase ledger fragments across the three editions. Every selected token keeps its pre-transaction physical identity. Earlier selected-token edits transport later offsets; whole ledger fragments do not redefine a later occurrence. SourceLeaf tokens remain wholly inside unchanged gaps. Every phase and the complete ordered transaction recover the actual preimage by inverse reconstruction and recover the resulting bytes by forward replay. CRLF counts and bare-LF counts remain fixed.',
        '',
        'The current source maps and proof artifacts are [notation_source_decisions.json](notation_source_decisions.json), [counterpart_preview.json](counterpart_preview.json), [root_vi_binding_receipt.json](root_vi_binding_receipt.json) and '+('[notation_applied_receipt.json](notation_applied_receipt.json).' if applied else '[notation_dry_run.json](notation_dry_run.json). The latter is a preview, with no source mutation claim.'),
        '',
        '## Reuse rule',
        '',
        'Read the printed contour in its actual article and inspect any mixture by occurrence. Keep note-definition ownership separate from the page where the note is emitted. Follow the documented argument emitters and quotation provenance. Reuse an atom mapping only with the checked active bindings; retain every original count and combined superscript order. For a damaged count, keep the principal observation and the comparator observation separately, as A0018 does. Store exact before/after fragments and reconstruct the full current bytes.',
        '',
    ])
    # Apostrophes inside the explanatory examples are literal TeX characters.
    text='\n'.join(lines).replace("h\\' ^2", "h'^2").replace("$770\\'\\'2143$", "$770''2143$")
    if applied:
        supplement='''## Independent current-byte check and the recorded interruption

The independent preview checked all 756 changed paths, 21,977 selected replacements, 17,516 ledger fragments and all 39 projected census representatives. It also checked the complete argument boundaries of all 122 mathematical-emitter invocation fragments. After application, vi_pages separately compared all 1,573 reached paths with the saved projected hashes, independently reversed and replayed the actual token and ledger maps, and directly inspected all 39 current representative contexts. The actual-after receipt is [notation_post_application_second_check_vi_pages.json](notation_post_application_second_check_vi_pages.json); its checker credit is expressly limited to the performed source check and retains the named native readers.

The first attempt stopped during the original single-prime body phase because CHANGED_FILES.tsv contained both a bare path and its repo/ alias for one already changed file. This was an observed bookkeeping interruption. The completed note phase and its events remained recorded. Vi_pages merged five duplicate VI path groups under lock while preserving every original reason. The resume operation identified all 144 changed partial states by the independently saved phase hashes, inverted only their selected token maps in memory, recovered every exact preimage hash, and regenerated the identical final hashes before completing the remaining phases. No edition rollback or before/after copy was made. [notation_resume_receipt.json](notation_resume_receipt.json) and [changed_path_alias_reconciliation_vi_pages.json](changed_path_alias_reconciliation_vi_pages.json) preserve the cause and exact recovery evidence.

'''
        text=text.replace('## Reuse rule\n',supplement+'## Reuse rule\n')
        mode_receipt=D.parent/'G031/ascending_node_mode_applied.json'
        if mode_receipt.exists():
            mode='''## Subsequent bounded text-mode wrapper

The first full original build reached source leaf 269 and exposed the existing `\\text{\\AscendingNode ...}` call. The whole table line remained byte-identical to the supplied source; the G031 macro had acquired a math-only `\\mathord` body. The finite diagnostic reproduces that failure and compiles the same line after wrapping the exact macro body in `\\ensuremath`. Its actual math-mode inner nodes and dimensions agree before and after, and the complete two-row text-mode expression was rendered and opened. The control-token audit identifies the same one call in each edition and no additional nondefinition canonical glyph call outside explicit math.

After root independently checked the proof and render, vi_glyphs applied exactly one wrapper to each common.tex file. No notation-changed body file was modified. The three exact fragments and old/new hashes are in [G031/ascending_node_mode_applied.json](../G031/ascending_node_mode_applied.json); the mode evidence is [ascending_node_mode_receipt.json](ascending_node_mode_receipt.json). The earlier 1,573-path comparison is retained as the state before this wrapper. [final_source_certificate.json](final_source_certificate.json) explicitly extends that state through the three independently reversed common.tex deltas; the former common hashes are not labelled as the live final hashes.

'''
            text=text.replace('## Reuse rule\n',mode+'## Reuse rule\n')
    a0019=D.parent/'G031/A0019_applied_receipt.json'
    if a0019.exists():
        later='''## Subsequent bounded mean-longitude digit

After the first successful PDF build, the actual review of source leaf 16 exposed the terminal digit of the mean-longitude cell. The native reading is 48; the three source cells had 49. G031 records the two native readers and the exact one-byte change in each edition. The prime and raised-zero atoms remain identical. [A0019_applied_receipt.json](../G031/A0019_applied_receipt.json) preserves the three preimages and resulting bytes. The vi_notation source certificate independently reverses each resulting file to its exact preceding graph hash and replays the one-byte step. This extends the historical notation certificate; it does not rerun or expand that transaction.

'''
        text=text.replace('## Reuse rule\n',later+'## Reuse rule\n')
    later_steps=[]
    for pid,case,description in [
        ('A0020','G031','The actual Summarische article comparisons led to 31 bounded beta-contour changes per edition on leaves 154, 157, 159, 160, 162, 164 and 168. The native readings belong to root and vi_glyphs; the separate source certificate reverses and replays all 31 exact tokens per file, preserving the adjacent superscripts.'),
        ('A0022','G031','The one Ceres contour on leaf 228 is reflected through the existing CeresReversed macro. The exact single-token counterpart maps and the independent source replay retain every neighboring byte.'),
        ('A0021','G032','The short remote trace in formula 19 on leaf 53 remains displayed. Its SourceUncertain wrapper expands to the entire old first argument, while storing an unselected unprimed reading. The exact current definition and each three-file inverse step are recorded separately.'),
    ]:
        rp=D.parent/case/(pid+'_applied_receipt.json')
        if rp.exists():
            later_steps.append('- '+description+' ['+pid+'_applied_receipt.json](../'+case+'/'+pid+'_applied_receipt.json).')
    if later_steps:
        text=text.replace('## Reuse rule\n','## Subsequent bounded review steps\n\n'+'\n\n'.join(later_steps)+'\n\nThe historical notation transaction remains unchanged. Its current graph hash map is extended only by the separately inverted and replayed fragments in [final_source_certificate.json](final_source_certificate.json). These source steps await the separately recorded final PDF reconciliation.\n\n## Reuse rule\n')
    if (D/'A0023_case.md').exists():
        text=text.replace('## Reuse rule\n','## Retained punctuation after tighter witness comparison\n\n[A0023](A0023_case.md) retains the comma-like principal trace between 94 and 15 on leaf 246, row 19. The initial broad-crop impression and the tight-crop correction are both preserved. The matched grey does not resolve that trace; both readers retain the principal-based source with no byte change.\n\n## Reuse rule\n')
    own_review=OUT/'reviews/VI/original/vi_notation_actual_review.json'
    if own_review.exists():
        viewed=json.loads(own_review.read_text())
        review='''## Actual original-PDF comparison receipt

The vi_notation comparison receipt covers **%s source leaves**, **%s actually opened PDF bands**, and **%s actually opened native crops**. It records the assigned 67 contexts above source leaf 250 and the explicitly transferred 21 selected contexts between 119 and 170 plus 44 selected contexts between 193 and 249. Each row gives the precise images, SHA-256 values, source leaf and observed finding; it supplies no whole-page reading credit. The deferred notes were compared at their actual emitted footnote locations.

This receipt belongs to the historical PDF with SHA-256 `%s`. Its source-leaf 164 and 168 findings explicitly retain the six observed beta-contour mismatches on each leaf under the bounded A0020 work. The native looped forms and the historical PDF's descending-stem forms are described separately. Final build reconciliation and the volume release gate remain distinct records.

The machine receipt is [vi_notation_actual_review.json](../../../../reviews/VI/original/vi_notation_actual_review.json). The human-readable companion gives the same leaf-specific findings and image identities.

'''%(len(viewed['readings']),viewed['actual PDF image count'],viewed['actual native image count'],viewed['PDF SHA-256'])
        text=text.replace('## Reuse rule\n',review+'## Reuse rule\n')
    german_review=OUT/'reviews/VI/german/vi_notation_actual_review.json'
    if german_review.exists():
        viewed=json.loads(german_review.read_text())
        review='''## Actual German-PDF comparison receipt

The vi_notation German receipt covers **%s selected source leaves above 350** and **%s actually opened PDF images**. Its **%s native witness identities** are bound to their actual earlier readings in the original-edition receipt; the German rows name that prior receipt explicitly, and additional native openings are credited only where performed. Every selected German PDF region was opened. The findings remain local to the specified titles, formulas, tables and notes.

The restored notice on source leaf 466 was compared in three dedicated clips on PDF pages 774–775. They cover all eight solar rows and five Ceres rows, including the two restored minus signs, the five raised rings and the selected prime groups. The emitted historical note 36 on source leaf 642 was compared in its dedicated PDF-page-1170 footnote crop. The respective supplement manifests are [vi_notation_supplement_manifest.json](../../../../reviews/VI/german/vi_notation_supplement_manifest.json) and [vi_glyphs_supplement_manifest.json](../../../../reviews/VI/german/vi_glyphs_supplement_manifest.json).

This receipt belongs to the PDF with SHA-256 `%s`. Its selected scopes yielded no additional discrepancy. Final build reconciliation is recorded separately. The machine receipt is [vi_notation_actual_review.json](../../../../reviews/VI/german/vi_notation_actual_review.json); its Markdown companion preserves the same leaf-specific findings and hashes.

'''%(len(viewed['readings']),viewed['actual PDF image count'],viewed['actual native image count'],viewed['PDF SHA-256'])
        text=text.replace('## Reuse rule\n',review+'## Reuse rule\n')
    # Keep prose source locators readable without changing any file identifier.
    import re
    text=re.sub(r'\bsource(?=\d)', 'source leaf ', text)
    text=re.sub(r'\bnative(?=\d)', 'native ', text)
    text=re.sub(r'\b(all|the|of|and|on|after|including|contains|contributes|has)(?=\d)',r'\1 ',text)
    (D/'case.md').write_text(text)
    if publish:
        assert applied,'Publish index only after the actual source transaction'
        name='knowledge/CHEATSHEET/CASES.tsv'
        row={'case':'G030','volume':'VI','scan page':'article witnesses9–655; exact individual rare and mixed scopes in native_readings.json','printed page':'exact native locators in the source reading receipts','kind':'prime atom morphism, raised contours, hidden arguments, deferred notes and quoted-source provenance','files':'cases/G030/case.md; cases/G030/native_readings.json; cases/G030/notation_source_decisions.json; cases/G030/root_vi_binding_receipt.json; cases/G030/notation_applied_receipt.json; cases/G030/a0018_receipt.json','decision':'39 notation places and A0018; 253 article scopes; original333 zero atoms and1315 circle atoms including2 hidden rings; 118 triple-prime runs and12 combined forms per edition; six current node comparisons; 756 changed paths with exact inverse/forward reconstruction. Extra editorial quotation tokens retain their own cited provenance.','checked by':'root; vi_glyphs; vi_pages (actual scopes and independent source checks in the linked receipts)','written by':'vi_notation'}
        existing=[r for r in read_tsv(name) if r['case']=='G030']
        if existing:update_row(name,'case','G030',row)
        else:append_tsv(name,row)
        index=OUT/'knowledge/CHEATSHEET/INDEX.md'
        with index.open('r+') as f:
            fcntl.flock(f,fcntl.LOCK_EX);old=f.read();tag='- [G030 — '
            line='- [G030 — Volume VI prime atoms, raised contours and quoted-source provenance](cases/G030/case.md):39 notation places and A0018; actual article witnesses and occurrence maps for mixed contours; six current node comparisons; exact emitting-note/quotation ownership and756 source-file reconstructions.'
            body='\n'.join(line if s.startswith(tag) else s for s in old.splitlines())
            if tag not in old:body+='\n\n'+line
            f.seek(0);f.truncate();f.write(body.rstrip()+'\n')
        verified={
          'N001':'Native 88 enumerators 1–5 have narrow vertical raised zeros. The exact original VI article map selects 333 zero atoms; mixed sections use individually read occurrences, with actual-view pages separately recorded.',
          'N002':'Native 129 first-row angle marks and the named later notice witnesses have small round rings. The original VI map selects 1,315 circle atoms, including two hidden phantom atoms on 476; 199 initially zero-spelled atoms follow the actual ring readings. Mixed article scopes S020/S021/S022/S030 use exact per-position decisions.',
          'N004':'The checked current VI active-apostrophe expansion maps one apostrophe to one prime atom. The original physical map has 2,672 single-prime runs, including eight hidden runs. All 12 combined prime/power occurrences retain the following numeral in the same superscript list; six actual node comparisons and all three current preamble bindings are recorded in G030.',
          'N005':'Native 130 first-table second values have two detached oblique strokes. The original VI physical map has 2,934 double-prime runs, including two hidden runs. Added A0018 on 302 uses the actually opened grey witness to settle the two strokes of 770 double-prime 2143; both target dot superscripts were locally repaired before the notation pass.',
          'N006':'All 118 original VI triple-prime positions have exact primary and independent native readings, including the dense early Palladis runs and the late chronometric scopes. Each printed run maps to exactly three prime atoms; the separate theta-prime cube retains one prime followed by the numeral 3.'}
        for rid,description in verified.items():
            old=next(r for r in read_tsv('standards/NOTATION.tsv') if r['id']==rid)
            marker=' C3 Volume VI: '
            example=old['print-verified example'].split(marker)[0]+marker+description
            basis=old['basis']
            extra=' Volume VI current native decisions, six exact node comparisons and independent actual-byte certificates are in knowledge/CHEATSHEET/cases/G030/case.md. Historical numerical census columns remain unchanged.'
            if extra not in basis:basis+=extra
            update_row('standards/NOTATION.tsv','id',rid,{'print-verified example':example,'basis':basis})
    print('G030 case written; applied =',applied,'index published =',publish)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--publish',action='store_true');build(parser.parse_args().publish)
