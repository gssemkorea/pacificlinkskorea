"""Build the head-office visual proposal from local product data and public brand media.
python proposal/build.py
"""
from pathlib import Path
from functools import lru_cache
from base64 import b64encode
import json, mimetypes, sys
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT.parent/'output'
OUTPUT.mkdir(exist_ok=True)
read=lambda name:(ROOT/name).read_text(encoding='utf8')
hq='https://www.pacificlinks.co.kr'
social_urls={
    'youtube':'https://www.youtube.com/channel/UCqyw5Z_krTmpOXZLzKQATOQ',
    'blog':'https://blog.naver.com/tourtalk1',
    'instagram':'https://www.instagram.com/pacificlinks_/',
    'band':'https://band.us/n/afaabb4egdT3g',
}
# Reusable tokens and source data for the branch edition
categories=['전체','라이프 (평생형)','프리미엄 소멸형','5년 반환형','해외 리조트 멤버십','WGL 멤버십']
products=json.loads(read('products.json'))
assert len({p['id'] for p in products})==len(products)==8
counts=[8]+[sum(p['category']==k for p in products) for k in range(1,6)]
assert counts==[8,2,2,2,1,1]
def price(n):
    a=int(n.replace(',',''))
    return ((f'{a//10000}억 ' if a>=10000 else '')+(f'{a%10000:,}만' if a%10000 else '')).strip()+'원'
@lru_cache(None)
def src(file):
    p=ROOT/'media'/file
    mime={'.woff2':'font/woff2','.ttf':'font/ttf','.webp':'image/webp','.svg':'image/svg+xml','.mp4':'video/mp4','.vcf':'text/vcard'}.get(p.suffix,mimetypes.guess_type(str(p))[0])
    if not mime: raise ValueError(file)
    return 'data:'+mime+';base64,'+b64encode(p.read_bytes()).decode('ascii')
def url(path):
    return hq+path if path.startswith('/') else path
