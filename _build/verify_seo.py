# -*- coding: utf-8 -*-
"""SEO P0·P1 검수(정적) — 빌드 결과 저장소를 그대로 본다.

검사 항목:
- 홈 H1 정확히 1개, 모든 페이지 이미지 alt 누락/빈 값 0
- 내부 링크(.html 종료) 0, canonical·og:url 이 Clean URL 이고 서로 같음
- 홈 og:type=website / 처방 og:type=article
- 메타 설명 70/70 160자 이하
- sitemap.xml 70 URL 전부 Clean URL(.html 0)이고 canonical 집합과 일치
- llms.txt 존재·구조·처방 69편 링크·.html 0
- robots.txt Disallow(/api/, /_build/, /.git/) + Sitemap
- .assetsignore 핵심 제외 패턴 + 사이트 파일은 제외하지 않음
- JSON-LD: Organization(sameAs 유튜브)·WebSite(publisher)·WebPage(dateModified·author·publisher·mainEntity·breadcrumb)·
  HowTo/FAQPage/BreadcrumbList, 모든 URL 에 .html 없음
"""
import os, re, sys, json, glob
import xml.etree.ElementTree as ET

BUILD = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.dirname(BUILD)
SITE = "https://stain-rx-web.1min-salim-kr.workers.dev"
YOUTUBE = "https://www.youtube.com/@1min_salim_kr"
TODAY = "2026-12-30"

problems = []


def bad(msg):
    problems.append(msg)
    print("!! " + msg)


def ld_of(src):
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)
    return [json.loads(b) for b in blocks]


def walk_strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from walk_strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk_strings(v)


