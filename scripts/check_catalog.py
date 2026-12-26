"""Check portfolio entry points locally, independently of Pages rollout."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
base = 'https://fernandomembrilla53-dot.github.io'
prefix = 'https://apify.com/fernando_membrilla/'
site = root / 'bm-apps'


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = []
        self.canonical = None
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonical = attrs.get('href')
        for key in ('href', 'src', 'poster'):
            if attrs.get(key):
                self.links.append(attrs[key])


def local_path(url):
    path = root / urlsplit(url).path.lstrip('/')
    return path / 'index.html' if path.is_dir() else path


assert Page(root / 'index.html').canonical == base + '/bm-apps/'
catalog = Page(site / 'index.html')
slugs = [x.removeprefix(prefix) for x in catalog.links if x.startswith(prefix)]
assert len(set(slugs)) >= 18, 'A published Actor disappeared from the catalog'
assert set(slugs) >= {'seo-competitor-monitor','merchant-feed-release-guard','ppc-spend-audit','price-stock-change-alerts','bm-utm-campaign-audit'}
locs = [x.text for x in ET.parse(site / 'sitemap.xml').getroot().findall('{*}url/{*}loc')]
assert all(n == 1 for n in Counter(locs).values())
assert {base + '/bm-apps/foto/', base + '/bm-apps/guides/business-location-qa.html'} <= set(locs)
for url in locs:
    assert urlsplit(url).netloc == urlsplit(base).netloc
    entry = local_path(url)
    page = Page(entry)
    assert page.canonical == url, (url, page.canonical)
    for ref in page.links:
        linked = urljoin(url, ref)
        if urlsplit(linked).netloc == urlsplit(base).netloc:
            assert local_path(linked).is_file(), (url, ref)
print(f'{len(set(slugs))} Actors, {len(locs)} páginas en el sitemap, enlaces locales OK')
