"""기능 중심 테스트의 도구: 유저가 보는 글 · 순서 · 링크만 뽑는다(HTML 세부는 보지 않는다).

기대값(tests/expected/*.json)은 원본(2022, .venv)이 실제로 낸 출력이다.
CAPTURE_EXPECTED=1 이면 기대값 파일을 처음 한 번 만든다(이미 있으면 거부 — 고치지 않는다).
"""
import json
import os
import re
import shutil
import tempfile
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED_DIR = Path(__file__).resolve().parent / 'expected'
FIXTURES = Path(settings.PROJECT_DIR) / 'base' / 'fixtures'


class _Visible(HTMLParser):
    """body 안의 글을 줄 단위로, 링크는 「글 →주소」로 뽑는다. script/style/그림은 뺀다."""
    SKIP = {'script', 'style', 'head', 'noscript', 'svg'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines = []
        self._skip = 0
        self._href = None
        self._buf = []

    def _flush(self):
        text = re.sub(r'\s+', ' ', ''.join(self._buf)).strip()
        self._buf = []
        if text:
            self.lines.append(text)

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self._skip += 1
            return
        if self._skip:
            return
        if tag == 'a':
            self._flush()
            self._href = dict(attrs).get('href')
        elif tag in ('p', 'div', 'li', 'h1', 'h2', 'h3', 'h4', 'h5', 'br', 'tr', 'td', 'th', 'ul', 'section', 'nav', 'footer', 'form', 'label', 'option', 'select', 'button', 'time', 'span'):
            if tag not in ('span', 'time'):
                self._flush()
        if tag == 'input':
            a = dict(attrs)
            if a.get('type') != 'hidden':
                self._flush()
                self.lines.append('<input %s %s>' % (a.get('type', 'text'), a.get('name', '')))
        if tag == 'textarea':
            self._flush()
            self.lines.append('<textarea %s>' % dict(attrs).get('name', ''))

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self._skip = max(0, self._skip - 1)
            return
        if self._skip:
            return
        if tag == 'a':
            text = re.sub(r'\s+', ' ', ''.join(self._buf)).strip()
            self._buf = []
            self.lines.append('%s →%s' % (text, self._href) if text else '→%s' % self._href)
            self._href = None
        elif tag in ('p', 'div', 'li', 'h1', 'h2', 'h3', 'h4', 'h5', 'tr', 'td', 'th', 'ul', 'section', 'nav', 'footer', 'form', 'label', 'option', 'select', 'button'):
            self._flush()

    def handle_data(self, data):
        if not self._skip:
            self._buf.append(data)


def visible(html):
    """HTML에서 유저가 보는 줄 목록."""
    body = re.search(r'<body.*', html, re.S)
    p = _Visible()
    p.feed(body.group(0) if body else html)
    p._flush()
    return p.lines


def expect(testcase, name, actual):
    """기대값과 견준다. CAPTURE_EXPECTED=1 이면 원본 출력으로 한 번만 만든다."""
    path = EXPECTED_DIR / (name + '.json')
    actual = json.loads(json.dumps(actual, ensure_ascii=False))  # 순수 JSON 꼴로
    if os.environ.get('CAPTURE_EXPECTED') == '1':
        if path.exists():
            raise RuntimeError('기대값은 고치지 않는다: %s' % path)
        path.write_text(json.dumps(actual, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        return
    if not path.exists():
        testcase.fail('기대값 파일이 없다: %s' % path)
    expected = json.loads(path.read_text(encoding='utf-8'))
    testcase.assertEqual(actual, expected, name)


def fixed_now(year, month, day, hour, minute=0):
    """LocationPage.is_open 이 쓰는 datetime.now() 를 고정한다."""
    when = datetime(year, month, day, hour, minute)

    class FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return when
    return mock.patch('bakerydemo.locations.models.datetime', FixedDatetime)


class SiteTestCase(TestCase):
    """테스트 DB에 원본 서버와 같은 예제 데이터를 넣는다(load_initial_data 와 같은 순서, 미디어는 임시 폴더)."""

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp(prefix='bakerydemo-media-')
        shutil.copytree(FIXTURES / 'media', cls._media, dirs_exist_ok=True)
        cls._override = override_settings(MEDIA_ROOT=cls._media)
        cls._override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        from wagtail import VERSION
        if VERSION >= (3, 0):
            from wagtail.models import Page, Site
        else:
            from wagtail.core.models import Page, Site
        if Site.objects.filter(hostname='localhost').exists():
            Site.objects.get(hostname='localhost').delete()
        if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
            Page.objects.get(title='Welcome to your new Wagtail site!').delete()
        call_command('loaddata', str(FIXTURES / 'bakerydemo.json'), verbosity=0)
        call_command('update_index', verbosity=0)
