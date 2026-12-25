"""Test the generic routing helper using a synthetic desk."""
import json, tempfile, unittest
from pathlib import Path
class Checks(unittest.TestCase):
    def setUp(self):
        self.profile=dict(model='Test', evidence=['synthetic'],pools={'Mix':{'limit':12},'LR':{'limit':1},'In':{'limit':20}},
            rules={k:dict(role=k,widths={str(w):{pool:1} for w in widths})
                   for k,pool,widths in [('input','In',[1]),('group','Mix',[2]),('aux','Mix',[1,2]),('main','LR',[2])]},
            routes=[['input','main','assign']])
    def test_transfer_capacity(self):
        from transfer import read,plan
        profile=self.profile
        items={str(i):dict(kind='aux' if i<7 else 'group',name=str(i),width=2) for i in range(12)}
        source=dict(items=items,routes=[])
        self.assertEqual(plan(source,profile)['used']['Mix'],12)
        items['extra']=dict(kind='aux',name='Extra',width=1)
        result=plan(source,profile)
        self.assertNotIn('extra',result['allocation'])
        self.assertEqual(len(result['issues']),1)
    def test_transfer_unknown(self):
        from transfer import read,plan
        profile=self.profile
        source={'items':{'A':dict(name='Keys',kind='input',width=2),'B':dict(name='Lead',kind='input',width=1)},
                'routes':[{'from':'A','to':'B','type':'send'},{'from':'B','to':'B','type':'assign'}]}
        result=plan(source,profile)
        self.assertEqual([r['status'] for r in result['routes']],['blocked','review'])
        source['routes'][0]['to']='missing'
        with self.assertRaises(ValueError):plan(source,profile)
    def test_transfer_inventory(self):
        from transfer import inventory,plan,read
        d=dict(model='Fixture',version=1,sha256='test',strips={
            'CH1':dict(n='Lead',st=False,links=[['GRP7',None,'']]),
            'CH2':dict(n='Extra',st=False,links=[['GRP7',None,'']]),
            'GRP7':dict(n='Main',st=True,links=[])})
        with self.assertRaises(ValueError):inventory(d,{'CH1':'input'})
        src=inventory(d,{'CH1':'input','GRP7':'main'})
        result=plan(src,self.profile)
        self.assertEqual(result['routes'][0]['status'],'proposed')
        self.assertTrue(src['excluded_inbound'])
        self.assertTrue(result['issues'])
    def test_transfer_csv(self):
        import subprocess,sys,csv
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            source={'items':{'A':dict(name='Lead',kind='input',width=1),'B':dict(name='Main',kind='main',width=2)},
                    'routes':[{'from':'A','to':'B','type':'assign'}]}
            (p/'source.json').write_text(json.dumps(source))
            (p/'profile.json').write_text(json.dumps(self.profile))
            subprocess.run([sys.executable,Path(__file__).with_name('transfer.py'),p/'source.json',p/'profile.json',p/'output'],check=True,capture_output=True)
            with (p/'output/mapping.csv').open(encoding='utf-8-sig') as f:
                self.assertEqual(list(csv.reader(f))[1][6],'LR 1 (Main)')
if __name__=='__main__':unittest.main()
