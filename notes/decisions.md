# 판단 기록 (까닭과 함께)

1. **wagtailfontawesome 제거, FontAwesome CSS를 직접 둔다** — 8.1에서 `pkg_resources`가 없어 앱이 시작되지 않는다(gap P5). 이 패키지가 템플릿에 내던 것은 `static/wagtailfontawesome/css/fontawesome.css` 링크 한 줄뿐이라, 같은 CSS와 글꼴(4.7.0)을 `bakerydemo/static/vendor/fontawesome/`에 복사해 링크만 바꿨다(head.html). 화면 글은 그대로, 아이콘은 같은 CSS다. 관리 화면의 아이콘 효과는 범위 밖.
2. **modeladmin은 별도 패키지로** — `wagtail.contrib.modeladmin`이 8.1에 없다(P4). `wagtail-modeladmin 2.5.0`을 requirements에 더하고 앱 이름 `wagtail_modeladmin`, import 경로만 바꿨다.
3. **검색어 기록 `Query`의 import 위치** — `wagtail.search.models` → `wagtail.contrib.search_promotions.models`(C7). 호출 코드(`Query.get`, `add_hit`)는 그대로 돈다(테스트 K7이 검색을 호출한다).
4. **fixture(`base/fixtures/bakerydemo.json`)를 새 스키마에 맞춤** — 앱 코드가 아니라 예제 데이터지만 `loaddata`가 새 판에서 읽히지 않았다: ① `wagtailsearch.query(dailyhits)` → `wagtailsearchpromotions.*`(6곳) ② `grouppagepermission.permission_type` → `permission`(natural key, 6곳) ③ 페이지마다 `locale: 1`(31곳). 값의 뜻은 같다.
5. **WAGTAILADMIN_BASE_URL** — 시스템 점검 경고가 요구해 dev/production의 `BASE_URL` 이름을 바꿨다(값 그대로).
6. **USE_L10N 삭제** — Django 5.0에서 사라진 설정(C6).
7. **마이그레이션 2개를 새로 만들었다** — `base 0007`(폼 필드 설정), `blog 0004`(태그 FK의 related_name). `makemigrations`가 만든 그대로이고, 이후 `makemigrations --check`가 「No changes」다. 옛 마이그레이션 18개 파일은 `wagtail.core.*` 경로만 새 경로로 바꿨다.
8. **StreamField는 손대지 않았다** — `use_json_field`를 넣지 않았다(6.0부터 기본). sqlite에서는 마이그레이션이 DB 값을 그대로 둔다 — 복사본·실제 DB 모두 본문이 같은 글로 열렸다(아래 report 참고).
9. **실제 DB의 권한 4개를 삭제했다** — Wagtail이 `PageRevision`을 `Revision`으로 이름 바꾸는 동안 옛 이름 권한(`add/change/delete/view_pagerevision`, id 145~148)과 새 이름 권한이 같은 콘텐츠 타입에 겹쳐 `migrate`가 마지막에 「permission rename conflict」로 멈춘다. 옛 권한은 어느 그룹 · 유저에도 연결되지 않았고(0건) 같은 이름의 새 권한이 이미 있어, 옛 것을 지우고 `migrate`를 한 번 더 돌렸다. 복사본에서 먼저 같은 순서로 확인했다.
10. **남겨 둔 것(이번 완료 조건 밖)** — jQuery 1.12 · bootstrap 3 · IE8 shim(☰ 접기가 기댄다, 고치면 깨질 위험), `requirements/production.txt`(운영 배포용 2019~2022 판), `Dockerfile` · `runtime.txt`(Python 3.9 · 3.10.2 표기) · `.travis.yml` 같은 배포 파일. 목표 판 표기가 필요하면 따로 올린다.

## 결정 — 검색 「bread」 결과 (2026-12-14, 사용자 지시로 기대값을 고쳤다)
- 원본(2022)의 검색은 색인 항목을 content type 없이 object_id만으로 맞춰, 빵 페이지 Bagel(id 39)이 이미지 「Rye Bread」(id 39) 때문에 「bread」 검색에 걸렸다(원본 DB `wagtailsearch_indexentry`: content_type 2=이미지, object_id 39). **원본의 버그**다.
- 새 판은 이 버그가 없어 Bagel이 빠지고, `/api/v2/pages/?search=bread`의 관련도 순서도 달라진다.
- 선택: **새 판 동작을 받아들이고 기대값을 고친다**(원본 버그를 되살릴 이유가 없다). 고친 것은 `tests/expected/k7_search.json`(Bagel 줄 2개 삭제)과 `k10_api.json`의 `pages_search` 키 하나뿐이다 — 기준점 `baseline-tests`와 `git diff`로 확인할 수 있다. 나머지 기대값 10개는 그대로다.
