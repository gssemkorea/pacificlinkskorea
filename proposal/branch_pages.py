"""Local detail pages. Route aliases match the existing navigation data."""
import json
import sections
import company_data
import sales_cards

PAGES = {
    **sections.PAGES,
    'intro': dict(path='membership',group='membership',parent='멤버십',title='멤버십 소개',en='MEMBERSHIP',
                  photo='golf-korea-1200.webp',intro='한 장의 멤버십으로 국내외 골프장과 여행, 컨시어지 서비스를 이용하세요.',
                  contact='나에게 맞는 멤버십을 안내해 드립니다'),
    'catalog': dict(path='membership/list',group='membership',parent='멤버십',title='상품 안내',en='PRODUCTS',
                    intro='여덟 가지 멤버십의 가입 구성과 이용 조건을 비교해 보세요.',contact='상품 선택을 도와드립니다'),
    'global': dict(path='golf/global',group='golf',parent='골프장',title='해외 골프장 찾기',en='GLOBAL COURSES',
                   photo='golf-global-1200.webp',intro='전 세계 1,000여 개 제휴 골프장을 국가와 이름으로 찾아보세요.',
                   contact='해외 라운드 일정을 함께 준비하세요'),
    'article': dict(path='news/detail',group='news',parent='소식',title='지사 소식',en='BRANCH NEWS',contact='강현식 지사장이 직접 안내합니다'),
    'couple': dict(path='news/couple',group='news',parent='소식',title='부부 모임과 정기 라운드',en='BRANCH NEWS',
                   story='10241',contact='강현식 지사장이 직접 안내합니다'),
    'product': dict(path='membership/product', title='멤버십 상품 안내'),
    'join': dict(path='membership/join', title='입회 안내', en='HOW TO JOIN', group='membership', parent='멤버십',
                 intro='멤버십 선택부터 회원카드 발급까지, 입회 과정을 한눈에 살펴보세요.',
                 action='입회 준비하기', contact='강현식 지사장과 입회를 준비하세요'),
    'concierge': dict(path='concierge', title='컨시어지 서비스', en='CONCIERGE', group='travel', parent='골프 여행',
                      intro='라운드와 숙소, 공항에서 골프장까지의 이동을 한 번에 계획하세요.',
                      action='서비스 보기', start='overview', contact='골프 여행에 맞는 멤버십을 안내합니다'),
    'korea': dict(path='golf/korea', title='국내 골프장', en='KOREA COURSES', group='golf', parent='골프장',
                  intro='수도권부터 제주까지, 자주 찾는 지역의 라운드를 계획해 보세요.',
                  action='희망 지역 선택',contact='원하는 지역과 라운드 일정을 알려주세요',photo='golf-korea-1200.webp'),
    'featured': dict(path='golf/featured', title='추천 명문 코스', en='FEATURED COURSES',group='golf',parent='골프장',
                     intro='사막의 스타디움 홀부터 바다를 따라 이어지는 링크스까지, 네 곳의 코스를 비교해 보세요.',
                     action='코스 선택하기',contact='가고 싶은 코스와 여행 시기를 알려주세요'),
    'major': dict(path='travel/major', title='메이저 대회 직관 투어', en='MAJOR TOURS',group='travel',parent='골프 여행',
                  intro='메이저 대회 관람과 개최지 인근 라운드를 하나의 여행으로 준비하세요.',
                  action='대회별 특징 보기',start='overview',contact='해외 라운드에 맞는 멤버십을 안내합니다',photo='major-the-open-1170.webp')
}