menus=[
('멤버십','membership',[('멤버십 혜택','#membership'),('8개 상품 안내','#products'),('입회 방법','/membership/join'),('이용관리규정','/membership/rule'),('지사 상담','#contact')]),
('골프장','golf',[('해외 골프장 찾기','#finder'),('국내 골프장','/golf/korea'),('추천 명문 코스','#featured')]),
('골프 여행','travel',[('메이저 대회 투어','#travel'),('해외 골프 여행','https://tourlinks.co.kr/overseas/index/4250'),('국내 골프 여행','https://tourlinks.co.kr/overseas/index/4261'),('컨시어지','/concierge'),('이용 사례','/concierge/cases')]),
('PLK 라이프','life',[('PLK Lounge','/life/lounge'),('PLK Mall','https://plkmall.co.kr/shop/list.php?ca_id=001'),('Junior PLK CUP','/life/junior-cup'),('대회·스폰서십','/media/sponsorship'),('앱 다운로드','/app')]),
('소식','news',[('뉴스와 공지','#news'),('지사 갤러리','#gallery'),('소셜 채널','#channels'),('뉴스레터','/media/newsletter'),('지사 블로그',social_urls['blog']),('자주 묻는 질문','#faq')]),
('회사소개','company',[('수도권지사장 소개','#manager'),('퍼시픽링스 코리아','#company'),('브랜드 필름','#film'),('사업 영역','/company/business'),('국내외 네트워크','/company/networks'),('인재 채용','/recruiting')])]
years=[('2009','퍼시픽링스 창립'),('2013','PGA 투어 TPC 코스와 제휴'),('2017','한국 법인 설립'),('2022','KLPGA 정규 대회 개최'),('2024','TEAM PLK 창단'),('2025','미국 AJGA와 파트너십 체결')]
brands=[('plk','퍼시픽링스 코리아','한국 멤버십'),('plj','퍼시픽링스 재팬','일본 멤버십'),('plt','퍼시픽링스 타일랜드','태국 멤버십'),('tourlinks','투어링스','골프 여행'),('mall','PLK Mall','회원 전용 쇼핑'),('lounge','PLK Lounge','골프 스튜디오'),('wgl','WGL','영골퍼 커뮤니티'),('gmk','골프매거진코리아','골프 미디어')]
highlights=[('klpga','KLPGA 정규 투어 개최'),('team-plk','강채연 프로 후원'),('ajga','AJGA 주니어 챔피언십')]
benefits=[('flag','라운드 횟수에 맞춘 평생형','라이프 멤버십은 연 30회와 50회 중 선택할 수 있고, 해외 이용 횟수가 추가됩니다.'),('globe','한 장으로 국내외 코스 이용','가까운 주말 라운드부터 해외 골프 여행까지, 상품별 제휴 코스에서 이용하세요.'),('concierge','전담 컨시어지','라운드 일정에 맞춰 이동과 숙박, 레스토랑 예약까지 한 번에 상담할 수 있습니다.'),('mobile','회원 전용 앱','원하는 날짜에 직접 예약하고 남은 이용 횟수를 확인하세요.')]
lineup=[('LIFE','라이프 평생형','개인부터 법인까지','연 30회 또는 50회'),('PREMIUM','프리미엄 소멸형','이용 기간에 맞춘 선택','4인 면제형 또는 골드'),('REFUNDABLE','5년 반환형','입회금 전액 또는 보증금 반환','연 30회, 50회, 60회')]
courses=[('tpc-scottsdale','Arizona, USA','TPC Scottsdale','스타디움 코스의 갤러리석으로 유명한 16번 홀'),('tpc-sawgrass','Florida, USA','TPC Sawgrass','17번 홀 아일랜드 그린을 만나는 코스'),('le-golf-national','Paris, France','Le Golf National','파리 근교에서 만나는 챔피언십 코스'),('yas-links','Abu Dhabi, UAE','Yas Links Abu Dhabi','해안선을 따라 펼쳐지는 링크스 코스')]
tours=[('masters','03','미국 · 조지아','마스터스 토너먼트','6박 8일'),('the-open','09','영국 · 머지사이드','디 오픈 챔피언십','7박 9일'),('us-womens-open','08','미국 · 캘리포니아','US여자오픈','7박 9일'),('evian','10','프랑스 · 에비앙','아문디 에비앙 챔피언십','8박 10일')]
life=[('lounge','PLK Lounge','강남과 광주에서 프라이빗 레슨, 스크린 골프와 클럽 피팅을 경험하세요.','/life/lounge'),('mall','PLK Mall','라운드에 필요한 골프용품과 웨어, PLK 굿즈를 회원 전용가로 만나세요.','https://plkmall.co.kr/shop/list.php?ca_id=001'),('junior','Junior PLK CUP','미국 주니어 무대로 이어지는 꿈나무들의 도전을 응원합니다.','/life/junior-cup')]
news=[[('10362','파이낸셜뉴스','퍼시픽링스코리아와 골프매거진코리아, 2026~2027 국내 4스타 코스 발표','2026.12.10'),('10361','파이낸셜뉴스','골프장 검색과 상품 비교를 강화한 새 공식 홈페이지 공개','2026.12.08'),('10360','파이낸셜뉴스','퍼시픽링스코리아·투어링스, 보람그룹과 협력','2026.11.25')],[('10323','공지사항','퍼시픽링스 코리아의 크리스마스 인사','2026.12.10'),('10293','공지사항','프리미엄 소멸형 3년 50회 주중주말형 이용약관 변경','2026.07.31'),('10292','공지사항','프리미엄 소멸형 5년 50회 주중주말형 이용약관 변경','2026.07.31')]]
faq=[
('퍼시픽링스 코리아는 어떤 회사인가요?','여러 골프장에서 함께 쓸 수 있는 골프 멤버십을 운영합니다. 라운드 예약 외에도 골프 여행, 컨시어지, 스튜디오와 쇼핑 서비스를 제공합니다. 수도권지사에서는 강현식 지사장이 상품 선택과 입회를 안내합니다.'),
('일반 골프장 회원권과 어떤 차이가 있나요?','퍼시픽링스 멤버십은 상품에서 정한 횟수와 조건에 맞춰 국내외 여러 제휴 코스를 예약하는 서비스입니다. 자주 가는 지역과 동반 인원, 주말 이용 빈도에 따라 상품을 선택할 수 있습니다.'),
('멤버십으로 어떤 혜택을 받을 수 있나요?','상품에 따라 정산 그린피 할인, 면제 또는 회원 요금이 적용됩니다. 컨시어지 상담으로 항공과 숙소를 함께 준비할 수 있고 PLK 라운지와 몰도 이용할 수 있습니다.'),
('이용할 수 있는 골프장은 몇 곳인가요?','국내 280여 개, 해외 50여 개국 1,000여 개 제휴 골프장이 있습니다. 상품에 따라 이용 가능한 지역과 코스가 다릅니다.'),
('라이프 30과 50은 어떻게 다른가요?','라이프 30은 연 30회와 추가 해외 5회, 라이프 50은 연 50회와 추가 해외 10회를 이용합니다. 기본 월 한도는 각각 3회와 5회입니다.'),
('5년 후에는 얼마를 돌려받나요?','5년 반환형 50회와 올그린 60회는 만기 시 입회금 전액을 반환합니다. 5년 반환형 30은 총 입회금 중 보증금 1억원을 반환합니다.'),
('기명과 무기명은 무엇인가요?','기명은 이용할 회원을 지정하는 방식입니다. 무기명은 정해진 이용 규정 안에서 동반자 등을 지정할 수 있는 구성입니다. 기명 회원의 동행 여부와 위임 가능 횟수는 상품마다 다릅니다.'),
('법인 접대에 맞는 상품은 어떻게 고르나요?','임직원이나 거래처 이용이 잦다면 법인 라이프 30·50, 프리미엄 소멸형, 5년 반환형 30의 월 이용 횟수와 위임 조건을 비교해 보세요.'),
('해외 라운드는 어떻게 준비하나요?','해외 골프장 검색에서 국가와 코스를 선택한 뒤 일정을 확인하세요. 항공과 호텔 예약까지 필요할 때는 컨시어지 서비스를 함께 이용할 수 있습니다.'),
('입회와 자료 요청은 어디서 하나요?','관심 상품을 선택한 뒤 상담 버튼을 누르세요. 강현식 지사장에게 전화하거나 카카오톡으로 안내서와 가입 조건을 요청할 수 있습니다.')]
family=[('퍼시픽링스 코리아',hq),('투어링스','https://tourlinks.co.kr/'),('PLK Mall','https://plkmall.co.kr/shop/list.php?ca_id=001'),('PLK Lounge','https://www.plklounge.com/'),('골프매거진코리아','https://golfmagazinekorea.com/'),('퍼시픽링스 태국','https://www.pacificlinksthailand.com/')]
env=Environment(loader=FileSystemLoader(str(ROOT)),undefined=StrictUndefined,autoescape=True,trim_blocks=True,lstrip_blocks=True)
env.filters['price']=price
env.globals['social_urls']=social_urls
gallery=json.loads(read('gallery.json'))
albums=gallery['albums'] or gallery['examples']
for album in albums:
    if not album['photos'] or not album['title'] or album['category'] not in ('고객 라운드','지사 행사'):
        raise ValueError(f"잘못된 갤러리 앨범: {album}")
    for file,alt in album['photos']:
        path=(ROOT/'media'/file).resolve()
        if not alt or not path.is_relative_to(ROOT/'media') or not path.is_file():
            raise ValueError(f"갤러리 사진 경로 또는 설명을 확인하세요: {file}")
env.globals.update(albums=albums, gallery_sample=not gallery['albums'],local=lambda path:path.startswith('#'))
def build():
    template=env.get_template('main.jinja')
    data={k:v for k,v in globals().items() if k in 'hq products categories counts menus years brands highlights benefits lineup courses tours life news faq family url src'.split()}
    data.update(countries=json.loads(read('countries.json')),style=read('style.css'),js=read('site.js'),icons=read('icons.svg'))
    for portable in (False,True):
        output=OUTPUT/'PLK-Seoul-HQ.html' if portable else ROOT/'index.html'
        # Only the portable edition embeds the high-definition source. The project keeps both renditions.
        asset=src if portable else lambda name:'media/'+name
        html=template.render(**data,asset=asset,portable=portable)
        output.write_text(html,encoding='utf8')
        print(output.name,len(html))
if __name__=='__main__':build()
