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
assert len(ITEMS) == 77, len(ITEMS)
N = len(ITEMS)

SITE = "https://stain-rx-web.1min-salim-kr.workers.dev"   # ← 배포 주소가 바뀌면 set_domain.py 로 전체 변경
BRAND = "1초 얼룩·살림 처방기"
CHANNEL = "1분 살림치트키"
YOUTUBE = "https://www.youtube.com/@1min_salim_kr"
ORG_ID = SITE + "/#organization"
TODAY = "2027-01-02"
HOME_PUBLISHED = "2026-12-06"

# 처방별 최초 공개일(datePublished) — git 최초 추가일을 스냅샷으로 기록한 파일
with open(os.path.join(ROOT, "pub_dates.json"), encoding="utf-8") as _f:
    PUB_DATES = json.load(_f)

ISO = {1: "PT30M", 2: "PT10M", 3: "PT1H", 4: "PT30M", 5: "PT1H", 6: "PT10M", 7: "PT5M",
       8: "PT10M", 9: "PT10M", 10: "PT5M", 11: "PT5M", 12: "PT5M", 13: "PT1M", 14: "PT5M",
       15: "PT5M", 16: "PT3M", 17: "PT5M", 18: "PT5M", 19: "PT5M", 20: "PT3M", 21: "PT5M",
       22: "PT1M", 23: "PT5M", 24: "PT1M", 25: "PT5M", 26: "PT10M", 27: "PT5M", 28: "PT5M",
       29: "PT10M", 30: "PT15M", 31: "PT15M", 32: "PT10M",
       33: "PT1M", 34: "PT3M", 35: "PT10M", 36: "PT1M", 37: "PT1M", 38: "PT1M",
       39: "PT3M", 40: "PT1M",
       41: "PT15M", 42: "PT10M", 43: "PT10M", 44: "PT15M",
       45: "PT1M", 46: "PT3M", 47: "PT10M", 48: "PT5M",
       49: "PT1M", 50: "PT1M", 51: "PT1M", 52: "PT1M",
       53: "PT2H", 54: "PT2M",
       55: "PT5M", 56: "PT1M",
       57: "PT5M", 58: "PT10M",
       59: "PT10M", 60: "PT10M",
       61: "PT10M", 62: "PT5M",
       63: "PT10M", 64: "PT5M",
       65: "PT10M", 66: "PT5M",
       67: "PT10M", 68: "PT5M",
       69: "PT10M", 70: "PT15M",
       71: "PT15M", 72: "PT15M",
       73: "PT15M", 74: "PT15M",
       75: "PT15M", 76: "PT15M",
       77: "PT15M", 78: "PT15M",
       79: "PT10M", 80: "PT10M",
       81: "PT10M", 82: "PT10M",
       83: "PT10M", 84: "PT10M"}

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


def esc_em(s):
    """<em>…</em> 강조만 허용하고 나머지는 이스케이프한다(주의 문구용)."""
    return "".join(t if t in ("<em>", "</em>") else esc(t)
                   for t in re.split(r"(</?em>)", s))


def url(slug=None):
    # Clean URL: Cloudflare 정적 자산은 /recipes/foo.html 요청을 /recipes/foo 로 307 보낸다.
    # 실제 200 으로 서빙되는 확장자 없는 주소를 canonical·사이트맵·내부링크의 유일한 형식으로 쓴다.
    return SITE + "/" if slug is None else SITE + "/recipes/" + slug


# ── 2안(2026-12-16) 표시용 도우미 ──────────────────────────────
# 전(왼)·후(오른) 좌우 분할 이미지. 나머지는 전(위)·후(아래) 분할(y≈800 경계).
LR_SLUGS = {"burnt-pot", "padding-fluff-restore"}
# 홈 상단 '🔥 지금 많이 찾는 처방' 3장 (2안 시안 그대로 · 12-16 방문·클릭 상위와 일치)
TOP3 = [
    ("burnt-pot", "탄 냄비 바닥"),
    ("kimchi-container-stain", "김치통 양념 배임"),
    ("shirt-sweat-stain", "흰 셔츠 땀얼룩"),
]
# 재료 칩 — 카드 검색 텍스트(제목·훅·키워드·준비물·요약·실패·주의·순서·FAQ)에서 찾는다
ING_CHIPS = ["베이킹소다", "구연산", "과탄산소다", "락스", "식초", "알코올"]


