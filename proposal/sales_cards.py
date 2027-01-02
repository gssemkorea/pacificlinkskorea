"""Shared metadata for the customer pages and the staff link library."""
from pathlib import Path

SITE = 'https://pacificlinkskorea.gssem.kr/'

# Page key, image stem, group, label, preview headline and description.
CARDS = [
    ('catalog', '01-list', '멤버십', '상품 비교', '내게 맞는 골프 멤버십은?',
     '8개 상품의 입회비와 이용 조건을 비교해 보세요.'),
    ('join', '02-join', '멤버십', '입회 안내', '골프 멤버십 입회 준비',
     '첫 상담부터 첫 라운드 예약까지 5단계로 안내합니다.'),
    ('korea', '03-local', '골프장', '국내 골프장', '국내 라운드, 어느 지역으로?',
     '수도권부터 제주까지 6개 권역을 살펴보세요.'),
    ('global', '04-global', '골프장', '해외 골프장', '해외 골프장 찾기',
     '나라와 지역, 골프장 이름으로 원하는 코스를 찾아보세요.'),
    ('major', '05-tour', '골프 여행', '메이저 대회', '메이저 대회, 직접 본다면?',
     '4개 대회 관람과 주변 골프장 라운드를 함께 준비하세요.'),
    ('concierge', '06-concierge', '골프 여행', '여행 준비', '골프 여행, 예약은 어떻게?',
     '라운드와 숙소, 이동까지 컨시어지 서비스를 알아보세요.'),
    ('press', '07-news', '지사 소식', '지사 소식', '수도권지사 소식',
     '골프 여행과 라운드, 회원 모임을 준비하는 방법을 소개합니다.'),
    ('couple', '08-couple', '지사 소식', '부부 라운드', '부부 모임과 정기 라운드',
     '동반 라운드를 원하시나요? 희망 지역과 요일을 알려주세요.'),
]

def metadata(path, image, title, description, label, group):
    file = 'sales/' + image + '-v1.jpg'
    if not (Path(__file__).parent / 'media' / file).is_file():
        raise FileNotFoundError(file)
    return dict(url=SITE + path, image=SITE + 'proposal/media/' + file,
                file=file, title=title, description=description, label=label, group=group)

def homepage():
    return metadata('', 'home', '퍼시픽링스 코리아 | 강현식 지사장',
                    '8개 멤버십의 입회비와 이용 조건을 한눈에 비교해 보세요.', '홈페이지 메인', '멤버십')

def render(home, pages):
    cards = {key: metadata(pages[key]['path']+'/', image, title, desc, label, group)
             for key,image,group,label,title,desc in CARDS}
    entries = [homepage(), *cards.values()]
    assert len(entries) == len({v['url'] for v in entries}) == 9
    out = home.ROOT.parent / 'cards'
    out.mkdir(exist_ok=True)
    library = home.env.get_template('sales_library.jinja').render(
        cards=entries, groups=list(dict.fromkeys(c['group'] for c in entries)))
    (out / 'index.html').write_text(library, encoding='utf8')
    return cards
