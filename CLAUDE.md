# bakerydemo 현대화 — Claude 규칙

## 목표
- 2022년 판(Wagtail 2.16 · Django 4.0 · Python 3.10)을 **Wagtail 8.1 · Django 6 · Python 3.12**로 한 번에 올린다.
- 유저가 쓰는 기능은 그대로다. 지킬 것은 `notes/request.md` · `notes/keep.md`. 관리 화면(/admin/)은 범위 밖이다.
- 완료 기준은 `harness/CONTRACT.md` 한 장이다.

## 실행 명령 (Windows PowerShell, 가상환경은 활성화하지 않고 경로로 부른다)
| 하는 일 | 명령 |
|---|---|
| 원본(2022) 앱 Python | `.\.venv\Scripts\python.exe` — 원본 기록용, **고치지 않는다** |
| 목표(새) 앱 Python | `.\.venv312\Scripts\python.exe` |
| 서버 | `.\.venv312\Scripts\python.exe manage.py runserver 8040` (원본은 `.venv`) |
| 테스트 | `.\.venv312\Scripts\python.exe manage.py test` |
| 점검 | `manage.py check` · `manage.py makemigrations --check --dry-run` |

## 폴더
| 폴더 | 규칙 |
|---|---|
| `notes/` | 묻지 않고 쓴다(기록·메모) |
| `tests/expected/` | **고치지 않는다**. 원본이 실제로 낸 출력의 기록이다 |
| `tests/` 의 .py | 기능 테스트다. 올리는 동안 고치지 않는다(만들 때만) |
| `requirements/` · `.claude/` | 묻고 고친다 |
| `bakerydemo/` (앱 코드) | 올리기에 필요한 만큼만 고친다 |
| `.venv` · `bakerydemodb` | 원본 가상환경과 실제 DB는 바꾸지 않는다(DB는 마지막 단계에서 백업 뒤에만) |

## 공통 규칙
- 목표 판으로 **한 번에** 올린다. 막히면 기준점(태그)으로 돌아가 판을 나눠 올린다.
- 테스트가 실패하면 **테스트와 기대값은 두고** 멈춰서 원인부터 보고한다.
- 커밋 · 태그 · push는 사람이 한다(권한 파일이 막는다). 셋업 파일(`.venv*`, DB, `collect_static`)은 커밋하지 않는다.
- 판단은 `notes/decisions.md`에 까닭과 함께 한 줄씩 적는다.

## 보고 형식
결론 한 줄 → 근거가 있는 표(명령 출력 · 파일:줄) → 내가 판단할 것. 확인하지 못한 것은 「추측」이라고 적는다.
