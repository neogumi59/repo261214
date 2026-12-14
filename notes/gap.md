# 차이 분석 — 2022 판(Wagtail 2.16 · Django 4.0 · Python 3.10) → 목표(Wagtail 8.1 · Django 6 · Python 3.12)

근거 종류: 파일:줄은 이 저장소에서 읽은 것. 「pip」는 `pip install --dry-run`이 돌려준 의존성 표(2026-12-14, 실제 설치 아님). 「추측」은 공식 문서를 이 자리에서 직접 확인하지 못한 것 — 올리면서 확인한다.

## 패키지 (올리기를 막는다)
| # | 줄 | 근거 | 영향 |
|---|---|---|---|
| P1 | requirements/base.txt:1 `Django>=4.0,<4.1` — Wagtail 8.1.1은 `Django>=5.2` 요구(pip) | requirements/base.txt:1 · pip | 막는다: 4.0 고정을 풀어야 Django 6.1.4가 깔린다 |
| P2 | requirements/base.txt:3 `wagtail>=2.16,<2.17` — Wagtail 8.1.1은 Python>=3.11(pip) | requirements/base.txt:3 · pip | 막는다: Python 3.10으로는 8.1을 못 깐다 → 3.12 가상환경이 필요 |
| P3 | requirements/base.txt:5 `django-debug-toolbar>=3.2,<4` — 9.0.0이 `django>=5.2` 요구(pip) | requirements/base.txt:5 · pip | 막는다: <4 상한을 풀어야 한다 |
| P4 | `wagtail.contrib.modeladmin`을 settings와 wagtail_hooks.py가 쓴다. 8.1에는 이 앱이 없고 별도 패키지 `wagtail-modeladmin 2.5.0`(Wagtail>=7.0)이 있다 | settings/base.py:57 · base/wagtail_hooks.py:1-2 · pip(패키지 존재) / 내장에서 빠진 것은 추측 | 막는다: 패키지를 requirements에 더하고 INSTALLED_APPS · import 경로를 바꾼다. 안 하면 시작이 안 된다 |
| P5 | `wagtailfontawesome 1.2.1`은 `wagtail>=1.4.0`만 요구(pip)하지만 2016년 판이다. 템플릿이 `{% fontawesome_css %}`로만 쓴다 | settings/base.py:65 · templates/includes/head.html:30-31 | 추측: 8.1에서 돌지 않을 수 있다. 돌지 않으면 FontAwesome CSS를 직접 넣는 쪽으로 바꾼다(footer · breadcrumbs 아이콘 `fa fa-*`가 달려 있다) |
| P6 | Wagtail 2.16이 Pillow를 10 아래로 묶고, Pillow 9.5에는 3.12용 설치 파일이 없다(교안 1부). 8.1은 `Pillow>=9.1.0`, 해결된 판 13.0.0(pip) | lock-2022.txt · pip | 풀리는 쪽: 새 가상환경에서 함께 올라간다 |
| P7 | `dj-database-url` · `uwsgi` · `psycopg2` · `whitenoise` · `boto3` 등이 production.txt에 2019~2022 판으로 고정 | requirements/production.txt:3-13 | 이번 범위 밖(운영 배포용). 개발 서버로 돌리는 이번 목표와 무관 — 올리지 않은 줄 |

