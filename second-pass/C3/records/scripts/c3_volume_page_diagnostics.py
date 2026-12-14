#!/usr/bin/env python3
"""Run the supplied page checker on one released-order volume's active overlay.

This command supplies source diagnostics only. It confers no visual-reading
credit and creates no editorial exception. Other-volume rows are preserved.
"""
import argparse
import csv
import datetime
import fcntl
import json
import sys

from c3_records import ROOT, OUT

sys.path.insert(0,str(ROOT/'tools'))
import check_pages


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--volume',required=True)
    args=ap.parse_args()
    rows,left,parsed=check_pages.evaluate(ROOT,OUT,only=args.volume)
    assert all(row[0]==args.volume for row in rows)
    assert all(v==args.volume for v,e in parsed)
    dest=OUT/'analysis'/('c3_CHECK_PAGES_'+args.volume+'.tsv')
    check_pages.write_report(dest,rows,left,parsed)
    fields=['volume','edition','scan page','kind','text','exception']
    fresh=[dict(zip(fields,row)) for row in rows]
    path=OUT/'CHECK_PAGES.tsv'
    with path.open('r+',encoding='utf-8',newline='') as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        reader=csv.DictReader(f,delimiter='\t')
        assert reader.fieldnames==fields
        old=list(reader)
        other=[r for r in old if r['volume']!=args.volume]
        previous=[r for r in old if r['volume']==args.volume]
        if fresh!=previous:
            merged=other+fresh
            assert [r for r in merged if r['volume']!=args.volume]==other
            f.seek(0);f.truncate()
            writer=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n')
            writer.writeheader();writer.writerows(merged);f.flush()
    receipt={'volume':args.volume,'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'previous selected rows':previous,'current selected rows':fresh,
             'other-volume rows preserved':len(other),'remaining defects':left,
             'parsed pages':{str(k):v for k,v in parsed.items()}}
    log=OUT/'analysis'/('c3_'+args.volume+'_page_diagnostics.json')
    log.write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
    print('Volume',args.volume,'current rows',len(fresh),'other-volume rows preserved',len(other))
    print('Diagnostic receipt:',log)


if __name__=='__main__':
    main()
