"""Offline static validation and optional status-only external link checks."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parent.parent

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = []
        self.links = []
        self.external = []
        self.errors = []
        self.lang = None
        self.direction = None
        self.headings = 0
        self.csp = False
        self.feed(path.read_text(encoding='utf-8'))
    def handle_starttag(self, tag, pairs):
        a = dict(pairs)
        if a.get('id'): self.ids.append(a['id'])
        if tag == 'html':
            self.lang, self.direction = a.get('lang'), a.get('dir')
        if tag == 'h1': self.headings += 1
        if tag == 'meta' and a.get('http-equiv','').lower() == 'content-security-policy':
            self.csp = "script-src 'self'" in a.get('content','')
        if tag == 'img' and 'alt' not in a: self.errors.append('img missing alt')
        if tag == 'a' and a.get('target') == '_blank' and 'noopener' not in a.get('rel',''):
            self.errors.append('unsafe target=_blank')
        if tag == 'script' and not a.get('src') and a.get('type') != 'application/ld+json':
            self.errors.append('inline executable script')
        if any(k.startswith('on') for k in a): self.errors.append('inline event handler')
        for key in ('href', 'src', 'poster'):
            if not a.get(key): continue
            value = a[key]
            if value.lower().startswith('javascript:'): self.errors.append('javascript URL')
            u = urlsplit(value)
            if u.scheme in ('https','http'):
                # Canonical and language alternates are metadata; still include external status only for hyperlinks.
                if tag == 'a': self.external.append(value)
            elif not u.scheme and not u.netloc: self.links.append(value)

pages = {f.resolve(): Page(f) for f in ROOT.glob('*.html')}
errors = []
for f,p in pages.items():
    errors.extend(f'{f.name}: {err}' for err in p.errors)
    if p.headings != 1: errors.append(f'{f.name}: {p.headings} h1 tags')
    if not p.csp: errors.append(f'{f.name}: missing restrictive CSP')
    if p.lang == 'ar' and p.direction != 'rtl': errors.append(f'{f.name}: missing RTL')
    if not p.lang: errors.append(f'{f.name}: no page language')
    for i,c in Counter(p.ids).items():
        if c>1: errors.append(f'{f.name}: duplicate id {i}')
    for value in p.links:
        u = urlsplit(value)
        if not u.path: target = f
        else: target = (f.parent / unquote(u.path)).resolve()
        if target.is_dir(): target = target/'index.html'
        if not target.exists(): errors.append(f'{f.name}: missing {value}')
        elif u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids:
            errors.append(f'{f.name}: missing fragment {value}')
assert len(pages) >= 15, 'Missing product or locale pages'
for cv in ('Nour_Gad_CV.pdf','Nour_Gad_CV_Telecom.pdf','Nour_Gad_CV_Cloud_Software.pdf'):
    if not (ROOT/cv).read_bytes().startswith(b'%PDF'): errors.append(f'Invalid {cv}')
for app in ('cv-match','qetaatak','pharmacy','sahtein','pdf-toolkit'):
    for suffix in ('','-ar'):
        if ROOT/f'app-{app}{suffix}.html' not in pages: errors.append(f'Missing app: {app}{suffix}')
if errors:
    print('\n'.join(errors)); sys.exit(1)
print(f'PASS: {len(pages)} HTML pages, {sum(len(p.links) for p in pages.values())} local URLs, 3 PDF files, IDs, accessibility basics, CSP and safe links')
if '--external' in sys.argv:
    urls=sorted({u for p in pages.values() for u in p.external})
    def status(url):
        try:
            req=urllib.request.Request(url,method='HEAD',headers={'User-Agent':'Portfolio-Link-Check/2.0'})
            with urllib.request.urlopen(req,timeout=10) as r:return (url,r.status)
        except Exception as err:return (url,str(err))
    # Protected links and rate limits must not be mistaken for public breakage.
    with ThreadPoolExecutor(max_workers=5) as pool:
        for url,result in pool.map(status,urls):print(f'{result}: {url}')
    print('External link check is informational (private repos, closed tests and bot-blocked links may fail).')
