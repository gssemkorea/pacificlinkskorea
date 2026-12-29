# 퍼시픽링스 코리아 수도권지사

지사 홈페이지와 멤버십 상품 안내서입니다. 메인 영상, 지사장 소개, 멤버십 8종과 가입 구성 25개, 상품 비교 및 인쇄 화면을 포함합니다.

## 실행

저장소를 내려받아 루트의 [index.html](index.html)을 브라우저로 엽니다. 이미지와 영상은 [proposal/media](proposal/media)에 있어 폴더 구조를 유지해야 합니다.

로컬 웹 서버에서 확인하려면 저장소 루트에서 다음 명령을 실행합니다.

```sh
python -m http.server 8080 --bind 127.0.0.1
```

- [메인](http://127.0.0.1:8080/)
- [상품 목록](http://127.0.0.1:8080/#products)
- [5년 반환형](http://127.0.0.1:8080/#refund-5)
- [로터스 밸리](http://127.0.0.1:8080/#lotus-valley)

## 인쇄 자료

- [상품 8종 요약본](output/pdf/PLK-Membership.pdf)
- [가입 구성 25종 상세본](output/pdf/PLK-Membership-25.pdf)

## 수정과 빌드

메인 템플릿과 공통 스타일은 [proposal](proposal)에, 상품 상세 화면과 인쇄 서식은 [proposal/leaflet](proposal/leaflet)에 있습니다. 가격과 상품 구성은 [products.json](proposal/products.json), 상세 조건은 [conditions.py](proposal/leaflet/conditions.py)에서 관리합니다. 금액의 원본 단위는 만원입니다.

Python 3.12와 Jinja2로 루트 페이지를 다시 생성합니다.

```sh
python -m pip install Jinja2
python proposal/leaflet/assemble.py
```

PDF를 갱신할 때는 [안내서 생성과 검수 절차](proposal/leaflet/README.md)를 따릅니다. 원본 미디어 출처와 공개 전 확인 사항은 [콘텐츠 안내](proposal/README.md)에 정리했습니다. 가격과 제휴 골프장 수는 본사와 실시간으로 동기화되지 않습니다.
