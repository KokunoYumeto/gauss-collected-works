#!/usr/bin/env python3
"""Append only explicitly approved, actually viewed root second readings."""
import json
from pathlib import Path
from c3_vi_read_record import CASE, record

def second(scope_id, finding):
    rows=json.loads((CASE/'native_readings.json').read_text())['readings']
    source=[r for r in rows if r['scope id']==scope_id]
    assert len(source)==1,scope_id
    source=source[0]
    assert source['worker']=='vi_pages',source['worker']
    selected=source['selected physical candidates']
    raised=[r['leaf kind ordinal'] for r in selected if r['family'].startswith(('zero','ring'))]
    primes=[r['leaf kind ordinal'] for r in selected if r['family'].startswith('p')]
    record(source['source leaf'],'root-second',
           [Path(i['file']).name for i in source['images']],finding,
           raised=raised,primes=primes,selected_atom=r'^{\circ}',
           scope_id=scope_id.replace('primary-vi_pages','second-root'))
