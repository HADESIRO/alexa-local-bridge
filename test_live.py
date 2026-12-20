import json
import threading
import time
import unittest
from websockets.sync.server import serve
from websockets.sync.client import connect
from live import Monitor
from server import inventory


def lamp(value):
    return dict(entity_id='light.bureau',state=value,attributes={})


class LiveTests(unittest.TestCase):
    def test_limit(self):
        cache=Monitor(inventory)
        cache.replace([lamp("off")])
        for i in range(150):
            cache.event(dict(entity_id='light.bureau',new_state=lamp(str(i))))
            cache.sample(i)
        data=cache.read()[1]
        self.assertEqual(len(data['history']),100)
        self.assertEqual(len(data['samples']),30)
        self.assertEqual(data['history'][0]['new'],'149')
        cache.event(dict(entity_id='light.bureau',new_state=None))
        self.assertEqual(cache.read()[1]['items'],[])

    def test_auth_failure(self):
        cache=Monitor(inventory)
        from unittest.mock import MagicMock
        connector=MagicMock()
        connector.return_value.__enter__.return_value.recv.side_effect=['{"type":"auth_required"}','{"type":"auth_invalid"}']
        cache.run(('example.invalid',443),'fake',threading.Event(),connector)
        self.assertIn('refusé',cache.status)
        connector.assert_called_once()

    def test_reconnect(self):
        cache=Monitor(inventory)
        stop=threading.Event()
        connections=[]
        def ha(ws):
            connections.append(True)
            def send(**v):ws.send(json.dumps(v))
            def read():return json.loads(ws.recv(timeout=4))
            send(type='auth_required')
            assert read()==dict(type='auth',access_token='fake')
            send(type='auth_ok')
            assert read()['event_type']=='state_changed'
            send(id=1,type='result',success=True,result=None)
            assert read()['type']=='get_states'
            send(id=2,type='result',success=True,result=[lamp('off')])
            ping=read()
            send(type='pong',id=ping['id'])
            if len(connections)==1:
                return
            send(type='event',id=1,event={'data':{'entity_id':'light.bureau','new_state':lamp('on')}})
            stop.wait(4)
        with serve(ha,'127.0.0.1',0) as server:
            port=server.socket.getsockname()[1]
            threading.Thread(target=server.serve_forever,daemon=True).start()
            def connector(uri,**kw):
                assert uri=='ws://supervisor/core/websocket'
                return connect(f'ws://127.0.0.1:{port}/api/websocket',proxy=None)
            runner=threading.Thread(target=cache.run,args=(('example.invalid',443),'fake',stop,connector),daemon=True)
            runner.start()
            for _ in range(100):
                if cache.history:break
                time.sleep(.05)
            stop.set()
            runner.join(3)
            self.assertEqual(len(connections),2)
            self.assertEqual(cache.history[0]['new'],'on')
            self.assertEqual(len(cache.samples),2)
            self.assertEqual(cache.read()[1]['items'][0]['state'],'on')
