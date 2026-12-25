"""Test the generic routing helper using a synthetic desk."""
import json, tempfile, unittest
import catalog, hashlib, os
from unittest.mock import patch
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

class CatalogChecks(unittest.TestCase):
    raw = b'{"schema":1,"modules":[{"brand":"Demo","path":"demo/test/v1","version":"1","models":["Demo"],"findings":["test"]}]}'

    def setUp(self):
        env = patch.dict(os.environ, {"SHOW_PREP_CATALOG": "github"})
        env.start()
        self.addCleanup(env.stop)
        pin = patch.object(catalog, "SHA256", hashlib.sha256(self.raw).hexdigest())
        pin.start()
        self.addCleanup(pin.stop)

    def test_default_no_fetch(self):
        del os.environ["SHOW_PREP_CATALOG"]
        with patch.object(catalog, "fetch") as fetch:
            self.assertEqual(catalog.shared(), ("disabled", []))
            fetch.assert_not_called()

    def test_pinned_online(self):
        with patch.object(catalog.subprocess, "run") as run:
            run.return_value.stdout = self.raw
            status, records = catalog.shared()
            self.assertEqual(status, "verified online")
            self.assertEqual(records[0]["brand"], "Demo")
            self.assertTrue(any(x.endswith("?ref=" + catalog.REVISION) for x in run.call_args.args[0]))

    def test_tampering_rejected_before_parsing(self):
        with patch.object(catalog, "fetch", return_value=self.raw + b" "), patch.object(catalog, "parse") as parse:
            self.assertEqual(catalog.shared(), ("integrity check failed", []))
            parse.assert_not_called()

    def test_offline(self):
        with tempfile.TemporaryDirectory() as td, patch.object(catalog, "fetch") as fetch:
            p = Path(td) / "catalog.json"
            os.environ["SHOW_PREP_CATALOG"] = str(p)
            self.assertEqual(catalog.shared(), ("unavailable", []))
            p.write_bytes(self.raw)
            self.assertEqual(catalog.shared()[0], "verified offline")
            p.write_bytes(self.raw.replace(b"Demo", b"Fake"))
            self.assertEqual(catalog.shared(), ("integrity check failed", []))
            fetch.assert_not_called()

    def test_no_fallback_on_network_failure(self):
        with patch.object(catalog, "fetch", side_effect=OSError):
            self.assertEqual(catalog.shared(), ("unavailable", []))


if __name__=='__main__':unittest.main()
