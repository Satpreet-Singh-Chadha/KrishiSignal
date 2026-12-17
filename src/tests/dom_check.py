"""DOM + backend integration through a test-only HTTP bridge; no browser URL navigation.
Chromium's URL navigation was blocked by sandbox policy. This does not test actual browser fetch transport/CSP.
"""
import os,sys,tempfile,subprocess,time,json,urllib.request,urllib.error
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
    env=dict(os.environ,KRISHI_DB=str(Path(t)/'dom.sqlite'),PARAM_EMBEDDINGS_URL='',PARAM_API_KEY='');p=subprocess.Popen([sys.executable,'app.py','--port','8767'],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    def bridge(url,opt):
        if not url.startswith('/api/'):raise ValueError('local API paths only')
        req=urllib.request.Request('http://127.0.0.1:8767'+url,data=opt.get('body','').encode() if opt.get('body') else None,headers=opt.get('headers',{}),method=opt.get('method','GET'))
        try:
            with urllib.request.urlopen(req,timeout=5) as r:return {'status':r.status,'body':r.read().decode()}
        except urllib.error.HTTPError as r:return {'status':r.code,'body':r.read().decode()}
    try:
        for _ in range(50):
            try:urllib.request.urlopen('http://127.0.0.1:8767/api/status',timeout=.5);break
            except Exception:time.sleep(.15)
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1050});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.expose_function('testHttp',bridge)
            html=(ROOT/'static/index.html').read_text().replace('<link rel="stylesheet" href="/style.css">','').replace('<script src="/app.js" defer></script>','')
            page.set_content(html);page.add_style_tag(content=(ROOT/'static/style.css').read_text());page.evaluate("() => {window.fetch=async(url,opt={})=>{const r=await window.testHttp(url,opt);return {ok:r.status>=200&&r.status<300,json:async()=>JSON.parse(r.body)}}}");page.add_script_tag(content=(ROOT/'static/app.js').read_text());page.locator('.group').first.wait_for();assert page.locator('.kpi strong').first.inner_text()=='48'
            page.select_option('#dataset','historical');page.wait_for_function("document.querySelector('.kpi strong')?.textContent==='20'");page.locator('.group').first.click();page.screenshot(path=str(ROOT.parent/'extra'/'dashboard.png'),full_page=False);assert 'weather report' in page.locator('#detail').inner_text().lower()
            page.locator('#detail select[name=status]').select_option('Assigned');page.locator('#detail input[name=owner]').fill('Field team');page.locator('#detail textarea').fill('Verify regional weather information demand');page.get_by_role('button',name='Save response').click();page.wait_for_function("document.querySelector('.group.selected')?.textContent.includes('Assigned')")
            page.locator('[data-view=search]').click();page.fill('#query','weather report');page.locator('#searchForm button').click();page.locator('#searchResults .evidence').first.wait_for();assert 'weather' in page.locator('#searchResults .evidence').first.inner_text().lower()
            page.locator('[data-view=intake]').click();page.locator('[name=dataset]').select_option('imported');page.locator('[name=state]').fill('Maharashtra');page.locator('[name=district]').fill('Jalna');page.locator('[name=crop]').fill('Cotton');page.locator('[name=text]').fill('कापसाच्या पिकाला पाणी कमी आहे');page.get_by_role('button',name='Save report').click();page.wait_for_function("document.querySelector('#reportMsg').textContent.includes('Saved')")
            page.select_option('#dataset','imported');page.wait_for_function("document.querySelector('.kpi strong')?.textContent==='1'");page.locator('[data-view=overview]').click();assert 'कापसाच्या' in page.locator('#detail').inner_text()
            page.select_option('#mode','param');page.locator('#error').wait_for();assert 'endpoint' in page.locator('#error').inner_text();page.select_option('#mode','lexical');page.wait_for_function("document.querySelector('.kpi strong')?.textContent==='1'")
            page.locator('[data-view=evaluation]').click();page.locator('.eval-table').wait_for();assert 'Cross-language Top-1' in page.locator('.eval-table').inner_text();page.get_by_label('Recorded test query').wait_for();assert 'recorded retrieval outputs' in page.locator('#evalContent').inner_text().lower()
            page.set_viewport_size({'width':390,'height':844});page.locator('[data-view=overview]').click();page.select_option('#dataset','historical');page.wait_for_function("document.querySelector('.kpi strong')?.textContent==='20'");assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.screenshot(path=str(ROOT.parent/'extra'/'mobile.png'),full_page=False);assert not errors,errors
            browser.close()
        print('PASS: Chromium DOM rendering and interactions via test-only bridge to actual local HTTP server; desktop/mobile, search, intake, action, evaluation, fail-closed, responsive width, no JS errors. Direct browser navigation separately blocked by administrator; actual fetch transport/CSP not browser-tested.')
    finally:p.terminate();p.wait(timeout=10)
