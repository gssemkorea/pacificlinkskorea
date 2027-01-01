"""Branch editorial content. Keep article IDs identical to those on the homepage."""
PAGES = {
    'press': dict(path='news', group='news', parent='소식', title='수도권지사 소식', en='BRANCH NEWS',
        intro='라운드, 골프 여행, 회원 모임을 준비할 때 참고할 지사 소식입니다.',
        sections=[('press','지사 소식')],
        action='소식 보기',contact='강현식 지사장에게 궁금한 내용을 문의하세요'),
    'lounge': dict(path='life/lounge', group='life', parent='PLK 라이프', title='PLK 라운지', en='PRIVATE GOLF STUDIO',
        intro='프라이빗 레슨과 스윙 분석, 클럽 피팅을 한곳에서 경험하는 골프 스튜디오입니다.',
        sections=[('studio','시설 안내'),('benefits','회원 혜택')],
        contact='라운지 혜택이 궁금한 멤버십을 상담해 보세요'),
    'company': dict(path='company', group='company', parent='회사소개', title='퍼시픽링스 코리아', en='ABOUT US',
        intro='2009년 북미에서 시작해 한국과 세계의 골프장을 하나의 멤버십으로 잇습니다.',
        photo='company-hero-1920.webp',contact='수도권지사 강현식 지사장이 직접 안내합니다'),
    'business': dict(path='company/business',group='company',parent='회사소개',title='사업 영역',en='BUSINESS',
        intro='멤버십부터 여행, 레슨, 쇼핑까지 퍼시픽링스의 주요 서비스를 소개합니다.',
        contact='관심 있는 서비스와 멤버십을 안내합니다'),
    'networks': dict(path='company/networks',group='company',parent='회사소개',title='오시는 길',en='SEOUL BRANCH',
        intro='수도권지사를 방문하시기 전에 강현식 지사장과 상담 일정을 정해 주세요.',
        contact='수도권지사 방문 상담을 도와드립니다'),
    'sports': dict(path='life/sports', group='life', parent='PLK 라이프', title='대회와 스폰서십', en='GOLF & SPONSORSHIP',
        intro='주니어 선수의 첫 국제 대회부터 프로 선수의 투어 도전까지, 퍼시픽링스가 함께합니다.',
        photo='life-junior-hero-1920.webp',sections=[('junior','주니어 대회'),('team','선수 후원'),('championship','대회 기록')],
        contact='골프 멤버십 가입과 이용을 안내합니다')
}
# Old article IDs still open their answers from bookmarks.
FAQ_GUIDES = {
    '10361': ('상품별 비용은 어떻게 비교하나요?', '멤버십 메뉴에서 상품 안내를 열고 상품 비교표를 선택하세요. 같은 가입 인원으로 입회비와 연회비, 연간 이용 횟수를 비교할 수 있습니다.'),
    '10360': ('골프 여행을 준비할 때 무엇을 확인하나요?', '여행지와 출발 시기, 전체 인원과 라운드 인원을 먼저 정하세요. 골프 여행 메뉴의 컨시어지 이용 사례에서 이동과 숙박을 함께 계획하는 방법을 확인할 수 있습니다.'),
    '10323': ('지사장 연락처를 어떻게 저장하나요?', '페이지 하단의 강현식 지사장 명함에서 연락처 저장을 누르세요. 내려받은 파일을 연락처 앱에서 열고 새 연락처로 추가하세요.'),
    '10293': ('프리미엄 소멸형은 어떤 조건을 비교하나요?', '이용 권역과 기간을 정하고 연간 라운드 횟수를 비교하세요. 상품 안내에서 가입 구성을 바꾸면 조건별 비용이 표시됩니다.'),
    '10292': ('이미 가입한 상품의 이용 조건은 어디에서 확인하나요?', '가입 당시 계약서에서 이용 기간과 동반인 혜택을 확인하세요. 회원 앱에서는 남은 이용 횟수와 예약 내역을 볼 수 있습니다.'),
    '10320': ('회원 앱은 어떻게 설치하나요?', '상단 메뉴에서 앱 다운로드를 선택하세요. 휴대전화에서는 해당 앱 스토어로 이동하고, PC에서는 휴대전화 카메라로 QR 코드를 읽어 설치할 수 있습니다.')
}

# The homepage and the branch archive share one set of posts and stable deep links.
NEWS = [
    ('press', '지사 소식', '/media/news', [
        ('10362', '골프장 안내', '수도권에서 출발하는 라운드, 권역부터 선택하세요',
         '국내 골프장 안내에서 6개 권역 중 희망 지역을 선택하세요. 출발지와 이동 시간, 동반 인원을 알려주시면 강현식 지사장이 이용 가능한 코스를 함께 살펴봅니다.'),
        ('10255', '골프 여행', '가족 여행 중 라운드와 관광을 함께 즐기는 법',
         '라운드에 참여할 인원과 함께 여행하는 인원을 나눠 보세요. 동반 가족의 이동과 식사 시간까지 정리하면 여행 일정을 더 편하게 계획할 수 있습니다.'),
        ('10241', '회원 모임', '부부 모임과 정기 라운드, 지사에 문의하세요',
         '동반 라운드를 원하시면 희망 지역과 인원, 가능한 요일을 지사에 알려주세요. 모임별 참가 방법과 일정을 안내해 드립니다.')
    ])
]

def routes(news):
    links={'/life/junior-cup':'life/sports/#junior','/media/sponsorship':'life/sports/#team',
           '/app':'#install'}
    for key,label,path,entries in news:
        links[path]='news/'+('#'+key if key!='press' else '')
        for code,*_ in entries:
            links[path+'/'+code]='news/detail/?id='+code
    return links
