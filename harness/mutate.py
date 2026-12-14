"""일부러 깨 보기 — 버그를 한 번에 하나만 앱 코드에 넣고 테스트가 FAIL하는지 본다. 끝나면 원래대로 되돌린다.

사용: .\.venv\Scripts\python.exe harness\mutate.py   (원본 기준점에서)
      .\.venv312\Scripts\python.exe harness\mutate.py --python .venv312
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'bakerydemo'

# (K, 이름, 파일, 찾을 글, 바꿀 글)
MUTATIONS = [
    ('K1', '메뉴 단추가 메뉴를 못 찾는다', 'templates/includes/header.html', 'data-target="#main-navigation"', 'data-target="#nav"'),
    ('K1', '메뉴에서 About이 빠진다', 'base/templatetags/navigation_tags.py', "menuitems = parent.get_children().live().in_menu()\n", "menuitems = parent.get_children().live().in_menu().exclude(title='About')\n"),
    ('K2', '블로그 글이 오래된 순', 'blog/models.py', "'-date_published')", "'date_published')"),
    ('K3', '태그를 눌러도 글이 안 줄어든다', 'blog/models.py', "posts = posts.filter(tags=tag)", "posts = posts"),
    ('K4', '글의 태그 링크가 빠진다', 'templates/blog/blog_page.html', "{% if page.get_tags %}", "{% if False %}"),
    ('K5', '빵의 원산지가 안 보인다', 'templates/breads/bread_page.html', "{% if page.origin %}", "{% if False %}"),
    ('K5', '빵의 종류가 안 보인다', 'templates/breads/bread_page.html', "{% if page.bread_type %}", "{% if False %}"),
    ('K6', '영업 상태가 반대로 나온다', 'locations/models.py', "opening_time__lte=current_time", "opening_time__gte=current_time"),
    ('K7', '검색에서 빵이 빠진다', 'search/views.py', "page_ids = blog_page_ids + bread_page_ids + location_result_ids", "page_ids = blog_page_ids + location_result_ids"),
    ('K8', '감사 화면에 감사 글이 없다', 'templates/base/form_page_landing.html', "{{ page.thank_you_text|richtext }}", ""),
    ('K9', '홈의 소개 글이 사라진다', 'templates/base/home_page.html', "{{ page.hero_text }}", ""),
    ('K10', 'API에서 이미지 연동이 빠진다', 'api.py', "api_router.register_endpoint('images', ImagesAPIViewSet)", "pass"),
    ('K10', 'API 페이지 연동이 문서 연동으로 바뀐다', 'api.py', "api_router.register_endpoint('pages', PagesAPIViewSet)", "api_router.register_endpoint('pages', DocumentsAPIViewSet)"),
    ('K12', '없는 주소가 404가 아니라 200이다', 'urls.py', "urlpatterns += [\n    path('', include(wagtail_urls)),", "urlpatterns += [\n    path('nope-page/', lambda r: __import__('django.http').http.HttpResponse('ok')),\n    path('', include(wagtail_urls)),"),
]


def main():
    py = '.venv'
    if '--python' in sys.argv:
        py = sys.argv[sys.argv.index('--python') + 1]
    exe = str(ROOT / py / 'Scripts' / 'python.exe')
    only = [a for a in sys.argv[1:] if a.startswith('K')]
    caught = 0
    rows = []
    for k, name, rel, old, new in MUTATIONS:
        if only and k not in only:
            continue
        path = APP / rel
        original = path.read_bytes()
        text = original.decode('utf-8')
        if old not in text:
            rows.append((k, name, '찾을 글이 없다(뮤테이션 목록을 고쳐야 한다)'))
            continue
        try:
            path.write_bytes(text.replace(old, new, 1).encode('utf-8'))
            r = subprocess.run([exe, 'manage.py', 'test', '--failfast'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
        finally:
            path.write_bytes(original)
        failed = r.returncode != 0
        caught += failed
        last = [l for l in (r.stderr or '').splitlines() if l.startswith(('FAIL:', 'ERROR:'))][:1]
        rows.append((k, name, ('잡았다 ' + (last[0] if last else '')) if failed else '놓쳤다'))
    for k, name, res in rows:
        print('%-4s %-30s %s' % (k, name, res))
    total = len(rows)
    print('=> %d개 중 %d개 잡았다' % (total, caught))
    return 0 if caught == total else 1


if __name__ == '__main__':
    sys.exit(main())
