/**
 * stain-rx-web — 정적 사이트 + 실시간 방문·클릭 집계 Worker
 *
 * 정적 파일(index.html, recipes/*.html, assets/*)은 Cloudflare Assets가 그대로 서빙하고,
 * 이 스크립트는 /api/* 요청만 받는다. (그 외 경로는 env.ASSETS.fetch 로 넘긴다)
 *
 *   POST /api/track   { type: "visit" | "click", recipe, item, kind }
 *                     → KV `stats:YYYY-MM-DD` 에 하루치 카운터를 누적
 *   GET  /api/stats   ?days=7  → 최근 N일(1~14, 기본 7) 일별 집계 + kv_connected
 *   GET  /api/health  → KV 바인딩 여부만 확인하는 진단용
 *
 * 시간대는 한국(Asia/Seoul, UTC+9) 기준이며 날짜 키는 YYYY-MM-DD 다.
 * env.STATS_KV 가 아직 바인딩되지 않았으면 집계는 하지 않고 stored:false / kv_connected:false 로 답한다.
 */

var KST_MS = 9 * 60 * 60 * 1000;
var STATS_PREFIX = "stats:";
var MAX_DAYS = 14;
var DEFAULT_DAYS = 7;
var MAX_BY_RECIPE = 200;      // 하루 문서가 무한정 커지지 않게 상한을 둔다
var MAX_BY_ITEM = 300;
var MAX_BODY = 2048;          // 비콘 본문은 작다. 그보다 크면 잘라서 읽는다
var KV_TTL = 60 * 60 * 24 * 400;   // 400일 (KV 최소 만료는 60초)

/* ─────────────────────────── 공통 유틸 ─────────────────────────── */

function corsHeaders() {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Max-Age": "86400"
  };
}

function jsonResponse(obj, status, extra) {
  var headers = corsHeaders();
  headers["Content-Type"] = "application/json; charset=utf-8";
  headers["Cache-Control"] = "no-store, no-cache, must-revalidate";
  if (extra) {
    for (var k in extra) {
      if (Object.prototype.hasOwnProperty.call(extra, k)) headers[k] = extra[k];
    }
  }
  return new Response(JSON.stringify(obj), { status: status || 200, headers: headers });
}

function preflight() {
  return new Response(null, { status: 204, headers: corsHeaders() });
}

function kstDateKey(ts) {
  return new Date(ts + KST_MS).toISOString().slice(0, 10);
}

function shiftDateKey(key, delta) {
  var d = new Date(key + "T00:00:00Z");
  d.setUTCDate(d.getUTCDate() + delta);
  return d.toISOString().slice(0, 10);
}

function num(v) {
  var n = Number(v);
  if (!isFinite(n) || n < 0) return 0;
  return Math.floor(n);
}

function has(obj, key) {
  return Object.prototype.hasOwnProperty.call(obj, key);
}

function cleanText(v, max) {
  if (typeof v !== "string") return "";
  var s = v.replace(/[\u0000-\u001f\u007f]/g, "").trim();
  if (s.length > max) s = s.slice(0, max);
  return s;
}

