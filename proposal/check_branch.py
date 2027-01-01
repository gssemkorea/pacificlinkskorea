"""Run against a local build or a deployed site URL. Never submit an inquiry."""
import sys
from playwright.sync_api import sync_playwright
from branch_pages import PAGES

base = sys.argv[1].rstrip('/')+'/' if len(sys.argv)>1 else 'http://127.0.0.1:8806/'
paths = {key:page['path']+'/' for key,page in PAGES.items()}
errors = []

def load(url):
    response = p.goto(url, wait_until='domcontentloaded')
    assert (response.ok if response else p.url==url and '#' in url), url
    p.evaluate("document.fonts.ready")
    assert not errors, errors
    assert not p.locator('.listen, [data-listen]').count()
    assert all(term not in p.content() for term in ('답변 듣기','speechSynthesis','1522-9980','1522-1621','280여'))
    assert '본사' not in p.content() and 'pacificlinks.korea_official' not in p.content()
    assert not p.locator('a[hreflang], a[lang]').count()
    assert not p.evaluate("Array.from(document.links).some(a=>/pacificlinks[.]co[.]kr[/](en|ja|zh|th)[/]/.test(a.href))")
    if not p.locator('main.productPage').count():
        assert [s.strip() for s in p.locator('.currentLanguage').all_text_contents()]==['한국어','한국어']
        assert p.locator('a[href="https://www.instagram.com/pacificlinks_/"]').count() == (1 if url==base else 0)
        blogs=p.locator('a[href*="blog.naver.com"]')
        assert blogs.count()==(4 if url==base else 2)
        assert all(link.get_attribute('href')=='https://blog.naver.com/tourtalk1' for link in blogs.all())
        assert not p.locator('footer a[href^="tel:"], .family, a[href*="recruiting"]').count()
        assert not p.locator('a[href*="plkcup.com"]').count()
        assert p.locator('footer a[href$="#faq"]').count()==1
        assert p.locator('footer a[href$="#channels"]').count()==1
    assert not p.locator('a[href="https://www.pacificlinks.co.kr/app"]').count()

def layout(w):
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'), (w,p.url)
    if p.locator('.branchNav').count():
        assert p.eval_on_selector('.branchNav .wrap','e=>e.scrollWidth<=e.clientWidth'),(w,p.url)
    if p.locator('footer .siteMap').count():
        p.wait_for_function("wide=>document.querySelector('footer .siteMap').open===wide",arg=w>=1024)
    clipped = p.evaluate("""() => [...document.querySelectorAll('h1,h2,h3,.branchNav a,.btn,.placeCopy,footer a,.regionMap button,.services article,.prepAside,.prepBody,.fields label,.sportsFacts dd')].filter(e=>e.clientWidth && e.scrollWidth>e.clientWidth+2).map(e=>e.innerText.slice(0,25))""")
    assert not clipped,(p.url,w,clipped)

def check_namecard():
    contact=p.locator('#contact')
    assert contact.locator('.businessCard a[href="tel:01047342000"]').count()==1
    assert contact.locator('.kakao').get_attribute('href')=='https://pf.kakao.com/_xbHxkQs/chat'
    contact.locator('[data-open=namecard]').click()
    p.wait_for_function("document.querySelector('#namecard[open] img')?.naturalWidth===1012")
    assert p.evaluate("document.querySelector('#namecard img').src===document.querySelector('#namecard a').href")
    p.click('#namecard [data-dismiss]')
    with p.expect_download() as result:
        contact.locator('a[download]').click()
    assert result.value.suggested_filename=='강현식-지사장.vcf'
    vcard=result.value.path().read_text(encoding='utf8').splitlines()
    assert 'FN:강현식 지사장' in vcard and 'TEL;TYPE=CELL:+821047342000' in vcard
    contact.locator('[data-contact]').click()
    assert p.is_visible('#inquiry[open]')
    p.keyboard.press('Escape')

def check_app():
    before=p.url
    if mobile:
        p.locator('[data-open="menu"]').click()
        p.locator('#menu [data-open=install]').click()
    else:
        p.locator('.utility [data-open=install]').click()
    assert p.locator('#install').is_visible() and not p.locator('#menu').is_visible()
    assert p.locator('#install .storeGrid a').count()==2
    assert p.locator('#install img:visible').count()==(0 if mobile else 2)
    assert p.locator('#install a[href*="id1596031504"]').count()==1
    assert p.locator('#install a[href*="kr.co.pacificlinks.mapp"]').count()==1
    p.locator('#install [data-dismiss]').click()
    assert p.url==before

