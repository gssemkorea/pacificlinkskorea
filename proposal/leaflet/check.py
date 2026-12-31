from pathlib import Path
from playwright.sync_api import sync_playwright
import fitz, shutil, sys, subprocess
from assemble import make,HERE,home
sys.stdout.reconfigure(encoding="utf8")
qa=HERE/'qa'
qa.mkdir(exist_ok=True)

portable=home.OUTPUT/'PLK-Seoul-Membership.html'
pdfdir=home.OUTPUT/'pdf'
pdfdir.mkdir(exist_ok=True)
pdf=pdfdir/'PLK-Membership.pdf'
errors=[]

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    a=browser.new_page(viewport={'width':1440,'height':950},locale='ko-KR',reduced_motion='reduce')
    a.on("pageerror",lambda e:errors.append(str(e)[:260]))
    a.route('https://**/*',lambda r:r.abort())
    a.set_default_timeout(3400)
    a.goto(portable.as_uri(),wait_until='load')
    a.evaluate('document.fonts.ready')
    assert a.evaluate("reader.open&&currentId==='refund-5'")
    assert a.evaluate("document.activeElement.id==='exitGuide'")
    assert a.locator('#detail .clubCard #askSide').is_visible()
    assert a.locator('#detail .clubCard #planPick').is_visible()
    a.select_option('#variant',index=1)
    assert a.locator('#sheetBody .feeCell strong').all_inner_texts()==['6억원','800만원']
    assert a.url.endswith('#refund-5/2')
    a.reload(wait_until='load')
    assert a.evaluate('currentOption===1')
    a.locator('#askSide').click()
    assert '올그린 60회' in a.locator('#message').input_value()
    a.keyboard.press('Escape')
    assert a.evaluate('reader.open&&currentOption===1')
    a.locator('.sideCompare').click()
    a.locator('#compare [data-detail="life-50"]').click()
    assert a.evaluate("reader.open&&currentId==='life-50'")
    a.select_option('#variant',index=2)
    a.locator('#exitGuide').click()
    assert not a.evaluate("reader.open")
    assert a.locator('.product').count()==8
    a.click('#toggleProducts')
    a.locator('#p-premium-expire [data-detail]').click()
    a.select_option('#variant',index=7)
    assert a.locator('.guideMain .fees strong').first.inner_text()=='8,000만원'
    a.locator('#detail .cardExtras summary').click()
    a.locator('#detail .rateTable [data-plan="8"]').click()
    assert a.evaluate("currentOption===8&&cardScroll.scrollTop===0")
    a.set_viewport_size({'width':390,'height':844})
    a.select_option('#miniProduct',value='wgl-699')
    a.select_option('#variant',index=1)
    a.locator('#askSide').click()
    assert '월 납부' in a.locator('#message').input_value()
    a.locator('#inquiry [data-dismiss]').click()
    a.select_option('#miniProduct',value='refund-5')
    a.select_option('#variant',index=0)
    a.locator('#detail .cardScroll').evaluate('e=>e.scrollTop=370')
    a.screenshot(path=qa/'smallMore.png')
    print('inquiry, comparison, variant selection, main menu OK',errors)
    a.evaluate("saveRoute=()=>{}")
    for w in [320,360,390,600,701,768,920,945,1060,1180,1400]:
        a.set_viewport_size({'width':w,'height':826})
        bad=a.evaluate("""()=>{let bad=[];for(let p of items){detail(p.id);for(let j=0;j<p.options.length;j++){
        renderPlan(p,j);
        const badNodes=$$('#detail, #detail .guideMain, #detail .specRow, #detail dd, #detail .feeCell, #detail .rate, #detail .inlinePick, #detail .cardTools, #detail .inlineActions, #detail .cardScroll').filter(el=>el.scrollWidth>el.clientWidth+1);
        const label=$('.guideMain .feeCell strong').textContent;
        if(badNodes.length||label!==money(p.options[j][1]))bad.push([p.id,j,badNodes.map(el=>el.className),label]);
        }}return bad}""")
        if bad:print('layout',w,bad[:2])
    a.emulate_media(media='print')
    a.evaluate("at('paper').innerHTML=items.map(p=>p.options.map((o,i)=>paperPage(p,i)).join('')).join('')")
    a.evaluate("document.fonts.ready")
    overflow=a.evaluate("""$$('.sheet').map((e,i)=>[i,e.dataset.product,e.clientHeight]).filter(([i,id,h])=>h>1122)""")
    print('Oversize print variants',overflow)
    a.pdf(path=qa/'all.pdf',prefer_css_page_size=True,print_background=True)
    with fitz.open(qa/'all.pdf') as doc:
        print(len(doc),'pages, phone absent',[(i+1) for i,p in enumerate(doc) if '010-4734-2000' not in p.get_text()])
    if not errors and not overflow:
        shutil.copyfile(qa/'all.pdf',pdfdir/'PLK-Membership-25.pdf')
    print('JS errors',errors[:4])
    browser.close()
