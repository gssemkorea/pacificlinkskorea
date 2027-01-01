"""Branch editorial content. Keep article IDs identical to those on the homepage."""
PAGES = {
    'press': dict(path='news', group='news', parent='소식', title='수도권지사 소식', en='BRANCH NEWS',
        intro='수도권지사 소식과 공지사항, 회원을 위한 지사 뉴스레터를 확인하세요.',
        sections=[('press','지사 소식'),('notices','공지사항'),('letters','뉴스레터')],
        action='소식 보기',contact='강현식 지사장에게 궁금한 내용을 문의하세요'),
    'lounge': dict(path='life/lounge', group='life', parent='PLK 라이프', title='PLK 라운지', en='PRIVATE GOLF STUDIO',
        intro='스윙을 점검하는 시간부터 라운드 후의 휴식까지, 강남과 광주에서 만나는 골프 스튜디오입니다.',
        sections=[('studio','시설 안내'),('locations','지점 안내'),('prepare','방문 상담')],
        action='지점 선택',start='locations',contact='가까운 라운지의 이용 방법을 안내해 드립니다'),
    'company': dict(path='company', group='company', parent='회사소개', title='퍼시픽링스 코리아', en='ABOUT US',
        intro='2009년 북미에서 시작해 한국과 세계의 골프장을 하나의 멤버십으로 잇습니다.',
        photo='company-hero-1920.webp',contact='수도권지사 강현식 지사장이 직접 안내합니다'),
    'business': dict(path='company/business',group='company',parent='회사소개',title='사업 영역',en='BUSINESS',
        intro='멤버십과 여행, 레슨과 쇼핑까지 골프와 함께하는 8개 브랜드를 만나보세요.',
        contact='관심 있는 서비스와 멤버십을 안내합니다'),
    'networks': dict(path='company/networks',group='company',parent='회사소개',title='국내외 네트워크',en='NETWORKS',
        intro='서울 수도권지사와 전국 지사, 일본과 태국의 해외 거점을 소개합니다.',
        contact='가까운 지사와 방문 일정을 안내합니다'),
    'sports': dict(path='life/sports', group='life', parent='PLK 라이프', title='대회와 스폰서십', en='GOLF & SPONSORSHIP',
        intro='주니어 선수의 첫 국제 대회부터 프로 선수의 투어 도전까지, 퍼시픽링스가 함께합니다.',
        photo='life-junior-hero-1920.webp',sections=[('junior','주니어 대회'),('team','선수 후원'),('championship','대회 기록')],
        action='주니어 대회 보기',contact='대회와 골프 행사에 대해 상담해 보세요')
}
# The homepage and the branch archive share one set of posts and stable deep links.
NEWS = [
    ('press', '지사 소식', '/media/news', [
        ('10362', '골프장 안내', '수도권에서 출발하는 라운드, 권역부터 선택하세요',
         '국내 골프장 안내에서 6개 권역 중 희망 지역을 선택하세요. 출발지와 이동 시간, 동반 인원을 알려주시면 강현식 지사장이 이용 가능한 코스를 함께 살펴봅니다.'),
        ('10361', '상품 안내', '지사 홈페이지에서 멤버십 8개 상품 비교하기',
         '멤버십 상품 목록에서 비교표를 열면 입회비와 연회비, 이용 기간을 함께 확인할 수 있습니다. 상세 안내서에서 가입 구성을 고르면 그 선택을 입회 준비 화면으로 가져갈 수 있습니다.'),
        ('10360', '여행 상담', '여행과 라운드를 한 번에 상담하는 방법',
         '컨시어지에서 여행 목적을 고르고 희망 지역과 일행 수를 입력하세요. 항공과 숙박 등 필요한 서비스만 선택해 지사에 문의할 수 있습니다.')
    ]),
    ('notices', '지사 공지사항', '/support/notice', [
        ('10323', '상담 안내', '수도권지사 연락처와 명함 저장 방법',
         '상담 영역에서 강현식 지사장의 명함 원본을 보거나 연락처 파일을 저장할 수 있습니다. 상담할 상품이 정해졌다면 상품 안내서에서 바로 문의하세요.'),
        ('10293', '입회 안내', '프리미엄 소멸형 상담 전 이용 기간을 확인하세요',
         '프리미엄 소멸형은 이용 기간과 연간 라운드 횟수에 따라 가입 구성이 달라집니다. 상품 안내서에서 원하시는 구성을 선택한 뒤 지사로 문의하세요.'),
        ('10292', '회원 안내', '가입한 상품의 이용 조건을 문의하실 때',
         '가입하신 상품명과 이용 기간, 희망 권역을 함께 알려주세요. 기존 회원의 이용 조건은 가입 당시 계약을 기준으로 지사에서 확인을 도와드립니다.')
    ]),
    ('letters', '지사 뉴스레터', '/media/newsletter', [
        ('10320', '앱 이용', '라운드 전 챙겨 두면 편리한 회원 앱',
         '앱 다운로드에서 휴대전화에 맞는 스토어를 선택하세요. PC에서는 휴대전화 카메라로 설치 QR 코드를 읽을 수 있습니다. 라운드 전에는 앱에서 예약 내역을 확인해 두세요.'),
        ('10255', '골프 여행', '가족과 함께 떠나는 골프 여행 준비하기',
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