def editorial(key):
    if key=='press':
        assert p.locator('.newsEntry').count()==3
        for item in p.locator('.newsEntry').all():
            item.locator('summary').click()
            assert item.locator('.newsBody').is_visible()
            p.wait_for_url(base+'news/#'+item.get_attribute('id'))
        p.goto(base+'news/#article-10361',wait_until='commit')
        p.wait_for_selector('#faq-10361[open]')
        load(base+'news/')
    elif key=='lounge':
        assert not p.locator('[data-studio],#prepare,a[href*="plklounge.com"]').count()
        assert p.locator('#studio article').count()==3
        assert p.locator('#benefits a[href$="membership/"]').count()==1
    elif key=='sports':
        assert not p.locator(':is(#junior,#team,#championship) a, .branchHero [data-contact], #interest option[value=branch]').count()
        assert p.locator('#team figure').count()==2
        assert p.locator('#championship article').count()==4
        for img in p.locator('#junior img,#team img,#championship img').all():
            img.scroll_into_view_if_needed()
            p.wait_for_function("i=>i.complete && i.naturalWidth>0",arg=img.element_handle())
    for a in p.locator('.branchNav a').all():
        a.click()
        p.wait_for_function("hash=>location.hash===hash",arg=a.get_attribute('href'))
    p.locator('#contact [data-contact]').click()
    assert p.locator('#inquiry').is_visible()
    if key=='sports':
        assert '멤버십 가입 상담' in p.input_value('#message') and '대회' not in p.input_value('#message')
    p.keyboard.press('Escape')
    assert not errors, errors
    print(width,key,'OK',flush=True)

def check_company(key):
    assert p.locator('.companyNav a[aria-current=page]').evaluate('a=>a.href')==p.url
    if key=='company':
        assert p.locator('.corpNumbers dd').count()==4
        assert '300' in p.inner_text('.corpNumbers')
        assert p.locator('.eras li').count()>=14
        p.locator('.eras summary').last.click()
        assert p.locator('.eras ol').last.is_visible()
        for name in ('business','networks'):
            p.goto(base+'company/#'+name,wait_until='commit')
            p.wait_for_url(base+paths[name])
            assert p.inner_text('h1')==PAGES[name]['title']
        load(base+paths[key])
    elif key=='business':
        assert p.locator('#business .serviceIndex a').count()==8
        assert not p.locator('#business a[href^="http"]:not([href*="plkmall.co.kr"])').count()
        assert p.locator('.serviceRow').count()==8
        for link in p.locator('.serviceIndex a').all():
            link.click()
            assert p.evaluate('document.querySelector(":target").classList.contains("serviceRow")')
    else:
        assert not p.locator('.officeGrid, [data-office], .international').count()
        assert '역삼로 235' in p.inner_text('.mainOffice')
        assert p.locator('.mapLinks a[target=_blank][rel~=noopener]').count()==3
        assert p.locator('.mainOffice a[href="tel:01047342000"]').count()==1
    p.locator('#contact [data-contact]').click()
    assert p.is_visible('#inquiry[open]')
    assert '멤버십 가입 상담' in p.input_value('#message')
    p.keyboard.press('Escape')
    next_key={'company':'business','business':'networks','networks':'company'}[key]
    p.locator('.companyNav a').nth(['company','business','networks'].index(next_key)).click()
    p.wait_for_url(base+paths[next_key])
    assert not errors,errors
    print(width,key,'OK',flush=True)

