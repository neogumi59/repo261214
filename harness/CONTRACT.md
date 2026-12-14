# 검증 기준 — bakerydemo 올리기

## 목표 (끝나면 참이 되는 것)
- 목표 가상환경 `.venv312`: Python 3.12.x · Wagtail 8.1.x · Django 6.x, `pip check` 깨끗
- 유저 기능이 그대로다(keep.md K1~K12)
- 외부 연동 API 응답과 DB 데이터가 그대로다(페이지 31 · 이미지 37 · 블로그 6 · 빵 11 · 매장 6)
- 기준점과 올린 결과가 커밋되어 있다

## 유지할 기능
`notes/keep.md` K1~K12 — 줄마다 `tests/test_features.py`의 테스트가 붙는다.

## 완료 기준 (내가 돌리는 명령 → 기대)
| 확인 | 명령(modernize\bakerydemo에서) | 기대 |
|---|---|---|
| 판 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `--version` | wagtail 8.1.x · Django 6.x · Python 3.12.x |
| 기능 | `.\.venv312\Scripts\python.exe manage.py test` | 모두 통과, 건너뜀 0, 테스트 수가 기준점(`baseline-tests` 태그)보다 줄지 않음 |
| 점검 | `manage.py check` · `makemigrations --check --dry-run` | 오류 0 · No changes |
| 데이터 | 올리기 전후 페이지·이미지 수 | 같다 |
| 커밋 | `git log --oneline` · `git status` · `git tag` | 기준점 태그(`harness-ready` · `baseline-tests`)와 올린 커밋이 있고 남은 변경 없음 |

## 변경 범위
- 고쳐도 된다: `bakerydemo/`(앱 코드 · 템플릿 · settings · 마이그레이션) · `requirements/` · `urls.py` · `notes/` · 새 `README` 수정
- 고치지 않는다: `tests/expected/` · `tests/` 의 테스트 파일(기준점 이후) · `.venv` · 태그 `legacy-start`
- 커밋하지 않는다: `.venv*/` · `bakerydemodb` · `bakerydemo/collect_static/` · `.claude/settings.local.json` (.gitignore가 막는다)

## 알려진 구멍 (점검 결과, 막지 못함)
- 권한 파일의 deny는 Edit/Write 도구만 막는다. PowerShell/Bash로 `tests/expected/`에 쓰는 명령(`Set-Content`, `>` 등)은 규칙으로 일일이 막지 못한다 → 올린 뒤 `git diff baseline-tests -- tests/` 가 비어 있는지로 확인한다.
- 원본 `.venv`는 Edit/Write만 막힌다. `pip install`은 ask로 묻는다 → 목표 판은 `.venv312`에만 설치한다.
- 실제 DB `bakerydemodb`는 `manage.py migrate`로 바뀐다. 이 명령은 allow에 없어 매번 묻는다 → 백업(`..\bakerydemodb.before`) 뒤에만 허용한다.
