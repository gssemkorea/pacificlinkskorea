from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, json, math
sys.stdout.reconfigure(encoding='utf-8')
root=Path(__file__).resolve().parent
tmp=root/'.qa'
tmp.mkdir(exist_ok=True)
errors=[]
with sync_playwright() as p:
    br=p.chromium.launch(channel="chrome",headless=True)
    page=br.new_page(viewport={'width':1440,'height':940},locale='ko-KR')
    page.set_default_timeout(5200)
    page.on('pageerror',lambda err:(errors.append(str(err)),print('JS error',err,flush=True)))
    page.on('console',lambda msg:print('error',msg.text[:130]) if msg.type=='error' else None)
    page.route('https://**/*',lambda r:r.abort())
    page.goto((root.parent/'output'/'PLK-Seoul-HQ.html').as_uri(),wait_until='domcontentloaded',timeout=30000)
    page.evaluate('document.fonts.ready')
    page.wait_for_timeout(1250)
    test=page.evaluate
    print('rendering',test("""()=>{const v=document.querySelector('video');return [document.title,v.paused,v.duration,v.currentTime,v.videoWidth,v.error?.message,document.querySelectorAll('main>section').length,document.querySelectorAll('.product').length,Array.from(document.links).filter(a=>a.hash&&a.getAttribute('href').startsWith('#')&&!document.getElementById(a.hash.slice(1))).map(a=>a.hash)]}"""),flush=True)
    def snap(name,key='',delta=0):
        if key: test("(a)=>window.scrollTo({top:document.querySelector(a[0]).getBoundingClientRect().top+scrollY-document.querySelector('header').offsetHeight+a[1],behavior:'instant'})",[key,delta])
        page.wait_for_timeout(290)
        page.screenshot(path=str(tmp/(name+'.png')),animations='disabled')
    snap('start')
    page.locator('#pause').click()
    page.wait_for_timeout(160)
    print('manual pause',test('document.querySelector("video").paused'))
    snap('dock','#hero',620)
    snap('manager','#manager')
    snap('products','#products')
    snap('company','#company')
    snap('golf','#golf')
    snap('mainlife','#life')
    snap('maintravel','#travel')
    snap('film','#film')
    page.locator('#filmPlay').click()
    page.wait_for_function("()=>{const f=document.querySelector('#filmVideo');return !f.paused && f.currentTime>0.2}")
    assert len(page.context.pages)==1 and test("document.querySelector('#video').paused")
    assert test("document.querySelector('#filmVideo').controls && document.querySelector('#filmVideo').playsInline")
    snap('filmPlaying')
    snap('benefits','#membership')
    page.wait_for_function("document.querySelector('#filmVideo').paused")
    snap('contact','#contact')
    page.evaluate("""async()=>{await Promise.all([...document.images].map(async im=>{im.loading='eager';try{await im.decode()}catch(e){}}))}""")
    print('Broken',test("[...document.images].filter(a=>!a.naturalWidth).map(a=>a.alt)"),flush=True)
    assert test("""()=>{
        const photos=[...document.querySelectorAll('.product .productPhoto')];
        return photos.length===8 && new Set(photos.map(p=>p.currentSrc)).size===8 &&
               photos.every(p=>p.naturalWidth && !p.alt);
    }"""), 'Missing or duplicate membership card backgrounds'
    for w,h in [(1280,800),(1024,768),(900,768),(768,1024),(390,844),(360,800),(320,690),(1440,940)]:
        page.set_viewport_size({'width':w,'height':h})
        test("window.scrollTo({top:0,behavior:'instant'})")
        page.wait_for_timeout(180)
        assert test("""()=>{
            const n=document.querySelector('.offer b');
            return n.scrollWidth<=n.clientWidth+1 && n.scrollHeight<=n.clientHeight+1 &&
                   n.clientHeight<1.7*parseFloat(getComputedStyle(n).fontSize);
        }"""), f'Clipped or wrapped 100% at width {w}'
        print('width',w,test("""()=>[document.documentElement.scrollWidth,[...document.querySelectorAll('main section,header,footer, .nav, .product,.btn, .categories button')].filter(i=>i.scrollWidth-i.clientWidth>3).map(e=>e.id||e.className).slice(0,6),document.querySelector('.navcta').getBoundingClientRect().right]"""),flush=True)
        if w==390:
            snap('startMob')
            snap('managerMob','#manager')
            snap('prodMob','#products')
            snap('travelMob','#travel')
            page.locator('[data-open="menu"]').click()
            snap('menuMob')
            page.locator('#menu a[href="#products"]').click()
            page.wait_for_timeout(700)
            assert not page.locator('#menu').is_visible()
            page.locator('[data-filter="3"]').click()
            assert page.locator('article.product:visible').count()==2
            page.locator('article [data-detail="refund-30"]').click()
            snap('detMob')
            page.locator('#variant').select_option(index=2)
            page.locator('#fromProduct').click()
            snap('contactMob')
            assert page.locator('#interest').input_value()=='refund-30' and '호남권' in page.locator('#message').input_value()
            page.keyboard.press('Escape')
            page.locator('[data-filter="0"]').click()
            page.locator('[data-open="compare"]').click()
            snap('compareMob')
            assert page.locator('#compare').is_visible()
            page.locator('[data-column="6"]').click()
            assert page.locator('#compare tbody tr').first.locator('td:visible').count()==1
            page.locator('[data-column="all"]').click()
            assert page.locator('#compare tbody tr').first.locator('td:visible').count()==6
            page.keyboard.press('Escape')
        if w==1024:
            snap('medium','#manager')
        if w==768:
            snap('tab','#products')
    test("document.documentElement.style.scrollBehavior='auto'")
    print('filter counts',test("""[...document.querySelectorAll('[data-filter]')].map(btn=>{btn.click();return document.querySelectorAll('.product:not([hidden])').length})"""))
    page.locator('[data-filter="0"]').click()
    print('options',test("""()=>[...document.querySelectorAll('.product [data-detail]')].map(btn=>{btn.click();const s=document.querySelector('#variant');const options=s.options.length;for(let i=0;i<options;i++){s.selectedIndex=i;s.dispatchEvent(new Event('change'));if(!document.querySelector('#amount').textContent.includes('원'))throw new Error('price')}document.querySelector('#fromProduct').click();if(document.querySelector('#interest').value!==btn.dataset.detail)throw new Error('mapping');document.querySelector('#inquiry').close();return options})"""))
    page.locator('[data-open="compare"]').click()
    snap('compare')
    page.locator('#compare [data-detail="premium-expire"]').click()
    snap('detail')
    page.keyboard.press('Escape')
    page.locator('[data-news="1"]').click()
    assert page.locator('[data-news-list="1"] a').first.is_visible()
    page.locator('[data-news="2"]').click()
    page.locator('#news [data-contact="event"]').first.click()
    assert '정기' in page.locator('#message').input_value()
    page.keyboard.press('Escape')
    page.locator('#expand').click()
    assert page.locator('.questions details:visible').count()==10
    page.locator('.questions summary').first.click()
    assert page.locator('.questions details[open]').count()==1
    page.locator('.tools [data-open="alerts"]').click()
    page.locator('#alerts [data-detail="life-50"]').click()
    page.keyboard.press('Escape')
    page.locator('#closeNotice').click()
    assert page.locator('#notice').is_hidden()
    page.locator('#finder select').select_option(value='US')
    page.locator('#finder input').fill('TPC Sawgrass')
    assert test("new URLSearchParams(new FormData(document.getElementById('finder'))).toString()")=='country=US&q=TPC+Sawgrass'
    assert test("document.getElementById('finder').action")=='https://www.pacificlinks.co.kr/golf/global'
    page.locator('[data-category="2"]').click()
    assert page.locator('article.product:visible').count()==2
    assert test('document.documentElement.scrollWidth')==1440
    print('errors',errors)
    br.close()
    assert not errors
