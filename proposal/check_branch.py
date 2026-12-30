"""Run against a local build or a deployed site URL. Never submit an inquiry."""
import sys
from playwright.sync_api import sync_playwright
from branch_pages import PAGES

base = sys.argv[1].rstrip('/')+'/' if len(sys.argv)>1 else 'http://127.0.0.1:8806/'
paths = {key:page['path']+'/' for key,page in PAGES.items()}
errors = []

def load(url):
    response = p.goto(url, wait_until='domcontentloaded')
    assert response.ok, url
    p.evaluate("document.fonts.ready")
    assert not errors, errors
    assert '본사' not in p.content() and 'pacificlinks.korea_official' not in p.content()
    assert p.locator('a[href="https://www.instagram.com/pacificlinks_/"]').count() == (2 if url==base else 1)

def layout(w):
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'), (w,p.url)
    assert p.eval_on_selector('.branchNav .wrap','e=>e.scrollWidth<=e.clientWidth'),(w,p.url)
    clipped = p.evaluate("""() => [...document.querySelectorAll('h1,h2,h3,.branchNav a,.btn,.placeCopy,footer a,.regionButtons button,.services article,.prepAside,.prepBody,.fields label')].filter(e=>e.clientWidth && e.scrollWidth>e.clientWidth+2).map(e=>e.innerText.slice(0,25))""")
    assert not clipped,(p.url,w,clipped)

def check_branch(key):
    load(base+paths[key])
    assert p.locator('h1').inner_text()==PAGES[key]['title']
    assert p.locator('.mobilebar').is_visible()==mobile
    if not mobile:
        for w in [320,360,390,430,768,1024,1440]:
            p.set_viewport_size(dict(width=w,height=950))
            layout(w)
    p.locator('.branchTitle a[href="#prepare"]').click()
    p.wait_for_function("Math.abs(document.querySelector('#prepare').getBoundingClientRect().top-document.querySelector('.branchNav').getBoundingClientRect().bottom)<24")
    if key=='join':
        count=p.evaluate("""() => {
            let n=0;
            for(const item of items) {
              product.value=item.id;product.dispatchEvent(new Event('change'));
              for(const [i,values] of item.options.entries()){
                option.selectedIndex=i;option.dispatchEvent(new Event('change'));
                if(!at('joinResult').innerText.includes(money(values[1]))) throw Error(item.id+' wrong fee');
                if(!at('returnProduct').href.endsWith('#'+item.id+'/'+(i+1))) throw Error(item.id+' link');
                if(document.body.scrollWidth>innerWidth) throw Error(item.id+' overflow');
                branchInquiry();
                if(!msg.value.includes(values[0])) throw Error(item.id+' inquiry');
                at('inquiry').close();
                n++;
              }
            }
            return n;
        }""")
        assert count==25
        p.select_option('#joinProduct','life-50')
        p.select_option('#joinOption',index=2)
        p.reload()
        assert p.eval_on_selector('#joinOption','e=>e.selectedIndex')==2
        expected='라이프 50'
    elif key=='korea':
        for b in p.locator('[data-map]').all():
            b.click()
            expected=b.get_attribute('data-map')
            assert expected==p.input_value('#selectedRegion')
        p.locator('[data-region]').first.click()
        expected=p.input_value('#selectedRegion')
        assert expected in p.inner_text('#regionTitle')
    elif key=='concierge':
        for b in p.locator('[data-purpose]').all():
            b.click()
            assert p.input_value('#purpose')==b.get_attribute('data-purpose')
            assert p.locator('.extras input:checked').count()
        expected='제주 여행'
        p.fill('input[data-answer="여행지"]',expected)
        assert expected in p.inner_text('#requestSummary')
    else:
        links=p.locator('.destination').all()
        assert len(links)==4
        for link in links:
            expected=link.get_attribute('data-name')
            link.click()
            p.wait_for_function('name=>document.getElementById("placeName").textContent===name',arg=expected)
            assert p.input_value('#destination')==expected
            p.reload()
            p.wait_for_function('name=>document.getElementById("destination").value===name',arg=expected)
        p.select_option('#destination',index=1)
        expected=p.input_value('#destination')
        assert expected==p.inner_text('#placeName')
    p.locator('#prepare [data-contact]').scroll_into_view_if_needed()
    p.wait_for_function("""() => {
        const section=document.querySelector('#prepare').getBoundingClientRect();
        return [...document.querySelectorAll('.floatCta,.mobileTop')].every(el=>
            !el.checkVisibility({visibilityProperty:true}) || el.getBoundingClientRect().top>=section.bottom);
    }""")
    p.locator('#prepare [data-contact]').click()
    assert expected in p.input_value('#message'), p.input_value('#message')
    p.locator('#inquiry [data-dismiss]').click()
    p.locator('#answers summary').first.click()
    assert p.locator('#answers details[open]').count()==1
    p.locator('.branchNav a[href="#contact"]').click()
    p.locator('#contact [data-contact]').click()
    assert p.locator('#inquiry').is_visible()
    p.keyboard.press('Escape')
    assert not errors,errors
    print(width,key,'OK',flush=True)

def check_root():
    load(base)
    urls=p.eval_on_selector_all('a[href]','aa=>aa.map(a=>a.href)')
    for path in paths.values():
        assert base+path in urls,path
    for url in set(u.split('#')[0] for u in urls if u.startswith(base) and u.split('#')[0]!=base):
        assert p.request.head(url).ok,url
    if mobile:
        p.locator('[data-open="menu"]').click()
        p.locator('#menu a[href="membership/join/"]').click()
    else:
        p.locator('.desktop>div>a').first.hover()
        p.locator('.desktop a[href="membership/join/"]').click()
    p.wait_for_url(base+paths['join'])
    p.locator('.logo').click()
    p.wait_for_url(base)
    if mobile:
        p.select_option('#jumpProduct','life-50')
        p.select_option('#guide-life-50 select',index=2)
        p.locator('.joinRoute a').click()
    else:
        p.locator('#p-life-50 [data-detail]').click()
        p.locator('#planPick [data-plan="2"]').click()
        p.locator('#detail a[data-join]').click()
    p.wait_for_url('**/membership/join/?plan=life-50%2F3')
    assert p.input_value('#joinProduct')=='life-50'
    assert p.eval_on_selector('#joinOption','e=>e.selectedIndex')==2
    p.locator('#returnProduct').click()
    p.wait_for_url('**/#life-50/3')
    p.wait_for_function("storedPlans.get('life-50')===2")
    if mobile:
        assert p.eval_on_selector('#guide-life-50 select','e=>e.selectedIndex')==2
    else:
        assert p.evaluate('reader.open&&currentOption===2')
    assert not errors,errors
    print(width,'root navigation, PDF and plan round trip OK',flush=True)

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    for width in (390,1440):
        mobile=width<500
        p=browser.new_page(viewport=dict(width=width,height=844 if mobile else 950),is_mobile=mobile,has_touch=mobile,reduced_motion='reduce')
        p.set_default_timeout(15000 if base.startswith('https://') else 4500)
        if not base.startswith('https://'):
            p.route('https://**/*',lambda route:route.abort())
        p.on('pageerror',lambda exc:errors.append(str(exc)))
        p.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
        for key in paths:
            check_branch(key)
        check_root()
        p.close()
    browser.close()
