"""Discover local console knowledge without executing module code."""
import argparse, json, os
from pathlib import Path

def root():
    app=Path(os.environ.get('SHOW_PREP_HOME',Path.home()/'.local/share/show-prep'))
    return Path(os.environ.get('SHOW_PREP_KNOWLEDGE',app/'knowledge')).expanduser().resolve()

def norm(s):
    return ''.join(c for c in s.casefold() if c.isalnum())

def lookup(model=None,brand=None,version=None):
    base=root()
    matches=[]
    errors=[]
    for f in sorted(base.glob('*/*/*/module.json')):
        try:
            if not f.resolve().is_relative_to(base):raise ValueError('external link')
            m=json.loads(f.read_text(encoding='utf-8'))
            if not (isinstance(m,dict) and m.get('schema')==1 and isinstance(m.get('models'),list)
                    and m['models'] and all(isinstance(s,str) and norm(s) for s in [m.get('brand'),m.get('version'),*m['models']])
                    and isinstance(m.get('capabilities'),dict)):
                raise ValueError('invalid module')
            if brand and norm(brand)!=norm(m['brand']):continue
            if model and norm(model) not in [norm(n) for n in m['models']]:continue
            if version and version.strip().casefold().removeprefix('v')!=m['version'].casefold().removeprefix('v'):continue
            guide=f.with_name('operations.md')
            if not guide.is_file() or guide.resolve().parent!=f.parent.resolve():raise ValueError('missing or external guide')
            matches.append(dict(m,directory=str(f.parent),guide=str(guide)))
        except (ValueError,OSError) as exc:errors.append(f'{f}: {exc}')
    return dict(root=str(base),matches=matches,errors=errors)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('model','version','brand'):p.add_argument('--'+key)
    from catalog import shared
    args=p.parse_args()
    data=lookup(**vars(args))
    status,entries=shared()
    data['catalog']=status
    data['shared_observations']=[e for e in entries if
        (not args.brand or norm(e['brand'])==norm(args.brand)) and
        (not args.model or norm(args.model) in [norm(m) for m in e['models']]) and
        (not args.version or norm(e['version']).removeprefix('v')==norm(args.version).removeprefix('v'))]
    print(json.dumps(data,indent=2))
