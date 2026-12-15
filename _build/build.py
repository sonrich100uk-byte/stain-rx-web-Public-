# -*- coding: utf-8 -*-
"""정적 SEO 사이트 생성기.

index.html / recipes/*.html / sitemap.xml / robots.txt / favicon.svg 를 만든다.
실행: python3 _build/build.py
"""
import os, re, sys, json, html

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.dirname(ROOT)
sys.path.insert(0, ROOT)

from data_a import A
from data_b import B
from data_c import C
from data_d import D
from data_e import E
from data_f import F
from data_g import G
from coupang_links import LINKS as COUPANG_LINKS

ITEMS = A + B + C + D + E + F + G
assert len(ITEMS) == 41, len(ITEMS)
N = len(ITEMS)

SITE = "https://stain-rx-web.1min-salim-kr.workers.dev"   # ← 배포 주소가 바뀌면 set_domain.py 로 전체 변경
BRAND = "1초 얼룩·살림 처방기"
CHANNEL = "1분 살림치트키"
TODAY = "2026-12-16"

ISO = {1: "PT30M", 2: "PT10M", 3: "PT1H", 4: "PT30M", 5: "PT1H", 6: "PT10M", 7: "PT5M",
       8: "PT10M", 9: "PT10M", 10: "PT5M", 11: "PT5M", 12: "PT5M", 13: "PT1M", 14: "PT5M",
       15: "PT5M", 16: "PT3M", 17: "PT5M", 18: "PT5M", 19: "PT5M", 20: "PT3M", 21: "PT5M",
       22: "PT1M", 23: "PT5M", 24: "PT1M", 25: "PT5M", 26: "PT10M", 27: "PT5M", 28: "PT5M",
       29: "PT10M", 30: "PT15M", 31: "PT15M", 32: "PT10M",
       33: "PT1M", 34: "PT3M", 35: "PT10M", 36: "PT1M", 37: "PT1M", 38: "PT1M",
       39: "PT3M", 40: "PT1M",
       41: "PT15M", 42: "PT10M", 43: "PT10M", 44: "PT15M",
       45: "PT1M", 46: "PT3M", 47: "PT10M", 48: "PT5M"}

# ── 쿠팡 파트너스 다이나믹 배너 (id 1065348 / trackingCode AF5977696) ──
CP_DISCLOSURE = "이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."

# ── Cloudflare Web Analytics (모든 페이지 </body> 직전에 자동 삽입) ──
CF_ANALYTICS = ("<!-- Cloudflare Web Analytics -->"
                "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
                "data-cf-beacon='{\"token\": \"8c537b9f5a5c4196b382f9df70f1d629\"}'></script>"
                "<!-- End Cloudflare Web Analytics -->")

CP_TAG = """<script src="https://ads-partners.coupang.com/g.js"></script>
<script>new PartnersCoupang.G({"id":1065348,"template":"carousel","trackingCode":"AF5977696","width":"680","height":"140","tsource":"","container":"#cpSlot"});</script>"""

CP_FIT_JS = """<script>
(function () {
  var banner = document.getElementById('cpBanner');
  if (!banner) return;
  var stage = document.getElementById('cpStage');
  var slot = document.getElementById('cpSlot');
  var settled = false;

  function fit() {
    var ins = slot.querySelector('ins');
    var fr = slot.querySelector('iframe');
    if (!ins || !fr || ins.style.display === 'none') return false;
    var w = parseFloat(fr.getAttribute('width')) || 0;
    var h = parseFloat(fr.getAttribute('height')) || 0;
    if (!w || !h) return false;
    banner.classList.add('cp-on');
    var avail = stage.clientWidth || banner.clientWidth || 0;
    if (!avail) { banner.classList.remove('cp-on'); return false; }
    var s = Math.min(1, avail / w);
    fr.style.width = w + 'px';
    fr.style.height = h + 'px';
    fr.style.maxWidth = 'none';
    fr.style.border = '0';
    slot.style.width = w + 'px';
    slot.style.height = h + 'px';
    slot.style.transformOrigin = 'top left';
    slot.style.transform = s < 1 ? 'scale(' + s + ')' : 'none';
    stage.style.height = Math.ceil(h * s) + 'px';
    settled = true;
    return true;
  }

  fit();
  if (window.MutationObserver) {
    var mo = new MutationObserver(function () { if (fit()) mo.disconnect(); });
    mo.observe(slot, {subtree: true, attributes: true, attributeFilter: ['style', 'width', 'height']});
  }
  window.addEventListener('load', fit);
  window.addEventListener('resize', function () { if (settled) fit(); });
})();
</script>"""