def short_time(t, max_len=14):
    """'5분 끓이기' → '5분' · '찬물에 30초 문지르기' → '30초' · '10~15분 불리기' → '10~15분'.

    안전 가드: 숫자+단위가 없는 공정 문장(예: 'A → B → C')은 첫 단계만 쓰고,
    그래도 길면 max_len 글자에서 단어 경계로 줄여 카드·칩에서 두 줄 넘침을 막는다.
    """
    t = (t or "").strip()
    m = re.search(r"\d+(?:\s*[~\-–]\s*\d+)?\s*(?:시간|분|초)", t)
    out = m.group(0).replace(" ", "") if m else t.split("+")[0].split("→")[0].strip()
    out = out.strip(" ·,")
    if len(out) > max_len:
        cut = out[: max_len - 1]
        if " " in cut:
            cut = cut.rsplit(" ", 1)[0]
        out = cut.rstrip(" ·,") + "…"
    return out


def time_seconds(t):
    """정렬용 최소 소요 시간(초)."""
    best = None
    for num, unit in re.findall(r"(\d+)\s*(시간|분|초)", t or ""):
        sec = int(num) * {"시간": 3600, "분": 60, "초": 1}[unit]
        if best is None or sec < best:
            best = sec
    return best if best is not None else 99999


def crop_cls(it):
    return " crop-lr" if it["slug"] in LR_SLUGS else ""


def search_blob(it):
    """검색·재료 칩 필터가 훑는 평문 텍스트(data-key)."""
    parts = [it["title"], it["hook"], it.get("keys", ""), it["cat"], it["group"], it["time"],
             it.get("seo_desc", ""), strip_tags(it["summary"]), strip_tags(it["ratio"]),
             " ".join(n for n, _ in it["items"])]
    for lead, txt in it.get("fails", []):
        parts += [lead, txt]
    for w in it.get("warn", []):
        parts.append(w)
    for s in it.get("steps", []):
        parts.append(strip_tags(s))
    for q, a in it.get("faq", []):
        parts += [q, a]
    return re.sub(r"\s+", " ", " ".join(parts)).strip()


BLOBS = {it["slug"]: search_blob(it) for it in ITEMS}


def ing_count(word):
    w = word.lower()
    return sum(1 for it in ITEMS if w in BLOBS[it["slug"]].lower())


def head(title, desc, canonical, extra="", base="", og_type="article"):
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
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/assets/og/@@SLUG@@.jpg">
<meta property="og:image:alt" content="{esc(title)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/assets/og/@@SLUG@@.jpg">
<meta name="twitter:image:alt" content="{esc(title)}">
<link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{base}assets/style.css">
{extra}</head>"""


def home_bar():
    """홈 상단바 — 41편 배지 + ☰ 메뉴."""
    return f"""<a class="skip" href="#main">본문 바로가기</a>
<header class="bar">
  <div class="bar-in">
    <a class="logo" href="./" aria-label="{esc(BRAND)} 홈">1</a>
    <a class="tname" href="./">{esc(BRAND)}</a>
    <span class="grow"></span>
    <span class="cnt" title="등록된 처방">{N}편</span>
    <details class="menu">
      <summary class="ibtn" aria-label="메뉴"><span aria-hidden="true">☰</span></summary>
      <nav class="menu-pop" aria-label="사이트 메뉴">
        <a href="#listTop">전체 처방 <b>{N}</b></a>
        <a href="#notice">이용 안내</a>
        <a href="#shop">쿠팡 살림용품</a>
      </nav>
    </details>
  </div>
</header>"""


def detail_bar(slug):
    """상세 상단바 — 뒤로 · 찜(♡) · 공유(↗)만. 제목은 본문 h1 한 번."""
    return f"""<a class="skip" href="#main">본문 바로가기</a>
<header class="dbar">
  <div class="dbar-in">
    <a class="back" href="../" aria-label="처방 목록으로 돌아가기"><span aria-hidden="true">‹</span></a>
    <span class="grow"></span>
    <button type="button" class="ibtn fav" id="favBtn" data-slug="{slug}" aria-pressed="false" aria-label="찜하기" title="찜하기">♡</button>
    <button type="button" class="ibtn share" id="shareBtn" aria-label="공유하기" title="공유하기">↗</button>
  </div>
