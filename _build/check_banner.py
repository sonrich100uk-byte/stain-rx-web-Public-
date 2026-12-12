# -*- coding: utf-8 -*-
"""쿠팡 파트너스 배너 검수: 가로 넘침 0 + 배너/대가성 문구 렌더 확인.

로컬 http 서버로 서빙한 뒤 모바일(390) / 데스크톱(1280)에서 확인한다.
실행: python3 _build/check_banner.py [base_url]
"""
import os, sys, asyncio, subprocess, time
from playwright.async_api import async_playwright

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "/workspace/tmp_banner/shots"
os.makedirs(OUT, exist_ok=True)
PORT = 8765
BASE = sys.argv[1] if len(sys.argv) > 1 else None

PAGES = [
    ("index", "index.html"),
    ("r26", "recipes/kimchi-container-stain.html"),
    ("r40", "recipes/black-coat-lint.html"),
]
VIEWPORTS = {"mobile": (390, 844, 2), "desktop": (1280, 900, 1)}

PROBE = """() => {
  const d = document.documentElement;
  const over = [];
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > d.clientWidth + 1.5) over.push(el.tagName + '.' + (el.className || '') + ' right=' + Math.round(r.right));
  });
  const b = document.getElementById('cpBanner');
  const ins = document.querySelector('#cpSlot ins');
  const fr = document.querySelector('#cpSlot iframe');
  const stage = document.getElementById('cpStage');
  return {
    sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 6),
    bannerOn: !!(b && b.classList.contains('cp-on')),
    bannerVisible: !!(b && b.getBoundingClientRect().height > 0),
    insDisplay: ins ? ins.style.display : null,
    iframeW: fr ? fr.getAttribute('width') : null,
    iframeH: fr ? fr.getAttribute('height') : null,
    iframeShownW: fr ? Math.round(fr.getBoundingClientRect().width) : 0,
    stageH: stage ? Math.round(stage.getBoundingClientRect().height) : 0,
    disclosure: (document.querySelector('#cpBanner .cp-disclosure') || {}).textContent || '',
  };
}"""


async def main():
    proc = None
    base = BASE
    if not base:
        proc = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                                cwd=SITE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.2)
        base = f"http://127.0.0.1:{PORT}/"
    print("base:", base)
    bad = 0
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            for vp, (w, h, dpr) in VIEWPORTS.items():
                ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr,
                                                is_mobile=(vp == "mobile"), has_touch=(vp == "mobile"))
                for name, rel in PAGES:
                    page = await ctx.new_page()
                    errors = []
                    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    await page.goto(base + rel, wait_until="load")
                    await page.wait_for_timeout(6000)
                    info = await page.evaluate(PROBE)
                    ok = info["sw"] <= info["cw"] and not info["over"] and not errors
                    if not ok:
                        bad += 1
                    print(f"{name}/{vp}: scrollW={info['sw']} clientW={info['cw']} overflow={len(info['over'])} "
                          f"bannerOn={info['bannerOn']} visible={info['bannerVisible']} ins={info['insDisplay']} "
                          f"iframe={info['iframeW']}x{info['iframeH']} shownW={info['iframeShownW']} "
                          f"stageH={info['stageH']} errors={errors[:2]}")
                    for o in info["over"]:
                        print("   overflow:", o)
                    print("   disclosure:", info["disclosure"])
                    if name in ("r26", "index"):
                        await page.locator("#cpBanner").scroll_into_view_if_needed()
                        await page.wait_for_timeout(300)
                        await page.screenshot(path=f"{OUT}/{name}-{vp}-banner.png")
                    await page.close()
                await ctx.close()
            await browser.close()
    finally:
        if proc:
            proc.terminate()
    print("\n가로 넘침/오류 문제 페이지:", bad)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
