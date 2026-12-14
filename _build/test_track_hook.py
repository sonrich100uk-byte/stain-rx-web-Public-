# -*- coding: utf-8 -*-
"""클릭 추적 훅 검증: data-track 속성·localStorage 카운터·/api/track 훅·이동 방해 없음."""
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
            names: as.map(a => a.dataset.trackItem)
          };
        }""")
        check(info["n"] > 0, f"data-track-item 앵커 {info['n']}개")
        check(info["recipes"] == ["sink-drain-clog"], f"data-track-recipe = {info['recipes']}")
        check(all("coupang.com" in h for h in info["hrefs"]), "모든 추적 앵커가 쿠팡 주소")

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

        # 3) 엔드포인트를 켰을 때: /api/track 이 404 여도 예외 없이 조용히 지나가는지
        reqs = []

        async def handler(route):
            reqs.append(route.request.url)
            await route.fulfill(status=404, body="nope")

        await page.route("**/api/track", handler)
        await page.evaluate("() => { window.SALIM_TRACK_ENDPOINT = '/api/track'; }")
        await page.click("a[data-track-item]")
        await page.wait_for_timeout(600)
        store2 = await page.evaluate("() => localStorage.getItem('salim:coupang:total')")
        check(store2 == "3", f"엔드포인트 켠 뒤에도 카운터 증가 ({store2})")
        check(len(reqs) >= 1, f"훅 전송 시도가 /api/track 으로 도착(404 허용) 요청 수={len(reqs)}")
        check(not errors, f"페이지 오류 없음: {errors}")

        # 4) 엔드포인트가 없을 때는 요청 0건
        page2 = await ctx.new_page()
        reqs2 = []
        page2.on("request", lambda r: reqs2.append(r.url) if "/api/track" in r.url else None)
        await page2.goto(base + PAGE)
        await page2.evaluate("() => document.addEventListener('click', e => e.preventDefault(), false)")
        await page2.click("a[data-track-item]")
        await page2.wait_for_timeout(300)
        check(len(reqs2) == 0, f"기본 상태(엔드포인트 없음) 요청 0건: {len(reqs2)}")

        await b.close()
    srv.shutdown()
    print("\nRESULT:", "OK" if ok else "HAS FAILURES")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
