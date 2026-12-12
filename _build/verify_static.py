# -*- coding: utf-8 -*-
"""정적 검수(브라우저 없이) — 카드 수는 recipes/*.html 개수와 비교.

- index.html의 카드 data-* 를 읽어 실제 검색/필터 JS와 같은 규칙으로 동작 확인
- 신규 상세 페이지 DOM 골격을 기존 028화와 비교, JSON-LD 값 확인
- CSS 클래스/이미지/링크 존재 확인
"""
import os, re, json, sys
from html.parser import HTMLParser
from urllib.parse import quote_plus

SITE_DIR = "/workspace/downloads/stain_rx_web"
NEW = ["zipper-stuck", "glasses-fog", "tshirt-collar-stretch", "black-coat-lint"]

V = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
     "param", "source", "track", "wbr"}
OPT = {"p", "li", "dt", "dd", "tr", "td", "th", "option", "thead", "tbody"}
INLINE = {"em", "b", "strong", "i", "span", "small", "br"}  # 문장 강조용은 골격 비교에서 제외


class Skel(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.buf = []
        self.in_script = False
        self.in_style = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.in_script = self.in_script or tag == "script"
            self.in_style = self.in_style or tag == "style"
            return
        if tag in INLINE:
            return
        cls = a.get("class", "")
        key = tag + ("." + ".".join(sorted(cls.split())) if cls else "")
        self.out.append(key)

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False
        elif tag == "style":
            self.in_style = False

    def handle_data(self, d):
        if not (self.in_script or self.in_style):
            t = d.strip()
            if t:
                self.buf.append(t)


def skeleton(path):
    s = open(path, encoding="utf-8").read()
    p = Skel()
    p.feed(s)
    # class 순서 무관 비교
    return p.out, p.buf, s


def cards():
    s = open(os.path.join(SITE_DIR, "index.html"), encoding="utf-8").read()
    out = []
    for m in re.finditer(r'<a class="card" href="recipes/([^"]+)\.html" data-cat="([^"]+)" '
                         r'data-group="([^"]+)" data-key="([^"]+)">', s):
        out.append({"slug": m.group(1), "cat": m.group(2), "group": m.group(3),
                    "key": m.group(4).replace("&amp;", "&").replace("&quot;", '"').replace("&#x27;", "'")})
    return out


def match(c, kw, cat, grp):
    kw = re.sub(r"\s+", " ", kw.strip().lower())
    return ((cat == "전체" or c["cat"] == cat) and (grp == "전체" or c["group"] == grp)
            and (not kw or kw in c["key"].lower()))


def main():
    problems = 0
    cs = cards()
    print("카드 수:", len(cs))
    n_pages = len([f for f in os.listdir(os.path.join(SITE_DIR, "recipes")) if f.endswith(".html")])
    if len(cs) != n_pages:
        print(f"!! 카드 수({len(cs)})가 페이지 수({n_pages})와 다름"); problems += 1
    if [c["slug"] for c in cs[-4:]] != NEW:
        print("!! 확인용 4개가 마지막이 아님:", [c["slug"] for c in cs[-4:]]); problems += 1
        NEW[:] = [c["slug"] for c in cs[-4:]]

    # 필터
    for cat in ["전체", "주방", "욕실", "세탁·의류", "생활"]:
        n = sum(match(c, "", cat, "전체") for c in cs)
        print(f"필터 공간 {cat}: {n}")
    for grp in ["전체", "급할 때", "담가두기", "주말 정비"]:
        n = sum(match(c, "", "전체", grp) for c in cs)
        print(f"필터 상황 {grp}: {n}")

    # 검색
    for kw in ["어그부츠", "스웨이드", "물얼룩", "가습기", "구연산", "니트", "성에", "냉동실",
               "린스", "식용유", "김치통", "볼펜", "패딩", "물때", "없는검색어zz"]:
        hits = [c["slug"] for c in cs if match(c, kw, "전체", "전체")]
        print(f"검색 {kw}: {len(hits)} {hits}")

    # 검색 힌트 버튼이 실제로 결과를 내는지
    idx = open(os.path.join(SITE_DIR, "index.html"), encoding="utf-8").read()
    for jump in re.findall(r'data-jump="([^"]+)"', idx):
        hits = [c["slug"] for c in cs if match(c, jump, "전체", "전체")]
        print(f"힌트 {jump}: {len(hits)}")
        if not hits:
            print("!! 힌트 결과 0"); problems += 1

    # 상세 페이지 골격 비교
    base_skel, base_text, base_src = skeleton(os.path.join(SITE_DIR, "recipes", "padding-collar-cosmetics.html"))
    for slug in NEW:
        path = os.path.join(SITE_DIR, "recipes", slug + ".html")
        sk, tx, src = skeleton(path)
        if sk != base_skel:
            # 첫 다른 지점만 보고
            for i, (a, b) in enumerate(zip(sk, base_skel)):
                if a != b:
                    print(f"!! {slug} 골격 차이 @{i}: {a} != {b}"); break
            if len(sk) != len(base_skel):
                print(f"   길이 {len(sk)} vs {len(base_skel)}")
            problems += 1
        else:
            print(f"골격 일치 {slug} (태그 {len(sk)}개)")

        ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S).group(1))
        g = {x["@type"]: x for x in ld["@graph"]}
        howto = g["HowTo"]
        print(f"   JSON-LD: totalTime={howto['totalTime']} steps={len(howto['step'])} "
              f"supply={len(howto['supply'])} faq={len(g['FAQPage']['mainEntity'])} "
              f"crumb={len(g['BreadcrumbList']['itemListElement'])}")
        if len(howto["step"]) != 4 or len(g["FAQPage"]["mainEntity"]) != 3:
            print("!! step/faq 개수 이상"); problems += 1

        canon = re.search(r'<link rel="canonical" href="(.*?)">', src).group(1)
        if canon != f"https://stain-rx-web.1min-salim-kr.workers.dev/recipes/{slug}.html":
            print("!! canonical", canon); problems += 1

        for rel in re.findall(r'(?:src|href)="(\.\./[^"#]+)"', src):
            t = os.path.normpath(os.path.join(os.path.dirname(path), rel))
            if not os.path.exists(t):
                print("!! 없는 리소스", rel); problems += 1

        if "https://www.coupang.com/np/search?q=" not in src:
            print("!! 쿠팡 링크 없음"); problems += 1

    # 카드 썸네일·OG 파일
    for slug in NEW:
        for p in [f"assets/img/{slug}.jpg", f"assets/og/{slug}.jpg"]:
            if not os.path.exists(os.path.join(SITE_DIR, p)):
                print("!! 이미지 없음", p); problems += 1

    # CSS 클래스가 실제로 정의되어 있는지
    css = open(os.path.join(SITE_DIR, "assets", "style.css"), encoding="utf-8").read()
    for cls in ["tldr", "ratio", "fails", "steps", "warnbox", "kit-item", "faq", "related", "hero-img", "rum"]:
        if "." + cls not in css:
            print("  (참고) CSS에 .%s 없음" % cls)

    print("\n문제:", problems)
    return 0 if problems == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