def check_directory(key):
    if key=='intro':
        assert p.locator('.benefitPhoto').count()==4
        p.locator('.tiles a').first.click()
        p.wait_for_url('**/membership/list/?category=1#lineup')
        assert p.locator('.catalogItem:visible').count()==2
    if key=='catalog':
        assert p.locator('.catalogItem:visible').count()==8
        for i,n in enumerate((8,2,2,2,1,1)):
            p.locator('.filters button').nth(i).click()
            assert p.locator('.catalogItem:visible').count()==n
        p.locator('.filters button').first.click()
        p.click('.otherPlans[data-detail="premium-expire"]')
        p.wait_for_selector('#cardOptions:not([hidden])')
        assert p.locator('#cardOptions [role=option]').count()==10
        p.click('#cardOptions [data-value="3"]')
        assert p.evaluate('currentOption===3')
        p.keyboard.press('Escape')
        p.locator('.feeRow[data-option="1"]').first.click()
        assert p.evaluate("reader.open && currentId==='life-30' && currentOption===1")
        p.keyboard.press('Escape')
        p.locator('.catalogItem h3 [data-detail]').first.click()
        assert p.is_visible('#detail[open]')
        p.keyboard.press('Escape')
        p.locator('main [data-open=compare]').first.click()
        p.click('#compare [data-column="6"]')
        assert p.locator('#compare tr').first.locator('th:visible').count()==2
        p.keyboard.press('Escape')
        p.locator('.catalogItem [data-contact]').first.click()
        assert p.input_value('#interest')=='life-30'
        p.keyboard.press('Escape')
        p.locator('.catalogItem [data-product-link]').first.click()
        assert p.input_value('#miniProduct')=='life-30'
    if key=='global':
        assert p.locator('.courseGrid article').count()==12
        p.click('#courseMore')
        assert p.locator('.courseGrid article').count()==24
        p.click('#countryMore')
        p.click('.countryGrid [value="US"]')
        p.fill('#courseFinder input','TPC')
        p.click('#courseFinder [type=submit]')
        p.reload()
        assert p.locator('.courseGrid article').count()>0
        assert all('미국' in t and 'TPC' in t for t in p.locator('.courseGrid article').all_inner_texts())
        p.locator('.courseGrid article button').first.click()
        assert 'TPC' in p.input_value('#message')
        p.keyboard.press('Escape')
        p.click('#courseFinder [type=reset]')
        assert '1,022' in p.inner_text('#courseCount')
    if key=='article':
        assert p.locator('[data-story]:visible').count()==1
        p.locator('.storyReturn:visible a').click()
        p.wait_for_url(base+'news/')
        p.locator('.newsEntry summary').nth(1).click()
        p.locator('.newsEntry[open] .actions a').click()
        p.wait_for_url(base+'news/detail/?id=10255')
        p.wait_for_selector('[data-story="10255"]')
    assert not errors, errors
    print(width,key,'OK',flush=True)

