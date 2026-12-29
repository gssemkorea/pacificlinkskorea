"""Supplement products.json with the published PLK details. All fees in the source are 만원."""
def conditions(p, index):
    pid=p['id']
    option,fee,annual,desc=p['options'][index]
    term=p['term']
    rounds=p['rounds']
    amount='입회비'
    alt=''
    lines=[]
    def row(symbol,title,value,hint=''):
        lines.append((symbol,title,value,hint))
    notes=['1인 기준 하루 1회, 18홀까지 이용할 수 있습니다. 같은 골프장은 월 2회까지 이용할 수 있습니다.',
           '주중 2회를 주말 1회로 바꿀 수 있습니다. 남은 횟수는 이월되지 않으며 해외 이용 한도는 골프장마다 다릅니다.']
    if pid.startswith('life-'):
        high=pid=='life-50'
        w,e,extra=(3,2,10) if high else (2,1,5)
        desc=desc.split(' · ')[0]
        row('date','이용 기간','평생',desc)
        row('flag','그린피','정산 그린피의 50% 부담')
        row('ball','이용 횟수',rounds+'  ·  월 '+str(w+e)+'회',f'해외 연 {extra}회 추가')
        row('rounds','월 이용 기준',f'주중 {w}회  ·  주말 {e}회','국내외 합산' if option=='1+1' else '수도권 성수기에만 적용됩니다. 그 외에는 주중과 주말 구분이 없습니다.')
        how=['연 12회 이내, 월 1회','위임 불가','연 50회 중 해외 최대 10회'] if high else ['위임 불가','연 30회']
        row('user','이용 위임',how[index], '기명 2인으로도 지정할 수 있습니다.' if option=='1+1' else '')
        row('switch','양도·양수','총 2회','최초 입회일로부터 5년 이후 15년 이내')
        if high: notes.append('1+1은 기명 2인 지정도 가능합니다. 법인은 정가 1억 7,900만원이며 프로모션 적용 여부는 상담 시 확인해 주세요.')
        notes.append('수도권은 서울·인천·경기·강원·충청을 포함합니다.')
    if pid=='premium-expire':
        region,term=option.split(' · ')[0].split()
        high=option.endswith('50회')
        rounds='연 50회' if high else '연 30회'
        area={'전국':'전국','영남권':'영남·호남 지역','호남권':'호남 지역'}[region]
        alt='4인 면제'
        row('date','이용 기간',term+' 소멸형',area+' 제휴 골프장')
        row('flag','그린피','4인 정산 그린피 면제')
        row('ball','이용 횟수',rounds+('  ·  월 7회' if high else '  ·  월 5회'),'연간 주중 30회 · 주말 20회' if high else '연간 주중 20회 · 주말 10회')
        row('globe','해외 이용','연간 한도 내 이용 가능')
        row('user','이용 위임','100% 가능')
        row('switch','양도·양수','해당 없음')
        notes.append('영남권은 영남·호남, 호남권은 호남 제휴 코스에 한합니다. 연 30회는 월 5회, 연 50회는 월 7회까지 이용합니다.')
    if pid=='premium-gold':
        alt='주중 8만원'
        row('date','이용 기간','8년 소멸형',desc)
        row('flag','그린피','국내 주중 8만원  ·  해외 US$60','국내 주말은 수도권·강원 12만원, 영남·충청·제주 10만원, 호남 8만원')
        row('ball','이용 횟수','연 60회','국내 연 48회 · 해외 연 12회')
        row('rounds','국내 월 한도','월 4회','주중 2회 · 주말 2회')
        row('gift','선택 혜택','해외여행 상품권 1,000만원','또는 이에 상당하는 메이저 대회 직관 투어 우선 관람권')
        row('user','이용 위임','연 60회')
        row('sheet','명의개서','입회 1년 후 연 1회')
    if pid=='refund-5':
        amount='입회금'
        rounds='연 60회' if index else '연 50회'
        row('date','이용 기간','5년','만기 시 입회금 전액 반환')
        row('flag','그린피','4인 정산 그린피의 '+('100%' if index else '50%'))
        row('ball','이용 횟수','국내외 '+rounds,'주중 36회 · 주말 24회' if index else '주중 30회 · 주말 20회')
        row('rounds','월 이용 한도','월 6회' if index else '월 5회','주중 3회 · 주말 3회' if index else '주중 3회 · 주말 2회')
        if not index: row('switch','변경 선택','올그린 연 25회로 전환 가능','4인 정산 그린피 100% · 연간 주중 15회, 주말 10회 / 월 3회 중 주중 2회, 주말 1회')
        row('users','양도·양수','해당 없음')
        row('sheet','명의개서','입회 1년 후 연 1회','기명인 변경 가능')
        notes.append('입회금에 대한 세금계산서 대신 계약서와 회원권 확인서를 제공합니다.')
    if pid=='refund-30':
        amount='총 입회금'
        row('date','이용 기간','5년','만기 시 보증금 1억원 반환')
        row('flag','그린피','기명 무료  ·  무기명 정산 그린피 50%','위임 시 기명 무료 혜택 제외')
        row('ball','이용 횟수','국내외 연 30회','월 3회 중 주중 2회 · 주말 1회')
        row('coins','입회금 구성','보증금 1억원',desc.split(' + ')[1]+'은 반환되지 않습니다.')
        row('pin','국내 이용 지역',['전국','영남·호남','호남'][index]+' 제휴 골프장')
        row('user','이용 위임','100% 가능')
        notes.append('영남권은 영남·호남, 호남권은 호남 제휴 코스에 한합니다. 만기 반환액은 모든 권역에서 1억원입니다.')
    if pid=='lotus-valley':
        amount='회원가'
        rounds='태국'
        alt='숙박·조식'
        row('date','이용 기간','5년',desc.split(' · ')[0])
        row('flag','포함 혜택','그린피 · 숙박비 · 조식')
        row('ball','11월~2월','연 30박','한 번 방문할 때 최대 10일 체류')
        row('rounds','3월~10월','무제한 이용')
        row('pin','이용 시설','태국 로터스밸리CC','Grand Sappaya Hotel')
        row('user','이용 위임','제한 없음' if index else '위임 불가')
        notes=['골프장은 하루 1회, 18홀 기준입니다.','카트비·캐디피·캐디팁, 중식과 석식, 샌딩 및 이동 비용은 별도입니다.']
    if pid=='wgl-699':
        amount='월 납부액' if index else '입회비'
        alt='50% 지원'
        row('date','이용 기간','3년 소멸형')
        row('flag','그린피','50% 지원')
        row('ball','이용 횟수','연 20회  ·  월 3회','주말은 연 최대 8회, 월 1회')
        row('globe','해외 이용','연간 한도 내 이용 가능')
        row('wallet','납부 방법','월 59만원씩 12개월' if index else '일시 납부','총 708만원' if index else '총 699만원')
        row('users','커뮤니티','매월 이너서클 행사 참여')
        row('gift','추가 혜택','WGL BAGC NFT 지급','회원 전용 이벤트 및 맞춤 굿즈 제작')
        notes=['1인 기준 하루 1회, 18홀까지 이용할 수 있습니다.','주말을 추가로 이용할 경우 주중 2회를 주말 1회로 변경할 수 있습니다.']
    assert lines and (annual or alt)
    return dict(label=amount,rounds=rounds,term=term,lines=lines,notes=notes,alt=alt)
