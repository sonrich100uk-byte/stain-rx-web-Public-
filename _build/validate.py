# -*- coding: utf-8 -*-
"""생성물 검수: 태그 균형, JSON-LD 파싱, 내부 링크, sitemap, 메타 길이."""
import os, re, json, glob, sys
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote
import xml.etree.ElementTree as ET

SITE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"}
OPTIONAL = {"p", "li", "dt", "dd", "tr", "td", "th", "option", "thead", "tbody"}


class Checker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []
        self.links = []
        self.ids = []
        self.texts = []
        self.ld = []
        self._in_script = False
        self._script_type = ""
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for k, v in attrs:
            if k in ("href", "src") and v:
                self.links.append(v)
            if k == "id" and v:
                self.ids.append(v)
        if tag in ("script", "style") and a.get("type") == "application/ld+json":
            self._in_script = True
            self._buf = []
            return
        if tag in VOID:
            return
        self.stack.append((tag, self.getpos()))

    def handle_startendtag(self, tag, attrs):
        for k, v in attrs:
            if k in ("href", "src") and v:
                self.links.append(v)

    def handle_endtag(self, tag):
        if tag == "script" and self._in_script:
            self._in_script = False
            self.ld.append("".join(self._buf))
            return
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f"stray </{tag}> at {self.getpos()}")
            return
        # 자동 닫힘 허용(p 등)
        while self.stack and self.stack[-1][0] != tag:
            open_tag, pos = self.stack[-1]
            if open_tag in OPTIONAL:
                self.stack.pop()
                continue
            self.errors.append(f"<{open_tag}> at {pos} not closed before </{tag}> at {self.getpos()}")
            self.stack.pop()
            break
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_data(self, data):
        if self._in_script:
            self._buf.append(data)
        else:
            t = data.strip()
            if t:
                self.texts.append(t)


def check_file(path):
    src = open(path, encoding="utf-8").read()
    c = Checker()
    c.feed(src)
    c.close()
    leftover = [t for t in c.stack if t[0] not in OPTIONAL]
    problems = list(c.errors)
    if leftover:
        problems.append("unclosed: " + ", ".join(f"<{t}>@{p}" for t, p in leftover))

    # JSON-LD
    ld_count = 0
    for block in c.ld:
        try:
            json.loads(block)
            ld_count += 1
        except Exception as e:
            problems.append(f"JSON-LD parse error: {e}")
    return problems, c.links, ld_count, src


def resolve_local(f, link):
    """상대/루트 경로 링크를 실제 파일로 해석한다(Clean URL: /recipes/slug → recipes/slug.html)."""
    path = unquote(urlparse(link).path)
    if path.startswith("/"):
        base = SITE_DIR
        rel = path.lstrip("/")
    else:
        base = os.path.dirname(f)
        rel = path
    target = os.path.normpath(os.path.join(base, rel))
    if path.endswith("/") or rel == "":
        cands = [os.path.join(target, "index.html")]
    else:
        cands = [target, target + ".html"]
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def main():
    files = [os.path.join(SITE_DIR, "index.html")] + sorted(glob.glob(os.path.join(SITE_DIR, "recipes", "*.html")))
    all_problems = 0
    link_problems = 0
    html_suffix_links = 0
    meta_problems = 0
    for f in files:
        problems, links, ld_count, src = check_file(f)
        rel = os.path.relpath(f, SITE_DIR)
        for p in problems:
            print(f"[HTML] {rel}: {p}")
        all_problems += len(problems)

        for l in links:
            if l.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            if urlparse(l).path.endswith(".html"):
                print(f"[LINK] {rel}: .html 내부 링크 -> {l}")
                html_suffix_links += 1
            target = resolve_local(f, l)
            if not target:
                print(f"[LINK] {rel}: {l} -> missing")
                link_problems += 1

        # 메타 길이
        t = re.search(r"<title>(.*?)</title>", src, re.S).group(1)
        d = re.search(r'<meta name="description" content="(.*?)">', src, re.S).group(1)
        if len(t) > 70:
            print(f"[META] {rel}: title {len(t)}자 ({t[:40]}…)")
        if not (50 <= len(d) <= 160):
            print(f"[META] {rel}: description {len(d)}자")
            meta_problems += 1

        if f != files[0] and ld_count < 1:
            print(f"[LD] {rel}: JSON-LD 블록 {ld_count}개")
            all_problems += 1

    # sitemap (Clean URL loc → 로컬 파일 매핑: / → index.html, /recipes/slug → recipes/slug.html)
    sm = os.path.join(SITE_DIR, "sitemap.xml")
    bad = 0
    sm_html = 0
    try:
        tree = ET.parse(sm)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [e.text for e in tree.getroot().findall("s:url/s:loc", ns)]
        for loc in locs:
            p = urlparse(loc).path
            if p.endswith(".html"):
                print("[SITEMAP] .html URL:", loc)
                sm_html += 1
                bad += 1
                continue
            if p == "/" or p == "":
                target = os.path.join(SITE_DIR, "index.html")
            else:
                target = os.path.join(SITE_DIR, p.lstrip("/") + ".html")
            if not os.path.exists(target):
                print("[SITEMAP] missing file:", loc)
                bad += 1
        print(f"\nsitemap: {len(locs)} urls, missing {bad - sm_html} | .html {sm_html}")
    except Exception as e:
        print("sitemap parse error:", e)
        bad = 1

    print(f"pages: {len(files)} | html problems: {all_problems} | broken links: {link_problems}"
          f" | .html internal links: {html_suffix_links} | meta problems: {meta_problems}")
    return 0 if (all_problems == 0 and link_problems == 0 and bad == 0
                 and html_suffix_links == 0 and meta_problems == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
