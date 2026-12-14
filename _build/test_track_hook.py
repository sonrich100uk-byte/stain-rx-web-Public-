# -*- coding: utf-8 -*-
"""클릭·방문 추적 훅 검증

- data-track 속성·localStorage 카운터·이동 방해 없음
- 페이지 진입 시 방문 1회(/api/track, type=visit) 전송, 같은 탭 새로고침은 중복 없음
- 클릭 시 {type:"click", recipe, item, kind} 전송
- 엔드포인트를 끄면(window.SALIM_TRACK_ENDPOINT = "") 요청 0건, 기록은 계속
- /api/track 이 404 여도 페이지 오류 없음
"""
import os, sys, asyncio, json, threading, functools, http.server
from playwright.async_api import async_playwright

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "recipes/sink-drain-clog.html"
PORT = 8765


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SITE)
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


async def main():
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + msg)
        if not cond:
            ok = False

    srv = serve()
    base = f"http://127.0.0.1:{PORT}/"
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context()
        page = await ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(base + PAGE)

        # 1) 속성 확인
        info = await page.evaluate("""() => {
          const as = [...document.querySelectorAll('a[data-track-item]')];
          return {
            n: as.length,
            hrefs: as.map(a => a.getAttribute('href')),
            recipes: [...new Set(as.map(a => a.dataset.trackRecipe))],
            kinds: as.map(a => a.dataset.trackKind),
            names: as.map(a => a.dataset.trackItem),
            endpoint: window.SALIM_TRACK_ENDPOINT
          };
        }""")
        check(info["n"] > 0, f"data-track-item 앵커 {info['n']}개")
        check(info["recipes"] == ["sink-drain-clog"], f"data-track-recipe = {info['recipes']}")
        check(all("coupang.com" in h for h in info["hrefs"]), "모든 추적 앵커가 쿠팡 주소")
        check(info["endpoint"] == "/api/track", f"엔드포인트 기본 활성 = {info['endpoint']}")

        # 2) 이동을 막고 클릭 → localStorage 기록 (capture 리스너가 먼저 돎)
        await page.evaluate("""() => {
          document.addEventListener('click', e => e.preventDefault(), false);
        }""")
        await page.click("a[data-track-item]")
        await page.click("a[data-track-item]")
        store = await page.evaluate("""() => {
          const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); o[k] = localStorage.getItem(k); }
          return o;
        }""")
        keys = [k for k in store if k.startswith("salim:coupang:")]
        check(any(k.endswith(":total") and store[k] == "2" for k in keys), f"총 클릭 카운터 2회 기록: {sorted(keys)}")
        check(any(":recipe:sink-drain-clog" in k for k in keys), "회차별 카운터 기록")

        # 3) 엔드포인트가 켜진 상태: 클릭 페이로드가 /api/track 으로 도착(404 여도 조용히 지나감)
        reqs = []

        async def handler(route):
            reqs.append({"url": route.request.url, "body": route.request.post_data})
            await route.fulfill(status=404, body="nope")

        await page.route("**/api/track", handler)
        await page.click("a[data-track-item]")
        await page.wait_for_timeout(600)
        store2 = await page.evaluate("() => localStorage.getItem('salim:coupang:total')")
        check(store2 == "3", f"엔드포인트 켠 뒤에도 카운터 증가 ({store2})")
        click_reqs = [r for r in reqs if r["body"] and "click" in r["body"]]
        check(len(click_reqs) >= 1, f"클릭 훅이 /api/track 으로 전송(404 허용) 요청 수={len(click_reqs)}")
        if click_reqs:
            payload = json.loads(click_reqs[0]["body"])
            check(payload.get("type") == "click" and payload.get("recipe") == "sink-drain-clog",
                  f"클릭 페이로드 = {payload.get('type')} / {payload.get('recipe')} / {payload.get('item')}")
            check(payload.get("item") and payload.get("kind") in ("short", "search"),
                  f"품목·종류 포함 = {payload.get('item')} / {payload.get('kind')}")
        check(not errors, f"페이지 오류 없음: {errors}")

        # 4) 새 탭 진입 → 방문 1회 전송, 새로고침은 중복 없음
        page2 = await ctx.new_page()
        seen = []

        async def handler2(route):
            seen.append({"url": route.request.url, "body": route.request.post_data})
            await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"stored":true}')

        await page2.route("**/api/track", handler2)
        errs2 = []
        page2.on("pageerror", lambda e: errs2.append(str(e)))
        await page2.goto(base + PAGE)
        await page2.wait_for_timeout(500)
        visit_reqs = [r for r in seen if r["body"] and '"visit"' in r["body"]]
        check(len(visit_reqs) == 1, f"진입 시 방문 1회 전송 (실제 {len(visit_reqs)}건)")
        if visit_reqs:
            vp = json.loads(visit_reqs[0]["body"])
            check(vp.get("type") == "visit" and vp.get("recipe") == "sink-drain-clog",
                  f"방문 페이로드 = {vp.get('type')} / {vp.get('recipe')}")

        await page2.reload()
        await page2.wait_for_timeout(400)
        visit_reqs2 = [r for r in seen if r["body"] and '"visit"' in r["body"]]
        check(len(visit_reqs2) == 1, f"같은 탭 새로고침은 방문 중복 없음 (실제 {len(visit_reqs2)}건)")

        # 5) 홈(index)도 방문을 보낸다
        page3 = await ctx.new_page()
        seen3 = []

        async def handler3(route):
            seen3.append(route.request.post_data or "")
            await route.fulfill(status=200, content_type="application/json", body="{}")

        await page3.route("**/api/track", handler3)
        await page3.goto(base + "index.html")
        await page3.wait_for_timeout(500)
        home_visits = [b for b in seen3 if '"visit"' in b]
        check(len(home_visits) == 1, f"홈 진입 방문 1회 (실제 {len(home_visits)}건)")
        if home_visits:
            check(json.loads(home_visits[0]).get("recipe") == "index", f"홈 recipe=index ({json.loads(home_visits[0]).get('recipe')})")

        # 6) 엔드포인트를 끄면 요청 0건, 로컬 기록은 계속
        page4 = await ctx.new_page()
        reqs4 = []

        async def handler4(route):
            reqs4.append(route.request.url)
            await route.fulfill(status=200, body="{}")

        await page4.route("**/api/track", handler4)
        await page4.goto(base + PAGE)
        await page4.wait_for_timeout(300)
        before = len(reqs4)
        await page4.evaluate("() => { window.SALIM_TRACK_ENDPOINT = ''; }")
        await page4.evaluate("() => document.addEventListener('click', e => e.preventDefault(), false)")
        await page4.click("a[data-track-item]")
        await page4.wait_for_timeout(300)
        check(len(reqs4) == before, f"엔드포인트를 끄면 클릭 전송 없음 ({before} → {len(reqs4)})")
        total4 = await page4.evaluate("() => localStorage.getItem('salim:coupang:total')")
        check(total4 is not None and int(total4) >= 1, f"엔드포인트가 없어도 로컬 기록은 남음 ({total4})")
        check(not errs2, f"진입·새로고침 페이지 오류 없음: {errs2}")

        await b.close()
    srv.shutdown()
    print("\nRESULT:", "OK" if ok else "HAS FAILURES")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
