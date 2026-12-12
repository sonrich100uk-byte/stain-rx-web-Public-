# -*- coding: utf-8 -*-
"""로컬 렌더링 검수: 모바일/데스크톱 스크린샷 + 가로 넘침 + 콘솔 오류 + 필터 동작."""
import os, sys, asyncio
from playwright.async_api import async_playwright

SITE = "/workspace/downloads/stain_rx_web"
OUT = "/workspace/tmp_preview/shots"
os.makedirs(OUT, exist_ok=True)

PAGES = [
    ("index", "index.html"),
    ("r26", "recipes/kimchi-container-stain.html"),
    ("r01", "recipes/heating-bill.html"),
    ("r22", "recipes/knit-pilling.html"),
]

VIEWPORTS = {"mobile": (390, 844, 2), "desktop": (1280, 900, 1)}


async def main():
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
                await page.goto("file://" + os.path.join(SITE, rel), wait_until="load")
                await page.wait_for_timeout(400)
                info = await page.evaluate("""() => {
                    const d = document.documentElement;
                    const over = [];
                    document.querySelectorAll('body *').forEach(el => {
                      const r = el.getBoundingClientRect();
                      if (r.width > 0 && r.right > d.clientWidth + 1.5) over.push(el.tagName + '.' + (el.className||'') + ' right=' + Math.round(r.right));
                    });
                    return {sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 6)};
                }""")
                full = await page.evaluate("document.documentElement.scrollHeight")
                await page.screenshot(path=f"{OUT}/{name}-{vp}.png", full_page=(name == "index"))
                print(f"{name}/{vp}: scrollW={info['sw']} clientW={info['cw']} overflow={len(info['over'])} h={full} errors={errors[:2]}")
                for o in info["over"]:
                    print("   overflow:", o)
                await page.close()
            await ctx.close()

        # 필터/검색 동작
        ctx = await browser.new_context(viewport={"width": 390, "height": 844})
        page = await ctx.new_page()
        await page.goto("file://" + os.path.join(SITE, "index.html"))
        await page.wait_for_timeout(300)
        total = await page.eval_on_selector_all("#grid .card", "els => els.length")
        await page.click('#catChips .chip[data-value="욕실"]')
        await page.wait_for_timeout(200)
        visible = await page.eval_on_selector_all("#grid .card", "els => els.filter(e => !e.hidden).length")
        print("카테고리 욕실:", visible, "/", total)
        await page.click('#catChips .chip[data-value="전체"]')
        await page.fill("#q", "볼펜")
        await page.wait_for_timeout(250)
        vis2 = await page.eval_on_selector_all("#grid .card", "els => els.filter(e => !e.hidden).length")
        print("검색 '볼펜':", vis2)
        await page.fill("#q", "없는검색어zz")
        await page.wait_for_timeout(200)
        empty = await page.eval_on_selector("#empty", "e => !e.hidden")
        print("빈 결과 안내 표시:", empty)
        await page.screenshot(path=f"{OUT}/index-filter.png")
        await browser.close()


asyncio.run(main())
