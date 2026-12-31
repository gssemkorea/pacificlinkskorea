from pathlib import Path
from playwright.sync_api import sync_playwright
import fitz, shutil, sys, subprocess
from assemble import make,HERE,home
sys.stdout.reconfigure(encoding="utf8")
qa=HERE/'qa'
qa.mkdir(exist_ok=True)
make()
portable=home.OUTPUT/'PLK-Seoul-Membership.html'
pdfdir=home.OUTPUT/'pdf'
pdfdir.mkdir(exist_ok=True)
pdf=pdfdir/'PLK-Membership.pdf'
errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    a=browser.new_page(viewport={'width':1440,'height':996},locale='ko-KR',reduced_motion="reduce")
    a.on("pageerror",lambda e:errors.append(str(e)[:300]))
    a.route('https://**/*',lambda r:r.abort())
    a.set_default_timeout(3500)
    a.goto(portable.as_uri(),wait_until='load')
    a.evaluate('document.fonts.ready')
    a.wait_for_timeout(320)
    print('open',a.evaluate("document.querySelector('dialog[open]')?.id"),errors)
    for name,w,h in [('large',1440,996),('small',390,844),('tablet',820,948)]:
        a.set_viewport_size({'width':w,'height':h})
        a.wait_for_timeout(140)
        a.screenshot(path=qa/(name+'.png'))
    a.set_viewport_size({'width':1400,'height':900})
    a.evaluate("detail('lotus-valley')")
    a.wait_for_timeout(200)
    a.locator('.guideMain .guideCover').screenshot(path=qa/'lotus-screen.png')
    a.set_viewport_size({'width':390,'height':844})
    a.wait_for_timeout(130)
    a.screenshot(path=qa/'lotus-mobile.png')
    a.emulate_media(media='print')
    a.evaluate("""at('paper').innerHTML=items.map(p=>paperPage(p,0)).join('')""")
    a.evaluate('document.fonts.ready')
    a.wait_for_timeout(200)
    print('A4 heights mm',a.evaluate("$$('.sheet').map(e=>Math.round(e.getBoundingClientRect().height*254/96)/10)"))
    print('Whitespace',a.evaluate("$$('.paperEnd').map(e=>Math.round(parseFloat(getComputedStyle(e).marginTop)))"))
    a.pdf(path=pdf,prefer_css_page_size=True,print_background=True,display_header_footer=False,tagged=True)
    with fitz.open(pdf) as doc:
        print('pages',len(doc),[len(p.get_text()) for p in doc])
        for i,pg in enumerate(doc):
            pg.get_pixmap(matrix=fitz.Matrix(1.25,1.25)).save(str(qa/f'page{i+1}.png'))
    if shutil.which('pdftoppm'):
        subprocess.run(['pdftoppm','-scale-to','720','-png',str(pdf),str(qa/'proof')],check=True)
    if len(fitz.open(pdf))==8:
        with fitz.open(pdf) as paper:
            paper[4].get_pixmap(matrix=fitz.Matrix(1.8,1.8)).save(str(home.OUTPUT/'PLK-Refund-5.png'))
        from shutil import copyfile
        copyfile(qa/'large.png',home.OUTPUT/'PLK-Guide-Desktop.png')
        copyfile(qa/'small.png',home.OUTPUT/'PLK-Guide-Mobile.png')
    a.emulate_media(media='screen')
    a.set_viewport_size({'width':1366,'height':835})
    a.locator('#exitGuide').click()
    a.locator('#products').scroll_into_view_if_needed()
    a.wait_for_timeout(450)
    a.screenshot(path=qa/'listing.png')
    print('returned',a.evaluate("document.querySelector('dialog[open]')?.id"),errors)
    browser.close()
