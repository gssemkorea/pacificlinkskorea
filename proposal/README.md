# 퍼시픽링스 수도권지사 · 본사 스타일 시안

2026년 12월 16일 기준의 로컬 검토본입니다. 원격 서비스에 자동으로 배포하지 않습니다.

- `../output/PLK-Seoul-HQ.html`은 사진, 서체와 1080p 영상을 포함하는 단일 파일입니다.
- `index.html`은 동일한 디자인을 확인하는 개발용 파일입니다. 같은 폴더의 `media`가 필요합니다.
- 화면 구성은 `main.jinja`, 색과 간격은 `style.css`, 영상과 대화상자 동작은 `site.js`에 있습니다. 다른 스타일을 실험할 때는 현재 시안의 출력 파일을 보존하세요.
- 상품과 가입 옵션은 `products.json`, 해외 검색 선택지는 `countries.json`, 기타 콘텐츠는 `build.py`에 있습니다. 이 시안은 본사 정보를 실시간으로 업데이트하지 않습니다.

## 생성과 확인

프로젝트 루트에서 Python 3와 Jinja2로 `python proposal/build.py`를 실행하면 두 HTML을 갱신합니다. Playwright와 Chrome이 설치된 환경에서는 `python proposal/verify.py`로 로컬 검수를 실행할 수 있습니다. 외부 요청을 차단하고 테스트 화면을 `.qa`에 보관합니다.

## 운영 전 점검

- 국내 280여 개는 지사의 요청 수치입니다. 본사 국내 골프장 페이지의 270여 개와 차이가 있어 게시 전 범위와 기준일을 확인하세요.
- 뉴스와 투어, 프로모션, 상품 가격과 부가세는 반영 시점에 공식 표를 다시 확인하세요.
- 상담 기능은 상품별 문의 문구와 지사 연락 수단을 제공합니다. 상담 서버에 개인정보를 저장하거나 전송하지 않습니다.
- 골프장 검색은 본사 검색 페이지에서 결과를 엽니다. 링크로 연결되는 영상·검색·여행·카카오톡은 네트워크가 필요합니다.

## 지사 갤러리

‘소식 → 지사 갤러리’ 또는 `#gallery`에서 확인합니다. 공개 동의를 확인한 사진만 [media/gallery](media/gallery)에 넣고 [gallery.json](gallery.json)의 `albums` 배열에 행사별로 항목을 추가합니다. 첫 사진이 표지이며, 앨범 순서대로 최대 5개가 먼저 표시됩니다. 전체 보기는 앨범이 6개 이상일 때 나타납니다.

```json
{
  "category": "고객 라운드",
  "title": "회원 동반 친선 라운드",
  "date": "행사 날짜",
  "place": "골프장명",
  "position": "50% 40%",
  "photos": [
    ["gallery/round-01.jpg", "첫 홀에서 함께 찍은 기념사진"],
    ["gallery/round-02.jpg", "그린에서 퍼팅을 준비하는 모습"]
  ]
}
```

분류는 ‘고객 라운드’ 또는 ‘지사 행사’를 사용합니다. 날짜와 장소는 생략할 수 있습니다. `position`은 표지의 가로·세로 초점이며 기본값은 중앙입니다. 각 사진은 media 기준 파일 경로와 대체 설명의 쌍입니다.

저장소 루트에서 `python proposal/leaflet/assemble.py`를 실행하면 홈페이지에 반영됩니다. 실제 앨범이 하나라도 있으면 예시 전체가 자동으로 제외됩니다. `albums`가 비어 있을 때에는 기존 [지사 홈페이지](https://pacificlinks.gssem.kr/)의 라운드 사진과 본사 행사 자료 등을 예시로 표시합니다.

## 콘텐츠 출처

멤버십 카드 상단의 골프 사진 7장은 [수도권지사 상품 카드](https://pacificlinks.gssem.kr/)에서 가져왔습니다. 로터스 밸리에는 기존 해외 골프장 섹션의 배경 이미지를 사용합니다.

[본사 홈페이지](https://www.pacificlinks.co.kr/)의 브랜드, 골프장, 투어와 라이프 이미지 및 [멤버십 상품 안내](https://www.pacificlinks.co.kr/membership/product)를 참고했습니다. 첫 광고 영상과 지사장 사진, 상담 채널은 [수도권지사](https://pacificlinks.gssem.kr/) 자료입니다. 서체는 [Pretendard Variable 1.3.9](https://github.com/orioncactus/pretendard)입니다. 외부 공개 시 사진과 영상의 지사 사용 범위를 확인하세요.