## 코드 (올리기를 막는다)
| # | 줄 | 근거 | 영향 |
|---|---|---|---|
| C1 | `wagtail.core` import. 3.0에서 `wagtail`로 옮겨지고 5.0에서 옛 경로가 사라졌다 | base/models.py:16-17 · blog/models.py:14-15 · breads/models.py:10-11 · locations/models.py:9,11 · search/views.py:5 · base/blocks.py:3 · templatetags/navigation_tags.py:3 · load_initial_data.py:8 · urls.py:9 · settings/base.py:60 `'wagtail.core'` (추측: 제거 시점은 문서 미확인) | 막는다: `wagtail.models` · `wagtail.fields` · `wagtail.blocks` · `wagtail.urls` · 앱 이름 `wagtail`로 바꾼다 |
| C2 | `wagtail.admin.edit_handlers` · `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel`. 4.0에서 `wagtail.admin.panels`로 옮겨졌고 앞의 셋은 `FieldPanel`로 합쳐졌다 | base/models.py:8-19,60,130,253,261,265,321,356-357 · blog/models.py:13-18,38,82-83,156 · breads/models.py:7-14,127-128,174 · locations/models.py:10-13,123,169-170 (추측) | 막는다: 모델이 import 단계에서 실패한다 |
| C3 | `StreamField(...)` 7곳이 `use_json_field` 없이 쓴다. 3.0~5.x에서 지정해야 했고 6.0부터 JSON이 기본이다. 지금 DB 열은 텍스트(JSON 문자열)다 | base/models.py:124,174,306,350 · blog/models.py:70 · breads/models.py:101 · locations/models.py:142 (추측) | 깨질 수 있다: 본문(body)이 열리지 않거나 마이그레이션이 DB 변환에서 실패(K2 K4 K5 K6 K9) |
| C4 | 마이그레이션 18개 파일에서 옛 경로 44곳을 쓴다(`wagtail.core.fields` · `wagtail.core.blocks` 등) | `grep -rn "wagtail.core" bakerydemo/*/migrations` → 44줄 | 막는다: 옛 경로 때문에 마이그레이션이 import 실패. 경로를 바꿔야 한다 |
| C5 | `django-debug-toolbar`를 urls.py에서 항상 import하고 `__debug__/`를 연다 | urls.py:5,24 · settings/base.py:66,78 | 판이 바뀌면 설정 방식이 달라질 수 있다(추측). 9.0.0에서 돌지 확인 |
| C6 | `USE_L10N = True` — Django 5.0에서 설정이 사라졌다(무시됨) | settings/base.py:152 | 깨지지 않지만 지원 중단 경고 대상이다(추측). 지운다 |
| C7 | `Query.add_hit()`로 검색어를 기록한다. 8.1은 의존성에 `modelsearch`가 들어와 검색 부분이 바뀐 것으로 보인다 | search/views.py:6,38-41 · pip(`modelsearch 1.3.2`) | 깨질 수 있다(추측): 검색 K7 |
| C8 | `WAGTAILSEARCH_BACKENDS` 가 `wagtail.search.backends.database`, `index.SearchField` import | settings/base.py:179-184 · base/models.py · blog/breads/locations models의 `from wagtail.search import index` | 깨질 수 있다(추측): `modelsearch`로 옮겨졌다면 경로를 바꿔야 한다 |
| C9 | `LocationPage.is_open`은 `datetime.now()`(시각대 없음)로 영업 중을 정한다 | locations/models.py:185-196 | 올리기와 무관하지만 K6 테스트는 시각을 고정해야 한다 |
| C10 | `wagtail.contrib.search_promotions` · `simple_translation` · `redirects` · `routable_page` · `forms` · `sitemaps` 를 쓴다 | settings/base.py:44-59 · urls.py:8 · blog/models.py(RoutablePageMixin) · base/models.py(AbstractEmailForm) | 추측: 앱 이름이 유지되는지 올리면서 확인 |

## 템플릿 · 프런트
| # | 줄 | 근거 | 영향 |
|---|---|---|---|
| T1 | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond(IE8용) | templates/base.html:42-43 · includes/head.html:46-47 · static/js/ | 올리기를 막지 않는다. 다만 ☰ 접기(data-toggle="collapse")가 jQuery에 기댄다(K1). 유지한다(바꾸면 ☰가 깨질 수 있고 이번 완료 조건이 아니다) |
| T2 | `{% load wagtailfontawesome %}` · `{% fontawesome_css %}` | templates/includes/head.html:30-31 | P5와 같다 |
| T3 | `wagtailuserbar` · `wagtailcore_tags` · `wagtailimages_tags` 의 `{% image %}` `{% pageurl %}` `{% richtext %}` | templates 전반 | 깨질 수 있다(추측): 렌더링 차이는 테스트가 잡는다 |

## 데이터
| # | 줄 | 근거 | 영향 |
|---|---|---|---|
| D1 | 실제 DB `bakerydemodb`(sqlite)가 2.16 스키마다. 페이지 31 · 이미지 37 | 원본 서버 · DB 조회 | 올리면 StreamField(C3) · Wagtail 마이그레이션이 한 번에 돈다. 백업 필수(`..\bakerydemodb.before`) |
| D2 | 검색 색인이 DB 검색 백엔드 표에 들어 있다 | settings/base.py:179-184 | 마이그레이션 뒤 `update_index`로 다시 만든다(추측) |
| D3 | 테스트가 0개다 | `find . -name 'test*.py'`(.venv 제외) → 0개 | 올리다 깨져도 모른다 → 4부에서 기능 중심 테스트를 먼저 만든다 |
