"""Contrôle Playwright isolé. Les requêtes sont interceptées sans accès à HA."""
from pathlib import Path
from playwright.sync_api import sync_playwright

html = Path('alexa_local_bridge/interface.html').read_text()
project = dict(entities=[
    dict(id='light.salon',name='Éclairage salon',enabled=True,device_class='-'),
    dict(id='switch.test',name='Eclairage-salon',enabled=True,device_class='-')
], region='eu',locale='fr-FR',events_verified=False,addEvents=False,demo=False)

def serve(route):
    url=route.request.url
    if url=='https://bridge.invalid/':
        return route.fulfill(content_type='text/html',body=html)
    if url=='https://bridge.invalid/project' and route.request.method=='GET':
        return route.fulfill(json=dict(project=project,revision='r1'))
    if url=='https://bridge.invalid/diagnostic':
        return route.fulfill(json=dict(status='En direct',areas='Synchronisé',count=2,ping=4,storage='ok',backup=False))
    if url=='https://bridge.invalid/maintenance/json/20':
        row=dict(id='sensor.pile',name='Pile test',status='Disponible',room='Salon',origin='Autre',low=True,level='8 %')
        return route.fulfill(json=dict(status='En direct',observed='12:00',threshold=20,events=[],rows=[row],rooms={},origins={}))
    route.abort()

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (360,390,768,1280):
        page=browser.new_page(viewport=dict(width=width,height=820))
        page.set_default_timeout(5000)
        page.route('**/*',serve)
        page.goto('https://bridge.invalid/')
        page.locator('#persist:enabled').wait_for()
        for tab in ['devices','reviewTab','healthTab','live','prefs','logs','archiveTab','setup','maintenance']:
            page.locator('[data-tab="'+tab+'"]').click()
            if tab=='maintenance':
                page.locator('#savePDF:enabled').wait_for()
                assert '8 %' in page.locator('#watchRows').inner_text()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width,tab)
        page.locator('[data-tab="reviewTab"]').click()
        assert page.locator('#actions button').count()==2
        page.locator('#actions button').first.click()
        page.locator('[aria-label="Nom vocal light.salon"]').fill('Lampe salon')
        page.locator('#persist').click()
        assert page.locator('#commit').is_enabled()
        assert 'Lampe salon' in page.locator('#delta').inner_text()
        page.close()
    browser.close()
