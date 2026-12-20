"""Read-only area lookup. Only this constant template is sent to Core."""
from http.client import HTTPConnection, HTTPException
import json
import time

TEMPLATE = """{
{%- for s in states if s.domain in ['light','switch','input_boolean','cover','climate','scene','script','sensor','binary_sensor'] and (s.domain != 'sensor' or s.attributes.get('device_class') in ['temperature','battery']) -%}
{{ s.entity_id | to_json }}:{{ (area_name(s.entity_id) or '') | to_json }}{% if not loop.last %},{% endif %}
{%- endfor -%}
}"""


def fetch(token):
    conn=HTTPConnection('supervisor',timeout=12)
    try:
        conn.request('POST','/core/api/template',body=json.dumps({'template':TEMPLATE}).encode(),
                     headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
        response=conn.getresponse()
        if response.status!=200:
            raise ValueError()
        raw=response.read(1048577)
        if len(raw)>1048576:
            raise ValueError()
        obj=json.loads(raw)
        if isinstance(obj,str):
            obj=json.loads(obj)
        if not isinstance(obj,dict):
            raise ValueError()
        return {k:v.strip() for k,v in obj.items() if isinstance(v,str) and v.isprintable() and len(v)<=80}
    finally:
        conn.close()


def refresh(monitor,token):
    try:
        names=fetch(token)
    except (HTTPException,OSError,ValueError,RecursionError):
        with monitor.lock:
            monitor.area_status='Indisponible · dernières pièces conservées'
            monitor.revision+=1
        return
    with monitor.lock:
        monitor.areas=names
        monitor.area_status='Synchronisé'
        monitor.area_time=int(time.time())
        monitor.revision+=1


def follow(monitor,token,stop):
    while not stop.is_set():
        refresh(monitor,token)
        stop.wait(120)
