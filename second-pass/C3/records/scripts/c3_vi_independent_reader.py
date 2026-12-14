"""Append explicit, actually opened independent native readings for VI."""
import fcntl
import hashlib
import json
from pathlib import Path
from c3_records import OUT, event

D = OUT / 'knowledge/CHEATSHEET/cases/G030'

def record(primary_scope, names, observations, finding, suffix=''):
    """observations: r/p+ordinal -> (actual atom/stroke count, image name).

    The calling reader supplies every contour/count after opening the image.
    A primary receipt supplies only the exact historical candidate locator.
    """
    with (D / 'native_readings.lock').open('r') as stream:
        fcntl.flock(stream, fcntl.LOCK_SH)
        data = json.loads((D / 'native_readings.json').read_text())
    primary = next(r for r in data['readings'] if r['scope id'] == primary_scope)
    scope = 'vi_glyphs-second-' + primary_scope + ('-' + suffix if suffix else '')
    candidates = {}
    for candidate in primary['selected physical candidates']:
        kind = candidate['candidate kind']
        key = ('r' if kind == 'raised' else 'p') + str(candidate['leaf kind ordinal'])
        candidates[key] = candidate
    selected = []
    for key, (value, name) in observations.items():
        assert name in names, (key, name)
        c = dict(candidates[key])
        for field in ('selected atom', 'glyph reading', 'native image', 'read by', 'actually visible prime strokes'):
            c.pop(field, None)
        c['native image'] = str((D / name).resolve().relative_to(OUT.resolve()))
        c['read by'] = 'vi_glyphs'
        if key.startswith('r'):
            assert value in ('^{0}', '^{\\circ}')
            c['selected atom'] = value
            c['glyph reading'] = 'raised ring' if value == '^{\\circ}' else 'raised zero'
        else:
            assert isinstance(value, int) and value > 0
            c['actually visible prime strokes'] = value
        selected.append(c)
    images = []
    for name in names:
        p = (D / name).resolve()
        images.append({'file': str(p.relative_to(OUT.resolve())), 'SHA-256': hashlib.sha256(p.read_bytes()).hexdigest()})
    row = {'source leaf': primary['source leaf'], 'worker': 'vi_glyphs',
           'scope id': scope, 'finding': finding, 'images': images,
           'selected physical candidates': selected,
           'historical candidate locator receipt': primary_scope,
           'scope': 'Only the named images actually opened by vi_glyphs and the explicitly located candidates; no whole-page reading credit.'}
    with (D / 'native_readings.lock').open('w') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        p = D / 'native_readings.json'
        result = json.loads(p.read_text())
        assert not any(r['scope id'] == scope for r in result['readings']), scope
        result['readings'].append(row)
        result['actually viewed image-worker pairs'] = len({(r['worker'], i['file']) for r in result['readings'] for i in r['images']})
        p.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    event('C3-VI-INDEPENDENT-' + primary_scope + ('-' + suffix if suffix else ''),
          'vi_glyphs', finding + ' Exact historical positions and actual image hashes: G030/native_readings.json, ' + scope + '.',
          'targeted proof check')
    print(scope, len(selected), len(images))
