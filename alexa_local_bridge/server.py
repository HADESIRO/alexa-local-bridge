"""Home Assistant Ingress service, inventory and local project only."""
from threading import Event, Thread, Lock
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import time
from maintenance import export_csv, export_pdf
import json
import os
from pathlib import Path
import re
import secrets
from live import Monitor
from areas import follow
from websockets.sync.client import connect

HTML = Path(__file__).with_name('interface.html')
LIMIT = 16 * 1024 * 1024
DOMAINS = {'light','switch','input_boolean','cover','climate','scene','script','sensor','binary_sensor'}


def capabilities(domain, attrs):
    """Only transmit labels derived from supported HA properties."""
    result=[]
    if domain in ('light','switch','input_boolean'):
        result.append('Marche / arrêt')
    if domain=='light':
        modes=attrs.get('supported_color_modes')
        modes={x for x in modes if isinstance(x,str)} if isinstance(modes,list) else set()
        if modes & {'brightness','color_temp','hs','xy','rgb','rgbw','rgbww','white'}:
            result.append('Luminosité')
        if 'color_temp' in modes:
            result.append('Température de blanc')
        if modes & {'hs','xy','rgb','rgbw','rgbww'}:
            result.append('Couleur')
    if domain=='cover':
        flags=attrs.get('supported_features')
        if type(flags) is int and flags>0:
            for bit,label in [(1,'Ouverture'),(2,'Fermeture'),(4,'Position'),(8,'Arrêt')]:
                if flags & bit:
                    result.append(label)
    if domain=='climate':
        if 'current_temperature' in attrs:
            result.append('Température mesurée')
        if 'temperature' in attrs:
            result.append('Consigne')
    if domain in ('sensor','binary_sensor'):
        result.append('Lecture de température' if domain=='sensor' else 'État binaire')
    if domain in ('scene','script'):
        result.append('Activation à vérifier')
    return result


def inventory(states):
    if not isinstance(states, list):
        raise ValueError('Réponse inattendue')
    items = []
    for state in states:
        if not isinstance(state,dict):
            continue
        key = state.get('entity_id')
        if not isinstance(key,str) or not re.fullmatch(r'[a-z_]+\.[a-z0-9_]+',key):
            continue
        domain = key.split('.')[0]
        attrs = state.get('attributes')
        if domain not in DOMAINS or not isinstance(attrs,dict):
            continue
        dc = attrs.get('device_class')
        if domain == 'sensor' and dc != 'temperature':
            continue
        value = state.get('state')
        if domain in ('scene','script') and value not in ('on','off','unavailable','unknown'):
            value = '—'
        features = attrs.get('supported_features')
        items.append(dict(id=key,capabilities=capabilities(domain,attrs), name=str(attrs.get('friendly_name') or key)[:180],
                          device_class=str(dc or '-')[:50], state=str(value)[:80],
                          features=features if type(features) is int else 0))
    return sorted(items,key=lambda row:row['id'])


def clean(p):
    if not isinstance(p,dict) or p.get('demo') is not False:
        raise ValueError()
    items=p.get('entities')
    if not isinstance(items,list) or not 1<=len(items)<=3000:
        raise ValueError()
    if p.get('locale') not in ('fr-FR','fr-CA','en-GB','de-DE','en-US') or p.get('region') not in ('eu','fe','na'):
        raise ValueError()
    out=dict(version='1.0',demo=False,locale=p['locale'],region=p['region'],
             events_verified=p.get('events_verified') is True,addEvents=p.get('addEvents') is True,entities=[])
    seen=set()
    for x in items:
        if not isinstance(x,dict):
            raise ValueError()
        key=x.get('id')
        if not isinstance(key,str) or not re.fullmatch(r'[a-z_]+\.[a-z0-9_]+',key) or key in seen or key.split('.')[0] not in DOMAINS:
            raise ValueError()
        seen.add(key)
        for k in ('name','device_class'):
            if not isinstance(x.get(k),str) or not x[k].isprintable() or len(x[k])>255:
                raise ValueError()
        room=x.get('room','')
        if not isinstance(room,str) or len(room)>80 or not room.isprintable():
            raise ValueError()
        origin=x.get('origin','unknown')
        if origin not in ('unknown','zigbee','tuya','wifi','other'):
            raise ValueError()
        out['entities'].append(dict(id=key,origin=origin,room=room.strip(),room_manual=x.get('room_manual',bool(room.strip())) is not False,name=x['name'],device_class=x['device_class'],
            enabled=x.get('enabled') is True,actions_reviewed=x.get('actions_reviewed') is True))
    return out


