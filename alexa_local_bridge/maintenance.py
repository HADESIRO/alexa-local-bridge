"""Read-only HA observations. Never add battery sensors to Alexa discovery."""
import csv
from collections import deque
from datetime import datetime, timezone
import io
import math
import re
from threading import RLock

ORIGINS={'zigbee':'Zigbee2MQTT','wifi':'Wi-Fi','tuya':'Tuya Local','other':'Autre','unknown':'Non précisée'}
OK='Disponible'
DOWN='Indisponible'
UNKNOWN='Inconnu'
MISSING='Absente'


def utc():
    return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')


def observe(raw):
    if not isinstance(raw,dict):
        return None
    key=raw.get('entity_id')
    a=raw.get('attributes')
    if not isinstance(key,str) or not re.fullmatch(r'[a-z_]+\.[a-z0-9_]+',key) or not isinstance(a,dict):
        return None
    domain=key.split('.')[0]
    dc=a.get('device_class')
    if domain not in ('light','switch','cover','climate','binary_sensor','sensor','input_boolean'):
        return None
    if domain=='sensor' and dc not in ('temperature','battery'):
        return None
    v=raw.get('state')
    status=DOWN if v=='unavailable' else UNKNOWN if v in ('unknown',None,'','None') else OK
    battery=None
    weak=None
    kind=''
    if dc=='battery' and domain=='binary_sensor':
        kind='signal'
        if v in ('on','off'):
            weak=v=='on'
    elif domain=='sensor' and dc=='battery':
        kind='level'
        if a.get('unit_of_measurement')=='%':
            battery=v
    elif 'battery_level' in a:
        kind='level'
        battery=a['battery_level']
    if battery is not None and status==OK and not isinstance(battery,bool):
        try:
            n=float(battery)
            battery=n if math.isfinite(n) and 0<=n<=100 else None
        except (ValueError,TypeError,OverflowError):
            battery=None
    else:
        battery=None
    return dict(id=key,name=str(a.get('friendly_name') or key)[:180],status=status,
                battery=battery,weak=weak,kind=kind)


class Watch:
    def __init__(self):
        self.rows={}
        self.events=deque(maxlen=200)
        self.observed=None
        self.lock=RLock()

    def replace(self,states):
        # A reconnect cannot establish when a device disconnected.
        with self.lock:
            self.rows={r['id']:r for s in states if (r:=observe(s))}
            self.observed=utc()

    def event(self,data):
        key=data.get('entity_id')
        row=observe(data.get('new_state'))
        if not isinstance(key,str) or (row and row['id']!=key):
            return
        with self.lock:
            old=self.rows.get(key)
            if not old and not row:
                return
            self.observed=utc()
            if row:
                self.rows[key]=row
            else:
                self.rows.pop(key,None)
            a=old['status'] if old else MISSING
            b=row['status'] if row else MISSING
            if a!=b and (old or b!=OK):
                self.events.appendleft(dict(at=self.observed,id=key,before=a,after=b))

    def report(self,project,areas,status,threshold):
        with self.lock:
            rows=self.rows.copy()
            events=list(self.events)
            observed=self.observed
        groups={'rooms':{},'origins':{}}
        details=[]
        saved={x['id']:x for x in (project or {}).get('entities',[])}
        if observed:
            for key,x in saved.items():
                if x['enabled'] and key not in rows and key.split('.')[0] not in ('scene','script'):
                    rows[key]=dict(id=key,name=x['name'],status=MISSING,battery=None,weak=None,kind='')
        for key in sorted(rows):
            x=saved.get(key,{})
            r=rows[key]
            room=x.get('room') if x.get('room_manual') else areas.get(key,x.get('room'))
            room=room or 'Sans pièce'
            origin=ORIGINS.get(x.get('origin'),ORIGINS['unknown'])
            low=r['weak'] is True or (r['battery'] is not None and r['battery']<=threshold)
            level='—'
            if r['kind']=='level':
                level='Non mesuré' if r['battery'] is None else f"{r['battery']:g} %"
            elif r['kind']=='signal':
                level='Non mesuré' if r['weak'] is None else 'Faible' if low else 'Normal'
            for bucket,label in [('rooms',room),('origins',origin)]:
                g=groups[bucket].setdefault(label,dict(total=0,available=0,low=0))
                g['total']+=1
                g['available']+=int(r['status']==OK)
                g['low']+=int(low)
            details.append(dict(id=key,name=r['name'],room=room,origin=origin,
                status=r['status'],level=level,low=low))
        return dict(rows=details,events=events,threshold=threshold,observed=observed,
                    generated=utc(),status=status,**groups)


