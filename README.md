# 키즈 연산

호텔 단체 체험 예약 홈페이지. 화면(HTML), `api.php`(PHP 8.3), MariaDB.

- 글과 화면 구성은 `tools/build.py`에 있다. 고친 뒤 `python3 tools/build.py`를 돌려 나온 `.html`까지 함께 올린다. `.html`은 직접 고치지 않는다.
- 요금, 타임, 프로그램, 물놀이 시작일은 `data.json` 하나. 화면과 서버가 같은 값을 쓴다. 고친 뒤 build.py를 돌린다.
- 모양은 `css/site.css`, 움직임은 `js/app.js`, 서버와 주고받기는 `js/store.js`, 서버는 `api.php`, 표는 `server/schema.sql`.
- github.io 주소로 들어오면 실제 주소로 넘어간다.
- 비밀값은 서버의 `config.local.php`에만 둔다. 이 저장소는 공개다.
- 적립률과 호텔 할인율은 관리자 > 설정에서 바꾼다.
- 시키지 않은 안내 문구를 화면에 넣지 않는다. 후기는 이용을 마친 회원 것만 올린다.
- 주식회사 고래등의 대표자 칸에는 늘 두 분을 직함과 함께 "대표이사 최진희(CFO), 진우재(CEO)"로 적는다(2027-01-01 대표님 "대표이사란에 항상 최진희 진우재 같이").
- 실제 주소는 https://kids.busanon.com (room06). `main`에 올리면 2분 안에 서버의 `/usr/local/sbin/kids-pull`이 설치한다. 결과는 `/version.txt`. `server/` 안의 파일은 자동으로 바뀌지 않아 서버에서 `server/install.sh room06`을 다시 실행해야 한다.

수영과 식사 상품의 식사와 간식은 `data.json`의 `meal`, `snack`에 있다. `p`는 어린이 한 명에 더하는 금액이며, 고친 뒤 `python3 tools/build.py`를 돌린다. 고른 값은 `kd_food` 표에 남는다.
