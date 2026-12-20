"""HA streaming cache shared by local dashboard tabs."""
from collections import deque
import time
import json
from threading import RLock
import ssl
from maintenance import Watch


class Monitor:
    def __init__(self, normalize, demo=False):
        self.normalize = normalize
        self.watch = Watch()
        self.demo = demo
        self.lock = RLock()
        self.rows = {}
        self.areas = {}
        self.area_status = 'En attente'
        self.area_time = None
        self.history = deque(maxlen=100)
        self.samples = deque(maxlen=30)
        self.status = 'Connexion'
        self.revision = 0

    def change(self, status):
        with self.lock:
            self.status = status
            self.revision += 1

    def replace(self, rows):
        with self.lock:
            self.rows = {x['id']:x for x in self.normalize(rows)}
            self.watch.replace(rows)
            self.change('Simulation' if self.demo else 'En direct')

    def event(self, data):
        eid = data.get('entity_id')
        row = self.normalize([data.get('new_state')])
        with self.lock:
            self.watch.event(data)
            before = self.rows.get(eid)
            after = row[0] if row and row[0]['id']==eid else None
            if before == after:
                return
            if after:
                self.rows[eid] = after
            else:
                self.rows.pop(eid,None)
            old, new = (v['state'] if v else '—' for v in (before,after))
            if old != new or not before or not after:
                self.history.appendleft(dict(at=int(time.time()*1000),id=eid,old=old,new=new))
            self.revision += 1

    def sample(self,ms):
        with self.lock:
            self.samples.append(round(ms,1))
            self.revision += 1

    def read(self):
        with self.lock:
            return 200,dict(demo=self.demo,status=self.status,items=[dict(row,ha_room=self.areas.get(key)) for key,row in self.rows.items()],
                            area_status=self.area_status,area_time=self.area_time,
                            history=list(self.history),samples=list(self.samples),revision=self.revision)

    def simulate(self, states, stop):
        self.replace(states)
        i=0
        while not stop.wait(3):
            i+=1
            r=dict(states[0],state='off' if i%2 else 'on')
            self.event(dict(entity_id=r['entity_id'],new_state=r))
            self.sample([41,68,33,90,54][i%5])

    def session(self,ws,token,stop):
        def send(**v):
            ws.send(json.dumps(v))
        def receive(timeout=12):
            return json.loads(ws.recv(timeout=timeout))
        if receive().get('type')!='auth_required':
            raise ValueError()
        send(type='auth',access_token=token)
        auth=receive().get('type')
        if auth=='auth_invalid':
            raise PermissionError()
        if auth!='auth_ok':
            raise ValueError()
        send(id=1,type='subscribe_events',event_type='state_changed')
        pending=[]
        for i in [1,2]:
            if i==2:
                send(id=2,type='get_states')
            deadline=time.monotonic()+15
            while True:
                left=deadline-time.monotonic()
                if left<=0:
                    raise TimeoutError()
                msg=receive(left)
                if msg.get('type')=='event' and msg.get('id')==1:
                    if len(pending)>5000:
                        raise ValueError()
                    pending.append(msg['event']['data'])
                    continue
                if msg.get('type')!='result' or msg.get('id')!=i or not msg.get('success'):
                    raise ValueError()
                break
        # The snapshot supersedes events that preceded it on the ordered stream.
        self.replace(msg['result'])
        seq=2
        due=time.monotonic()
        sent=None
        while not stop.is_set():
            now=time.monotonic()
            if sent is not None and now-sent>12:
                raise TimeoutError()
            if sent is None and now>=due:
                seq+=1
                sent=now
                send(id=seq,type='ping')
            try:
                msg=receive(1)
            except TimeoutError:
                continue
            if msg.get('type')=='pong' and msg.get('id')==seq and sent is not None:
                self.sample((time.monotonic()-sent)*1000)
                sent=None
                due=time.monotonic()+10
            elif msg.get('type')=='event' and msg.get('id')==1:
                self.event(msg['event']['data'])

    def run(self,target,token,stop,connect):
        delay=1
        while not stop.is_set():
            started=time.monotonic()
            try:
                with connect('ws://supervisor/core/websocket',proxy=None,
                             open_timeout=10,
                             close_timeout=2,max_size=16*1024*1024) as ws:
                    self.session(ws,token,stop)
            except PermissionError:
                self.change('Jeton refusé · relancer le programme')
                return
            except ssl.SSLError:
                self.change('Échec TLS · vérifier le certificat')
                return
            except Exception:
                if time.monotonic()-started>60:
                    delay=1
                self.change(f'Hors ligne · nouvelle tentative dans {delay} s')
                stop.wait(delay)
                delay=min(60,delay*2)