# ── 방문 1회 기록 (index.html · recipes/*.html 하단에 삽입) ──
# 1) window.SALIM_TRACK_ENDPOINT 를 켠다 → 아래 클릭 훅도 같은 주소로 보낸다.
# 2) 페이지가 열리면 { type: "visit", recipe } 를 sendBeacon 으로 한 번 보낸다.
#    (sessionStorage 로 같은 탭 새로고침 중복만 줄인다)
# 3) 엔드포인트가 없거나(404) 실패하면 조용히 넘어간다 — 페이지 동작에는 영향 없음.
SALIM_VISIT_JS = """<script>
/* 방문 기록 — Cloudflare Workers /api/track 으로 조용히 한 번 보낸다. */
window.SALIM_TRACK_ENDPOINT = "/api/track";
(function () {
  try {
    var ep = window.SALIM_TRACK_ENDPOINT || "";
    if (!ep) return;
    var path = window.location.pathname || "/";
    var recipe = "index";
    var m = path.match(/\\/recipes\\/([^\\/]+?)(?:\\.html)?$/);
    if (m) recipe = m[1];
    var seen = "salim:seen:" + path;
    try {
      if (window.sessionStorage) {
        if (sessionStorage.getItem(seen)) return;   /* 같은 탭 새로고침은 한 번만 */
        sessionStorage.setItem(seen, "1");
      }
    } catch (e) {}
    var payload = JSON.stringify({
      type: "visit", recipe: recipe, path: path,
      ref: (document.referrer || "").slice(0, 200)
    });
    try {
      if (window.navigator && navigator.sendBeacon) {
        var blob = new Blob([payload], { type: "application/json" });
        if (navigator.sendBeacon(ep, blob)) return;
      }
    } catch (e) {}
    try {
      fetch(ep, { method: "POST", body: payload, keepalive: true,
        headers: { "Content-Type": "application/json" } })
        .catch(function () {});
    } catch (e) {}
  } catch (e) { /* 방문 기록 실패는 조용히 무시 — 페이지에는 영향 없음 */ }
})();
</script>"""


# ── 쿠팡 링크 클릭 추적 훅 (처방 페이지 하단에 삽입) ──
# 1) 클릭 시 localStorage 에 날짜·회차·품목별 카운터를 남긴다.
# 2) 같은 클릭을 Workers KV 엔드포인트(/api/track)로도 보낸다.
#    주소는 SALIM_VISIT_JS 가 켜 두는 window.SALIM_TRACK_ENDPOINT 다(→ "/api/track").
#    비어 있으면 전송하지 않는다.
# 3) 무슨 일이 있어도 링크 이동은 막지 않는다: capture 단계에서 읽기만 하고
#    preventDefault 를 부르지 않으며, 모든 처리는 try/catch 로 감싼다.
# ※ href(link.coupang.com 단축 링크)는 절대 건드리지 않는다 — 파트너스 트래킹 보존.
SALIM_TRACK_JS = """<script>
/* 쿠팡 파트너스 클릭 추적 훅 — 기록만 하고 이동은 그대로 둔다. */
function salimTrackCoupangClick(ev) {
  try {
    var el = ev.target;
    if (!el || !el.closest) el = el && el.parentElement;
    var a = el && el.closest ? el.closest('a[data-track-item]') : null;
    if (!a) return;
    var href = a.getAttribute('href') || '';
    if (href.indexOf('coupang.com') === -1) return;
    var recipe = a.getAttribute('data-track-recipe') || '';
    var item = a.getAttribute('data-track-item') || '';
    var kind = a.getAttribute('data-track-kind') || '';
    var d = new Date();
    var day = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
    var P = 'salim:coupang:';
    function bump(k) {
      try {
        var n = parseInt(window.localStorage.getItem(k) || '0', 10);
        window.localStorage.setItem(k, String((isNaN(n) ? 0 : n) + 1));
      } catch (e) {}
    }
    bump(P + 'total');
    bump(P + 'day:' + day);
    if (recipe) { bump(P + 'recipe:' + recipe); bump(P + 'day:' + day + ':recipe:' + recipe); }
    if (item) bump(P + 'item:' + item);
    try {
      window.localStorage.setItem(P + 'last', day + 'T' + d.toTimeString().slice(0, 8));
    } catch (e) {}

    var endpoint = window.SALIM_TRACK_ENDPOINT || '';
    if (!endpoint) return;   /* 엔드포인트가 없으면 조용히 로컬 기록만 남긴다 */
    var payload = JSON.stringify({
      type: 'click', recipe: recipe, item: item, kind: kind,
      href: href, day: day, ts: d.getTime(), path: window.location.pathname
    });
    try {
      if (window.navigator && navigator.sendBeacon) {
        var blob = new Blob([payload], { type: 'application/json' });
        if (navigator.sendBeacon(endpoint, blob)) return;
      }
    } catch (e) {}
    try {
      fetch(endpoint, { method: 'POST', body: payload, keepalive: true,
        headers: { 'Content-Type': 'application/json' } })
        .catch(function () {});
    } catch (e) {}
  } catch (e) { /* 추적 실패는 조용히 무시 — 링크 이동에는 영향 없음 */ }
}
document.addEventListener('click', salimTrackCoupangClick, true);
</script>"""


