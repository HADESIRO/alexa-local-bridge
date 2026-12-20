import unittest
import csv
import io
from pathlib import Path
import test_ingress
from server import inventory,clean
from live import Monitor
from maintenance import observe,export_csv,export_pdf


def battery(state,unit='%'):
    return dict(entity_id='sensor.pile',state=state,attributes=dict(device_class='battery',unit_of_measurement=unit,friendly_name='Pile entrée',local_key='PRIVATE'))


def lamp(state):
    return dict(entity_id='light.salon',state=state,attributes={'battery_level':33})


class Maintenance(unittest.TestCase):
    def setUp(self):
        self.cache=Monitor(inventory)
        self.watch=self.cache.watch

    def report(self,limit=20):
        return self.watch.report(None,{},self.cache.status,limit)

    def test_isolation(self):
        self.cache.replace([battery('20')])
        self.assertEqual(self.cache.read()[1]['items'],[])
        r=self.report()['rows'][0]
        self.assertTrue(r['low'])
        self.assertNotIn('PRIVATE',str(r))
        self.assertFalse(self.report(15)['rows'][0]['low'])
        self.cache.event(dict(entity_id='sensor.pile',new_state=battery('0')))
        self.assertTrue(self.report()['rows'][0]['low'])

    def test_unknown_and_units(self):
        for v in ['NaN','-1','101','unavailable','unknown','bad','Infinity']:
            self.assertIsNone(observe(battery(v))['battery'])
        self.assertIsNone(observe(battery('3.1','V'))['battery'])
        self.assertIsNone(observe(lamp('unavailable'))['battery'])
        self.assertEqual(observe(lamp('on'))['battery'],33)

    def test_binary(self):
        raw=dict(entity_id='binary_sensor.pile',state='on',attributes={'device_class':'battery'})
        self.cache.replace([raw])
        self.assertTrue(self.report()['rows'][0]['low'])
        self.cache.replace([{**raw,'state':'off'}])
        self.assertFalse(self.report()['rows'][0]['low'])

    def test_events(self):
        self.cache.replace([lamp('on')])
        for v in ['off','unavailable','unavailable','unknown','on']:
            self.cache.event(dict(entity_id='light.salon',new_state=lamp(v)))
        log=self.report()['events']
        self.assertEqual(len(log),3)
        self.assertEqual(log[-1]['after'],'Indisponible')
        self.cache.replace([lamp('unavailable')])
        self.assertEqual(len(self.report()['events']),3)
        for i in range(220):
            self.cache.event(dict(entity_id='light.salon',new_state=lamp('on' if i%2 else 'unavailable')))
        self.assertEqual(len(self.report()['events']),200)

    def test_groups(self):
        project=dict(entities=[dict(id='light.salon',enabled=True,origin='wifi',room='Salon',room_manual=True),
                                dict(id='light.lampe',enabled=True,name='Lampe',origin='zigbee')])
        self.assertFalse(self.watch.report(project,{},'Connexion',20)['rows'])
        self.cache.replace([lamp('on'),battery('10')])
        data=self.watch.report(project,{'sensor.pile':'Salon'},'En direct',20)
        self.assertEqual(data['rooms']['Salon'],dict(total=2,available=2,low=1))
        self.assertEqual(data['origins']['Wi-Fi']['available'],1)
        self.assertEqual(data['origins']['Zigbee2MQTT']['available'],0)

    def test_exports(self):
        self.cache.replace([battery('15')])
        d=self.report()
        d['rows'][0]['name']=' =CMD()'
        lines=list(csv.reader(io.StringIO(export_csv(d).decode('utf-8-sig')),delimiter=';'))
        self.assertEqual(lines[2][1],"'=CMD()")
        self.assertTrue(all(len(r)==7 for r in lines))
        self.assertTrue(export_pdf(d).startswith(b'%PDF-'))

    def test_panel(self):
        config=Path('alexa_local_bridge/config.yaml').read_text()
        for line in ['panel_title: Alexa Local Bridge','panel_admin: true','ingress: true','panel_icon: mdi:home-sound-in']:
            self.assertIn(line,config)


class Routes(unittest.TestCase):
    setUp=test_ingress.Ingress.setUp
    request=test_ingress.Ingress.request

    def test_access(self):
        for fmt in ['csv','pdf','json']:
            route='/maintenance/'+fmt+'/20'
            self.assertEqual(self.request('127.0.0.1','GET',route),403)
            self.assertEqual(self.request('127.0.0.1','GET',route,{'X-Bridge-App':'1.0'}),200)
        for n in ('-1','0','101','NaN'):
            self.assertEqual(self.request('127.0.0.1','GET','/maintenance/json/'+n,{'X-Bridge-App':'1.0'}),404)

    def test_wifi(self):
        self.p['project']['entities'][0]['origin']='wifi'
        self.assertEqual(clean(self.p['project'])['entities'][0]['origin'],'wifi')
