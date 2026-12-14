"""기능 중심 테스트 — notes/keep.md 의 K줄 하나가 테스트 하나(또는 몇 개)다.

기대값은 원본이 낸 출력이다(tests/expected/). 지키는 것은 「지금 동작」이다.
"""
from django.core import mail

from .helpers import SiteTestCase, expect, fixed_now, visible


class FeatureTests(SiteTestCase):

    def get_visible(self, url, status=200, **kw):
        response = self.client.get(url, **kw)
        self.assertEqual(response.status_code, status, url)
        return visible(response.content.decode('utf-8'))

    # K1 메뉴 --------------------------------------------------------------
    def test_k1_menu(self):
        html = self.client.get('/').content.decode('utf-8')
        lines = visible(html)
        nav = [l for l in lines if l.endswith(tuple('→' + p for p in
               ['/breads/', '/locations/', '/blog/', '/gallery/', '/contact-us/', '/about/']))]
        self.assertIn('The Wagtail Bakery →/', lines)          # 로고 링크
        self.assertIn('Toggle navigation', lines)               # ☰ 단추 글
        self.assertIn('navbar-toggle', html)                    # ☰ 단추
        self.assertIn('data-target="#main-navigation"', html)   # 접히는 메뉴와 연결
        expect(self, 'k1_menu', {'menu_links': nav[:6]})

    # K2 블로그 순서 -------------------------------------------------------
    def test_k2_blog_order(self):
        lines = self.get_visible('/blog/')
        expect(self, 'k2_blog_index', lines)

    # K3 블로그 태그 -------------------------------------------------------
    def test_k3_blog_tags(self):
        result = {}
        for tag in ['baking', 'dessert', 'fermentation', 'fire', 'grain', 'sandwich', 'soda', 'yeast']:
            result[tag] = self.get_visible('/blog/tags/%s/' % tag)
        response = self.client.get('/blog/tags/nope/')
        result['nope'] = {'status': response.status_code, 'location': response['Location']}
        expect(self, 'k3_blog_tags', result)

    # K4 블로그 글 ---------------------------------------------------------
    def test_k4_blog_post(self):
        expect(self, 'k4_blog_post', {
            slug: self.get_visible('/blog/%s/' % slug)
            for slug in ['wild-yeast', 'bread-circuses', 'icelandic-baking',
                         'joy-baking-soda', 'sliced-bread', 'desserts-benefits']})

    # K5 빵 ----------------------------------------------------------------
    def test_k5_breads(self):
        result = {'index': self.get_visible('/breads/')}
        for slug in ['anadama-bread', 'anpan', 'appam-hoppers', 'arepa', 'bagel',
                     'baguette-french-stick-french-bread', 'bammy', 'bazin', 'bhakri',
                     'black-bread', 'bolani']:
            result[slug] = self.get_visible('/breads/%s/' % slug)
        expect(self, 'k5_breads', result)

    # K6 매장 --------------------------------------------------------------
    def test_k6_locations(self):
        slugs = ['new-york', 'reykjavik', 'london', 'wellington', 'hofn', 'akranes']
        result = {'index': self.get_visible('/locations/')}
        # 2019-01-07 은 월요일 · 2019-01-12 는 토요일(시각대 없는 서버 시각으로 정한다)
        for label, when in [('mon_10h', (2019, 1, 7, 10)), ('mon_23h', (2019, 1, 7, 23)),
                            ('sat_10h', (2019, 1, 12, 10))]:
            with fixed_now(*when):
                for slug in slugs:
                    result['%s@%s' % (slug, label)] = self.get_visible('/locations/%s/' % slug)
        expect(self, 'k6_locations', result)

    # K7 검색 --------------------------------------------------------------
    def test_k7_search(self):
        result = {}
        for q in ['bread', 'yeast', 'Iceland', 'zzzz']:
            result[q] = self.get_visible('/search/?q=%s' % q)
        result['(none)'] = self.get_visible('/search/')
        result['page=2'] = self.get_visible('/search/?q=bread&page=2')
        expect(self, 'k7_search', result)

    # K8 문의 --------------------------------------------------------------
    def test_k8_contact(self):
        result = {'form': self.get_visible('/contact-us/')}
        ok = {'subject': 'Hello', 'your_name': 'Tester', 'your_email': 'tester@example.com',
              'purpose': 'Question', 'body': 'Is the bread fresh?'}
        response = self.client.post('/contact-us/', ok)
        result['sent_status'] = response.status_code
        result['sent'] = visible(response.content.decode('utf-8'))
        result['mails'] = [{'subject': m.subject, 'to': m.to, 'from': m.from_email} for m in mail.outbox]
        bad = dict(ok, your_email='nope')
        bad.pop('body')
        response = self.client.post('/contact-us/', bad)
        result['invalid_status'] = response.status_code
        result['invalid'] = visible(response.content.decode('utf-8'))
        expect(self, 'k8_contact', result)

    # K9 홈 · 갤러리 · 소개 · K12 404 --------------------------------------
    def test_k9_pages(self):
        result = {path: self.get_visible(path) for path in ['/', '/gallery/', '/about/']}
        expect(self, 'k9_pages', result)

    def test_k12_not_found(self):
        self.assertEqual(self.client.get('/nope-page/').status_code, 404)
        self.assertEqual(self.client.get('/breads/nope/').status_code, 404)

    # K10 외부 연동 API ----------------------------------------------------
    def test_k10_api(self):
        import json
        result = {}
        pages = []
        for offset in (0, 20):
            data = json.loads(self.client.get('/api/v2/pages/?limit=20&offset=%d' % offset).content)
            result.setdefault('pages_total', data['meta']['total_count'])
            pages += data['items']
        result['pages'] = pages
        for pid in (34, 62, 64, 60):
            result['page_%d' % pid] = json.loads(self.client.get('/api/v2/pages/%d/' % pid).content)
        result['pages_type_blog'] = json.loads(
            self.client.get('/api/v2/pages/?type=blog.BlogPage&order=title').content)
        result['pages_search'] = json.loads(self.client.get('/api/v2/pages/?search=bread').content)
        images = json.loads(self.client.get('/api/v2/images/?limit=20').content)
        result['images_total'] = images['meta']['total_count']
        result['images_first'] = [{k: v for k, v in i.items() if k != 'thumbnail'} for i in images['items']]
        result['documents'] = json.loads(self.client.get('/api/v2/documents/').content)
        result['too_many'] = {'status': self.client.get('/api/v2/pages/?limit=50').status_code}
        expect(self, 'k10_api', result)

    # K11 데이터 -----------------------------------------------------------
    def test_k11_data(self):
        from wagtail import VERSION
        if VERSION >= (3, 0):
            from wagtail.models import Page
        else:
            from wagtail.core.models import Page
        from wagtail.images.models import Image
        from wagtail.contrib.forms.models import FormSubmission
        from taggit.models import Tag
        from bakerydemo.blog.models import BlogPage, BlogPageTag
        from bakerydemo.breads.models import BreadPage, Country, BreadType, BreadIngredient
        from bakerydemo.locations.models import LocationPage, LocationOperatingHours
        from bakerydemo.base.models import People, FooterText
        expect(self, 'k11_data', {
            'pages': Page.objects.count(),
            'live_pages': Page.objects.live().count(),
            'images': Image.objects.count(),
            'blog_posts': BlogPage.objects.count(),
            'blog_tag_links': BlogPageTag.objects.count(),
            'tags': sorted(Tag.objects.values_list('slug', flat=True)),
            'breads': BreadPage.objects.count(),
            'countries': Country.objects.count(),
            'bread_types': BreadType.objects.count(),
            'ingredients': BreadIngredient.objects.count(),
            'locations': LocationPage.objects.count(),
            'opening_hours': LocationOperatingHours.objects.count(),
            'people': People.objects.count(),
            'footer_texts': FooterText.objects.count(),
            'form_submissions': FormSubmission.objects.count(),
            'page_titles': sorted(Page.objects.values_list('title', flat=True)),
        })
