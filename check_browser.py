from playwright.sync_api import sync_playwright
import json
from pathlib import Path
from gui import make_server
from test_package_lens import demo
import threading
server = make_server()
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome')
    p=b.new_page(viewport={'width':1200,'height':910})
    p.set_default_timeout(4000)
    p.on('pageerror',lambda e: print(e))
    p.goto('http://' + server.host + server.prefix)

    p.click('#demo')
    p.wait_for_selector('article')
    assert p.locator('article').count()==3
    p.screenshot(path='review.png',full_page=True)
    p.click('#assets')
    assert p.locator('article').count()==4

    with p.expect_download() as d:p.click('#save')
    assert len(json.loads(d.value.path().read_text())['findings'])==3
    p.fill('#root','Assets')
    p.click('#run')
    p.wait_for_selector('article')
    assert p.locator('article').count()==2
    p.set_input_files('#file',dict(name='tiny.unitypackage',mimeType='application/octet-stream',buffer=demo()))
    p.wait_for_selector('article')
    assert 'Private/Level.unity' in p.inner_text('#rows')
    p.set_input_files('#file',dict(name='broken.unitypackage',mimeType='application/octet-stream',buffer=b'bad'))
    p.wait_for_selector('#status:not(:empty)')
    assert p.is_disabled('#save')
    p.set_viewport_size(dict(width=375,height=800))
    p.click('#demo');p.wait_for_selector('article')
    assert p.evaluate('document.body.scrollWidth')<=375
    p.goto(Path('interface.html').resolve().as_uri())
    p.wait_for_selector('article')
    assert p.locator('article').count()==3
    assert not p.is_visible('#pick')
    p.click('#assets')
    assert p.locator('article').count()==4
    b.close()
server.shutdown()
server.server_close()