class Store:
    def __init__(self,path):
        self.path=path
        self.lock=Lock()

    LIMIT=5

    def _load(self,include_history=True):
        if not self.path.exists():
            return dict(revision='',project=None,history=[])
        obj=json.loads(self.path.read_text(encoding='utf8'))
        obj['project']=clean(obj['project'])
        if not include_history:
            return obj
        if 'history' not in obj:
            obj['history']=[]
            legacy=self.path.with_suffix('.previous.json')
            if legacy.exists():
                prev=json.loads(legacy.read_text(encoding='utf8'))
                obj['history'].append(dict(project=clean(prev['project']),
                    revision=prev['revision'],saved=None))
        if not isinstance(obj['history'],list):
            raise ValueError()
        return obj

    def read(self):
        obj=self._load(False)
        return dict(revision=obj['revision'],project=obj['project'])

    def history(self):
        return [dict(revision=h['revision'],saved=h.get('saved'))
                for h in self._load()['history']]

    def snapshot(self,key=None):
        for h in self._load()['history']:
            if key is None or h['revision']==key:
                return dict(revision=h['revision'],project=clean(h['project']))
        return dict(revision='',project=None)

    def previous(self):
        return self.snapshot()

    def put(self,obj):
        with self.lock:
            current=self._load()
            if not isinstance(obj,dict) or obj.get('revision')!=current['revision']:
                return 409,dict(error='Projet modifié ailleurs. Exporte ta copie puis recharge la page.')
            history=current['history']
            if current['project'] is not None:
                history.insert(0,dict(revision=current['revision'],project=current['project'],
                                      saved=current.get('saved')))
            data=dict(revision=secrets.token_hex(16),project=clean(obj.get('project')),
                      history=history[:self.LIMIT],saved=int(time.time()))
            tmp=self.path.with_suffix('.tmp')
            try:
                with tmp.open('w',encoding='utf8') as f:
                    json.dump(data,f,ensure_ascii=False,separators=(',',':'))
                    f.flush()
                    os.fsync(f.fileno())
                tmp.replace(self.path)
            finally:
                tmp.unlink(missing_ok=True)
            return 200,dict(revision=data['revision'])


def handler(monitor,store,allowed='172.30.32.2'):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def send(self,status,data,mime=None):
            html=isinstance(data,bytes)
            body=data if html else json.dumps(data).encode()
            self.send_response(status)
            self.send_header('Content-Type',mime or ('text/html' if html else 'application/json')+'; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.client_address[0]!=allowed:
                return self.send(403,{})
            if self.path.split('?')[0]=='/':
                return self.send(200,HTML.read_bytes())
            if self.headers.get('X-Bridge-App')!='1.0':
                return self.send(403,{})
            match=re.fullmatch(r'/maintenance/(json|pdf|csv)/([1-9]|[1-9][0-9]|100)',self.path)
            if match:
                fmt,threshold=match.groups()
                try:
                    project=store.read()['project']
                    with monitor.lock:
                        areas=dict(monitor.areas)
                        status=monitor.status
                    report=monitor.watch.report(project,areas,status,int(threshold))
                    if fmt=='pdf':
                        return self.send(200,export_pdf(report),'application/pdf')
                    if fmt=='csv':
                        return self.send(200,export_csv(report),'text/csv; charset=utf-8')
                    return self.send(200,report)
                except (KeyError,ValueError,OSError,TypeError):
                    return self.send(500,dict(error='Rapport indisponible.'))
            if self.path=='/inventory':
                return self.send(*monitor.read())
            if self.path=='/diagnostic':
                _,data=monitor.read()
                count=0
                try:
                    count=len(store.history())
                    storage='ok' if os.access(store.path.parent,os.W_OK) else 'read_only'
                except (KeyError,ValueError,OSError,TypeError):
                    storage='invalid'
                return self.send(200,dict(status=data['status'],areas=data['area_status'],area_time=data['area_time'],count=len(data['items']),
                    ping=data['samples'][-1] if data['samples'] else None,
                    storage=storage,backup=count>0,versions=count,limit=store.LIMIT))
            if self.path=='/history' or self.path.startswith('/history/'):
                try:
                    if self.path=='/history':
                        return self.send(200,dict(entries=store.history(),limit=store.LIMIT))
                    key=self.path[len('/history/'):]
                    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,128}',key):
                        return self.send(404,{})
                    result=store.snapshot(key)
                    return self.send(200 if result['project'] else 404,result)
                except (KeyError,ValueError,OSError,TypeError):
                    return self.send(500,dict(error='Historique illisible.'))
            if self.path in ('/project','/previous'):
                try:
                    return self.send(200,store.previous() if self.path=='/previous' else store.read())
                except (KeyError,ValueError,OSError,TypeError):
                    return self.send(500,dict(error='Projet illisible. Restaurer une sauvegarde.'))
            self.send(404,{})

        def do_POST(self):
            if self.client_address[0]!=allowed or self.headers.get('X-Bridge-App')!='1.0':
                return self.send(403,{})
            if self.path!='/project':
                return self.send(404,{})
            if self.headers.get_content_type()!='application/json':
                return self.send(415,{})
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=3000000:
                    return self.send(413,{})
                self.connection.settimeout(10)
                status,body=store.put(json.loads(self.rfile.read(n)))
                self.send(status,body)
            except (TypeError,KeyError,ValueError,RecursionError):
                self.send(400,dict(error='Projet invalide ou démonstration active.'))
            except OSError:
                self.send(500,dict(error='Écriture impossible. Vérifier le stockage.'))
    return Handler


if __name__=='__main__':
    os.umask(0o077)
    token=os.environ.pop('SUPERVISOR_TOKEN','')
    if not token:
        raise SystemExit('Jeton Supervisor absent.')
    cache=Monitor(inventory)
    stop=Event()
    worker=Thread(target=cache.run,args=(None,token,stop,connect),daemon=True)
    with ThreadingHTTPServer(('0.0.0.0',8099),handler(cache,Store(Path('/data/project.json')))) as server:
        worker.start()
        Thread(target=follow,args=(cache,token,stop),daemon=True).start()
        print('Alexa Local Bridge 1.0.0-rc6 · Ingress prêt')
        try:
            server.serve_forever()
        finally:
            stop.set()
