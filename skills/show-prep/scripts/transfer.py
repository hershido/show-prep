"""Plan logical routing against an evidence-backed desk profile. No native writes."""
import argparse, csv, json
from pathlib import Path

def check(ok, message):
    if not ok: raise ValueError(message)

def plan(source, profile):
    items=source['items']
    pools=profile['pools']
    check(items and profile['model'] and profile['evidence'],'Missing inventory or target evidence')
    used={key:0 for key in pools}
    for pool in pools.values():
        check(type(pool['limit']) is int and pool['limit']>=0,'Invalid pool limit')
    mapped={}
    issues=[]
    for key,item in items.items():
        kind=item['kind']
        width=item['width']
        check(type(width) is int and width>0,'Invalid width')
        rule=profile['rules'].get(kind)
        costs=rule and rule['widths'].get(str(width))
        if not costs:
            issues.append(f'{key} · No confirmed {kind} mapping for width {width}')
            continue
        for pool,cost in costs.items():
            check(pool in pools and type(cost) is int and cost>0,'Invalid resource cost')
        full=[p for p,c in costs.items() if used[p]+c>pools[p]['limit']]
        if full:
            issues.append(f"{key} · Capacity exceeded in {', '.join(full)}")
            continue
        loc=[]
        for p,c in costs.items():
            start=used[p]+1
            used[p]+=c
            loc.append(f'{p} {start}' + (f'–{used[p]}' if c>1 else ''))
        mapped[key]={'role':rule['role'],'allocation':', '.join(loc),'name':item['name'],'width':width}
    routes=[]
    for r in source['routes']:
        a,b=r['from'],r['to']
        check(a in items and b in items,'Dangling route')
        status='blocked'
        if a in mapped and b in mapped:
            if [items[a]['kind'],items[b]['kind'],r['type']] in profile.get('routes',[]):
                status='proposed'
            else:status='review'
        if status!='proposed':issues.append(f'{a} → {b} · {status}')
        routes.append(dict(r,status=status))
    if source.get('excluded_inbound'):
        issues.append(f"{len(source['excluded_inbound'])} out-of-scope inbound links · inspect excluded_inbound")
    return dict(status='proposal only',source=source,target=profile,used=used,allocation=mapped,
                routes=routes,issues=issues,unchecked=['Physical patch and head amps','Levels, processing and plug-ins',
                'Tap and pan equivalence','Snapshots and automation','Surface and controls','Native file and editor'])

def inventory(d,selection):
    items={}
    routes=[]
    strips=d['strips']
    check(set(selection)<=set(strips),'Unknown selected strip')
    check(selection,'Specify the source scope')
    for key,kind in selection.items():
        v=strips[key]
        items[key]=dict(kind=kind,name=v['n'],width=2 if v['st'] else 1,source_record=v)
        for dest,db,tap in v['links']:
            check(dest in selection,f'Include linked destination {dest} from {key}')
            routes.append({'from':key,'to':dest,'type':'assign' if db is None else 'send','source_db':db,'source_tap':tap})
    excluded=[key for key in strips if key not in selection]
    inbound=[(key,link) for key in excluded for link in strips[key]['links'] if link[0] in selection]
    return dict(model=d['model'],version=d['version'],sha256=d['sha256'],items=items,routes=routes,
                excluded=excluded,excluded_inbound=inbound)

def read(path):
    def unique(pairs):
        check(len(dict(pairs))==len(pairs),'Duplicate key')
        return dict(pairs)
    return json.loads(path.read_text(encoding='utf-8'),object_pairs_hook=unique)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('source','profile','out'):parser.add_argument(arg,type=Path)
    parser.add_argument('--selection',type=Path,help='Explicit ID to role map for an inspected session.json')
    args=parser.parse_args()
    src=read(args.source)
    if args.selection:src=inventory(src,read(args.selection))
    result=plan(src,read(args.profile))
    data=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)
    args.out.mkdir(parents=True,mode=0o700)
    (args.out/'transfer.json').write_text(data,encoding='utf-8')
    def safe(x):
        return "'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x
    with (args.out/'mapping.csv').open('x',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['Source ID','Name','Source role','Width','Proposed role','Logical allocation','Proposed destinations','Review or blocked destinations'])
        for key,v in src['items'].items():
            m=result['allocation'].get(key,{})
            def destinations(ok):
                return ', '.join(result['allocation'].get(r['to'],{}).get('allocation',r['to'])+' ('+src['items'][r['to']]['name']+')' for r in result['routes'] if r['from']==key and (r['status']=='proposed')==ok)
            writer.writerow(map(safe,[key,v['name'],v['kind'],v['width'],m.get('role','REVIEW'),m.get('allocation',''),destinations(True),destinations(False)]))
    print(json.dumps({k:result[k] for k in ('status','used','issues','unchecked')},indent=2))
if __name__=='__main__':main()