def main():
    recipes = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(SITE_DIR, "recipes", "*.html")))
    pages = [os.path.join(SITE_DIR, "index.html")] + [os.path.join(SITE_DIR, "recipes", s + ".html") for s in recipes]
    print(f"pages: {len(pages)} (home 1 + recipes {len(recipes)})")
    if len(recipes) != 69:
        bad(f"처방 페이지 수 {len(recipes)} (69 기대)")

    home = open(os.path.join(SITE_DIR, "index.html"), encoding="utf-8").read()

    # ── 홈 H1 ──
    h1s = re.findall(r"<h1\b[^>]*>(.*?)</h1>", home, re.S)
    if len(h1s) != 1:
        bad(f"홈 H1 개수 {len(h1s)}")
    else:
        txt = re.sub(r"<[^>]+>", "", h1s[0]).strip()
        print("home H1:", re.sub(r"\s+", " ", txt))
        if not txt:
            bad("홈 H1 텍스트 비어 있음")

    # ── 이미지 alt ──
    total_img = empty_alt = missing_alt = 0
    for f in pages:
        src = open(f, encoding="utf-8").read()
        for tag in re.findall(r"<img\b[^>]*>", src):
            total_img += 1
            m = re.search(r'\balt="([^"]*)"', tag)
            if not m:
                missing_alt += 1
                bad(f"alt 누락: {os.path.relpath(f, SITE_DIR)} {tag[:80]}")
            elif not m.group(1).strip():
                empty_alt += 1
                bad(f"alt 빈 값: {os.path.relpath(f, SITE_DIR)} {tag[:80]}")
    print(f"img: {total_img} · missing alt {missing_alt} · empty alt {empty_alt}")

    # ── 내부 링크 .html 0 ──
    html_links = 0
    link_total = 0
    for f in pages:
        src = open(f, encoding="utf-8").read()
        rel = os.path.relpath(f, SITE_DIR)
        for l in re.findall(r'(?:href|src)="([^"]+)"', src):
            if l.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
                continue
            link_total += 1
            if l.split("#")[0].split("?")[0].endswith(".html"):
                html_links += 1
                bad(f".html 내부 링크: {rel} → {l}")
    print(f"internal links: {link_total} · .html {html_links}")

    # ── canonical / og:url / og:type / description ──
    desc_over = 0
    max_desc = 0
    for f in pages:
        src = open(f, encoding="utf-8").read()
        rel = os.path.relpath(f, SITE_DIR)
        slug = None if f.endswith("index.html") and os.path.dirname(f) == SITE_DIR else os.path.basename(f)[:-5]
        want = SITE + "/" if slug is None else f"{SITE}/recipes/{slug}"
        cm = re.search(r'<link rel="canonical" href="([^"]+)">', src)
        if not cm or cm.group(1) != want:
            bad(f"canonical 불일치 {rel}: {cm.group(1) if cm else '없음'} (기대 {want})")
        om = re.search(r'<meta property="og:url" content="([^"]+)">', src)
        if not om or om.group(1) != want:
            bad(f"og:url 불일치 {rel}: {om.group(1) if om else '없음'}")
        ot = re.search(r'<meta property="og:type" content="([^"]+)">', src)
        want_type = "website" if slug is None else "article"
        if not ot or ot.group(1) != want_type:
            bad(f"og:type {rel}: {ot.group(1) if ot else '없음'} (기대 {want_type})")
        dm = re.search(r'<meta name="description" content="([^"]*)">', src)
        dlen = len(dm.group(1)) if dm else 0
        max_desc = max(max_desc, dlen)
        if dlen == 0 or dlen > 160:
            desc_over += 1
            bad(f"description {dlen}자: {rel}")
    print(f"meta description: 최대 {max_desc}자 · 160자 초과/누락 {desc_over}")

    # ── sitemap ──
    tree = ET.parse(os.path.join(SITE_DIR, "sitemap.xml"))
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [e.text for e in tree.getroot().findall("s:url/s:loc", ns)]
    sm_html = [l for l in locs if l.endswith(".html")]
    want_set = {SITE + "/"} | {f"{SITE}/recipes/{s}" for s in recipes}
    if len(locs) != 70:
        bad(f"sitemap URL {len(locs)}개 (70 기대)")
    if sm_html:
        bad(f"sitemap .html URL {len(sm_html)}개")
    if set(locs) != want_set:
        bad(f"sitemap 집합 불일치: 빠짐 {sorted(want_set - set(locs))[:3]} · 추가 {sorted(set(locs) - want_set)[:3]}")
    print(f"sitemap: {len(locs)} urls · .html {len(sm_html)} · canonical 집합 일치 {set(locs) == want_set}")

    # ── llms.txt ──
    llms_path = os.path.join(SITE_DIR, "llms.txt")
    if not os.path.exists(llms_path):
        bad("llms.txt 없음")
    else:
        llms = open(llms_path, encoding="utf-8").read()
        if not llms.startswith("# "):
            bad("llms.txt 가 # 제목으로 시작하지 않음")
        for sec in ["## 카테고리", "## 전체 처방 목록", "## 안전·면책", "## 출처 및 운영"]:
            if sec not in llms:
                bad(f"llms.txt 섹션 없음: {sec}")
        links = re.findall(r"\]\((https://[^)]+)\)", llms)
        rec_links = sorted(set(l for l in links if "/recipes/" in l))
        if len(rec_links) != 69:
            bad(f"llms.txt 처방 링크 {len(rec_links)}개 (69 기대)")
        if set(rec_links) != {f"{SITE}/recipes/{s}" for s in recipes}:
            bad("llms.txt 처방 링크 집합이 처방 목록과 다름")
        if ".html" in llms:
            bad("llms.txt 에 .html URL 있음")
        if YOUTUBE not in llms:
            bad("llms.txt 에 유튜브 채널 링크 없음")
        print(f"llms.txt: {len(llms)}자 · 처방 링크 {len(rec_links)} · .html {'있음' if '.html' in llms else '0'}")

    # ── robots.txt ──
    robots = open(os.path.join(SITE_DIR, "robots.txt"), encoding="utf-8").read()
    for needle in ["Allow: /", "Disallow: /api/", "Disallow: /_build/", "Disallow: /.git/", f"Sitemap: {SITE}/sitemap.xml"]:
        if needle not in robots:
            bad(f"robots.txt 에 '{needle}' 없음")

    # ── .assetsignore ──
    ai = os.path.join(SITE_DIR, ".assetsignore")
    if not os.path.exists(ai):
        bad(".assetsignore 없음")
    else:
        pats = [l.strip() for l in open(ai, encoding="utf-8") if l.strip() and not l.strip().startswith("#")]
        for need in [".git/", "_build/", "worker.js", "wrangler.jsonc", "*.py", "*.md"]:
            if need not in pats:
                bad(f".assetsignore 에 '{need}' 없음")
        for keep in ["_redirects", "robots.txt", "sitemap.xml", "llms.txt", "index.html", "recipes/", "assets/"]:
            if keep in pats or keep.rstrip("/") in pats:
                bad(f".assetsignore 가 사이트 파일 '{keep}' 를 제외함")
        print(f".assetsignore: 패턴 {len(pats)}개")

    # ── 홈 JSON-LD ──
    hlds = ld_of(home)
    nodes = {}
    for ld in hlds:
        for n in ld.get("@graph", []):
            nodes[n.get("@type")] = n
    for t in ["Organization", "WebSite", "CollectionPage"]:
        if t not in nodes:
            bad(f"홈 JSON-LD {t} 없음")
    if "Organization" in nodes:
        org = nodes["Organization"]
        if org.get("name") != "1분 살림치트키":
            bad(f"Organization.name {org.get('name')}")
        if YOUTUBE not in (org.get("sameAs") or []):
            bad("Organization.sameAs 에 유튜브 채널 없음")
        if not str((org.get("logo") or {}).get("url", "")).startswith(SITE):
            bad("Organization.logo.url 없음")
    if "WebSite" in nodes and nodes["WebSite"].get("publisher", {}).get("@id") != SITE + "/#organization":
        bad("WebSite.publisher 연결 없음")
    if "CollectionPage" in nodes:
        cp = nodes["CollectionPage"]
        if cp.get("dateModified") != TODAY:
            bad(f"CollectionPage.dateModified {cp.get('dateModified')}")
        me = cp.get("mainEntity", {})
        if me.get("numberOfItems") != 69:
            bad(f"ItemList.numberOfItems {me.get('numberOfItems')}")
    for ld in hlds:
        for s in walk_strings(ld):
            if ".html" in s:
                bad(f"홈 JSON-LD 에 .html URL: {s}")

    # ── 처방 JSON-LD ──
    r_bad = 0
    date_pub_seen = set()
    for slug in recipes:
        src = open(os.path.join(SITE_DIR, "recipes", slug + ".html"), encoding="utf-8").read()
        lds = ld_of(src)
        if not lds:
            bad(f"{slug}: JSON-LD 없음"); r_bad += 1; continue
        g = {}
        for ld in lds:
            for n in ld.get("@graph", []):
                g[n.get("@type")] = n
        for t in ["WebPage", "HowTo", "FAQPage", "BreadcrumbList"]:
            if t not in g:
                bad(f"{slug}: {t} 없음"); r_bad += 1
        wp = g.get("WebPage", {})
        canon = f"{SITE}/recipes/{slug}"
        if wp.get("@id") != canon + "#webpage" or wp.get("url") != canon:
            bad(f"{slug}: WebPage @id/url"); r_bad += 1
        if wp.get("dateModified") != TODAY:
            bad(f"{slug}: WebPage.dateModified {wp.get('dateModified')}"); r_bad += 1
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(wp.get("datePublished", ""))):
            bad(f"{slug}: WebPage.datePublished 없음"); r_bad += 1
        date_pub_seen.add(wp.get("datePublished"))
        if wp.get("author", {}).get("@id") != SITE + "/#organization" or wp.get("publisher", {}).get("@id") != SITE + "/#organization":
            bad(f"{slug}: WebPage author/publisher 연결"); r_bad += 1
        if wp.get("isPartOf", {}).get("@id") != SITE + "/#website":
            bad(f"{slug}: WebPage.isPartOf"); r_bad += 1
        mids = [x.get("@id") for x in wp.get("mainEntity", [])]
        if canon + "#howto" not in mids or canon + "#faq" not in mids:
            bad(f"{slug}: WebPage.mainEntity {mids}"); r_bad += 1
        if wp.get("breadcrumb", {}).get("@id") != canon + "#breadcrumb":
            bad(f"{slug}: WebPage.breadcrumb"); r_bad += 1
        hw = g.get("HowTo", {})
        if hw.get("@id") != canon + "#howto" or hw.get("dateModified") != TODAY:
            bad(f"{slug}: HowTo @id/dateModified"); r_bad += 1
        bl = g.get("BreadcrumbList", {})
        items = [x.get("item") for x in bl.get("itemListElement", [])]
        if items != [SITE + "/", canon]:
            bad(f"{slug}: Breadcrumb item {items}"); r_bad += 1
        for ld in lds:
            for s in walk_strings(ld):
                if ".html" in s:
                    bad(f"{slug}: JSON-LD 에 .html URL: {s}"); r_bad += 1
    print(f"recipe JSON-LD: {len(recipes)}편 · 문제 {r_bad} · datePublished 범위 {min(date_pub_seen) if date_pub_seen else '-'}~{max(date_pub_seen) if date_pub_seen else '-'}")

    # ── 홈 카드 alt 72개(카드 69 + TOP3 3) 확인 ──
    home_alts = re.findall(r'<img\b[^>]*\balt="([^"]*)"[^>]*>', home)
    filled = [a for a in home_alts if a.strip()]
    print(f"home imgs: {len(home_alts)} · filled alt {len(filled)}")
    if len(home_alts) != 72 or len(filled) != 72:
        bad(f"홈 이미지 alt 채움 {len(filled)}/{len(home_alts)} (72 기대)")

    print("\nproblems:", len(problems))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
