# 전후 비교 보고 (2026-12-14) — 확인만 했고, 받아들일지는 내가 정한다

결론: **판 · 화면 · 데이터가 올라갔고 기능 테스트 12개가 모두 통과한다. 검색 「bread」의 기대값 한 곳만(원본 버그 수정) 새 판 동작으로 고쳤다(decisions.md). 기준점과 올린 결과가 커밋되어 있다.**

| 확인 | 원본(2022) | 지금 | 근거(내가 실행한 명령) |
|---|---|---|---|
| 판 | Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10 | **Python 3.12.16 · Wagtail 8.1.1 · Django 6.1.4** | `.venv312\Scripts\python.exe --version` · `pip show wagtail django` · `pip check` → 깨진 것 없음 |
| 점검 | — | 통과 | `manage.py check` → no issues · `makemigrations --check --dry-run` → No changes detected |
| 기능 테스트(원본 판) | 12개 모두 통과(기대값을 만든 뒤 재실행 OK) | — | `.venv\Scripts\python.exe manage.py test` → Ran 12, OK |
| 기능 테스트(새 판) | — | **12개 모두 통과**(건너뜀 0, 개수 그대로 12) — 검색 기대값 한 곳은 고친 뒤 | `.venv312\Scripts\python.exe manage.py test` → Ran 12, OK |
| 테스트가 버그를 잡나 | 뮤테이션 14개 중 14개 잡았다 | 새 판에서도 14개 중 14개 잡았다 | `harness\mutate.py`(원본 `.venv` · 새 `--python .venv312` 둘 다) → 14개 중 14개 잡았다 |
| 테스트 · 기대값 | — | 테스트 파일 그대로, 기대값은 k7 · k10(`pages_search`)만 변경 | `git diff baseline-tests -- tests/` |
| 화면 | 44개 주소의 글 · 링크 | **44개 중 44개 같다** | 원본 코드(`legacy-start`)+옛 가상환경+백업 DB와, 새 코드+`.venv312`+올린 DB를 같은 방법으로 열어 글을 견줌(페이지 30 · 태그 8 · 검색 `yeast` `Iceland` · API pages/images/documents). 검색 `bread`는 따로 아래 |
| 서버 | — | 새 판으로 뜬다 | `runserver 8040`(.venv312) → `/` `/blog/` `/breads/` `/locations/` `/contact-us/` `/api/v2/pages/` 200, `/nope/` 404, `/admin/login/` 200 |
| 데이터 | 페이지 31 · 이미지 37 · 블로그 6 · 빵 11 · 매장 6 · 태그 연결 12 · 문의 1 | **전부 같다** | 올리기 전 `..\bakerydemodb.before`와 올린 `bakerydemodb`를 sqlite로 센 값 |
| 커밋 | 커밋 1개(`legacy-start`) | 하네스(`harness-ready`) · 기준점(`baseline-tests`) · 올린 결과 | `git log --oneline` · `git tag` · `git status` |

## 달라진 줄 — 유저가 보는 결과가 달라진 것
| 줄 | 원본 | 새 판 | 까닭 |
|---|---|---|---|
| 검색 `bread` (K7) | Bagel · Black bread · 글 4개 | **Black bread · 글 4개**(Bagel 없음) | 원본 버그: 색인을 object_id만으로 맞춰 id가 같은 이미지 「Rye Bread」에 Bagel이 걸림(notes/decisions.md) |
| API `?search=bread` (K10) | 6건, Bagel 첫째 | 5건, 관련도 순서가 다름 | 같은 까닭 + 새 검색 엔진의 순서 |

## 내가 확인하지 못한 것 (직접 볼 방법)
- ☰ 단추를 눌러 메뉴가 펼쳐지는 JS 동작 — 브라우저가 없어 못 봤다. jQuery 1.12 · bootstrap.js 3.3.7은 그대로라 변하지 않았을 것으로 **추측**한다. 브라우저에서 http://127.0.0.1:8040/ 를 좁게 열어 ☰를 눌러 본다.
- 관리 화면(/admin/)은 범위 밖이라 열리는지만(200) 봤다.
- `-Wa`로 지원 중단 경고를 모두 훑지는 않았다.
