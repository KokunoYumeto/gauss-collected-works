"""Record only actual opened English PDF/native comparisons for Volume III."""
from pathlib import Path
import hashlib
import json
import sys
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import OUT,event

D=OUT/'reviews/III/english'
MANIFEST=D/'render_manifest.json'
RECEIPT=D/'iii_pages_review.json'
SUPPLEMENTS=D/'iii_pages_render_supplements.json'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def render_supplement(leaf,page,clip,label):
    """Render a bounded emitted-note region; this supplies no reading credit."""
    import fitz
    manifest=json.loads(MANIFEST.read_text());pdf=OUT/manifest['PDF']
    assert sha(pdf)==manifest['PDF SHA-256']
    prior=json.loads(SUPPLEMENTS.read_text()) if SUPPLEMENTS.exists() else {'PDF':manifest['PDF'],'PDF SHA-256':manifest['PDF SHA-256'],'regions':[]}
    assert prior['PDF SHA-256']==manifest['PDF SHA-256']
    name=f's{leaf:04}_pdf{page:04}_{label}.png';path=D/name
    assert not any(Path(r['image']).name==name for r in prior['regions'])
    with fitz.open(pdf) as doc:
        pix=doc[page-1].get_pixmap(matrix=fitz.Matrix(300/72,300/72),clip=fitz.Rect(clip),colorspace=fitz.csGRAY)
        pix.save(path)
    prior['regions'].append({'source leaf':leaf,'PDF page':page,'clip points':list(clip),'image':path.relative_to(OUT).as_posix(),'SHA-256':sha(path),'width':pix.width,'height':pix.height,'supplement purpose':'Deferred note outside the main-text source-anchor band; generated only, not a reading claim.'})
    SUPPLEMENTS.write_text(json.dumps(prior,indent=2)+'\n')
    return name

def record(leaf,pdf_names,native_paths,scope,finding):
    assert pdf_names and native_paths and scope.strip() and finding.strip()
    manifest=json.loads(MANIFEST.read_text());pdf=OUT/manifest['PDF']
    assert sha(pdf)==manifest['PDF SHA-256'],'PDF bytes no longer match the render manifest'
    prior=json.loads(RECEIPT.read_text()) if RECEIPT.exists() else dict(volume='III',edition='english',worker='iii_pages',
        status='partial actual-view review',PDF=manifest['PDF'],leaves=[])
    if 'PDF SHA-256' in prior:assert prior['PDF SHA-256']==manifest['PDF SHA-256'],'Build changed; explicit reconciliation is required'
    assert all(r['source leaf']!=leaf for r in prior['leaves']),'Duplicate leaf review'
    viewed=[]
    supplements=json.loads(SUPPLEMENTS.read_text()) if SUPPLEMENTS.exists() else None
    regions=manifest['regions']+(supplements['regions'] if supplements else [])
    if supplements:assert supplements['PDF SHA-256']==manifest['PDF SHA-256']
    for name in pdf_names:
        match=[r for r in regions if Path(r['image']).name==name]
        assert len(match)==1 and match[0]['source leaf']==leaf
        r=match[0];assert sha(OUT/r['image'])==r['SHA-256'];viewed.append(r)
    native=[]
    for path in native_paths:
        p=OUT/path;assert p.is_file();native.append({'image':path,'SHA-256':sha(p),'view evidence':'Actually opened by iii_pages for this PDF comparison'})
    row={'source leaf':leaf,'target scope':scope,'status':'reviewed','viewed PDF images':viewed,
         'viewed native images':native,'finding':finding}
    prior['leaves'].append(row);prior['leaves'].sort(key=lambda r:r['source leaf'])
    prior['PDF SHA-256']=manifest['PDF SHA-256'];prior['render manifest SHA-256']=sha(MANIFEST)
    if supplements:prior['supplement render manifest SHA-256']=sha(SUPPLEMENTS)
    prior['reviewed leaf count']=len(prior['leaves']);prior['viewed PDF band count']=sum(len(r['viewed PDF images']) for r in prior['leaves'])
    prior['viewed native image count']=sum(len(r['viewed native images']) for r in prior['leaves'])
    RECEIPT.write_text(json.dumps(prior,ensure_ascii=False,indent=2)+'\n')
    lines=['# Volume III — English PDF comparisons by iii_pages\n\n',
        f"Current PDF: `{manifest['PDF']}`, SHA-256 `{manifest['PDF SHA-256']}`.\n\n",
        f"{prior['reviewed leaf count']} assigned leaf comparisons recorded; {prior['viewed PDF band count']} actual PDF-band openings and {prior['viewed native image count']} actual native-crop openings.\n\n",
        'The scope is limited to the named notation, correction, and source-finding regions. Neither image generation nor text extraction supplies reading credit.\n\n']
    for r in prior['leaves']:
        lines.extend([f"## Source scan {r['source leaf']}\n\n",r['target scope']+'\n\n',r['finding']+'\n\n','Actually opened PDF bands:\n\n'])
        for a in r['viewed PDF images']:lines.append(f"- `{a['image']}`, SHA-256 `{a['SHA-256']}`.\n")
        lines.append('\nActually opened native witnesses:\n\n')
        for a in r['viewed native images']:lines.append(f"- `{a['image']}`, SHA-256 `{a['SHA-256']}`.\n")
        lines.append('\n')
    (D/'iii_pages_review.md').write_text(''.join(lines))
    event('C3-III-EN-PDF-'+str(leaf),'iii_pages',
          'Actually opened '+', '.join(pdf_names)+' and native witnesses '+', '.join(native_paths)+'. '+finding+
          ' Current PDF and all image hashes are recorded in reviews/III/english/iii_pages_review.json. No whole-leaf reading credit.',
          kind='targeted proof check')
    return leaf,len(viewed),len(native)
