# 문제 기록 — 이번에 풀 문제

원칙: 올리기를 막는 줄(P·C)과 기능을 깨뜨릴 수 있는 줄만 문제로 올린다. 마지막에 「올리지 않은 줄」과 이유를 적는다.

## 문제 1 — 패키지가 목표 판을 막는다 (P1~P4, P6)
- 무엇이 막나: Django<4.1 · wagtail<2.17 고정, Python 3.10, django-debug-toolbar<4, 내장에서 빠진 modeladmin
- 근거: gap.md P1~P4 · P6 (requirements/base.txt:1,3,5 · settings/base.py:57)
- 완료 상태: 새 가상환경 `.venv312`(Python 3.12)에 Wagtail 8.1 · Django 6 이 깔리고 `pip check`가 깨끗하다
- 확인 방법: `.\.venv312\Scripts\python.exe -m pip show wagtail django` → 8.1.x · 6.x, `python --version` → 3.12

## 문제 2 — 코드가 옛 경로와 옛 클래스를 쓴다 (C1~C8, 얽혀 있어 함께 푼다)
- 무엇이 막나: `wagtail.core`, `edit_handlers`, `*ChooserPanel`, StreamField의 JSON 설정, 마이그레이션의 옛 경로, 검색 · 디버그 툴바 설정
- 근거: gap.md C1~C8 (모델 4개 앱 · settings · urls · 마이그레이션 44줄)
- 완료 상태: `manage.py check` 통과, `makemigrations --check --dry-run`이 「No changes」, 기능 중심 테스트 모두 통과
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py check` · `makemigrations --check --dry-run` · `manage.py test`

## 문제 3 — 실제 DB를 새 판으로 올린다 (D1 · D2)
- 무엇이 깨질 수 있나: StreamField 본문 변환, Wagtail 마이그레이션, 검색 색인
- 근거: gap.md D1 · D2
- 완료 상태: 올린 뒤 페이지 31 · 이미지 37 · 블로그 6 · 빵 11 · 매장 6이 그대로이고 본문이 열린다
- 확인 방법: 올리기 전후의 개수 표, 서버를 켜 K1~K12 화면을 다시 본다. 막히면 `..\bakerydemodb.before`로 되돌린다

## 올리지 않은 줄 (이유)
- P5/T2 (wagtailfontawesome): 문제 2 안에서 필요할 때만 푼다(돌면 그대로, 안 돌면 CSS를 직접 연결) — 미리 고치지 않는다
- P7 (production.txt): 운영 배포용이고 이번 완료 조건(개발 서버 · 테스트)과 무관
- C9 (is_open의 시각대 없음): 원본의 버그가 아니라 설계 — 지킨다. 테스트에서 시각만 고정
- C10 · T3: 문제 2의 테스트가 잡는다(따로 문제로 올리지 않는다)
- T1 (jQuery 1.12 · bootstrap 3 · IE8 shim): 완료 조건에 없고 ☰를 깨뜨릴 위험이 크다 → 남겨 둔다(notes/decisions.md에 까닭 기록)
- C6 (USE_L10N): 문제 2에서 같이 지운다(작은 줄)