def coupang_banner(title):
    """모바일에서도 가로 넘침이 없는 쿠팡 파트너스 다이나믹 배너 + 필수 대가성 문구."""
    return (
        '<aside class="cp-banner" id="cpBanner" aria-label="쿠팡 파트너스 추천 상품">\n'
        '  <div class="cp-head"><span class="cp-tag">AD</span>'
        '<span class="cp-title">' + html.escape(title) + '</span></div>\n'
        '  <div class="cp-stage" id="cpStage">\n'
        '    <div class="cp-slot" id="cpSlot">\n'
        + CP_TAG + '\n'
        '    </div>\n'
        '  </div>\n'
        '  <p class="cp-disclosure">' + CP_DISCLOSURE + '</p>\n'
        '</aside>\n'
        + CP_FIT_JS
    )


CATS = ["전체", "주방", "욕실", "세탁·의류", "생활"]
GROUPS = ["전체", "급할 때", "담가두기", "주말 정비"]
GROUP_LABEL = {"전체": "전체", "급할 때": "급할 때", "담가두기": "5분 불림", "주말 정비": "주말 정비"}

BY_CAT = {}
for it in ITEMS:
    BY_CAT.setdefault(it["cat"], []).append(it)


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def esc(s):
    return html.escape(s, quote=True)


def url(slug=None):
    return SITE + "/" if slug is None else SITE + "/recipes/" + slug + ".html"


def head(title, desc, canonical, extra="", base=""):
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0e8f66">
<meta name="google-site-verification" content="gAOPUnnAc0hjeG6ik0LVDEFGm4hZUuUD7Xk73wlEg5Y" />
<meta name="naver-site-verification" content="868d71339ecf5987ec14341d3e87dfa97185c466" />
<meta property="og:type" content="article">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/assets/og/@@SLUG@@.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/assets/og/@@SLUG@@.jpg">
<link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{base}assets/style.css">
{extra}</head>"""


def topbar(is_home=False, base=""):
    link = "" if is_home else f'<a class="home-link" href="{base}index.html">전체 처방 목록</a>'
    return f"""<a class="skip" href="#main">본문 바로가기</a>
<header class="topbar">
  <div class="topbar-in">
    <a class="logo" href="{base}index.html" aria-label="{BRAND} 홈">1</a>
    <div class="name"><a href="{base}index.html" style="color:inherit;text-decoration:none">{BRAND}</a><small>{CHANNEL} {N}편에서 정리한 살림 레시피</small></div>
    <span class="spacer"></span>
    {link}
  </div>
</header>"""


def footer(base=""):
    return f"""<footer class="site">
  <div class="f-in">
    <p class="f-brand">{BRAND}</p>
    <div class="f-links"><a href="{base}index.html">전체 처방</a><a href="{base}index.html#notice">이용 안내</a></div>
    <p>유튜브 채널 ‘{CHANNEL}’에서 실제로 제작·검수한 레시피를 검색용으로 다시 정리한 페이지입니다. 세제·산·염소계 제품은 반드시 라벨의 주의사항을 따르고, 처음 쓰는 소재는 눈에 안 보이는 곳에 먼저 테스트하세요.</p>
    <p style="margin-top:6px">이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
  </div>
