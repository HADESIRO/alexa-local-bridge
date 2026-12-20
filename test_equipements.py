import unittest
import test_ingress
from server import inventory,clean,capabilities

class Equipment(unittest.TestCase):
    setUp=test_ingress.Ingress.setUp

    def test_light_modes(self):
        for mode,expected in [('onoff',1),('brightness',2),('color_temp',3),('rgb',3)]:
            v=capabilities('light',dict(supported_color_modes=[mode]))
            self.assertEqual(len(v),expected)
            self.assertEqual('Couleur' in v,mode=='rgb')
        self.assertEqual(capabilities('light',{'supported_color_modes':[None,{}]}),['Marche / arrêt'])

    def test_cover(self):
        self.assertEqual(capabilities('cover',{'supported_features':5}),['Ouverture','Position'])
        self.assertEqual(capabilities('cover',{'supported_features':-1}),[])

    def test_information_minimization(self):
        raw=dict(entity_id='light.test',state='on',attributes=dict(supported_color_modes=['hs'],local_key='PRIVATE'))
        result=inventory([raw])[0]
        self.assertIn('Couleur',result['capabilities'])
        self.assertNotIn('PRIVATE',str(result))
        self.assertNotIn('supported_color_modes',result)

    def test_rc4_origin(self):
        p=self.p['project']
        self.assertEqual(clean(p)['entities'][0]['origin'],'unknown')
        p['entities'][0]['origin']='invalid'
        self.assertRaises(ValueError,clean,p)

    def test_history_origin(self):
        p=self.p['project']['entities'][0]
        p.update(origin='zigbee',capabilities=['Couleur'])
        _,data=self.store.put(self.p)
        p['origin']='tuya'
        self.p['revision']=data['revision']
        self.store.put(self.p)
        old=self.store.previous()['project']['entities'][0]
        self.assertEqual(old['origin'],'zigbee')
        self.assertNotIn('capabilities',old)
        self.assertEqual(self.store.read()['project']['entities'][0]['origin'],'tuya')
