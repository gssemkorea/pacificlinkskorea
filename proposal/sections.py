"""Branch editorial content. Keep article IDs identical to those on the homepage."""
PAGES = {
    'press': dict(path='news', group='news', parent='소식', title='소식 센터', en='NEWSROOM',
        intro='퍼시픽링스의 새로운 소식과 회원 공지, 뉴스레터를 한곳에서 확인하세요.',
        art='golf-global-1200.webp', sections=[('press','뉴스'),('notices','공지사항'),('letters','뉴스레터')],
        action='소식 보기',contact='관심 있는 소식에 대해 더 알아보세요'),
    'lounge': dict(path='life/lounge', group='life', parent='PLK 라이프', title='PLK 라운지', en='PRIVATE GOLF STUDIO',
        intro='스윙을 점검하는 시간부터 라운드 후의 휴식까지, 강남과 광주에서 만나는 골프 스튜디오입니다.',
        photo='life-lounge-800.webp',sections=[('studio','시설 안내'),('locations','지점 안내'),('prepare','방문 상담')],
        action='지점 선택',start='locations',contact='가까운 라운지의 이용 방법을 안내해 드립니다'),
    'company': dict(path='company', group='company', parent='회사소개', title='퍼시픽링스 코리아', en='PACIFICLINKS KOREA',
        intro='하나의 멤버십으로 국내외 골프장과 여행, 일상의 골프 서비스를 연결합니다.',
        photo='company-hero-1920.webp',sections=[('history','회사 소개'),('business','사업 영역'),('networks','네트워크')],
        action='국내외 네트워크',start='networks',contact='수도권지사 강현식 지사장이 직접 안내합니다'),
    'sports': dict(path='life/sports', group='life', parent='PLK 라이프', title='대회와 스폰서십', en='GOLF & SPONSORSHIP',
        intro='주니어 선수의 첫 국제 대회부터 프로 선수의 투어 도전까지, 퍼시픽링스가 함께합니다.',
        photo='life-junior-hero-1920.webp',sections=[('junior','주니어 대회'),('team','선수 후원'),('championship','대회 기록')],
        action='주니어 대회 보기',contact='대회와 골프 행사에 대해 상담해 보세요')
}
SUMMARIES = {
    '10362':'퍼시픽링스코리아와 골프매거진코리아가 2026~2027년 국내 4스타 코스를 발표했습니다. 다음 라운드를 준비할 때 코스 평가와 함께 희망 지역, 이동 시간, 멤버십 이용 범위도 살펴보세요.',
    '10361':'골프장 검색과 멤버십 비교 기능을 중심으로 홈페이지가 개편됐습니다. 수도권지사에서도 8개 상품의 입회비와 연회비를 비교하고 가입 구성을 바꿔 볼 수 있습니다.',
    '10360':'퍼시픽링스코리아와 투어링스, 보람그룹이 골프와 여행을 연결하는 회원 서비스 개발을 위한 업무협약을 맺었습니다. 개별 혜택은 실제 출시된 서비스의 이용 조건을 확인하세요.',
    '10323':'한 해 동안 함께해 주신 회원 여러분께 감사드립니다. 소중한 분들과 따뜻한 연말을 보내시고 새해에도 건강하고 즐거운 라운드를 이어가시길 바랍니다.',
    '10293':'프리미엄 소멸형 3년 50회 주중주말형 가입자를 위한 약관 변경 안내입니다. 가입하신 상품의 기간과 이용 유형을 먼저 확인한 뒤 변경 공지 원문에서 세부 조항을 확인하세요.',
    '10292':'프리미엄 소멸형 5년 50회 주중주말형에 관한 약관 변경 안내입니다. 3년형과 구분하여 해당 계약에 적용되는 조항과 이용 조건을 원문에서 확인하세요.'
}
LETTERS = [
    ('10320','제13호','2026.09','앱과 함께하는 골프 라이프','회원용 앱 가입 소식, PLK 아너스클럽 3기, 로터스밸리CC와 수도권 쌍쌍골프 결선을 담았습니다.','newsletter-13-640.webp'),
    ('10255','제12호','2026.06','여름 골프 여행과 주니어 대회','주니어 골퍼를 위한 대회와 쌍쌍골프 현장, 해외 골프 여행과 공동구매 소식을 소개합니다.','newsletter-12-640.webp'),
    ('10241','제11호','2026.04','전북지사에서 전하는 봄 소식','전북지사 개소와 함께 회원들이 참여한 쌍쌍골프, 클럽대항전 이야기를 만나보세요.','newsletter-11-640.webp')
]

def articles(news):
    groups=[]
    for key,caption,path,entries in [('press','뉴스','/media/news',news[0]),('notices','공지사항','/support/notice',news[1])]:
        groups.append((key,caption,path,[(code,label,date,title,SUMMARIES[code],None) for code,label,title,date in entries]))
    return groups+[('letters','뉴스레터','/media/newsletter',LETTERS)]

def routes(news):
    links={'/company/business':'company/#business','/company/networks':'company/#networks',
           '/life/junior-cup':'life/sports/#junior','/media/sponsorship':'life/sports/#team',
           '/app':'#install'}
    for key,label,path,entries in articles(news):
        links[path]='news/'+('#'+key if key!='press' else '')
        for code,*_ in entries:
            links[path+'/'+code]='news/#article-'+code
    return links
