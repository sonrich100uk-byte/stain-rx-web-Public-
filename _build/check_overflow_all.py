# -*- coding: utf-8 -*-
"""전체 41페이지 가로 넘침 전수 검사(모바일 390)."""
import os, sys, asyncio, subprocess, time, glob
from playwright.async_api import async_playwright

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8766
VIEW = (int(sys.argv[1]) if len(sys.argv) > 1 else 390, 844)

PROBE = """() => {
  const d = document.documentElement;
  const over = [];
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > d.clientWidth + 1.5) over.push(el.tagName + '.' + (el.className || '') + ' right=' + Math.round(r.right));
  });
  const b = document.getElementById('cpBanner');
  return {sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 4),
          bannerOn: !!(b && b.classList.contains('cp-on'))};
}"""


async def main():
    rels = sorted(os.path.relpath(p, SITE) for p in glob.glob(os.path.join(SITE, "recipes", "*.html")))
    rels = ["index.html"] + rels
    proc = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                            cwd=SITE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)
    bad = 0
    on = 0
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            ctx = await browser.new_context(viewport={"width": VIEW[0], "height": VIEW[1]},
                                            is_mobile=(VIEW[0] < 500), has_touch=(VIEW[0] < 500))
            for rel in rels:
                page = await ctx.new_page()
                errs = []
                page.on("pageerror", lambda e: errs.append(str(e)))
                await page.goto(f"http://127.0.0.1:{PORT}/{rel}", wait_until="load")
                await page.wait_for_timeout(3000)
                info = await page.evaluate(PROBE)
                if info["bannerOn"]:
                    on += 1
                if info["sw"] > info["cw"] or info["over"] or errs:
                    bad += 1
                    print("!!", rel, info["sw"], info["cw"], info["over"], errs[:2])
                await page.close()
            await browser.close()
    finally:
        proc.terminate()
    print(f"검사 {len(rels)}페이지 @{VIEW[0]}px · 배너 렌더 {on} · 넘침/오류 {bad}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
