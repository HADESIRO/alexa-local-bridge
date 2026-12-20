import json
from unittest import TestCase
from unittest.mock import patch
from server import inventory,clean
from live import Monitor
import areas

class Areas(TestCase):
    def setUp(self):
        self.monitor=Monitor(inventory)
        self.monitor.replace([dict(entity_id='light.test',state='on',attributes={})])

    @patch('areas.HTTPConnection')
    def test_internal(self,client):
        r=client.return_value.getresponse.return_value
        r.status=200
        r.read.return_value=b'{"light.test":"Salon","private":42}'
        areas.refresh(self.monitor,'TEST_PRIVATE')
        req=client.return_value.request.call_args
        self.assertEqual(req.args,('POST','/core/api/template'))
        self.assertEqual(json.loads(req.kwargs['body']),{'template':areas.TEMPLATE})
        data=self.monitor.read()[1]
        self.assertEqual(data['items'][0]['ha_room'],'Salon')
        self.assertNotIn('private',str(data).lower())

    @patch('areas.fetch',side_effect=[{'light.test':'Salon'},OSError(),{'light.test':''}])
    def test_loss(self,fetch):
        for expected in ['Salon','Salon','']:
            areas.refresh(self.monitor,'token')
            self.assertEqual(self.monitor.read()[1]['items'][0]['ha_room'],expected)

    @patch('areas.HTTPConnection')
    def test_redirect(self,client):
        client.return_value.getresponse.return_value.status=302
        areas.refresh(self.monitor,'token')
        self.assertIsNone(self.monitor.read()[1]['items'][0]['ha_room'])
        client.return_value.request.assert_called_once()

    def test_old_local_choice(self):
        row=dict(id='light.test',name='Test',room='Bureau',device_class='-')
        p=dict(demo=False,locale='fr-FR',region='eu',entities=[row])
        self.assertTrue(clean(p)['entities'][0]['room_manual'])
        row['room_manual']=False
        self.assertFalse(clean(p)['entities'][0]['room_manual'])

    def test_build(self):
        from pathlib import Path
        d=Path('alexa_local_bridge')
        for line in (d/'Dockerfile').read_text().splitlines():
            if line.startswith('COPY '):
                for f in line.split()[1:-1]:
                    self.assertTrue((d/f).is_file())
