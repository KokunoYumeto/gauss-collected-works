"""Locked writes to the C3 records; reading decisions are supplied by the worker."""
import csv
import datetime
import fcntl
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[1]
ROOT = OUT.parent
WHO = 'GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '

HEADERS = {
    'PLACES_DONE.tsv': ['id','volume','scan page','file (under repo/)','line','what the scan shows','outcome','translations','read by','checked by'],
    'PLACES_ADDED_BY_RUN.tsv': ['id','volume','scan page','file (under repo/)','line','kind','what the note says','note file'],
    'ASTRA_NOTE_FILES_READ.tsv': ['file','volume','places it marks','read by'],
    'NOTATION_APPLIED.tsv': ['volume','edition','section','printed sign','the scan pages looked at','the LaTeX form','the row of NOTATION.tsv','occurrences changed','place ids'],
    'PROGRESS_C3.tsv': ['volume','places','outcomes with their counts','changes to the original','changes to the English','changes to the German','build','checkpoint'],
    'EVENT_TYPE_CORRECTIONS.tsv': ['original data row','original event SHA-256','statement id','original type','canonical type','reason'],
}

def read_tsv(name):
    with (OUT/name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def append_tsv(name, rows):
    if isinstance(rows, dict):
        rows = [rows]
    with (OUT/name).open('a+', encoding='utf-8', newline='') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        reader = csv.DictReader(f, delimiter='\t')
        fields = reader.fieldnames or HEADERS.get(name)
        if not fields:
            raise ValueError('Missing record header: '+name)
        existing = list(reader)
        if name in ('PLACES_DONE.tsv','PLACES_ADDED_BY_RUN.tsv'):
            seen = {r['id'] for r in existing}
            for row in rows:
                if row['id'] in seen:
                    raise ValueError('Repeated place '+row['id'])
                seen.add(row['id'])
        f.seek(0, 2)
        writer = csv.DictWriter(f, fieldnames=fields, delimiter='\t', lineterminator='\n')
        if f.tell() == 0:
            writer.writeheader()
        writer.writerows(rows)
        f.flush()

def append_markdown(name, text):
    with (OUT/name).open('a', encoding='utf-8') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(text)
        f.flush()

def update_row(name, key, value, updates):
    if name == 'CHECK_EVENTS.tsv':
        raise ValueError('Check events are append-only')
    with (OUT/name).open('r+', encoding='utf-8', newline='') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        reader=csv.DictReader(f,delimiter='\t'); fields=reader.fieldnames; rows=list(reader)
        found=[r for r in rows if r.get(key)==value]
        if len(found)!=1:
            raise ValueError((name,key,value,len(found)))
        found[0].update(updates)
        f.seek(0); f.truncate()
        writer=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n')
        writer.writeheader(); writer.writerows(rows); f.flush()

def event(statement, worker, outcome, kind='targeted proof check'):
    allowed = {'targeted proof check', 'independent re-proof', 'computation or formal certificate',
               'used and rechecked in this run', 'carried as background without fault found',
               "refuted, with the refined statement's id"}
    if kind not in allowed:
        raise ValueError('Check-event type outside the requested vocabulary: '+kind)
    append_tsv('CHECK_EVENTS.tsv', {
        'statement id': statement,
        'date': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
        'who': WHO+worker, 'type': kind, 'outcome': outcome,
    })

def places():
    with (ROOT/'records/PLACES_C3.tsv').open(encoding='utf-8', newline='') as f:
        result = {r['id']:r for r in csv.DictReader(f, delimiter='\t')}
    added = OUT/'PLACES_ADDED_BY_RUN.tsv'
    if added.exists():
        with added.open(encoding='utf-8', newline='') as f:
            result.update({r['id']:r for r in csv.DictReader(f, delimiter='\t')})
    return result

def add_place(pid, evidence, outcome, translations, worker, checked='', page=None, file=None, line=None):
    allowed_outcomes = {'right as it stands', 'corrected', 'doubt resolved, mark removed', 'doubt kept', 'source slip kept as printed', 'settled by the second witness', 'notation applied', 'exception recorded', 'not about the text'}
    if outcome not in allowed_outcomes:
        raise ValueError('Place outcome outside the requested vocabulary: ' + outcome)
    allowed_translations = {'carried into English and German', 'no counterpart in the translations', 'no translation of this volume yet', 'nothing changed'}
    if translations not in allowed_translations:
        raise ValueError('Translation status outside the requested vocabulary: ' + translations)
    p = places()[pid]
    append_tsv('PLACES_DONE.tsv', {
        'id':pid, 'volume':p['volume'], 'scan page':p['scan page'] if page is None else str(page),
        'file (under repo/)':p['file (under repo/)'] if file is None else file,
        'line':p['line'] if line is None else str(line),
        'what the scan shows':evidence, 'outcome':outcome, 'translations':translations,
        'read by':worker, 'checked by':checked,
    })
    event(pid,worker,evidence+' Outcome: '+outcome+'.')

def checked(pid, worker, evidence):
    with (OUT/'PLACES_DONE.tsv').open('r+', encoding='utf-8', newline='') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        reader = csv.DictReader(f,delimiter='\t'); fields = reader.fieldnames; rows = list(reader)
        matches = [r for r in rows if r['id']==pid]
        if len(matches)!=1 or matches[0]['read by']==worker:
            raise ValueError('Invalid independent-check assignment: '+pid)
        matches[0]['checked by']=worker
        f.seek(0); f.truncate()
        writer=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n')
        writer.writeheader(); writer.writerows(rows); f.flush()
    event(pid,worker,evidence)

def active_path(relative):
    relative = str(relative)
    if relative.startswith('repo/'):
        relative = relative[5:]
    candidate = OUT/'repo'/relative
    return candidate if candidate.exists() else ROOT/'repo'/relative

