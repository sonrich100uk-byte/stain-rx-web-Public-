/* worker.js 동작 검증 (quickjs 드라이버 _build/test_worker.py 가 실행한다)
 *
 * 전역에 __worker__ (worker.js 의 export default 를 옮긴 것) 가 먼저 들어와 있어야 한다.
 * Cloudflare 의 Response / Headers / URL / Request 를 아주 얇게 흉내 내어
 * 실제 fetch 핸들러를 그대로 돌린다. 결과는 globalThis.__out__ 에 쌓인다.
 */

globalThis.__out__ = { pass: 0, fail: 0, lines: [] };

function check(cond, msg) {
  if (cond) { __out__.pass++; __out__.lines.push("PASS " + msg); }
  else { __out__.fail++; __out__.lines.push("FAIL " + msg); }
}

function eq(a, b) { return JSON.stringify(a) === JSON.stringify(b); }

/* ── 최소 폴리필 ── */
function Headers(obj) {
  this._h = {};
  if (obj) { for (var k in obj) { if (Object.prototype.hasOwnProperty.call(obj, k)) this._h[String(k).toLowerCase()] = String(obj[k]); } }
}
Headers.prototype.get = function (k) { var v = this._h[String(k).toLowerCase()]; return v === undefined ? null : v; };
Headers.prototype.set = function (k, v) { this._h[String(k).toLowerCase()] = String(v); };

function Response(body, init) {
  init = init || {};
  this.body = body;
  this.status = init.status === undefined ? 200 : init.status;
  this.headers = new Headers(init.headers || {});
  this.ok = this.status >= 200 && this.status < 300;
}
Response.prototype.text = async function () { return this.body === null || this.body === undefined ? "" : String(this.body); };
Response.prototype.json = async function () { return JSON.parse(this.body); };