</footer>"""


# ─────────────────────────────────────────── index
def build_index():
    cards = []
    for it in ITEMS:
        key = "%s %s %s %s %s" % (it["title"], it["hook"], it["keys"], it["cat"], it["group"])
        cards.append(f"""    <a class="card" href="recipes/{it['slug']}.html" data-cat="{it['cat']}" data-group="{it['group']}" data-key="{esc(key)}">
      <div class="thumb"><img src="assets/img/{it['slug']}.jpg" alt="{esc(it['title'])} 처방 예시 이미지" width="720" height="1280"></div>
      <div class="body">
        <h3>{esc(it['title'])}</h3>
        <p class="hook">{esc(it['hook'])}</p>
        <div class="meta"><span class="tag">{it['cat']}</span><span class="tag time">⏱ {esc(it['time'])}</span></div>
      </div>
    </a>""")

    cat_chips = "".join(
        f'<button class="chip" data-filter="cat" data-value="{c}" aria-pressed="{"true" if c=="전체" else "false"}">{c}</button>'
        for c in CATS)
    grp_chips = "".join(
        f'<button class="chip" data-filter="group" data-value="{g}" aria-pressed="{"true" if g=="전체" else "false"}">{GROUP_LABEL[g]}</button>'
        for g in GROUPS)

    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": SITE + "/#website",
                "url": SITE + "/",
                "name": BRAND,
                "alternateName": CHANNEL + " 처방기",
                "inLanguage": "ko-KR",
                "description": f"얼룩·때·냄새를 1분 안에 끝내는 살림 처방 {N}가지. 실패한 방법과 정확한 비율, 소재별 주의사항까지.",
            },
            {
                "@type": "CollectionPage",
                "@id": SITE + "/#collection",
                "url": SITE + "/",
                "name": BRAND + f" 전체 처방 {N}",
                "isPartOf": {"@id": SITE + "/#website"},
                "inLanguage": "ko-KR",
                "mainEntity": {
                    "@type": "ItemList",
                    "numberOfItems": len(ITEMS),
                    "itemListElement": [
                        {"@type": "ListItem", "position": i + 1, "url": url(it["slug"]), "name": it["title"]}
                        for i, it in enumerate(ITEMS)
                    ],
                },
            },
        ],
    }

    doc = head(
        f"{BRAND} | 얼룩·때·냄새 1분 처방 {N}가지 ({CHANNEL})",
        f"김치통 빨간 물, 흰 셔츠 목때, 탄 냄비, 욕실 곰팡이, 어그부츠 물얼룩까지. 실패한 방법과 정확한 비율, 소재별 주의사항을 담은 살림 처방 {N}가지. 검색해서 바로 쓰세요.",
        SITE + "/",
        f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n',
    ).replace("@@SLUG@@", "kimchi-container-stain")

    body = f"""<body>
{topbar(is_home=True)}
<main id="main">
  <div class="wrap">
    <section class="hero">
     <div class="hero-inner">
      <div class="hero-copy">
      <p class="eyebrow">🔎 급할 때 검색하는 살림 처방전</p>
      <h1>얼룩·때·냄새,<br><em>1분</em> 안에 끝내는 처방</h1>
      <p class="lead">“그 방법 해봤는데 안 되던데”에서 시작했습니다. 실패한 이유와 정확한 비율, 소재별 금지사항까지 함께 적었습니다.</p>
      <div class="hero-stats">
        <span class="stat"><b>{N}</b>가지 처방</span>
        <span class="stat"><b>2D</b> 생활툰으로 정리</span>
        <span class="stat">비율·순서·주의사항 포함</span>
      </div>
      </div>
      <div class="hero-art" aria-hidden="true">
        <img src="assets/img/kimchi-container-stain.jpg" alt="" width="720" height="1280">
        <img src="assets/img/ballpoint-ink.jpg" alt="" width="720" height="1280">
        <img src="assets/img/tile-grout.jpg" alt="" width="720" height="1280">
      </div>
     </div>
    </section>

    <div class="search">
      <span class="ico" aria-hidden="true">🔍</span>
      <input type="search" id="q" placeholder="김치통·볼펜·목때 검색" aria-label="처방 검색" autocomplete="off">
      <p class="hint">예: <button type="button" data-jump="김치통">김치통</button> · <button type="button" data-jump="볼펜">볼펜</button> · <button type="button" data-jump="어그부츠">어그부츠</button> · <button type="button" data-jump="가습기">가습기</button> · <button type="button" data-jump="성에">성에</button></p>
    </div>

    <section class="filters" aria-label="필터">
      <div class="filter-row"><span class="filter-label">공간</span><div class="chips" id="catChips">{cat_chips}</div></div>
      <div class="filter-row"><span class="filter-label">상황</span><div class="chips" id="grpChips">{grp_chips}</div></div>
    </section>

    <p class="result-line"><span><b id="count">{len(ITEMS)}</b>개 처방</span><span>최근 정리 {TODAY}</span></p>

    <div class="grid" id="grid">
{chr(10).join(cards)}
      <div class="empty" id="empty" hidden>찾는 처방이 없어요. 다른 단어로 검색하거나 필터를 ‘전체’로 바꿔 보세요.</div>
    </div>

    <section class="notice" id="notice">
      <h2>이 처방기를 쓰는 방법</h2>
      <ul>
        <li>카드를 누르면 <b>1초 요약 → 실패 이유 → 정확한 순서 → 금지사항 → 준비물</b> 순서로 나옵니다. 급하면 맨 위 요약만 보고 시작하세요.</li>
        <li>모든 처방은 유튜브 <b>{CHANNEL}</b>에서 실제로 만들고 검수한 영상을 바탕으로 정리했습니다. 영상에 없는 비율은 적지 않았습니다.</li>
        <li>락스(염소계)와 식초·구연산(산성)은 <b>절대 섞지 마세요.</b> 섞으면 눈과 기도를 아프게 하는 가스가 생깁니다.</li>
        <li>대리석·천연석, 무광 코팅, 스웨이드·가죽, 울·실크는 산·알칼리·오일에 약합니다. 항상 눈에 안 보이는 곳에 먼저 테스트하세요.</li>
      </ul>
    </section>

    <section class="section">
{coupang_banner('살림용품 추천, 쿠팡에서 보기')}
    </section>
  </div>
