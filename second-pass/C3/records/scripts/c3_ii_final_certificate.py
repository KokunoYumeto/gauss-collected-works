#!/usr/bin/env python3
"""Verify current II notation files against exact ledgers and supplied inputs."""
import collections
import hashlib
import json
import zipfile

from c3_records import ROOT, OUT, active_path, read_tsv, event
from c3_i_notation import inverse_file, forward_file, prior_c3_reference
from c3_ii_notation import EDITIONS, IDS, inventory

CASE = OUT / 'knowledge/CHEATSHEET/cases/G021'
RECEIPT = json.loads((CASE/'notation_applied_receipt.json').read_text())
INITIAL = {r['file']:r['before sha256'] for r in RECEIPT['file certificates']}
FAMILY_IDS = {v[0] for k,v in IDS.items() if k != 'zero-retained'}
POST_PATH = CASE/'beta353_receipt.json'
POST = (json.loads(POST_PATH.read_text())['files'] if POST_PATH.exists() else [])
POST_BY_FILE = {r['file']:r for r in POST}


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def reverse_post_notation(current, relative, allrows):
    """Verify the explicit later beta353 operation before the notation inverse."""
    post = POST_BY_FILE.get(relative)
    if post is None:
        return current, []
    assert sha(current) == post['after SHA-256']
    assert post['after'] == post['before'].replace(r'\beta', r'\varbeta')
    assert post['before'].count(r'\beta') == 2
    assert post['after'].count(r'\varbeta') == 2
    assert current.count(post['after']) == 1
    before = current.replace(post['after'], post['before'], 1)
    assert sha(before) == post['before SHA-256']
    rows = [r for r in allrows if r['volume'] == 'II'
            and r['file'].removeprefix('repo/') == relative
            and r['scan page'] == '353'
            and r['before'] == post['before'] and r['after'] == post['after']]
    assert len(rows) == 1
    assert inverse_file(current, rows) == before
    assert forward_file(before, rows) == current
    return before, rows


def main():
    results=[]; totals=collections.Counter()
    archive=ROOT.parent/'upload/GAUSS_STANDARD_CHECK_C2_edition_files.zip'
    with zipfile.ZipFile(archive) as z:
        names=set(z.namelist())
        for edition,(_,_,ledger) in EDITIONS.items():
            allrows=read_tsv(ledger)
            selected=[r for r in allrows if r['volume']=='II' and r['kind']=='notation'
                      and r['place'] in FAMILY_IDS]
            byfile=collections.defaultdict(list)
            for r in selected:byfile[r['file']].append(r)
            for relative,rows in byfile.items():
                current=active_path(relative).read_bytes().decode('utf-8')
                notation_result,post_rows=reverse_post_notation(current,relative,allrows)
                prior=inverse_file(notation_result,rows)
                assert sha(prior)==INITIAL[relative]
                assert forward_file(prior,rows)==notation_result
                member='out/repo/'+relative
                supplied=(z.read(member).decode('utf-8') if member in names
                          else (ROOT/'repo'/relative).read_bytes().decode('utf-8'))
                others=[r for r in allrows if r.get('place') and r['volume']=='II'
                        and r['file'].removeprefix('repo/')==relative
                        and not (r['kind']=='notation' and r['place'] in FAMILY_IDS)
                        and r not in post_rows]
                rebuilt=prior_c3_reference(supplied,others,'keep')
                assert rebuilt==prior,(edition,relative,'supplied input plus recorded local C3 changes')
                basis='supplied C2 input' if supplied==prior else 'supplied C2 input plus other recorded C3 changes'
                totals[basis]+=1;totals[edition]+=1
                results.append({'edition':edition,'file':relative,
                                'preimage sha256':sha(prior),'current sha256':sha(current),
                                'notation transaction result sha256':sha(notation_result),
                                'supplied input sha256':sha(supplied),'preimage basis':basis,
                                'other C3 exact fragments':len(others),'notation fragments':len(rows),
                                'post-notation source-reading fragments':len(post_rows),
                                'post-notation inverse and forward exact':True,
                                'inverse exact':True,'forward exact':True,'supplied-input replay exact':True})
    assert len(results)==211
    residual={}
    for edition in EDITIONS:
        _, occurrences=inventory(edition)
        residual[edition]=dict(collections.Counter(r['family'] for r in occurrences))
        assert residual[edition]=={'zero-retained':342,'ring-retained':11}
    receipt={'scope':'Volume II current notation-edited files only; no source mutation',
             'file count':len(results),'totals':dict(totals),'residual candidates':residual,
             'post-notation operation': {
                 'receipt':'beta353_receipt.json',
                 'receipt SHA-256':hashlib.sha256(POST_PATH.read_bytes()).hexdigest(),
                 'files':len(POST),
                 'glyph changes per edition':2,
                 'exact fragments per edition':1,
                 'verification':'Each current whole-file hash matches the recorded postimage; reversing its single exact display recovers the recorded whole-file preimage. That preimage is then checked by the unchanged notation inverse. Replaying both operations recovers every current byte.'
             } if POST else None,
             'files':results}
    (CASE/'final_source_certificate.json').write_text(json.dumps(receipt,indent=2)+'\n')
    event('C3-II-FINAL-SOURCE-CERTIFICATE','ii_notation',
          'Current 211 notation files verified against exact inverse/forward fragments and independently '
          'against the supplied C2 inputs plus the other recorded C3 edits. Raw newline bytes are retained. '
          'The later beta353 operation is explicitly reversed first and replayed last: three files, '
          'two glyph changes and one exact display fragment per edition; all recorded whole-file hashes agree. '
          'Actual preimage counts: '+repr(dict(totals))+'. Actual residual 342 canonical zeros and 11 rings '
          'per edition. Per-file current SHA values in G021/final_source_certificate.json.',
          'computation or formal certificate')
    print(json.dumps({k:v for k,v in receipt.items() if k!='files'},indent=2))


if __name__=='__main__':main()