function URL(u) {
  var m = String(u).match(/^([a-zA-Z][a-zA-Z0-9+.-]*:)?\/\/([^\/?#]*)([^?#]*)(\?[^#]*)?(#.*)?$/);
  this.href = String(u);
  this.protocol = m && m[1] ? m[1] : "https:";
  this.host = m ? m[2] : "";
  this.pathname = (m && m[3]) || "/";
  var q = m && m[4] ? m[4].replace(/^\?/, "") : "";
  var params = {};
  if (q) {
    q.split("&").forEach(function (pair) {
      if (!pair) return;
      var i = pair.indexOf("=");
      var k = i < 0 ? pair : pair.slice(0, i);
      var v = i < 0 ? "" : pair.slice(i + 1);
      params[decodeURIComponent(k)] = decodeURIComponent(v);
    });
  }
  this.search = q ? "?" + q : "";
  this.searchParams = {
    get: function (k) { return Object.prototype.hasOwnProperty.call(params, k) ? params[k] : null; },
    has: function (k) { return Object.prototype.hasOwnProperty.call(params, k); }
  };
}

function mkRequest(method, url, opts) {
  opts = opts || {};
  var hs = opts.headers || {};
  return {
    method: method,
    url: url,
    headers: {
      get: function (k) {
        var kk = String(k).toLowerCase();
        for (var h in hs) { if (Object.prototype.hasOwnProperty.call(hs, h) && String(h).toLowerCase() === kk) return hs[h]; }
        return null;
      }
    },
    text: async function () { return opts.body === undefined || opts.body === null ? "" : String(opts.body); },
    json: async function () { return JSON.parse(opts.body); }
  };
}

function mkKV(seed) {
  var map = seed || {};
  return {
    _map: map,
    get: async function (key, type) {
      if (!Object.prototype.hasOwnProperty.call(map, key)) return null;
      var v = map[key];
      if (type === "json") return typeof v === "string" ? JSON.parse(v) : v;
      return typeof v === "string" ? v : JSON.stringify(v);
    },
    put: async function (key, val) { map[key] = String(val); }
  };
}

var ASSETS_SEEN = [];
var ASSETS = {
  fetch: async function (req) {
    ASSETS_SEEN.push(req.url);
    return new Response("<html>static " + req.url + "</html>", { status: 200, headers: { "content-type": "text/html; charset=utf-8" } });
  }
};

var UA_BROWSER = "Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36";
var BASE = "https://stain-rx-web.1min-salim-kr.workers.dev";

function todayKst() { return new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10); }
function shiftKey(key, delta) {
  var d = new Date(key + "T00:00:00Z");
  d.setUTCDate(d.getUTCDate() + delta);
  return d.toISOString().slice(0, 10);
}

async function run() {
  var W = globalThis.__worker__;
  var TODAY = todayKst();

  /* 1) 정적 파일은 그대로 흘려보낸다 */
  var r = await W.fetch(mkRequest("GET", BASE + "/recipes/sink-drain-clog.html", { headers: { "user-agent": UA_BROWSER } }), { ASSETS: ASSETS });
  var body = await r.text();
  check(r.status === 200 && body.indexOf("static") >= 0, "정적 요청은 ASSETS.fetch 로 전달 (" + body + ")");
  check(ASSETS_SEEN.length === 1, "ASSETS 호출 1회");

  r = await W.fetch(mkRequest("GET", BASE + "/", { headers: { "user-agent": UA_BROWSER } }), { ASSETS: ASSETS });
  check(r.status === 200, "홈(/)도 정적 자산으로 서빙");

  /* 2) KV 없음 → no_kv */
  var noKvEnv = { ASSETS: ASSETS };
  r = await W.fetch(mkRequest("POST", BASE + "/api/track", {
    headers: { "user-agent": UA_BROWSER, "content-type": "application/json" },
    body: JSON.stringify({ type: "visit", recipe: "sink-drain-clog" })
  }), noKvEnv);
  var j = await r.json();
  check(j.ok === true && j.stored === false && j.reason === "no_kv", "KV 미바인딩 → {ok:true, stored:false, reason:no_kv} : " + JSON.stringify(j));

  /* 3) 방문 누적 */
  var kv = mkKV({});
  var env = { ASSETS: ASSETS, STATS_KV: kv };
  r = await W.fetch(mkRequest("POST", BASE + "/api/track", {
    headers: { "user-agent": UA_BROWSER, "content-type": "application/json" },
    body: JSON.stringify({ type: "visit", recipe: "sink-drain-clog" })
  }), env);
  j = await r.json();
  check(j.ok === true && j.stored === true && j.date === TODAY, "방문 저장 (date=" + j.date + ")");
  var key = "stats:" + TODAY;
  var doc = JSON.parse(kv._map[key]);
  check(doc.visits === 1 && doc.clicks === 0, "KV 하루치 visits=1 : " + JSON.stringify(doc));
  check(doc.by_recipe["sink-drain-clog"].visits === 1, "by_recipe 에 회차 누적");

  /* 4) 클릭 누적 + 품목 */
  r = await W.fetch(mkRequest("POST", BASE + "/api/track", {
    headers: { "user-agent": UA_BROWSER },
    body: JSON.stringify({ type: "click", recipe: "sink-drain-clog", item: "굵은 빨대", kind: "short" })
  }), env);
  j = await r.json();
  doc = JSON.parse(kv._map[key]);
  check(j.stored === true && doc.clicks === 1, "클릭 저장 clicks=1");
  check(doc.by_item["굵은 빨대"] === 1, "by_item 에 품목 누적");
  check(doc.by_recipe["sink-drain-clog"].clicks === 1, "by_recipe 클릭 누적");

  /* 5) 예전 형식(t: coupang_click)·경로 형태 recipe 도 받아 준다 */
  r = await W.fetch(mkRequest("POST", BASE + "/api/track", {
    headers: { "user-agent": UA_BROWSER },
    body: JSON.stringify({ t: "coupang_click", recipe: "/recipes/burnt-pot.html", item: "베이킹소다" })
  }), env);
  j = await r.json();
  doc = JSON.parse(kv._map[key]);
  check(j.stored === true && doc.by_recipe["burnt-pot"].clicks === 1, "예전 형식·경로 slug 정규화 : " + JSON.stringify(doc.by_recipe));

  /* 6) 봇 UA / 프리페치 헤더 제외 */
  r = await W.fetch(mkRequest("POST", BASE + "/api/track", {
    headers: { "user-agent": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)" },
    body: JSON.stringify({ type: "visit", recipe: "index" })
  }), env);
  j = await r.json();
  check(j.stored === false && j.reason === "bot", "Googlebot 제외");
  r = await W.fetch(mkRequest("POST", BASE + "/api/track", {
    headers: { "user-agent": UA_BROWSER, "sec-purpose": "prefetch" },
    body: JSON.stringify({ type: "visit", recipe: "index" })
  }), env);
  j = await r.json();
  check(j.stored === false && j.reason === "bot", "Sec-Purpose: prefetch 제외");
  r = await W.fetch(mkRequest("POST", BASE + "/api/track", {
    headers: { "user-agent": "" },
    body: JSON.stringify({ type: "visit", recipe: "index" })
  }), env);
  j = await r.json();
  check(j.stored === false && j.reason === "bot", "UA 없는 요청 제외");
  doc = JSON.parse(kv._map[key]);
  check(doc.visits === 1, "봇 요청은 카운터에 영향 없음");

  /* 7) 잘못된 본문 */
  r = await W.fetch(mkRequest("POST", BASE + "/api/track", {
    headers: { "user-agent": UA_BROWSER }, body: "{not json"
  }), env);
  check(r.status === 400, "깨진 JSON → 400 (" + r.status + ")");
  r = await W.fetch(mkRequest("POST", BASE + "/api/track", {
    headers: { "user-agent": UA_BROWSER }, body: JSON.stringify({ type: "hack", recipe: "index" })
  }), env);
  j = await r.json();
  check(r.status === 400 && j.error === "bad_event", "허용되지 않은 type → 400 bad_event");

  /* 8) 메서드 */
  r = await W.fetch(mkRequest("GET", BASE + "/api/track", { headers: { "user-agent": UA_BROWSER } }), env);
  check(r.status === 405, "GET /api/track → 405");
  r = await W.fetch(mkRequest("OPTIONS", BASE + "/api/track", { headers: { "user-agent": UA_BROWSER } }), env);
  check(r.status === 204 && r.headers.get("access-control-allow-origin") === "*", "OPTIONS 프리플라이트 204 + CORS");

  /* 9) /api/stats : 7일 시리즈 */
  var seed = {};
  seed["stats:" + TODAY] = JSON.stringify({
    date: TODAY, visits: 10, clicks: 3,
    by_recipe: { "sink-drain-clog": { visits: 6, clicks: 2 }, "burnt-pot": { visits: 4, clicks: 1 } },
    by_item: { "굵은 빨대": 2, "베이킹소다": 1 }
  });
  seed["stats:" + shiftKey(TODAY, -1)] = JSON.stringify({ date: shiftKey(TODAY, -1), visits: 5, clicks: 1, by_recipe: {}, by_item: {} });
  var kv2 = mkKV(seed);
  var env2 = { ASSETS: ASSETS, STATS_KV: kv2 };
  r = await W.fetch(mkRequest("GET", BASE + "/api/stats?days=7", { headers: { "user-agent": UA_BROWSER } }), env2);
  j = await r.json();
  check(r.status === 200 && j.kv_connected === true, "stats: kv_connected=true");
  check(j.series.length === 7, "기본 7일 시리즈 (실제 " + j.series.length + ")");
  check(j.series[6].date === TODAY && j.series[6].visits === 10, "마지막 항목이 오늘");
  check(j.series[5].visits === 5, "어제 값 반영");
  check(j.series[0].visits === 0, "데이터 없는 날은 0");
  check(eq(j.totals, { visits: 15, clicks: 4, ctr: 26.7, active_days: 2 }), "totals 합계 : " + JSON.stringify(j.totals));
  check(j.series[6].top_items[0].item === "굵은 빨대" && j.series[6].top_items[0].clicks === 2, "top_items 정렬");
  check(j.series[6].top_recipes[0].recipe === "sink-drain-clog", "top_recipes 정렬");
  check(r.headers.get("access-control-allow-origin") === "*", "stats CORS 헤더");
  check((r.headers.get("cache-control") || "").indexOf("no-store") >= 0, "stats no-store");

  /* 9-1) 미니앱 백엔드(app.py)가 읽는 키가 그대로 있는지 — 두 코드의 계약 */
  var need = ["ok", "kv_connected", "today", "days", "totals", "series"];
  var missing = need.filter(function (k) { return !(k in j); });
  check(missing.length === 0, "stats 응답 최상위 키: " + (missing.length ? "빠짐 " + missing : "전부 있음"));
  var tkeys = ["visits", "clicks", "ctr", "active_days"];
  check(tkeys.every(function (k) { return k in j.totals; }), "totals 키 4개");
  var row = j.series[j.series.length - 1];
  var rkeys = ["date", "visits", "clicks", "ctr", "top_recipes", "top_items"];
  check(rkeys.every(function (k) { return k in row; }), "일별 행 키 6개");
  check(row.top_items.length > 0 && "item" in row.top_items[0] && "clicks" in row.top_items[0], "top_items[].item/clicks");
  check(row.top_recipes.length > 0 && "recipe" in row.top_recipes[0], "top_recipes[].recipe");

  /* 10) days 클램프 */
  r = await W.fetch(mkRequest("GET", BASE + "/api/stats?days=99", { headers: { "user-agent": UA_BROWSER } }), env2);
  j = await r.json();
  check(j.series.length === 14, "days=99 → 14일 상한 (" + j.series.length + ")");
  r = await W.fetch(mkRequest("GET", BASE + "/api/stats?days=abc", { headers: { "user-agent": UA_BROWSER } }), env2);
  j = await r.json();
  check(j.series.length === 7, "days=abc → 기본 7일");
  r = await W.fetch(mkRequest("GET", BASE + "/api/stats?days=0", { headers: { "user-agent": UA_BROWSER } }), env2);
  j = await r.json();
  check(j.series.length === 1, "days=0 → 1일");
  r = await W.fetch(mkRequest("GET", BASE + "/api/stats?days=1", { headers: { "user-agent": UA_BROWSER } }), env2);
  j = await r.json();
  check(j.series.length === 1 && j.series[0].visits === 10, "days=1 → 오늘만");

  /* 11) KV 없을 때 stats */
  r = await W.fetch(mkRequest("GET", BASE + "/api/stats", { headers: { "user-agent": UA_BROWSER } }), noKvEnv);
  j = await r.json();
  check(j.kv_connected === false && j.series.length === 0 && j.totals.visits === 0, "KV 없음 → kv_connected:false, series []");

  /* 12) 알 수 없는 API 경로는 정적 자산으로 */
  r = await W.fetch(mkRequest("GET", BASE + "/api/unknown", { headers: { "user-agent": UA_BROWSER } }), env);
  check(r.status === 200 && (await r.text()).indexOf("static") >= 0, "그 외 /api/* 도 ASSETS 로 위임");

  /* 13) health */
  r = await W.fetch(mkRequest("GET", BASE + "/api/health", { headers: { "user-agent": UA_BROWSER } }), env2);
  j = await r.json();
  check(j.kv_connected === true && j.today === TODAY, "health: kv_connected/오늘 날짜");

  /* 14) 깨진 KV 값이어도 죽지 않는다 */
  var kv3 = mkKV({});
  kv3._map["stats:" + TODAY] = "{{{ broken";
  var env3 = { ASSETS: ASSETS, STATS_KV: kv3 };
  r = await W.fetch(mkRequest("POST", BASE + "/api/track", {
    headers: { "user-agent": UA_BROWSER }, body: JSON.stringify({ type: "visit", recipe: "index" })
  }), env3);
  j = await r.json();
  check(j.stored === true, "깨진 저장값이면 새로 시작해 저장");
  r = await W.fetch(mkRequest("GET", BASE + "/api/stats?days=1", { headers: { "user-agent": UA_BROWSER } }), env3);
  j = await r.json();
  check(r.status === 200, "깨진 저장값이어도 stats 는 정상 응답");

  /* 15) 연속 방문 20회 카운트 */
  var kv4 = mkKV({});
  var env4 = { ASSETS: ASSETS, STATS_KV: kv4 };
  for (var i = 0; i < 20; i++) {
    await W.fetch(mkRequest("POST", BASE + "/api/track", {
      headers: { "user-agent": UA_BROWSER },
      body: JSON.stringify({ type: i % 2 ? "visit" : "click", recipe: "index", item: "테스트" })
    }), env4);
  }
  var d4 = JSON.parse(kv4._map["stats:" + TODAY]);
  check(d4.visits === 10 && d4.clicks === 10, "20회 누적 (방문 " + d4.visits + " / 클릭 " + d4.clicks + ")");
}

run();