/* 요청 경로·슬러그 어느 쪽으로 와도 같은 이름으로 맞춘다 */
function normRecipe(v) {
  var s = cleanText(v, 160);
  if (!s) return "";
  s = s.split("?")[0].split("#")[0];
  s = s.replace(/^https?:\/\/[^/]+/i, "");
  s = s.replace(/^\/+/, "").replace(/^recipes\//, "").replace(/\.html$/, "");
  s = s.replace(/\/+$/, "");
  if (!s || s === "index" || s === "home") return "index";
  return s.slice(0, 80);
}

/* ─────────────────────────── 봇 / 프리페치 제외 ─────────────────────────── */

var BOT_RE = /bot|crawl|spider|slurp|scrap|preview|prefetch|prerender|headless|lighthouse|pagespeed|monitor|uptime|pingdom|statuscake|datadog|newrelic|curl|wget|libwww|python-requests|python-urllib|aiohttp|httpx|go-http-client|java\/|okhttp|apache-httpclient|scrapy|phantomjs|puppeteer|playwright|selenium|facebookexternalhit|kakaotalk-scrap|yeti\/|daumoa|yandex|semrush|ahrefs|screaming|archive\.org|ia_archiver|feedfetcher|mediapartners|adsbot/i;

function looksLikeBot(request) {
  var ua = request.headers.get("user-agent") || "";
  if (!ua) return true;                       // UA 없는 요청은 브라우저 방문이 아니다
  if (BOT_RE.test(ua)) return true;
  var purpose = [
    request.headers.get("sec-purpose") || "",
    request.headers.get("purpose") || "",
    request.headers.get("x-purpose") || "",
    request.headers.get("x-moz") || ""
  ].join(" ");
  if (/prefetch|prerender|preview/i.test(purpose)) return true;
  return false;
}

/* ─────────────────────────── 이벤트 정규화 ─────────────────────────── */

function normEvent(body) {
  if (!body || typeof body !== "object") return null;
  var t = "";
  if (typeof body.type === "string") t = body.type.toLowerCase();
  else if (typeof body.t === "string") t = body.t.toLowerCase();
  t = t.trim();
  if (t === "coupang_click" || t === "buy_click" || t === "link_click") t = "click";
  if (t === "pageview" || t === "page_view" || t === "view") t = "visit";
  if (t !== "visit" && t !== "click") return null;

  var recipe = normRecipe(body.recipe || body.path || "");
  var item = t === "click" ? cleanText(body.item, 80) : "";
  var kind = t === "click" ? cleanText(body.kind, 24) : "";
  return { type: t, recipe: recipe, item: item, kind: kind };
}

/* ─────────────────────────── 하루치 문서 ─────────────────────────── */

function emptyDay(date) {
  return { date: date, visits: 0, clicks: 0, by_recipe: {}, by_item: {} };
}

function normalizeDay(raw, date) {
  var out = emptyDay(date);
  if (!raw || typeof raw !== "object") return out;
  out.visits = num(raw.visits);
  out.clicks = num(raw.clicks);
  var br = raw.by_recipe;
  if (br && typeof br === "object") {
    for (var k in br) {
      if (!has(br, k)) continue;
      var v = br[k];
      if (v && typeof v === "object") {
        out.by_recipe[k] = { visits: num(v.visits), clicks: num(v.clicks) };
      } else {
        out.by_recipe[k] = { visits: 0, clicks: num(v) };   // 예전 형식(숫자)도 받아 준다
      }
    }
  }
  var bi = raw.by_item;
  if (bi && typeof bi === "object") {
    for (var j in bi) {
      if (!has(bi, j)) continue;
      out.by_item[j] = num(bi[j]);
    }
  }
  return out;
}

function bumpRecipe(day, key, field) {
  if (!key) return;
  var row = has(day.by_recipe, key) ? day.by_recipe[key] : null;
  if (!row) {
    var count = 0;
    for (var k in day.by_recipe) { if (has(day.by_recipe, k)) count++; }
    if (count >= MAX_BY_RECIPE) return;    // 상한에 닿으면 합계만 센다
    row = { visits: 0, clicks: 0 };
    day.by_recipe[key] = row;
  }
  row[field] = num(row[field]) + 1;
}

function bumpItem(day, key) {
  if (!key) return;
  if (!has(day.by_item, key)) {
    var count = 0;
    for (var k in day.by_item) { if (has(day.by_item, k)) count++; }
    if (count >= MAX_BY_ITEM) return;
    day.by_item[key] = 0;
  }
  day.by_item[key] = num(day.by_item[key]) + 1;
}

function applyEvent(day, ev) {
  if (ev.type === "visit") {
    day.visits = num(day.visits) + 1;
    bumpRecipe(day, ev.recipe, "visits");
  } else {
    day.clicks = num(day.clicks) + 1;
    bumpRecipe(day, ev.recipe, "clicks");
    bumpItem(day, ev.item);
  }
}

/* ─────────────────────────── 요약(top 목록) ─────────────────────────── */

function topRecipes(day, limit) {
  var rows = [];
  for (var k in day.by_recipe) {
    if (!has(day.by_recipe, k)) continue;
    var r = day.by_recipe[k];
    rows.push({ recipe: k, visits: num(r.visits), clicks: num(r.clicks) });
  }
  rows.sort(function (a, b) {
    var ta = a.visits + a.clicks, tb = b.visits + b.clicks;
    if (tb !== ta) return tb - ta;
    if (b.clicks !== a.clicks) return b.clicks - a.clicks;
    return a.recipe < b.recipe ? -1 : (a.recipe > b.recipe ? 1 : 0);
  });
  return rows.slice(0, limit);
}

function topItems(day, limit) {
  var rows = [];
  for (var k in day.by_item) {
    if (!has(day.by_item, k)) continue;
    rows.push({ item: k, clicks: num(day.by_item[k]) });
  }
  rows.sort(function (a, b) {
    if (b.clicks !== a.clicks) return b.clicks - a.clicks;
    return a.item < b.item ? -1 : (a.item > b.item ? 1 : 0);
  });
  return rows.slice(0, limit);
}

function summarize(date, raw) {
  var day = normalizeDay(raw, date);
  var ctr = day.visits > 0 ? Math.round(day.clicks / day.visits * 1000) / 10 : 0;
  return {
    date: date,
    visits: day.visits,
    clicks: day.clicks,
    ctr: ctr,
    top_recipes: topRecipes(day, 5),
    top_items: topItems(day, 5)
  };
}

/* ─────────────────────────── POST /api/track ─────────────────────────── */

async function handleTrack(request, env) {
  if (request.method === "OPTIONS") return preflight();
  if (request.method !== "POST") {
    return jsonResponse({ ok: false, error: "method_not_allowed" }, 405);
  }

  if (looksLikeBot(request)) {
    /* 봇·프리페치도 200 으로 조용히 돌려보낸다(비콘 쪽은 응답을 보지 않는다) */
    return jsonResponse({ ok: true, stored: false, reason: "bot" });
  }

  var declared = parseInt(request.headers.get("content-length") || "0", 10);
  if (isFinite(declared) && declared > MAX_BODY) {
    return jsonResponse({ ok: false, error: "too_large" }, 413);
  }

  var text = "";
  try {
    text = await request.text();
  } catch (e) {
    return jsonResponse({ ok: false, error: "unreadable" }, 400);
  }
  if (text && text.length > MAX_BODY) text = text.slice(0, MAX_BODY);

  var body = null;
  try {
    body = JSON.parse(text || "{}");
  } catch (e) {
    return jsonResponse({ ok: false, error: "bad_json" }, 400);
  }

  var ev = normEvent(body);
  if (!ev) return jsonResponse({ ok: false, error: "bad_event" }, 400);

  if (!env || !env.STATS_KV) {
    return jsonResponse({ ok: true, stored: false, reason: "no_kv" });
  }

  var today = kstDateKey(Date.now());
  var key = STATS_PREFIX + today;

  try {
    var raw = null;
    try {
      raw = await env.STATS_KV.get(key, "json");
    } catch (e) {
      raw = null;                      // 저장값이 깨졌으면 새로 시작
    }
    var day = normalizeDay(raw, today);
    applyEvent(day, ev);
    await env.STATS_KV.put(key, JSON.stringify(day), { expirationTtl: KV_TTL });
    return jsonResponse({
      ok: true,
      stored: true,
      date: today,
      type: ev.type,
      visits: day.visits,
      clicks: day.clicks
    });
  } catch (e) {
    return jsonResponse({ ok: true, stored: false, reason: "kv_error" });
  }
}

/* ─────────────────────────── GET /api/stats ─────────────────────────── */

async function readDay(env, date) {
  try {
    var raw = await env.STATS_KV.get(STATS_PREFIX + date, "json");
    return raw;
  } catch (e) {
    return null;
  }
}

async function handleStats(request, env) {
  if (request.method === "OPTIONS") return preflight();
  if (request.method !== "GET" && request.method !== "HEAD") {
    return jsonResponse({ ok: false, error: "method_not_allowed" }, 405);
  }

  var url = new URL(request.url);
  var rawDays = url.searchParams.get("days");
  var n = parseInt(rawDays === null ? "" : rawDays, 10);
  if (!isFinite(n) || isNaN(n)) n = DEFAULT_DAYS;
  if (n < 1) n = 1;
  if (n > MAX_DAYS) n = MAX_DAYS;

  var connected = !!(env && env.STATS_KV);
  var today = kstDateKey(Date.now());
  var dates = [];
  for (var i = n - 1; i >= 0; i--) dates.push(shiftDateKey(today, -i));

  if (!connected) {
    return jsonResponse({
      ok: true,
      kv_connected: false,
      today: today,
      days: n,
      from: dates[0],
      to: dates[n - 1],
      totals: { visits: 0, clicks: 0, ctr: 0, active_days: 0 },
      series: []
    });
  }

  var docs = await Promise.all(dates.map(function (d) { return readDay(env, d); }));
  var series = dates.map(function (d, idx) { return summarize(d, docs[idx]); });

  var tv = 0, tc = 0, active = 0;
  for (var s = 0; s < series.length; s++) {
    tv += series[s].visits;
    tc += series[s].clicks;
    if (series[s].visits > 0 || series[s].clicks > 0) active++;
  }

  return jsonResponse({
    ok: true,
    kv_connected: true,
    today: today,
    days: n,
    from: dates[0],
    to: dates[n - 1],
    totals: {
      visits: tv,
      clicks: tc,
      ctr: tv > 0 ? Math.round(tc / tv * 1000) / 10 : 0,
      active_days: active
    },
    series: series
  });
}

/* ─────────────────────────── GET /api/health ─────────────────────────── */

async function handleHealth(env) {
  var connected = !!(env && env.STATS_KV);
  var out = { ok: true, kv_connected: connected, today: kstDateKey(Date.now()) };
  if (connected) {
    try {
      var raw = await env.STATS_KV.get(STATS_PREFIX + out.today, "json");
      var day = normalizeDay(raw, out.today);
      out.today_visits = day.visits;
      out.today_clicks = day.clicks;
    } catch (e) {
      out.kv_connected = false;
      out.reason = "kv_error";
    }
  }
  return jsonResponse(out);
}

/* ─────────────────────────── 엔트리 ─────────────────────────── */

export default {
  async fetch(request, env) {
    var url;
    try {
      url = new URL(request.url);
    } catch (e) {
      return new Response("Bad Request", { status: 400, headers: { "Content-Type": "text/plain; charset=utf-8" } });
    }

    var path = url.pathname.replace(/\/+$/, "") || "/";

    if (path === "/api/track") return handleTrack(request, env);
    if (path === "/api/stats") return handleStats(request, env);
    if (path === "/api/health") return handleHealth(env);

    /* 그 외 모든 요청은 기존 정적 사이트를 그대로 서빙한다 */
    try {
      return await env.ASSETS.fetch(request);
    } catch (e) {
      return new Response("Not Found", { status: 404, headers: { "Content-Type": "text/plain; charset=utf-8" } });
    }
  }
};
