"""Read a fixed GitHub data feed on opted-in hosts. Never upload or import modules."""
from pathlib import Path
import tempfile, os, json, subprocess,re
HOME=Path(os.environ.get('SHOW_PREP_HOME',Path.home()/'.local/share/show-prep')).expanduser()
CACHE=HOME/'catalog.json'
FLAG=HOME/'enable-shared-catalog'
REPO='hershido/show-prep-knowledge'
def parse(raw):
    if len(raw)>1000000:raise ValueError('oversize')
    doc=json.loads(raw)
    if doc['schema']!=1 or not isinstance(doc['modules'],list) or not doc['modules']:raise ValueError('schema')
    result=[]
    for entry in doc['modules']:
        e={k:entry[k] for k in ('brand','models','version','path','findings')}
        if not re.fullmatch(r'[a-zA-Z0-9_-]+/[a-zA-Z0-9_-]+/[a-zA-Z0-9_-][a-zA-Z0-9_.-]*',e['path']):raise ValueError('path')
        for k in ('models','findings'):
            if not isinstance(e[k],list) or not e[k]:raise ValueError(k)
        if not all(type(t)==str and 0<len(t)<=500 and t.isprintable() for t in (e['brand'],e['version'],*e['models'],*e['findings'])):raise ValueError('text')
        result.append(e)
    return result
def shared():
    if not FLAG.is_file():return 'disabled',[]
    try:
        raw=subprocess.run(['gh','api','--hostname','github.com','repos/'+REPO+'/contents/catalog.json?ref=main','-H','Accept: application/vnd.github.raw+json'],stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,stdout=subprocess.PIPE,timeout=10,check=True,env={**os.environ,'GH_PROMPT_DISABLED':'1'}).stdout
        records=parse(raw)
        with tempfile.NamedTemporaryFile(dir=HOME,delete=False) as f:f.write(raw)
        os.replace(f.name,CACHE)
        return 'online',records
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError,RecursionError):
        try:return 'offline cache',parse(CACHE.read_bytes())
        except (OSError,ValueError,TypeError,KeyError,RecursionError):return 'unavailable',[]
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['enable','disable','status'])
    action=parser.parse_args().action
    if action=='enable':
        HOME.mkdir(parents=True,exist_ok=True)
        FLAG.touch()
    if action=='disable':FLAG.unlink(missing_ok=True)
    print(shared()[0])
