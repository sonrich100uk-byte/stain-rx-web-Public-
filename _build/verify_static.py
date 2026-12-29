# -*- coding: utf-8 -*-
"""정적 검수(브라우저 없이) — 저장소의 실제 빌드 결과를 본다.

- index.html의 카드 data-* 를 읽어 실제 검색/필터 JS와 같은 규칙으로 동작 확인
- 처방 페이지 39장 전부: 섹션 골격·JSON-LD·canonical·상대경로 리소스·쿠팡 링크
- 방문(/api/track visit)·클릭 추적 훅이 모든 페이지에 들어갔는지
- 카드 썸네일·OG 이미지 파일 존재
"""
import os, re, json, sys
from html.parser import HTMLParser

# 저장소에서 바로 검수한다(예전에는 downloads/ 사본을 보느라 오래된 결과가 나왔다)
SITE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://stain-rx-web.1min-salim-kr.workers.dev"
SECTIONS = ["1초 핵심 요약", "다른 곳에선 왜 실패할까?", "정확한 순서", "절대 하면 안 되는 것",
            "필요한 준비물", "자주 묻는 질문", "함께 보면 좋은 처방"]
BLOCKS = ["tldr", "ratio", "fails", "steps", "warnbox", "kit", "faq", "related", "hero-img"]


class Skel(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.headings = []
        self._open_h2 = False
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a.get("class", "")))
        if tag == "h2":
            self._open_h2 = True
            self._buf = []

    def handle_endtag(self, tag):
        if tag == "h2" and self._open_h2:
            self._open_h2 = False
            self.headings.append(re.sub(r"\s+", " ", "".join(self._buf)).strip())

    def handle_data(self, d):
        if self._open_h2:
            self._buf.append(d)


def skeleton(src):
    p = Skel()
    p.feed(src)
    return p


def cards():
    s = open(os.path.join(SITE_DIR, "index.html"), encoding="utf-8").read()
    out = []
    for m in re.finditer(r'<a class="row card" href="recipes/([^"]+)" data-cat="([^"]+)" '
                         r'data-group="([^"]+)" data-key="([^"]+)"', s):
        out.append({"slug": m.group(1), "cat": m.group(2), "group": m.group(3),
                    "key": m.group(4).replace("&amp;", "&").replace("&quot;", '"').replace("&#x27;", "'")})
    return out


def match(c, kw, cat, grp):
    kw = re.sub(r"\s+", " ", kw.strip().lower())
    return ((cat == "전체" or c["cat"] == cat) and (grp == "전체" or c["group"] == grp)
            and (not kw or kw in c["key"].lower()))