</header>"""


# ── 홈 인터랙션: 검색 · 재료 칩 · 리스트/2열 그리드 · 정렬 ──
HOME_JS = """<script>
(function () {
  var box = document.getElementById('grid');
  if (!box) return;
  var cards = Array.prototype.slice.call(box.querySelectorAll('.row'));
  var q = document.getElementById('q');
  var qBtn = document.getElementById('qBtn');
  var count = document.getElementById('count');
  var titleText = document.getElementById('titleText');
  var empty = document.getElementById('empty');
  var sortSel = document.getElementById('sortSel');
  var state = { ing: '전체', view: 'list', sort: 'pop' };

  try {
    var sv = window.localStorage && localStorage.getItem('salim:view');
    if (sv === 'grid' || sv === 'list') state.view = sv;
  } catch (e) {}

  function applyView() {
    box.classList.toggle('is-grid', state.view === 'grid');
    var btns = document.querySelectorAll('#viewToggle .v');
    for (var i = 0; i < btns.length; i++) {
      var on = btns[i].dataset.view === state.view;
      btns[i].classList.toggle('on', on);
      btns[i].setAttribute('aria-pressed', String(on));
    }
  }

  function apply() {
    var kw = (q.value || '').trim().toLowerCase().replace(/\\s+/g, ' ');
    var ing = state.ing.toLowerCase();
    var shown = 0;
    cards.forEach(function (c) {
      var k = (c.dataset.key || '').toLowerCase();
      var on = (state.ing === '전체' || k.indexOf(ing) > -1) && (!kw || k.indexOf(kw) > -1);
      c.hidden = !on;
      c.style.display = on ? '' : 'none';
      if (on) shown++;
    });
    count.textContent = shown;
    if (titleText) {
      titleText.textContent = state.ing !== '전체' ? state.ing + ' 처방' : (kw ? '검색 결과' : '전체 처방');
    }
    empty.hidden = shown !== 0;
  }

  function sortCards() {
    var arr = cards.slice();
    if (state.sort === 'name') {
      arr.sort(function (a, b) { return (a.dataset.title || '').localeCompare(b.dataset.title || '', 'ko'); });
    } else if (state.sort === 'time') {
      arr.sort(function (a, b) { return (+a.dataset.secs - +b.dataset.secs) || (+a.dataset.pop - +b.dataset.pop); });
    } else {
      arr.sort(function (a, b) { return +a.dataset.pop - +b.dataset.pop; });
    }
    arr.forEach(function (c) { box.insertBefore(c, empty); });
  }

  var chips = document.querySelectorAll('#ingChips .ichip');
  chips.forEach(function (b) {
    b.addEventListener('click', function () {
      state.ing = b.dataset.ing;
      chips.forEach(function (o) {
        var on = o === b;
        o.classList.toggle('on', on);
        o.setAttribute('aria-pressed', String(on));
      });
      apply();
      var top = document.getElementById('listTop');
      if (top && top.getBoundingClientRect().top < 0) top.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });

  document.querySelectorAll('#viewToggle .v').forEach(function (b) {
    b.addEventListener('click', function () {
      state.view = b.dataset.view;
      try { localStorage.setItem('salim:view', state.view); } catch (e) {}
      applyView();
    });
  });

  if (sortSel) sortSel.addEventListener('change', function () {
    state.sort = sortSel.value;
    sortCards();
  });

  function go() {
    apply();
    if (q.blur) q.blur();
    var top = document.getElementById('listTop');
    if (top && top.getBoundingClientRect().top < 0) top.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  q.addEventListener('input', apply);
  q.addEventListener('keydown', function (ev) {
    if (ev.key === 'Enter') { ev.preventDefault(); go(); }
  });
  if (qBtn) qBtn.addEventListener('click', go);

  try {
    var menu = document.querySelector('header .menu');
    if (menu) {
      document.addEventListener('click', function (ev) {
        if (menu.open && !menu.contains(ev.target)) menu.open = false;
      });
      menu.querySelectorAll('a').forEach(function (a) {
        a.addEventListener('click', function () { menu.open = false; });
      });
    }
  } catch (e) {}

  applyView();
  sortCards();
  apply();
})();
</script>"""


# ── 상세 인터랙션: 찜(♡) · 공유(↗) ──
DETAIL_UI_JS = """<script>
(function () {
  function toast(msg) {
    var t = document.getElementById('toast');
    if (!t) {
      t = document.createElement('div');
      t.id = 'toast';
      t.className = 'toast';
      t.setAttribute('role', 'status');
      document.body.appendChild(t);
    }
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(toast._t);
    toast._t = setTimeout(function () { t.classList.remove('show'); }, 1900);
  }

  var fav = document.getElementById('favBtn');
  if (fav) {
    var slug = fav.getAttribute('data-slug') || '';
    var KEY = 'salim:fav:' + slug;
    try {
      if (localStorage.getItem(KEY) === '1') {
        fav.classList.add('on');
        fav.setAttribute('aria-pressed', 'true');
        fav.setAttribute('aria-label', '찜 해제');
        fav.textContent = '♥';
      }
    } catch (e) {}
    fav.addEventListener('click', function () {
      var on = !fav.classList.contains('on');
      fav.classList.toggle('on', on);
      fav.setAttribute('aria-pressed', String(on));
      fav.setAttribute('aria-label', on ? '찜 해제' : '찜하기');
      fav.textContent = on ? '♥' : '♡';
      try { if (on) localStorage.setItem(KEY, '1'); else localStorage.removeItem(KEY); } catch (e) {}
      toast(on ? '찜했어요. 다시 오면 ♥로 표시돼요.' : '찜을 풀었어요.');
    });
  }

  var sh = document.getElementById('shareBtn');
  if (sh) {
    sh.addEventListener('click', function () {
      var url = window.location.href.split('#')[0];
      if (navigator.share) {
        navigator.share({ title: document.title, url: url }).catch(function () {});
        return;
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () { toast('링크를 복사했어요.'); },
          function () { toast('주소창의 링크를 복사해 주세요.'); });
      } else {
        toast('주소창의 링크를 복사해 주세요.');
      }
    });
  }
})();
</script>"""


def footer(base=""):
    home_href = base or "./"
    return f"""<footer class="site">
  <div class="f-in">
    <p class="f-brand">{BRAND}</p>
    <div class="f-links"><a href="{home_href}">전체 처방</a><a href="{home_href}#notice">이용 안내</a></div>
    <p>유튜브 채널 ‘{CHANNEL}’에서 실제로 제작·검수한 레시피를 검색용으로 다시 정리한 페이지입니다. 세제·산·염소계 제품은 반드시 라벨의 주의사항을 따르고, 처음 쓰는 소재는 눈에 안 보이는 곳에 먼저 테스트하세요.</p>
    <p style="margin-top:6px">이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
  </div>
</footer>"""


# ─────────────────────────────────────────── index
def build_index():
    by_slug = {it["slug"]: it for it in ITEMS}

    rows = []
    for idx, it in enumerate(ITEMS, 1):
        kit_txt = " · ".join(n for n, _ in it["items"][:2])
        rows.append(f"""    <a class="row card" href="recipes/{it['slug']}" data-cat="{esc(it['cat'])}" data-group="{esc(it['group'])}" data-key="{esc(BLOBS[it['slug']])}" data-title="{esc(it['title'])}" data-pop="{idx}" data-secs="{time_seconds(it['time'])}">
      <div class="th"><img src="assets/img/{it['slug']}.jpg" alt="{esc(it['title'])} 전후 비교" width="144" height="144" loading="lazy" class="crop{crop_cls(it)}"></div>
      <div class="rc">
        <h3>{esc(it['title'])}</h3>
        <div class="hk"><span class="x" aria-hidden="true">✕</span>{esc(it['hook'])}</div>
        <div class="rmeta"><span class="tm">⏱ {esc(short_time(it['time']))}</span><span class="kit"><b>준비물</b><span class="knames">{esc(kit_txt)}</span></span></div>
      </div>
      <span class="go" aria-hidden="true">›</span>
    </a>""")
    rows_html = "\n".join(rows)

    pops = []
    for i, (slug, short_title) in enumerate(TOP3, 1):
        it = by_slug[slug]
        pops.append(f"""        <a class="pc" href="recipes/{slug}" aria-label="TOP {i} {esc(it['title'])}">
          <div class="pimg"><img src="assets/img/{slug}.jpg" alt="{esc(it['title'])} 전후 비교" width="290" height="132" loading="lazy" class="crop{crop_cls(it)}"><span class="rank">TOP {i}</span></div>
          <div class="pbody">
            <h3>{esc(short_title)}</h3>
            <div class="pmeta"><span class="ptime">⏱ {esc(short_time(it['time']))}</span><span class="pdot">·</span><span>준비물 {len(it['items'])}종</span></div>
          </div>
        </a>""")
    pops_html = "\n".join(pops)

    ing_chips = ['<button type="button" class="ichip on" data-ing="전체" aria-pressed="true">전체</button>']
    for w in ING_CHIPS:
        ing_chips.append(
            f'<button type="button" class="ichip" data-ing="{esc(w)}" aria-pressed="false">{esc(w)}'
            f'<span class="n">{ing_count(w)}</span></button>')
    ing_html = "".join(ing_chips)

    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": ORG_ID,
                "name": CHANNEL,
                "url": SITE + "/",
                "logo": {
                    "@type": "ImageObject",
                    "url": SITE + "/assets/logo.png",
                    "width": 512,
                    "height": 512,
                },
                "sameAs": [YOUTUBE],
                "description": f"유튜브 채널 ‘{CHANNEL}’의 살림 처방 영상을 검색용으로 정리한 {BRAND} 운영 주체입니다.",
            },
            {
                "@type": "WebSite",
                "@id": SITE + "/#website",
                "url": SITE + "/",
                "name": BRAND,
                "alternateName": CHANNEL + " 처방기",
                "inLanguage": "ko-KR",
                "description": f"얼룩·때·냄새를 1분 안에 끝내는 살림 처방 {N}가지. 실패한 방법과 정확한 비율, 소재별 주의사항까지.",
                "publisher": {"@id": ORG_ID},
            },
            {
                "@type": "CollectionPage",
                "@id": SITE + "/#collection",
                "url": SITE + "/",
                "name": BRAND + f" 전체 처방 {N}",
                "description": f"얼룩·때·냄새 1분 살림 처방 {N}편을 주제별로 모은 목록입니다.",
                "isPartOf": {"@id": SITE + "/#website"},
                "inLanguage": "ko-KR",
                "datePublished": HOME_PUBLISHED,
                "dateModified": TODAY,
                "author": {"@id": ORG_ID},
                "publisher": {"@id": ORG_ID},
                "mainEntity": {
                    "@type": "ItemList",
                    "@id": SITE + "/#itemlist",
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
        og_type="website",
    ).replace("@@SLUG@@", "kimchi-container-stain")

    body = f"""<body class="home">
{home_bar()}
<main id="main">
  <div class="wrap">
    <div class="search">
      <span class="ico" aria-hidden="true">🔎</span>
      <input type="search" id="q" placeholder="김치통 · 볼펜 · 목때 · 물때 검색" aria-label="처방 검색" autocomplete="off">
      <button type="button" class="hint" id="qBtn">검색</button>
    </div>

    <div class="ing" id="ingChips" role="group" aria-label="재료·준비물 빠른 필터">
      {ing_html}
    </div>

    <section class="pop" aria-label="지금 많이 찾는 처방 TOP 3">
      <div class="pop-h">
        <h2>🔥 지금 많이 찾는 처방</h2>
        <span class="more" aria-hidden="true">TOP 3 ›</span>
      </div>
      <div class="prow">
{pops_html}
      </div>
    </section>

    <div class="lh" id="listTop">
      <h1 class="l"><span id="titleText">전체 처방</span> <b id="count">{N}</b><span class="sr-only"> — 얼룩·때·냄새 1분 살림 처방</span></h1>
      <span class="grow"></span>
      <div class="vt" id="viewToggle" role="group" aria-label="보기 방식">
        <button type="button" class="v on" data-view="list" aria-pressed="true" aria-label="리스트 보기">☰</button>
        <button type="button" class="v" data-view="grid" aria-pressed="false" aria-label="2열 그리드 보기">▦</button>
      </div>
      <label class="sortwrap">
        <span class="sr-only">정렬</span>
        <select id="sortSel" class="sort" aria-label="정렬">
          <option value="pop">인기순</option>
          <option value="name">이름순</option>
          <option value="time">시간순</option>
        </select>
      </label>
    </div>

    <div class="rows" id="grid">
{rows_html}
      <div class="empty" id="empty" hidden>찾는 처방이 없어요. 다른 단어로 검색하거나 재료 칩을 ‘전체’로 바꿔 보세요.</div>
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

    <section class="shop" id="shop">
{coupang_banner('살림용품 추천, 쿠팡에서 보기')}
    </section>
  </div>
</main>
{footer()}
{HOME_JS}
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
    canon = url(slug)
    page_id = canon + "#webpage"
    pub_date = PUB_DATES.get(slug, TODAY)
    og_image = SITE + "/assets/og/" + slug + ".jpg"

    main_entities = [{"@id": canon + "#howto"}] + ([{"@id": canon + "#faq"}] if faq else [])
    ld_graph = [
        {
            "@type": "WebPage",
            "@id": page_id,
            "url": canon,
            "name": it["seo_title"],
            "description": it["seo_desc"],
            "inLanguage": "ko-KR",
            "isPartOf": {"@id": SITE + "/#website"},
            "mainEntity": main_entities,
            "breadcrumb": {"@id": canon + "#breadcrumb"},
            "primaryImageOfPage": {"@type": "ImageObject", "url": og_image},
            "datePublished": pub_date,
            "dateModified": TODAY,
            "author": {"@id": ORG_ID},
            "publisher": {"@id": ORG_ID},
        },
        {
            "@type": "HowTo",
            "@id": canon + "#howto",
            "name": it["title"] + " — " + CHANNEL + " 처방",
            "description": it["seo_desc"],
            "image": og_image,
            "inLanguage": "ko-KR",
            "totalTime": ISO[it["no"]],
            "datePublished": pub_date,
            "dateModified": TODAY,
            "publisher": {"@id": ORG_ID},
            "mainEntityOfPage": {"@id": page_id},
            "supply": [{"@type": "HowToSupply", "name": name} for name, _ in it["items"]],
            "step": [
                {"@type": "HowToStep", "position": i + 1, "text": t} for i, t in enumerate(steps_plain)
            ],
        },
    ]
    if faq:
        ld_graph.append({
            "@type": "FAQPage",
            "@id": canon + "#faq",
            "inLanguage": "ko-KR",
            "dateModified": TODAY,
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faq
            ],
        })
    ld_graph.append({
        "@type": "BreadcrumbList",
        "@id": canon + "#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": BRAND, "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": it["title"], "item": canon},
        ],
    })
    ld = {"@context": "https://schema.org", "@graph": ld_graph}

    fails_html = "\n".join(
        f'          <li class="fi"><span class="x" aria-hidden="true">✕</span><div><b>{esc(lead)}</b><span>{esc(txt)}</span></div></li>'
        for lead, txt in it["fails"])
    steps_html = "\n".join(f'          <li><div class="txt">{s}</div></li>' for s in it["steps"])
    warn_html = "\n".join(f"            <li>{esc_em(w)}</li>" for w in it["warn"])

    kit_parts = []
    for name, why in it["items"]:
        # 쿠팡 파트너스 단축 링크가 있는 품목은 그 링크를, 없으면 일반 검색 URL 을 쓴다
        # (href 는 추적용으로도 변형하지 않는다 — data-track-* 속성만 덧붙인다)
        short = COUPANG_LINKS.get(name)
        href = short or ("https://www.coupang.com/np/search?q=" + quote_plus(name))
        kind = "short" if short else "search"
        kit_parts.append(f"""        <div class="kit-item">
          <div class="ki-body">
            <div class="ki-name">{esc(name)}</div>
            <div class="ki-why">{esc(why)}</div>
          </div>
          <a class="buy" href="{href}" target="_blank" rel="nofollow sponsored noopener" data-track-recipe="{slug}" data-track-item="{esc(name)}" data-track-kind="{kind}">최저가 보기</a>
        </div>""")
    kit_html = "\n".join(kit_parts)

    faq_html = "\n".join(f"""          <details>
            <summary><span class="q">Q</span><span>{esc(q)}</span><span class="arrow" aria-hidden="true">▾</span></summary>
            <div class="a"><p>{esc(a)}</p></div>
          </details>""" for q, a in faq)

    rel_html = "\n".join(
        f'          <a href="{r["slug"]}"><span>{esc(r["title"])}</span><span class="r-go">보기 →</span></a>'
        for r in rel)

    # ── 하단 고정 구매 바 ──
    # 단축 링크가 매핑된 대표 준비물이 있으면 그 상품 링크로 바로 연결하고(클릭 추적 훅은
    # 기존 a[data-track-item] 규칙 그대로 적용), 없으면 준비물 섹션(#kit)으로 부드럽게 스크롤한다.
    kit_n = len(it["items"])
    mapped = [(name, COUPANG_LINKS[name]) for name, _ in it["items"] if name in COUPANG_LINKS]
    if mapped:
        rep_name, rep_href = mapped[0]
        cta_html = (f'<a class="cta" href="{rep_href}" target="_blank" rel="nofollow sponsored noopener" '
                    f'data-track-recipe="{slug}" data-track-item="{esc(rep_name)}" data-track-kind="short">'
                    f'<span class="em" aria-hidden="true">🛒</span>최저가 한 번에 보기<span class="ar" aria-hidden="true">↗</span></a>')
    else:
        rep_name = it["items"][0][0]
        cta_html = ('<a class="cta" href="#kit">'
                    '<span class="em" aria-hidden="true">🛒</span>최저가 한 번에 보기<span class="ar" aria-hidden="true">↗</span></a>')

    buybar_html = f"""<div class="buybar" id="buyBar" role="region" aria-label="준비물 쿠팡 최저가">
  <div class="buybar-in">
    <div class="bb-note">
      <span class="ad">AD</span>
      <span class="txt">{esc(rep_name)} 등 <b>준비물 {kit_n}종</b></span>
      <span class="pr">쿠팡 최저가</span>
    </div>
    {cta_html}
  </div>
</div>"""

    doc = head(it["seo_title"], it["seo_desc"], canon,
               f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n',
               base="../").replace("@@SLUG@@", slug)

    body = f"""<body class="detail has-buybar">
{detail_bar(slug)}
<main id="main">
  <div class="wrap d">
    <article class="recipe">
      <header class="rhead">
        <h1>{esc(it['title'])}</h1>
        <p class="hook"><span class="x" aria-hidden="true">✕</span>{esc(it['hook'])}</p>
        <div class="tags">
          <span class="tag">{esc(it['cat'])}</span>
          <span class="tag brand">⏱ {esc(it['time'])}</span>
          <span class="tag"><span class="k">준비물</span> {kit_n}종</span>
        </div>
      </header>

      <figure class="dhero hero-img">
        <img src="../assets/img/{slug}.jpg" alt="{esc(it['title'])} 전후 비교" width="720" height="1280" fetchpriority="high" class="crop{crop_cls(it)}">
        <div class="fade" aria-hidden="true"></div>
        <span class="cap">{CHANNEL} · 2D 생활툰</span>
      </figure>

      <section class="section">
        <h2 class="sec"><span class="n one">1초</span> 핵심 요약</h2>
        <div class="sum tldr">
          <p>{it['summary']}</p>
          <div class="ratio"><span class="k">핵심 비율</span><span class="v">{esc(it['ratio'])}</span></div>
        </div>
      </section>

      <section class="section">
        <h2 class="sec"><span class="n">2</span> 다른 곳에선 왜 실패할까?<span class="sub">먼저 확인</span></h2>
        <ul class="fails">
{fails_html}
        </ul>
      </section>

      <section class="section">
        <h2 class="sec"><span class="n">3</span> 정확한 순서<span class="sub">{esc(it['ratio'])}</span></h2>
        <ol class="steps">
{steps_html}
        </ol>
      </section>

      <section class="section">
        <h2 class="sec"><span class="n">4</span> 절대 하면 안 되는 것</h2>
        <div class="warnbox">
          <h3>🚫 소재별 주의사항</h3>
          <ul>
{warn_html}
          </ul>
        </div>
      </section>

      <section class="section" id="kit">
        <h2 class="sec"><span class="n">5</span> 필요한 준비물</h2>
        <div class="kit">
{kit_html}
        </div>
        <p class="disclosure">이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다. 가격·재고는 판매처 기준이며, 집에 있는 것으로 대체 가능한 품목은 그대로 쓰셔도 됩니다.</p>
      </section>

      <section class="section">
{coupang_banner('이 처방에 쓰는 살림용품, 쿠팡에서 보기')}
      </section>

      <section class="section">
        <h2 class="sec"><span class="n">6</span> 자주 묻는 질문</h2>
        <div class="faq">
{faq_html}
        </div>
      </section>

      <section class="section">
        <h2 class="sec"><span class="n">7</span> 함께 보면 좋은 처방</h2>
        <div class="related">
{rel_html}
        </div>
      </section>

      <a class="backhome" href="../">전체 처방 {N}가지 보기</a>
    </article>
  </div>
</main>
{footer(base="../")}
{buybar_html}
{SALIM_VISIT_JS}
{SALIM_TRACK_JS}
{DETAIL_UI_JS}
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
Disallow: /api/
Disallow: /_build/
Disallow: /.git/

# 구글 서치콘솔 · 네이버 서치어드바이저에 아래 주소를 제출하세요
Sitemap: {SITE}/sitemap.xml
"""
    with open(os.path.join(SITE_DIR, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)


def _one_line(text, limit=110):
    """평문 한 줄 요약 — 문장 경계에서 맞추고 단어 중간은 자르지 않는다."""
    plain = re.sub(r"\s+", " ", strip_tags(text)).strip()
    if len(plain) <= limit:
        return plain
    out = ""
    for sent in re.split(r"(?<=[.!?])\s+", plain):
        nxt = (out + " " + sent).strip()
        if len(nxt) <= limit:
            out = nxt
        else:
            break
    if not out:
        cut = plain[: limit - 1]
        if " " in cut:
            cut = cut.rsplit(" ", 1)[0]
        out = cut.rstrip(" ·,") + "…"
    elif out.endswith("."):
        out = out.rstrip(".") + "…"
    return out


def build_llms_txt():
    """`/llms.txt` — AI 검색이 사이트 구조와 처방 목록을 한 번에 읽도록 정리한 안내 파일."""
    by_cat = {}
    for it in ITEMS:
        by_cat.setdefault(it["cat"], []).append(it)
    cat_order = [c for c in CATS if c != "전체"]

    lines = [
        f"# {BRAND}",
        "",
        f"> 얼룩·때·냄새를 1분 안에 끝내는 살림 처방 {N}편. 유튜브 채널 ‘{CHANNEL}’에서 실제로 제작·검수한 영상을 검색용으로 다시 정리한 정적 웹사이트입니다. "
        "처방마다 1초 핵심 요약, 다른 방법이 실패하는 이유, 정확한 순서와 비율, 소재별 주의사항, 자주 묻는 질문을 담았습니다.",
        "",
        f"- 정식 주소: {SITE}/",
        f"- 운영 주체: {CHANNEL} ({YOUTUBE})",
        f"- 최종 업데이트: {TODAY}",
        f"- 인용 표기: 「{BRAND}」({CHANNEL} 처방)",
        "",
        "## 카테고리",
        "",
    ]
    for cat in cat_order:
        items = by_cat.get(cat, [])
        examples = ", ".join(f"[{it['title']}]({url(it['slug'])})" for it in items[:3])
        lines.append(f"- {cat} ({len(items)}편): {examples}")
    lines += ["", "## 전체 처방 목록", ""]
    for it in ITEMS:
        timed = re.search(r"\d+(?:~\d+)?(?:시간|분|초)", it["time"] or "")
        prefix = f"소요 {short_time(it['time'])} · " if timed else ""
        lines.append(
            f"- [{it['title']}]({url(it['slug'])}) — {prefix}{_one_line(it['summary'])}")
    lines += [
        "",
        "## 안전·면책",
        "",
        "- 락스(염소계)와 식초·구연산(산성)은 절대 섞지 마세요. 섞으면 눈과 기도를 아프게 하는 가스가 생깁니다.",
        "- 대리석·천연석, 무광 코팅, 스웨이드·가죽, 울·실크는 산·알칼리·오일에 약합니다. 처음 쓰는 소재는 눈에 안 보이는 곳에 먼저 테스트하세요.",
        "- 세제·산·염소계 제품은 반드시 제품 라벨의 주의사항을 따르고, 처방마다 적힌 소재별 주의사항을 함께 확인하세요.",
        "- 이 사이트의 내용은 유튜브 ‘" + CHANNEL + "’ 영상에서 다룬 방법을 정리한 참고 정보입니다. 소재와 상태에 따라 결과가 다를 수 있습니다.",
        "- 이 사이트의 구매 링크는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.",
        "",
        "## 출처 및 운영",
        "",
        f"- 원본 영상 채널: 유튜브 ‘{CHANNEL}’ — {YOUTUBE}",
        f"- 운영: {BRAND} ({SITE}/)",
        "- 문의: 유튜브 채널 ‘" + CHANNEL + "’ 댓글",
        f"- 최종 업데이트: {TODAY}",
        "",
    ]
    with open(os.path.join(SITE_DIR, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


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
    build_llms_txt()
    print("built index +", len(ITEMS), "recipes + llms.txt")


if __name__ == "__main__":
    main()