def records(data):
    yield ['Entité','Nom','Pièce','Origine','État','Batterie','Alerte']
    for x in data['rows']:
        yield [x[k] for k in ('id','name','room','origin','status','level')]+['Faible' if x['low'] else '']
    for key,label in [('rooms','Pièce'),('origins','Origine')]:
        yield [label,'Disponibles','Total','Part','Alertes pile','','']
        for name,g in sorted(data[key].items()):
            yield [name,str(g['available']),str(g['total']),f"{g['available']/g['total']:.0%}",str(g['low']),'','']
    yield ['UTC','Entité','Avant','Après','','','']
    for e in data['events']:
        yield [e['at'],e['id'],e['before'],e['after'],'','','']


def safe_cell(value):
    s=' '.join(str(value).split())
    return "'"+s if s.startswith(('=','+','-','@')) else s


def export_csv(data):
    out=io.StringIO(newline='')
    writer=csv.writer(out,delimiter=';',quoting=csv.QUOTE_ALL)
    writer.writerow(['UTC',data['generated'],'Seuil %',data['threshold'],'Connexion',safe_cell(data['status']),''])
    for row in records(data):
        writer.writerow([safe_cell(v) for v in row])
    return out.getvalue().encode('utf-8-sig')


def export_pdf(data):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.utils import simpleSplit
    out=io.BytesIO()
    c=Canvas(out,pagesize=(842,595))
    c.setTitle('Alexa Local Bridge | Maintenance')
    def page():
        c.setFillColorRGB(.06,.16,.24)
        c.rect(0,526,842,69,fill=1,stroke=0)
        c.setFillColorRGB(1,1,1)
        c.setFont('Helvetica-Bold',16)
        c.drawString(28,565,'Alexa Local Bridge   /   Maintenance RC6')
        c.setFont('Helvetica',10)
        c.drawString(28,541,f"{data['generated']} UTC   |   {data['status']}   |   Seuil {data['threshold']} %   |   {len(data['rows'])} entités   |   {sum(r['low'] for r in data['rows'])} alertes batterie")
        c.setFillColorRGB(.13,.25,.32)
        c.drawString(28,16,'Rapport privé   /   Dernier relevé connu   /   Disponibilité instantanée')
        c.drawRightString(811,16,str(c.getPageNumber()))
        return 510
    def wrapped(value,width):
        text=' '.join(str(value).split()).encode('cp1252','replace').decode('cp1252')
        result=[]
        for l in simpleSplit(text,'Helvetica',9,width-10):
            while c.stringWidth(l,'Helvetica',9)>width-10:
                size=max(1,int((width-10)/9))
                result.append(l[:size])
                l=l[size:]
            result.append(l)
        return result or ['']
    top=page()
    widths=[175,160,119,108,90,80,54]
    rooms=len(data['rows'])+1
    origins=rooms+1+len(data['rooms'])
    events=origins+1+len(data['origins'])
    for i,rec in enumerate(records(data)):
        header=i in (0,rooms,origins,events)
        if header:
            labels=rec
            if i==events:
                widths=[135,365,143,143]
            elif i:
                widths=[286,125,125,125,125]
        fields=[wrapped(v,w) for v,w in zip(rec,widths)]
        height=10*max(map(len,fields))+10
        if top-height<32 or (header and top<90):
            c.showPage()
            top=page()
            if not header:
                c.setFont('Helvetica-Bold',9)
                x=32
                for text,w in zip(labels,widths):
                    c.drawString(x,top-12,text)
                    x+=w
                top-=22
        c.setFillColorRGB(*((.02,.42,.4) if header else (1,.94,.85) if rec[-1] else (.93,.96,.97) if i%2 else (1,1,1)))
        c.rect(28,top-height,786,height,fill=1,stroke=0)
        c.setFillColorRGB(*((1,1,1) if header else (.06,.16,.24)))
        c.setFont('Helvetica-Bold' if header else 'Helvetica',9)
        x=32
        for lines,w in zip(fields,widths):
            for j,line in enumerate(lines):
                c.drawString(x,top-12-j*10,line)
            x+=w
        top-=height
    c.save()
    return out.getvalue()
