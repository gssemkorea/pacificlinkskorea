"""Prepare the comparison page and add bookmarks to the two verified brochures."""
from assemble import home,HERE,get
import fitz,sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8')
out=home.OUTPUT
qa=HERE/'qa'
page=out/'PLK-Design-Review.html'
file='PLK-Seoul-Membership.html'
page.write_text(home.env.from_string(get('design.jinja')).render(asset=home.src,file=file),encoding='utf8')
for name,n in [('PLK-Membership',8),('PLK-Membership-25',25)]:
    pdf=out/'pdf'/(name+'.pdf')
    doc=fitz.open(pdf)
    assert len(doc)==n
    toc=[]
    j=1
    for p in home.products:
        toc.append([1,p['name'],j])
        for opt in p['options'] if n==25 else p['options'][:1]:
            if n==25:toc.append([2,p['name']+' · '+opt[0],j])
            t=doc[j-1].get_text().replace(' ','').replace('\n','')
            assert '010-4734-2000' in t, j
            assert p['name'].replace(' ','') in t, (j,t[:140])
            assert format(int(opt[1].replace(',',''))*10000,',d')+'원' in t,(j,t[:135])
            j+=1
    doc.set_toc(toc,collapse=1)
    doc.set_metadata({'title':'퍼시픽링스 코리아 수도권지사 | '+('멤버십 8종 안내' if n==8 else '멤버십 가입 구성 25종 상세 안내'),'subject':'멤버십 상품 안내서'})
    data=doc.tobytes(garbage=3,deflate=True)
    doc.close()
    with fitz.open(stream=data,filetype='pdf') as test:
        assert len(test)==n and len(test.get_toc())==len(toc)
    pdf.write_bytes(data)
    print(name,len(data),n,'verified, bookmarks',len(toc))
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    a=browser.new_page(viewport={'width':1380,'height':980},locale='ko-KR')
    a.route('https://**/*',lambda r:r.abort())
    a.set_default_timeout(5300)
    a.goto(page.as_uri(),wait_until='load')
    a.evaluate('document.fonts.ready')
    for label,w,h in [('review',1380,980),('review-mobile',390,844)]:
        a.set_viewport_size({'width':w,'height':h})
        a.wait_for_timeout(180)
        a.screenshot(path=qa/(label+'.png'))
        assert a.evaluate("document.body.scrollWidth<=innerWidth")
    for link in a.locator('a[href],img[src]').evaluate_all("els=>els.map(el=>el.getAttribute('href')||el.getAttribute('src')).filter(s=>!s.startsWith('http')&&!s.startsWith('data:'))"):
        assert (out/link.split('#')[0]).exists(),link
    a.set_viewport_size({'width':1280,'height':820})
    for k in ['top','products','refund-5']:
        a.goto(page.as_uri(),wait_until='load')
        a.locator('nav a[href$="#'+k+'"]').first.click()
        a.wait_for_load_state('load')
        a.wait_for_timeout(500)
        print(k,a.evaluate("document.querySelector('dialog[open]')?.id || Math.round(scrollY)"))
    browser.close()