</main>
{footer()}
<script>
(function () {{
  var cards = Array.prototype.slice.call(document.querySelectorAll('#grid .card'));
  var q = document.getElementById('q');
  var count = document.getElementById('count');
  var empty = document.getElementById('empty');
  var state = {{ cat: '전체', group: '전체' }};

  function apply() {{
    var kw = q.value.trim().toLowerCase().replace(/\\s+/g, ' ');
    var shown = 0;
    cards.forEach(function (c) {{
      var okCat = state.cat === '전체' || c.dataset.cat === state.cat;
      var okGrp = state.group === '전체' || c.dataset.group === state.group;
      var okKw = !kw || c.dataset.key.toLowerCase().indexOf(kw) > -1;
      var on = okCat && okGrp && okKw;
      c.hidden = !on;
      c.style.display = on ? '' : 'none';   // CSS 캐시가 남아 있어도 확실히 숨긴다
      if (on) shown++;
    }});
    count.textContent = shown;
    empty.hidden = shown !== 0;
  }}

  function bind(sel, key) {{
    document.querySelectorAll(sel + ' .chip').forEach(function (b) {{
      b.addEventListener('click', function () {{
        state[key] = b.dataset.value;
        document.querySelectorAll(sel + ' .chip').forEach(function (o) {{
          o.setAttribute('aria-pressed', String(o === b));
        }});
        apply();
        // 목록이 화면 밖이면 결과가 바뀐 게 보이도록 목록 첫 줄로 이동
        var line = document.querySelector('.result-line');
        if (line && line.getBoundingClientRect().top < 0) {{
          line.scrollIntoView({{behavior: 'smooth', block: 'start'}});
        }}
      }});
    }});
  }}

  bind('#catChips', 'cat');
  bind('#grpChips', 'group');
  q.addEventListener('input', apply);
  document.querySelectorAll('[data-jump]').forEach(function (b) {{
    b.addEventListener('click', function () {{
      q.value = b.dataset.jump; apply();
      var line = document.querySelector('.result-line');
      if (line && line.getBoundingClientRect().top < 0) {{
        line.scrollIntoView({{behavior: 'smooth', block: 'start'}});
      }} else {{ q.focus(); }}
    }});
  }});
  apply();
}})();
</script>
{SALIM_VISIT_JS}
{CF_ANALYTICS}
</body>
</html>
"""
    with open(os.path.join(SITE_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(doc + body)


# ─────────────────────────────────────────── recipe page
def related_for(it):
    if it.get("rel"):
        by_slug = {x["slug"]: x for x in ITEMS}
        pick = [by_slug[s] for s in it["rel"] if s in by_slug and s != it["slug"]][:3]
        if len(pick) == 3:
            return pick
    same = [x for x in BY_CAT.get(it["cat"], []) if x["no"] != it["no"]]
    pick = same[:3]
    if len(pick) < 3:
        rest = [x for x in ITEMS if x["no"] != it["no"] and x not in pick]
        rest.sort(key=lambda x: abs(x["no"] - it["no"]))
        pick += rest[: 3 - len(pick)]
    return pick[:3]


def build_recipe(it):
    slug = it["slug"]
    steps_plain = [strip_tags(s) for s in it["steps"]]
    faq = it.get("faq", [])
    rel = related_for(it)

    ld_graph = [
        {
            "@type": "HowTo",
            "@id": url(slug) + "#howto",
            "name": it["title"] + " — " + CHANNEL + " 처방",
            "description": it["seo_desc"],
            "image": SITE + "/assets/og/" + slug + ".jpg",
            "inLanguage": "ko-KR",
            "totalTime": ISO[it["no"]],
            "supply": [{"@type": "HowToSupply", "name": name} for name, _ in it["items"]],
            "step": [
                {"@type": "HowToStep", "position": i + 1, "text": t} for i, t in enumerate(steps_plain)
            ],
        }
    ]
    if faq:
        ld_graph.append({
            "@type": "FAQPage",
            "@id": url(slug) + "#faq",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faq
            ],
        })
    ld_graph.append({
        "@type": "BreadcrumbList",
        "@id": url(slug) + "#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": BRAND, "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": it["title"], "item": url(slug)},
        ],
    })
    ld = {"@context": "https://schema.org", "@graph": ld_graph}

    fails_html = "\n".join(
        f'<li><span class="x" aria-hidden="true">✕</span><div><b>{esc(lead)}</b><span>{esc(txt)}</span></div></li>'
        for lead, txt in it["fails"])
    steps_html = "\n".join(f'<li><div class="txt">{s}</div></li>' for s in it["steps"])
    warn_html = "\n".join(f"<li>{esc(w)}</li>" for w in it["warn"])

    kit_html = []
    for name, why in it["items"]:
        # 쿠팡 파트너스 단축 링크가 있는 품목은 그 링크를, 없으면 일반 검색 URL 을 쓴다
        # (href 는 추적용으로도 변형하지 않는다 — data-track-* 속성만 덧붙인다)
        short = COUPANG_LINKS.get(name)
        href = short or ("https://www.coupang.com/np/search?q=" + quote_plus(name))
        kind = "short" if short else "search"
        kit_html.append(f"""      <div class="kit-item">
        <div class="ki-body">
          <div class="ki-name">{esc(name)}</div>
          <div class="ki-why">{esc(why)}</div>
        </div>
        <a class="buy" href="{href}" target="_blank" rel="nofollow sponsored noopener" data-track-recipe="{slug}" data-track-item="{esc(name)}" data-track-kind="{kind}">최저가 보기</a>
      </div>""")
    kit_html = "\n".join(kit_html)

    faq_html = "\n".join(f"""      <details>
        <summary><span class="q">Q</span><span>{esc(q)}</span><span class="arrow" aria-hidden="true">▾</span></summary>
        <div class="a"><p>{esc(a)}</p></div>
      </details>""" for q, a in faq)

    rel_html = "\n".join(
        f'<a href="{r["slug"]}.html"><span>{esc(r["title"])}</span><span class="r-go">보기 →</span></a>'
        for r in rel)

    doc = head(it["seo_title"], it["seo_desc"], url(slug),
               f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n',
               base="../").replace("@@SLUG@@", slug)

    body = f"""<body>
{topbar(base="../")}
<main id="main">
  <div class="wrap">
    <nav class="crumbs" aria-label="위치">
      <a href="../index.html">처방 목록</a><span class="sep">›</span><span>{esc(it['cat'])}</span><span class="sep">›</span><span>{esc(it['title'])}</span>
    </nav>

    <article class="recipe">
      <header class="recipe-head">
        <div class="badges">
          <span class="badge">{esc(it['cat'])}</span>
          <span class="badge">⏱ {esc(it['time'])}</span>
        </div>
        <h1>{esc(it['title'])}</h1>
        <p class="hook">{esc(it['hook'])}</p>
      </header>

      <figure class="hero-img">
        <img src="../assets/img/{slug}.jpg" alt="{esc(it['title'])} 전후 비교" width="720" height="1280" fetchpriority="high">
        <figcaption>{CHANNEL} · 2D 생활툰 장면</figcaption>
      </figure>

      <section class="section">
        <h2><span class="no">1</span>1초 핵심 요약</h2>
        <div class="tldr">
          <p>{it['summary']}</p>
          <div class="ratio"><span class="k">핵심 비율</span><span class="v">{esc(it['ratio'])}</span></div>
        </div>
      </section>

      <section class="section">
        <h2><span class="no">2</span>다른 곳에선 왜 실패할까? <span class="sub">먼저 확인하세요</span></h2>
        <ul class="fails">
{fails_html}
        </ul>
      </section>

      <section class="section">
        <h2><span class="no">3</span>정확한 순서 <span class="sub">{esc(it['ratio'])}</span></h2>
        <ol class="steps">
{steps_html}
        </ol>
      </section>

      <section class="section">
        <h2><span class="no">4</span>절대 하면 안 되는 것</h2>
        <div class="warnbox">
          <h3>🚫 소재별 주의사항</h3>
          <ul>
{warn_html}
          </ul>
        </div>
      </section>

      <section class="section">
        <h2><span class="no">5</span>필요한 준비물</h2>
        <div class="kit">
{kit_html}
        </div>
        <p class="disclosure">이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다. 가격·재고는 판매처 기준이며, 집에 있는 것으로 대체 가능한 품목은 그대로 쓰셔도 됩니다.</p>
      </section>

      <section class="section">
{coupang_banner('이 처방에 쓰는 살림용품, 쿠팡에서 보기')}
      </section>

      <section class="section">
        <h2><span class="no">6</span>자주 묻는 질문</h2>
        <div class="faq">
{faq_html}
        </div>
      </section>

      <section class="section">
        <h2><span class="no">7</span>함께 보면 좋은 처방</h2>
        <div class="related">
{rel_html}
        </div>
      </section>

      <a class="backhome" href="../index.html">전체 처방 {N}가지 보기</a>
    </article>
  </div>