def main():
    problems = 0

    def bad(msg):
        nonlocal problems
        print("!! " + msg)
        problems += 1

    # ── index: 카드 수 = 페이지 수 ──
    cs = cards()
    print("카드 수:", len(cs))
    pages = sorted(f[:-5] for f in os.listdir(os.path.join(SITE_DIR, "recipes")) if f.endswith(".html"))
    if len(cs) != len(pages):
        bad(f"카드 수({len(cs)})가 페이지 수({len(pages)})와 다름")
    if sorted(c["slug"] for c in cs) != pages:
        missing = set(pages) - set(c["slug"] for c in cs)
        bad(f"카드와 파일 목록 불일치: 빠진 카드 {sorted(missing)}")

    # ── 필터·검색 규칙 ──
    for cat in ["전체", "주방", "욕실", "세탁·의류", "생활"]:
        print(f"필터 공간 {cat}: {sum(match(c, '', cat, '전체') for c in cs)}")
    for grp in ["전체", "급할 때", "담가두기", "주말 정비"]:
        n = sum(match(c, "", "전체", grp) for c in cs)
        print(f"필터 상황 {grp}: {n}")
        if n == 0:
            bad(f"필터 상황 {grp} 결과 0")
    for kw in ["어그부츠", "스웨이드", "물얼룩", "가습기", "구연산", "니트", "성에", "냉동실",
               "린스", "식용유", "김치통", "볼펜", "패딩", "물때", "없는검색어zz"]:
        hits = [c["slug"] for c in cs if match(c, kw, "전체", "전체")]
        print(f"검색 {kw}: {len(hits)} {hits}")
        if kw != "없는검색어zz" and not hits:
            bad(f"검색 {kw} 결과 0")

    idx = open(os.path.join(SITE_DIR, "index.html"), encoding="utf-8").read()
    for jump in re.findall(r'data-jump="([^"]+)"', idx):
        hits = [c["slug"] for c in cs if match(c, jump, "전체", "전체")]
        print(f"힌트 {jump}: {len(hits)}")
        if not hits:
            bad(f"힌트 {jump} 결과 0")

    # index 에도 방문 기록 훅
    if 'window.SALIM_TRACK_ENDPOINT = "/api/track"' not in idx:
        bad("index.html 에 방문 추적 훅 없음")
    if not re.search(r'type:\s*"visit"', idx):
        bad("index.html 에 visit 페이로드 없음")

    # ── 처방 페이지 39장 전부 ──
    bad_pages = 0
    for slug in pages:
        path = os.path.join(SITE_DIR, "recipes", slug + ".html")
        src = open(path, encoding="utf-8").read()
        sk = skeleton(src)

        # 섹션 7개가 순서대로
        nums = [h for h in sk.headings if re.match(r"^\d", h)]
        if len(nums) != 7:
            bad(f"{slug}: h2 섹션 {len(nums)}개"); bad_pages += 1
        for i, want in enumerate(SECTIONS):
            if i >= len(nums) or want not in nums[i]:
                bad(f"{slug}: 섹션 {i+1} 제목이 '{want}' 아님 ({nums[i] if i < len(nums) else '없음'})")
                bad_pages += 1
                break

        # 본문 블록
        classes = set(c for _, c in sk.tags)
        flat = " ".join(classes)
        for b in BLOCKS:
            if b not in flat.split():
                bad(f"{slug}: .{b} 블록 없음"); bad_pages += 1

        # JSON-LD
        try:
            ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S).group(1))
            g = {x["@type"]: x for x in ld["@graph"]}
            howto = g["HowTo"]
            if len(howto["step"]) < 1 or len(g["FAQPage"]["mainEntity"]) < 1:
                bad(f"{slug}: HowTo step/FAQ 비어 있음")
            if len(g["BreadcrumbList"]["itemListElement"]) != 2:
                bad(f"{slug}: BreadcrumbList 항목 수 이상")
        except Exception as e:
            bad(f"{slug}: JSON-LD 파싱 실패 {e}")

        # canonical (Clean URL — .html 없음)
        canon = re.search(r'<link rel="canonical" href="(.*?)">', src).group(1)
        if canon != f"{SITE}/recipes/{slug}":
            bad(f"{slug}: canonical {canon}")

        # 상대경로 리소스
        for rel in re.findall(r'(?:src|href)="(\.\./[^"#]+)"', src):
            t = os.path.normpath(os.path.join(os.path.dirname(path), rel))
            if not os.path.exists(t):
                bad(f"{slug}: 없는 리소스 {rel}")

        # 준비물 링크(단축 링크 또는 검색 URL)
        buys = re.findall(r'<a class="buy" href="([^"]+)"[^>]*data-track-item=', src)
        if not buys:
            bad(f"{slug}: 준비물 구매 링크 없음")
        for h in buys:
            if "link.coupang.com" not in h and "coupang.com/np/search" not in h:
                bad(f"{slug}: 쿠팡이 아닌 구매 링크 {h[:40]}")
        if "data-track-recipe=\"" + slug + "\"" not in src:
            bad(f"{slug}: data-track-recipe 불일치")

        # 추적 훅
        if 'window.SALIM_TRACK_ENDPOINT = "/api/track"' not in src:
            bad(f"{slug}: 엔드포인트 활성 코드 없음")
        if not re.search(r'type:\s*"visit"', src):
            bad(f"{slug}: visit 페이로드 없음")
        if "type: 'click', recipe: recipe" not in src:
            bad(f"{slug}: click 페이로드 없음")
        if "salimTrackCoupangClick" not in src:
            bad(f"{slug}: 클릭 훅 없음")

        # 이미지
        for p in [f"assets/img/{slug}.jpg", f"assets/og/{slug}.jpg"]:
            if not os.path.exists(os.path.join(SITE_DIR, p)):
                bad(f"{slug}: 이미지 없음 {p}")

    print(f"상세 페이지 검수: {len(pages)}장 (문제 있는 페이지 {bad_pages})")

    # ── CSS 클래스 ──
    css = open(os.path.join(SITE_DIR, "assets", "style.css"), encoding="utf-8").read()
    for cls in ["sum", "ratio", "fails", "steps", "warnbox", "kit-item", "faq", "related", "dhero", "buybar"]:
        if "." + cls not in css:
            bad(f"CSS에 .{cls} 없음")

    print("\n문제:", problems)
    return 0 if problems == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
