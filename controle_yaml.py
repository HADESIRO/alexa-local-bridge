"""Contrôle du YAML généré. Dépendances de test uniquement : Node et PyYAML."""
import json
import subprocess
import yaml

class Loader(yaml.SafeLoader):
    pass
Loader.add_constructor('!secret',lambda loader,node:node.value)
outputs=json.loads(subprocess.check_output(['node','test_assistant.cjs','--yaml']))
fragment=yaml.safe_load(outputs['fragment'])
assert yaml.safe_load(outputs['section'])=={'alexa':{'smart_home':fragment}}
assert fragment['filter']['include_entities']==['switch.b','light.a']
assert fragment['entity_config']['light.a']['name']=='Lampe : #1'
assert yaml.load(outputs['events'],Loader=Loader)['alexa']['smart_home']['client_secret']=='alexa_events_client_secret'
print('YAML OK · fragment, section complète et références !secret')