def check_branch(key):
    load(base+paths[key])
    if key=='article':
        assert p.inner_text('h1')==p.get_attribute('[data-story]:visible','data-title')
    else:
        assert p.locator('h1').inner_text()==PAGES[key]['title']
    assert p.locator('.mobileAsk' if key=='product' else '.mobilebar').is_visible()==mobile
    if not mobile:
        for w in [320,360,390,430,768,1024,1440]:
            p.set_viewport_size(dict(width=w,height=950))
            layout(w)
    if key=='product':
        assert p.is_visible('main.productPage') and not p.locator('dialog[open]').count()
        if mobile:
            p.select_option('#miniProduct','premium-expire')
        else:
            p.click('.guideNav [data-detail="premium-expire"]')
        p.click('#planDetails [data-plan="7"]')
        p.reload()
        assert p.input_value('#miniProduct')=='premium-expire' and p.evaluate('currentOption')==7
        p.click('#askMobile' if mobile else '#askSide')
        assert p.input_value('#interest')=='premium-expire' and p.input_value('#pick')=='7'
        p.keyboard.press('Escape')
        print(width,key,'OK',flush=True)
        return
    assert not p.locator('dialog[open]').count()
    p.locator('header [data-contact]').first.click()
    assert p.input_value('#message')=='안녕하세요, 강현식 지사장님. 퍼시픽링스 멤버십 가입 상담과 자료를 요청드립니다.',key
    p.keyboard.press('Escape')
    check_app()
    if key in ('company','business','networks'):
        check_company(key)
        return
    if key in ('intro','catalog','global','article'):
        check_directory(key)
        return
    if 'sections' in PAGES[key]:
        editorial(key)
        return
    if key in ('concierge','major'):
        assert not p.locator('#prepare,[href="#prepare"],[data-answer]').count()
        p.locator('.branchTitle a[href="#overview"]').click()
        if key=='concierge':
            p.locator('.branchNav a[href="#cases"]').click()
            assert p.locator('.caseGrid article').count()==3
        else:
            for a in p.locator('.destination').all():
                a.click()
                p.wait_for_function("n=>document.getElementById('placeName').textContent===n",arg=a.get_attribute('data-name'))
        p.click('#answers summary')
        assert p.is_visible('#answers details[open] p') and not errors,errors
        print(width,key,'OK',flush=True)
        return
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
                if(new URL(location.href).searchParams.get('plan')!==item.id+'/'+(i+1)) throw Error(item.id+' link');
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
        assert p.input_value('#selectedRegion')==''
        p.locator('.regionBody a[href="#prepare"]').click()
        assert p.input_value('#selectedRegion')=='수도권'
        for b in p.locator('[data-map]').all():
            b.click()
            expected=b.get_attribute('data-map')
            assert expected==p.input_value('#selectedRegion')
            assert p.locator('.regionMap .selected').get_attribute('data-zone')==expected
            assert expected in p.inner_text('#requestSummary')
        assert p.locator('[data-zone]').count()==6
        p.select_option('#selectedRegion','수도권')
        assert p.locator('[data-map][aria-pressed=true]').get_attribute('data-map')=='수도권'
        expected=p.input_value('#selectedRegion')
        assert expected in p.inner_text('#regionTitle')
    else:
        links=p.locator('.destination').all()
        assert len(links)==4
        assert p.input_value('#destination')==''
        p.locator('#placeDetail a[href="#prepare"]').click()
        assert p.input_value('#destination')==p.inner_text('#placeName')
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
    if mobile:
        p.click('[data-open="menu"]')
        assert p.locator('.menuGroup summary').count()==6
        for row in p.locator('.menuGroup summary').all():
            row.click()
            assert p.locator('.menuGroup details[open]').count()==1
            assert row.evaluate("e=>e.parentElement.open")
        p.click('#menu [data-dismiss]')
    else:
        assert p.locator('.desktop>div').count()==6
        for group in p.locator('.desktop>div').all():
            group.locator('a').first.hover()
            assert p.locator('.dropdown:visible').count()==1
            group.locator('.menuSpot img').evaluate("img=>img.decode()")
            assert group.locator('.menuLinks').is_visible()
        p.keyboard.press('Escape')
        assert not p.locator('.dropdown:visible').count()
    brands=p.locator('#company .brands')
    brands.scroll_into_view_if_needed()
    assert brands.locator('li img').count()==8 and not brands.locator('a').count()
    assert brands.evaluate("el=>getComputedStyle(el).gridTemplateColumns.split(' ').length")==(2 if mobile else 4)
    for logo in brands.locator('img').all():
        logo.evaluate("el=>el.decode()")
        assert logo.is_visible()
    assert p.locator('#company .actions a').evaluate('a=>a.href')==base+'company/'
    assert p.locator('.tourlinks a[target="_blank"]').count()==2
    assert p.locator('.tourGuides a').evaluate_all('links=>links.map(a=>a.href)')==[base+'travel/major/',base+'concierge/']
    assert p.locator('.lifefoot > a').evaluate('a=>a.href')==base+'life/sports/#team'
    stores=p.locator('.lifefoot .serviceButtons a[target="_blank"]').evaluate_all('links=>links.map(a=>a.href)')
    assert len(stores)==2 and stores==p.locator('#install .storeGrid a').evaluate_all('links=>links.map(a=>a.href)')
    p.locator('.lifefoot [data-open=install]').click()
    p.wait_for_selector('#install[open]')
    p.keyboard.press('Escape')
    p.locator('.benefits').scroll_into_view_if_needed()
    photos=p.locator('.benefitPhoto')
    assert photos.count()==4
    for img in photos.all():
        img.evaluate("e=>e.decode()")
        assert img.is_visible()
    p.select_option('#finder select','TH')
    p.fill('#finder input','Lotus')
    p.click('#finder button')
    p.wait_for_url('**/golf/global/?country=TH&q=Lotus')
    p.wait_for_selector('.courseGrid article')
    assert '태국' in p.locator('.courseGrid article').first.inner_text()
    load(base)
    check_namecard()
    check_app()
    assert p.is_visible('#gallery') and p.locator('#galleryWall .album:visible').count()
    p.locator('#galleryWall .album').first.click()
    assert p.is_visible('#galleryViewer[open]')
    p.keyboard.press('Escape')
    p.locator('[data-news="1"]').click()
    p.locator('#newsPanel1 button[data-event]').first.click()
    assert 'PLK 정기 라운드' in p.input_value('#message')
    p.keyboard.press('Escape')
    p.locator('[data-news="0"]').click()
    cards=p.locator('#gallery ~ #channels a.channelCard')
    assert cards.count()==4 and p.locator('#channels + #faq').count()==1
    assert not p.locator('#news a[href*="instagram.com"]').count()
    assert cards.evaluate_all('cards=>cards.every(a=>a.target==="_blank" && a.relList.contains("noopener"))')
    assert cards.evaluate_all('cards=>cards.map(a=>a.href)')==[
        'https://www.youtube.com/channel/UCqyw5Z_krTmpOXZLzKQATOQ',
        'https://blog.naver.com/tourtalk1',
        'https://www.instagram.com/pacificlinks_/',
        'https://band.us/n/afaabb4egdT3g'
    ]
    assert p.locator('.stats>div').count()==3
    assert '1,300' in p.inner_text('#stats')
    p.locator('footer .copyright').scroll_into_view_if_needed()
    p.wait_for_function("""()=>[...document.querySelectorAll('.tools,.mobileTop,.floatCta,.mobilebar')].every(el=>
        !el.checkVisibility({visibilityProperty:true}))""")
    assert p.is_visible('.footnav')!=mobile
    if mobile:
        p.click('.siteMap summary')
        assert p.is_visible('.footnav')
        p.click('.siteMap summary')
    if mobile:
        p.click('.siteMap summary')
    p.click('footer a[href$="#faq"]')
    p.wait_for_url(base+'#faq')
    assert not p.locator('#faq a[href^="tel:"], #faq .listen, #memberSupport').count()
    assert '답변 듣기' not in p.content() and 'speechSynthesis' not in p.content()
    assert p.locator('#faqList details:visible').count()==4
    p.locator('#faqList summary').first.click()
    assert p.is_visible('#faqList details[open] p')
    p.click('#expand')
    assert p.is_visible('#faqList .extra')
    p.click('#expand')
    assert not p.is_visible('#faqList .extra')
    urls=p.eval_on_selector_all('a[href]','aa=>aa.map(a=>a.href)')
    for path in paths.values():
        assert any(u.split('#')[0].split('?')[0]==base+path for u in urls),path
    for url in set(u.split('#')[0] for u in urls if u.startswith(base) and u.split('#')[0]!=base):
        assert p.request.head(url).ok,url
    if mobile:
        p.locator('[data-open="menu"]').click()
        p.locator('.menuGroup summary').first.click()
        p.locator('#menu a[href="membership/join/"]').click()
    else:
        p.locator('.desktop>div>a').first.hover()
        p.locator('.desktop a[href="membership/join/"]').click()
    p.wait_for_url(base+paths['join'])
    p.locator('.logo').click()
    p.wait_for_url(base)
    assert not p.is_visible('#products')
    p.click('#toggleProducts')
    assert p.is_visible('#products') and p.get_attribute('#toggleProducts','aria-expanded')=='true'
    p.click('#foldProducts')
    assert not p.is_visible('#products')
    p.click('.categories [data-category="1"]')
    assert p.is_visible('#products')
    if mobile:
        p.select_option('#jumpProduct','life-50')
        p.select_option('#guide-life-50 select',index=2)
        p.locator('.joinRoute a').click()
    else:
        p.locator('#p-life-50 [data-detail]').click()
        p.click('#planPick .cardTrigger')
        p.click('#cardOptions [data-value="2"]')
        p.locator('#detail a[data-join]').click()
    p.wait_for_url('**/membership/join/?plan=life-50%2F3')
    assert p.input_value('#joinProduct')=='life-50'
    assert p.eval_on_selector('#joinOption','e=>e.selectedIndex')==2
    p.evaluate('window.joinDoc=document')
    p.locator('#returnProduct').click()
    if mobile:
        p.wait_for_selector('#joinInline .clubCard')
        assert not p.locator('#detail').is_visible()
        p.select_option('#joinOption',index=0)
        assert '4,500만원' in p.inner_text('#joinInline')
        p.click('#returnProduct')
        assert not p.locator('#joinInline').is_visible()
    else:
        p.wait_for_selector('#detail[open]')
        assert p.evaluate('reader.offsetWidth<innerWidth && currentOption===2')
        p.click('.cardSelector .cardTrigger')
        assert p.locator('#cardOptions [role=option]').count()==8
        p.keyboard.press('Escape')
        assert p.is_visible('#detail') and not p.is_visible('#cardOptions')
        p.keyboard.press('Enter')
        p.click('#cardOptions [data-value="refund-5"]')
        p.keyboard.press('Escape')
        assert p.input_value('#joinProduct')=='life-50' and p.evaluate('option.selectedIndex===2')
        p.click('#returnProduct')
        p.click('.cardSelector .cardTrigger')
        p.click('#cardOptions [data-value="refund-5"]')
        p.click('#planPick .cardTrigger')
        p.keyboard.press('ArrowDown')
        p.keyboard.press('Enter')
        p.click('#applyChoice')
        assert p.input_value('#joinProduct')=='refund-5' and p.evaluate('option.selectedIndex===1&&!reader.open')
    assert p.evaluate('window.joinDoc===document')
    assert not errors,errors
    print(width,'root navigation, PDF and in-place product preview OK',flush=True)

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
