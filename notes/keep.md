# 지킬 기능 체크리스트 (유저가 하는 일 → 보이는 결과)

확인 방법: 원본(2022, .venv, 8040 서버)이 실제로 돌려준 화면(HTTP 응답)을 읽어 줄마다 확인했다. ☰ 단추를 눌러 메뉴가 펼쳐지는 JS 동작은 브라우저가 없어 확인하지 못했다(K1은 마크업까지만 확인 → 사람이 확인할 것).
기대값은 「옳은 동작」이 아니라 원본의 「지금 동작」이다. 원본의 버그도 지키고 표시한다.

| # | 기능 | 유저가 하는 일 → 보이는 결과 | 테스트 |
|---|---|---|---|
| K1 | 메뉴 | 홈(/)을 연다 → 위 메뉴에 Breads(/breads/) · Locations(/locations/) · Blog(/blog/) · Gallery(/gallery/) · Contact Us(/contact-us/) · About(/about/)가 이 순서로 있고, 로고 링크는 /, 「Toggle navigation」 ☰ 단추(navbar-toggle)가 있다 | menu |
| K2 | 블로그 순서 | /blog/ → 글 6개가 최신 게시일순: The Great Icelandic Baking Show(2019-03-21) · Desserts with Benefits · Bread and Circuses · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Tracking Wild Yeast | blog_order |
| K3 | 블로그 태그 | /blog/ 의 태그 단추(baking · dessert · fermentation · fire · grain · sandwich · soda · yeast)를 누른다 → 그 태그의 글만 남는다(예: yeast → Bread and Circuses · The Joy of (Baking) Soda · Tracking Wild Yeast). 없는 태그(/blog/tags/nope/)는 /blog/ 로 되돌아간다 | blog_tags |
| K4 | 블로그 글 | /blog/wild-yeast/ → 제목 · 게시일 · 글쓴이 · 태그 링크(/blog/tags/<태그>)가 보인다 | blog_post |
| K5 | 빵 | /breads/ → 빵 11개 목록. 빵 페이지(예: /breads/anpan/)에 Origin=Japan · Type=Sweet bun. 원산지가 여럿이면(Appam) 모두 보인다 | breads |
| K6 | 매장 | /locations/ → 매장 6곳. 매장 페이지(/locations/new-york/ = Hof)에 요일별 영업시간(MON 8 a.m.-6 p.m. … SAT · SUN Closed)과 영업 상태 문구가 보인다: 지금이 영업시간 안이면 「This location is currently open」, 아니면 「Sorry, this location is currently closed」. 시각은 테스트에서 고정한다 | locations |
| K7 | 검색 | /search/?q=bread → 「You searched for “bread”」 아래 빵 1개(Black bread)와 글 4개(Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread)가 이 순서로 나온다(매장은 q에 따라 나온다). q가 없으면 「You didn’t search for anything!」, 나오지 않는 말(zzzz)은 결과 0 | search |
| K8 | 문의 | /contact-us/ 에 폼 5칸(Subject · Your Name · Your Email · Purpose[Comment · Question · Feedback] · Body — 모두 필수)이 보이고, 채워 보내면 감사 화면(thank_you_text)이 뜬다. 칸을 잘못 채우면(예: 이메일 형식 오류 · Body 빠짐) 같은 화면(200)에 폼이 다시 나온다 — 오류 문구는 보이지 않는다(원본 특이점, 그대로 지킨다) | contact |
| K9 | 홈 · 갤러리 · 소개 | /, /gallery/, /about/ 이 열리고 제목 · 본문 글이 보인다 | pages |
| K10 | 외부 연동 API | /api/v2/pages/ → 합계 30. 항목 이름(id · meta.type · detail_url · html_url · slug · first_published_at · parent · locale · title …)과 값이 그대로다. /api/v2/images/ 합계 37, /api/v2/documents/ 합계 0 | api |
| K11 | 데이터 | 예제 데이터를 넣으면 페이지 30(루트 포함 31) · 이미지 37 · 블로그 6 · 빵 11 · 매장 6 · 태그 연결 12 | data |
| K12 | 없는 주소 | 없는 주소는 404 화면(404.html) | pages |

원본의 버그/특이점(그대로 지키고 표시):
- 원본의 검색은 색인을 object_id만으로 맞춰, 빵 Bagel(id 39)이 id가 같은 이미지 「Rye Bread」 때문에 「bread」 검색에 걸렸다. 새 판에서 고쳐져 Bagel이 빠진다 — **이 한 줄만 새 판 동작으로 기대값을 고쳤다**(2026-12-14 결정, decisions.md)
- 문의 폼은 틀리게 보내면 오류 문구 없이 폼만 다시 나온다(K8)
- API의 detail_url · html_url 은 요청 서버가 아니라 사이트 설정의 호스트(127.0.0.1:8000)로 나온다 → 올린 뒤에도 같아야 한다(테스트는 호스트를 포함해 비교)
- 영업 상태는 서버 시각(naive datetime.now())으로 계산한다 → 시각 고정 필요
