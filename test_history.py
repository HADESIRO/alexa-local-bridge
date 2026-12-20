import json
import unittest
from unittest.mock import patch
from pathlib import Path
import test_ingress
from server import Store

class History(unittest.TestCase):
    setUp=test_ingress.Ingress.setUp
    request=test_ingress.Ingress.request

    def save(self,name):
        self.p['project']['entities'][0]['name']=name
        status,result=self.store.put(self.p)
        self.assertEqual(status,200)
        self.p['revision']=result['revision']
        return result['revision']

    def test_retention_and_restart(self):
        revisions=[self.save(str(n)) for n in range(8)]
        restored=Store(self.store.path)
        self.assertEqual([x['revision'] for x in restored.history()],revisions[2:7][::-1])
        self.assertIsNone(restored.snapshot(revisions[1])['project'])
        self.assertEqual(restored.snapshot(revisions[2])['project']['entities'][0]['name'],'2')
        self.assertNotIn('PRIVATE',self.store.path.read_text())
        self.assertNotIn('entities',str(restored.history()))
        self.assertNotIn('history',restored.read())

    def test_legacy(self):
        self.save('A')
        prev=self.store.path.with_suffix('.previous.json')
        prev.write_text(json.dumps(self.store.read()))
        self.save('B')
        self.store.path.write_text(json.dumps(self.store.read()))
        self.assertEqual(self.store.previous()['project']['entities'][0]['name'],'A')
        self.save('C')
        self.assertEqual(len(self.store.history()),2)
        self.assertEqual(self.store.previous()['project']['entities'][0]['name'],'B')

    def test_atomic_failure(self):
        self.save('A')
        self.save('B')
        original=self.store.path.read_bytes()
        with patch.object(Path,'replace',side_effect=OSError()):
            self.assertRaises(OSError,self.store.put,self.p)
        self.assertEqual(original,self.store.path.read_bytes())
        self.assertFalse(self.store.path.with_suffix('.tmp').exists())

    def test_no_rotation_on_conflict(self):
        self.save('A')
        self.save('B')
        self.p['revision']='old'
        self.assertEqual(self.store.put(self.p)[0],409)
        self.assertEqual(len(self.store.history()),1)

    def test_routes(self):
        key=self.save('A')
        self.save('B')
        for path in ['/history','/history/'+key]:
            self.assertEqual(self.request('127.0.0.1','GET',path),403)
            self.assertEqual(self.request('127.0.0.1','GET',path,{'X-Bridge-App':'1.0'}),200)
        for key in ['deleted','../project','']:
            self.assertEqual(self.request('127.0.0.1','GET','/history/'+key,{'X-Bridge-App':'1.0'}),404)
