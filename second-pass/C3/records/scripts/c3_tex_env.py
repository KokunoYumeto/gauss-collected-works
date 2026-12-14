"""Configure the installed TeX tree locally; system package post-install files are absent."""
import os
import pathlib
import subprocess
import tempfile
import fcntl

ROOT=pathlib.Path(__file__).resolve().parents[2]
LOCAL=ROOT/'texmf-c3'

def _ensure_runtime_font_map():
    """Restore only the two exact upstream mappings checked in III and VI.

    The physical fonts and metrics are the installed originals. These entries
    bind the TFM names to those files; the before/after converter receipts are
    retained in out/analysis/{III,VI}/runtime_font_diagnostic.
    """
    target=LOCAL/'fonts/map/pdftex/c3/pdftex.map'
    target.parent.mkdir(parents=True,exist_ok=True)
    entries=(b'lcircle10 LCIRCLE10 <lcircle1.pfb',
             b'cmex10   CMEX10   <cmex10.pfb')
    with target.with_suffix('.lock').open('a+b') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        before=target.read_bytes() if target.exists() else b''
        after=before
        for entry in entries:
            name=entry.split()[0]
            matches=[line for line in after.splitlines()
                     if line.split() and line.split()[0]==name]
            if matches and matches!=[entry]:
                raise RuntimeError('Conflicting runtime font mapping: '+name.decode())
            if not matches:
                after+=(b'' if not after or after.endswith(b'\n') else b'\n')+entry+b'\n'
        if after!=before:
            with tempfile.NamedTemporaryFile(mode='wb',dir=target.parent,
                                             prefix='pdftex-',suffix='.map',
                                             delete=False) as pending:
                pending.write(after)
                temporary=pathlib.Path(pending.name)
            temporary.replace(target)

def environment():
    _ensure_runtime_font_map()
    (LOCAL/'web2c').mkdir(parents=True,exist_ok=True)
    cfg=LOCAL/'web2c/texmf.cnf'
    contents='\n'.join([
        'TEXMFDIST = /usr/share/texlive/texmf-dist',
        'TEXMFLOCAL = /usr/share/texmf',
        'TEXMFHOME = '+str(LOCAL),
        'TEXMFVAR = '+str(LOCAL/'var'),
        'TEXMFCONFIG = '+str(LOCAL/'config'),
        'TEXMF = {$TEXMFHOME,$TEXMFVAR,$TEXMFLOCAL,$TEXMFDIST}',
        'TEXMFDBS = {$TEXMFHOME,$TEXMFVAR,$TEXMFLOCAL,$TEXMFDIST}',
        'VARTEXFONTS = '+str(LOCAL/'fonts'),
    ])+'\n'
    # Parallel edition builds call this function. Do not truncate a shared
    # configuration while another engine can be reading it.
    if not cfg.exists() or cfg.read_text() != contents:
        with tempfile.NamedTemporaryFile(mode='w', dir=cfg.parent,
                                         prefix='texmf-', suffix='.cnf',
                                         delete=False) as pending:
            pending.write(contents)
            temporary = pathlib.Path(pending.name)
        temporary.replace(cfg)
    env=os.environ.copy()
    env['TEXMFCNF']=str(LOCAL/'web2c')+':/etc/texmf/web2c:/usr/share/texlive/texmf-dist/web2c'
    return env

def ensure_xelatex():
    env=environment()
    fmt=LOCAL/'web2c/xelatex.fmt'
    if not fmt.exists():
        config=LOCAL/'tex/generic/config';config.mkdir(parents=True,exist_ok=True)
        # A later active volume can require additional installed languages.
        # Retain that explicit configuration when rebuilding the local format.
        language=config/'language.dat'
        if not language.exists():
            language.write_text('english hyphen.tex\n')
        run=subprocess.run(['xetex','-ini','-etex','-interaction=nonstopmode','-halt-on-error','-jobname=xelatex','xelatex.ini'],cwd=LOCAL/'web2c',env=env,capture_output=True,text=True)
        (LOCAL/'web2c/format-build.txt').write_text(run.stdout+run.stderr)
        print(run.stdout[-5000:]+run.stderr[-1000:])
        if run.returncode or not fmt.exists():
            raise RuntimeError('xelatex format generation failed')
    return env

if __name__=='__main__':
    env=ensure_xelatex()
    print('Local xelatex format ready:',LOCAL/'web2c/xelatex.fmt')
