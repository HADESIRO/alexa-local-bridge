from server import Store,handler,inventory,Monitor
import unittest,threading,tempfile,http.client,json
from pathlib import Path
from http.server import ThreadingHTTPServer

class Ingress(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store=Store(Path(folder.name)/'project.json')
        self.p=dict(revision='',project=dict(locale='fr-FR',region='eu',demo=False,
            entities=[dict(id='light.lampe',name='Lampe',device_class='-',enabled=True,state='on')],token='PRIVATE'))
    def test_persist(self):
        self.assertEqual(self.store.put(self.p)[0],200)
        saved=Store(self.store.path).read()
        self.assertTrue(saved['project']['entities'][0]['enabled'])
        self.assertNotIn('PRIVATE',str(saved))
        self.assertNotIn('state',str(saved))
    def test_conflict(self):
        self.store.put(self.p)
        self.assertEqual(self.store.put(self.p)[0],409)
    def test_refuse_demo(self):
        self.p['project']['demo']=True
        self.assertRaises(ValueError,self.store.put,self.p)
    def request(self,addr,method,path,headers={}):
        with ThreadingHTTPServer(('127.0.0.1',0),handler(Monitor(inventory),self.store,addr)) as srv:
            threading.Thread(target=srv.serve_forever,args=(.01,),daemon=True).start()
            try:
                c=http.client.HTTPConnection(*srv.server_address,timeout=2)
                c.request(method,path,body=json.dumps(self.p) if method=='POST' else None,headers=headers)
                res=c.getresponse()
                res.read()
                c.close()
                return res.status
            finally:srv.shutdown()
    def test_deny(self):
        self.assertEqual(self.request('172.30.32.2','GET','/',{'X-Forwarded-For':'172.30.32.2'}),403)
    def test_read(self):
        self.assertEqual(self.request('127.0.0.1','GET','/'),200)
        self.assertEqual(self.request('127.0.0.1','GET','/inventory',{'X-Bridge-App':'1.0'}),200)
    def test_write(self):
        self.assertEqual(self.request('127.0.0.1','POST','/project'),403)
        self.assertEqual(self.request('127.0.0.1','POST','/project',{'X-Bridge-App':'1.0','Content-Type':'application/json'}),200)