</main>
{footer(base="../")}
{SALIM_VISIT_JS}
{SALIM_TRACK_JS}
{CF_ANALYTICS}
</body>
</html>
"""
    path = os.path.join(SITE_DIR, "recipes", slug + ".html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc + body)


def quote_plus(s):
    from urllib.parse import quote_plus as qp
    return qp(s)


def build_sitemap():
    rows = [f"  <url>\n    <loc>{SITE}/</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>1.0</priority>\n  </url>"]
    for it in ITEMS:
        rows.append(f"  <url>\n    <loc>{url(it['slug'])}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "\n".join(rows) + "\n</urlset>\n")
    with open(os.path.join(SITE_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)

    robots = f"""User-agent: *
Allow: /

# 구글 서치콘솔 · 네이버 서치어드바이저에 아래 주소를 제출하세요
Sitemap: {SITE}/sitemap.xml
"""
    with open(os.path.join(SITE_DIR, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)


def build_favicon():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="16" fill="#0e8f66"/>
  <path d="M23 20h18v6H23z" fill="#ffffff" opacity=".55"/>
  <path d="M27 26h10v22a5 5 0 0 1-10 0z" fill="#ffffff"/>
  <circle cx="32" cy="38" r="3" fill="#0e8f66"/>
</svg>
"""
    with open(os.path.join(SITE_DIR, "assets", "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def main():
    build_index()
    for it in ITEMS:
        build_recipe(it)
    build_sitemap()
    build_favicon()
    print("built index +", len(ITEMS), "recipes")


if __name__ == "__main__":
    main()
