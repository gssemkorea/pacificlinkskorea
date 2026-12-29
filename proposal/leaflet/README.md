# 수도권지사 멤버십 상세 시안

이전 본사형 메인과 같은 가격 데이터, 공통 스타일, 연락처 및 미디어를 사용한다. 메인과 상세 안내서는 같은 네이비 카드 디자인을 사용한다.

## 재생성

저장소 최상위에서 아래 명령을 순서대로 실행한다. Python, Jinja2, Playwright, Chrome, PyMuPDF가 필요하다. pdftoppm이 있으면 PDF 검수용 PNG도 만든다.

```powershell
python .\proposal\leaflet\review.py
python .\proposal\leaflet\check.py
python .\proposal\leaflet\deliver.py
python .\proposal\leaflet\inspect_art.py --all
```

HTML만 다시 만들 때는 `python .\proposal\leaflet\assemble.py`를 사용한다. `output/PLK-Seoul-Membership.html`은 단독 실행할 수 있다. `output/PLK-Design-Review.html`은 같은 폴더의 PNG와 HTML 및 pdf 하위 폴더를 참조한다. 검토안에서는 5년 반환형을 먼저 연다. 홈 시작 주소는 `#top`, 전체 목록은 `#products`, 올그린 60회는 `#refund-5/2`다.

## 화면 검토 기록

[Web Interface Guidelines](https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md)를 참고한 수정 사항이다.

- guide.jinja:3 — 8개 상품 메뉴를 건너뛰고 안내서 본문으로 가는 버튼을 추가했다.
- guide.js:63 — 선택한 상품과 구성을 주소에 반영했다. 새로 고침 후에도 해당 구성이 유지된다.
- guide.js:71 — 선택 결과를 화면 읽기 프로그램에 알린다.
- guide.js:96 — 다음 상품을 열 때 키보드 초점을 바뀐 상품 제목으로 옮긴다.
- guide.css:204 — 고정 헤더와 상담 버튼에 초점이 가리지 않게 스크롤 여백을 추가했다.
- guide.css:210 — 좁은 화면의 비교 및 인쇄 버튼에 최소 44px 높이를 적용했다.
- paper.css:50 — 인쇄 시 5년 반환형과 프리미엄 소멸형의 하단 연락처가 다음 장으로 넘어가는 문제를 수정했다.

## 데이터 관리

[본사 상품 표](https://www.pacificlinks.co.kr/membership/product)에서 기재 금액과 조건을 재확인한 뒤 `proposal/products.json` 및 `conditions.py`를 함께 변경한다. 선택 구성별 대표 금액 단위는 만원이다. 기존 지사 사이트는 [상품 전환 방식](https://pacificlinks.kr/pages/membership)을 참고했다. 게시 전 지사 확인이 필요한 조건은 검토안에 명시했다.

11개 화면 너비에서 25개 가입 구성의 가로 넘침 및 금액 표시를 점검했다. 키보드 이동, 비교표, 상담 구성 전달, 인쇄 분량을 로컬 Chrome으로 확인했다. 실제 상담 메시지 발송이나 운영 서버 반영은 하지 않는다.

## 회원 카드와 표지

- 원본 로고의 벡터 경로와 [Natural Earth 육지 좌표](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/)를 사용한 시안이다. 발급 카드의 실제 외형과 다를 수 있다.
- `media/plk-card.svg`에서 테두리와 금속 질감은 고해상도 바탕이고 로고와 점 지도는 벡터다. `media/plk-cover-srgb.jpg`는 색상 혼합을 마친 불투명 표지 배경이다. 상품 정보와 가격은 HTML 텍스트로 유지한다.
- 카드와 배경을 변경할 때는 먼저 Shapely를 준비하고 `python .\proposal\leaflet\artwork.py`와 `python .\proposal\build.py`를 실행한다. 색상 검증에 NumPy를 사용한다.
- `#lotus-valley`와 `#lotus-valley/2`가 로터스 밸리 S와 G의 바로가기다. 출력 검수 시 8쪽 요약본의 7쪽과 25쪽 상세본의 22·23쪽을 비교한다.