FAQ = {
    'join': [
        ('상품을 정하지 않아도 상담할 수 있나요?', '네. 주로 가는 지역, 주말 이용 빈도와 동반 인원을 알려주시면 적합한 가입 구성을 함께 살펴봅니다.'),
        ('개인과 법인의 준비사항은 어떻게 다른가요?', '개인은 실제 이용자와 동반 형태를, 법인은 기명자와 위임 범위를 먼저 정하세요. 구비서류는 계약 주체와 상품에 따라 담당자가 안내합니다.'),
        ('입회금은 만기에 모두 돌려받나요?', '반환형도 상품별로 반환 범위가 다릅니다. 5년 반환형 30은 보증금과 소멸 입회금을 구분해 계약 내용을 확인하세요.')],
    'concierge': [
        ('여행 날짜가 확정되어야 하나요?', '계획 단계에서도 희망하는 달과 인원으로 상담할 수 있습니다. 실제 서비스는 회원 여부와 확정 일정에 따라 달라집니다.'),
        ('가족이 골프를 치지 않아도 되나요?', '라운드 참여 인원과 동반 가족을 나누어 알려주세요. 식사와 관광, 합류 시간 등을 함께 조율할 수 있습니다.'),
        ('여행 예약은 언제 확정되나요?', '여행 운영처에서 항공편과 숙박, 골프장별 예약 가능 여부와 비용을 확인하고 예약 절차를 마쳐야 합니다.')],
    'korea': [
        ('권역을 고르면 모든 코스를 이용할 수 있나요?', '상품별 이용 지역과 제휴 상태에 따라 다릅니다. 희망 코스와 가입 구성을 함께 확인하세요.'),
        ('주말 이용 횟수는 어떻게 확인하나요?', '상품별 연간 횟수와 월 한도, 주중·주말 조건을 확인하세요. 일부 조건은 지역과 성수기에 따라 달라집니다.'),
        ('희망 골프장을 아직 정하지 못했습니다.', '출발지와 이동할 수 있는 시간, 이용 요일을 남겨주시면 상담할 때 적합한 지역을 함께 살펴봅니다.')],
    'featured': [
        ('여러 코스를 함께 상담할 수 있나요?', '먼저 한 코스를 선택하고 상담창에 다른 희망 코스와 날짜를 추가하세요.'),
        ('표시된 코스는 언제든 예약할 수 있나요?', '코스 운영 일정과 대회, 회원 이용 조건에 따라 달라집니다. 항공편을 확정하기 전에 가능한 날짜를 확인하세요.'),
        ('숙박과 이동도 함께 준비할 수 있나요?', '상담 문구에 숙소 위치와 이동 요청을 추가하면 골프 일정과 함께 조율할 수 있습니다.')],
    'major': [
        ('관람과 라운드가 모두 포함되나요?', '관람권과 주변 코스 라운드의 포함 여부는 투어마다 다릅니다. 희망하는 대회의 여행 상품에서 포함 내역을 확인하세요.'),
        ('여행 기간과 개최지는 매년 같은가요?', '대회마다 일정이 달라지고 일부 대회는 개최 코스도 바뀝니다. 카드의 일정은 예시이며 희망 연도의 공식 일정을 확인해야 합니다.'),
        ('티켓과 항공권은 언제 확정되나요?', '상담 요청으로 좌석이 확보되지는 않습니다. 운영처에서 티켓과 항공편, 숙소의 예약 가능 여부와 비용을 안내합니다.')]
}

def navigation(home, root='', standalone=False):
    paths={'/'+page['path']:page['path']+'/' for page in PAGES.values()}
    paths.update(sections.routes(home.news))
    paths.update({'/travel':'travel/major/','/concierge/cases':'concierge/#cases'})
    paths.update({'/travel/major/'+key:'travel/major/#'+code for code,key,*_ in home.tours})
    def local(path):
        return path.startswith('#') or path.partition('#')[0].partition('?')[0] in paths
    def url(path):
        if path=='/app':
            return '#install'
        if path.startswith('#'):
            return ('' if standalone else root)+path
        name,sep,anchor=path.partition('#')
        name,q,query=name.partition('?')
        if name in paths:
            return root+paths[name]+q+query+sep+anchor
        return home.url(path)
    menus=[]
    for label,key,children in home.menus:
        links=[(name,{'#featured':'/golf/featured','#travel':'/travel','#company':'/company','#news':'/media/news'}.get(path,path)) for name,path in children]
        menus.append((label,key,links))
    return dict(local=local,url=url,menus=menus)

def render(home,data):
    template=home.env.get_template('branch.jinja')
    cards=sales_cards.render(home,PAGES)
    for route,page in PAGES.items():
        key='article' if 'story' in page else route
        root='../'*len(page['path'].split('/'))
        context=dict(data,**navigation(home,root),share=cards.get(route))
        context.update(company_data.CONTENT.get(key,{}))
        if key=='global':
            context['directory']=json.loads(home.read('courses.json'))
        context.update(page=page,key=key,root=root,portable=False,questions=FAQ.get(key,[]),icons=home.read('icons.svg').replace('</defs>',home.read('leaflet/symbols.svg')+'</defs>'),
                       js=home.read('leaflet/content.js')+'\n'+(home.read('leaflet/product.js') if key=='product' else home.read('leaflet/guide.js')+'\n'+home.read('branch.js')),
                       asset=lambda name:home.media_url(root+'proposal/media/',name),
                       reader_css='\n'.join(home.read('leaflet/'+f+'.css') for f in ('product' if key=='product' else 'guide','paper','club')).replace('@symbols-url',root+'proposal/media/club-symbols.ttf'),
                       guide_pdf=root+'output/pdf/PLK-Membership.pdf')
        html=template.render(**context).replace('<body id="top">',f'<body id="top" data-entry="branch" data-page="{key}">')
        out=home.ROOT.parent/page['path']/'index.html'
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(html,encoding='utf8')
        print(page['path'],out.stat().st_size)
