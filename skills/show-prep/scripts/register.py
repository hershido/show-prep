"""Install the same skill directory in either or both agent homes."""
from pathlib import Path
import argparse, os, shutil, tempfile
from knowledge import root
ROOT=Path(__file__).resolve().parents[1]
def files(folder):
    return {f.relative_to(folder):f.read_bytes() for f in folder.rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.suffix!='.pyc'}
def register(host):
    home=Path.home()
    codex=Path(os.environ['CODEX_HOME'])/'skills' if os.environ.get('CODEX_HOME') else home/'.agents/skills'
    claude=Path(os.environ.get('CLAUDE_CONFIG_DIR',home/'.claude'))/'skills'
    for k,parent in [('codex',codex),('claude',claude)]:
        if host not in (k,'both'):continue
        parent=parent.expanduser().resolve()
        target=parent/'show-prep'
        if target.exists() or target.is_symlink():
            if files(target)!=files(ROOT):raise SystemExit(f'Existing copy differs. Preserve or move it first: {target}')
            print('Already installed',target)
            continue
        parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as tmp:
            stage=Path(tmp)/'show-prep'
            shutil.copytree(ROOT,stage,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
            stage.rename(target)
        print('Installed',target)
def install_library(folder):
    folder=folder.expanduser().resolve()
    modules=sorted(folder.glob('*/*/*/module.json'))
    if not modules:raise SystemExit('No module manifests in this folder')
    for f in modules:
        src=f.parent
        target=root()/src.relative_to(folder)
        if not target.resolve().is_relative_to(root()) or any(x.is_symlink() for x in [*src.rglob('*'),src,src.parent,src.parent.parent]):
            raise SystemExit('Use regular module directories')
        if target.is_symlink() or target.exists():
            if target.is_symlink() or files(target)!=files(src):raise SystemExit(f'Existing module differs, preserved: {target}')
            continue
        target.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            stage=Path(tmp)/'module'
            shutil.copytree(src,stage,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
            stage.rename(target)
        print('Installed module',target)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('host',choices=['both','codex','claude'])
    p.add_argument('--knowledge',type=Path,help='Optional trusted library folder to install independently')
    args=p.parse_args()
    if args.knowledge:install_library(args.knowledge)
    register(args.host)
