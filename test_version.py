import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from server import Store,clean
import test_ingress


class Version(unittest.TestCase):
    setUp=test_ingress.Ingress.setUp
    request=test_ingress.Ingress.request

    def test_migration(self):
        old=self.p['project']
        old.update(version='0.9')
        self.store.path.write_text(json.dumps({'project':old,'revision':'old'}))
        result=self.store.read()
        self.assertEqual(result['project']['entities'][0]['room'],'')
        self.assertEqual(result['project']['version'],'1.0')
        self.assertEqual(result['revision'],'old')

    def test_restore_previous(self):
        self.p['project']['entities'][0]['room']='Séjour'
        _,saved=self.store.put(self.p)
        self.p['revision']=saved['revision']
        self.p['project']['entities'][0]['room']='Cuisine'
        _,saved=self.store.put(self.p)
        self.assertEqual(self.store.previous()['project']['entities'][0]['room'],'Séjour')
        self.assertEqual(self.store.put(self.p)[0],409)
        self.store.put(dict(revision=saved['revision'],project=self.store.previous()['project']))
        self.assertEqual(self.store.read()['project']['entities'][0]['room'],'Séjour')
        self.assertEqual(self.store.previous()['project']['entities'][0]['room'],'Cuisine')

    def test_failure_during_write(self):
        _,data=self.store.put(self.p)
        self.p['revision']=data['revision']
        with patch.object(Path,'replace',side_effect=OSError('full')):
            self.assertRaises(OSError,self.store.put,self.p)
        self.assertEqual(self.store.read()['revision'],self.p['revision'])

    def test_bad_room(self):
        for v in ['x'*81,[],5,'\n']:
            self.p['project']['entities'][0]['room']=v
            self.assertRaises(ValueError,clean,self.p['project'])

    def test_diagnostic(self):
        for route in ['/diagnostic','/previous']:
            self.assertEqual(self.request('127.0.0.1','GET',route),403)
            self.assertEqual(self.request('127.0.0.1','GET',route,{'X-Bridge-App':'1.0'}),200)

    def test_html_bindings(self):
        import re
        html=Path('alexa_local_bridge/interface.html').read_text()
        ids=re.findall(' id="([^"]+)"',html.split('<script>')[0])
        self.assertEqual(len(ids),len(set(ids)))
        self.assertFalse(set(re.findall(r"\$\('([A-Za-z]+)'\)",html))-set(ids))
