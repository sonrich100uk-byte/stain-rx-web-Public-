# -*- coding: utf-8 -*-
"""최종 점검: canonical·og:image 파일 존재, JSON-LD @type, 메타 길이, 외부 리소스 여부."""
import os, re, json, glob
import xml.etree.ElementTree as ET

SITE_DIR = "/workspace/downloads/stain_rx_web"
SITE = "https://stain-rx-web.1min-salim-kr.workers.dev"
pages = [os.path.join(SITE_DIR, "index.html")] + sorted(glob.glob(SITE_DIR + "/recipes/*.html"))

issues = 0
titles = []
for p in pages:
    rel = os.path.relpath(p, SITE_DIR)
    s = open(p, encoding="utf-8").read()
    t = re.search(r"<title>(.*?)</title>", s, re.S).group(1)
    d = re.search(r'<meta name="description" content="(.*?)">', s, re.S).group(1)
    can = re.search(r'<link rel="canonical" href="(.*?)">', s).group(1)
    og = re.search(r'<meta property="og:image" content="(.*?)">', s).group(1)
    titles.append((rel, t, len(t), len(d)))
    if rel != "index.html":
        exp = SITE + "/recipes/" + os.path.basename(rel)
        if can != exp:
            print("[canonical]", rel, can); issues += 1
    og_path = og.replace(SITE + "/", "")
    if not os.path.exists(os.path.join(SITE_DIR, og_path)):
        print("[og:image]", rel, og_path); issues += 1
    if not re.search(r'property="og:title"', s) or not re.search(r'property="og:description"', s):
        print("[og]", rel, "og:title/description 없음"); issues += 1
    ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    types = set()
    for block in ld:
        data = json.loads(block)
        def walk(o):
            if isinstance(o, dict):
                if "@type" in o: types.add(o["@type"])
                for v in o.values(): walk(v)
            elif isinstance(o, list):
                for v in o: walk(v)
        walk(data)
    need = {"HowTo", "FAQPage"} if rel != "index.html" else {"WebSite"}
    if not need <= types:
        print("[JSON-LD]", rel, "누락:", need - types, "| 있음:", sorted(types)); issues += 1
    if re.search(r'(src|href)="https?://(?!stain-rx-web)', s):
        ext = set(re.findall(r'(?:src|href)="(https?://[^"]+)"', s))
        ext = {u for u in ext if "stain-rx-web" not in u and "coupang.com" not in u}
        if ext:
            print("[external]", rel, ext); issues += 1

print("\n페이지 수:", len(pages))
print("title 길이 min/max:", min(x[2] for x in titles), max(x[2] for x in titles))
print("description 길이 min/max:", min(x[3] for x in titles), max(x[3] for x in titles))
print("문제:", issues)

# sitemap
tree = ET.parse(SITE_DIR + "/sitemap.xml")
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
locs = [e.text for e in tree.getroot().findall("s:url/s:loc", ns)]
print("sitemap url 수:", len(locs), "| 전부 SITE 도메인:", all(l.startswith(SITE) for l in locs))

# 이미지 용량
total = sum(os.path.getsize(f) for f in glob.glob(SITE_DIR + "/assets/**/*", recursive=True) if os.path.isfile(f))
print("assets 용량: %.1f MB" % (total / 1024 / 1024))
