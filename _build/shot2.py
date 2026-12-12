# -*- coding: utf-8 -*-
import os, asyncio
from playwright.async_api import async_playwright

SITE = "/workspace/downloads/stain_rx_web"
OUT = "/workspace/tmp_preview/shots"
os.makedirs(OUT, exist_ok=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        m = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page = await m.new_page()
        await page.goto("file://" + SITE + "/index.html")
        await page.wait_for_timeout(400)
        await page.screenshot(path=f"{OUT}/d-index-m-top.png")
        await page.evaluate("window.scrollTo(0, 620)")
        await page.wait_for_timeout(300)
        await page.screenshot(path=f"{OUT}/d-index-m-cards.png")
        await page.click('#grpChips .chip[data-value="급할 때"]')
        await page.evaluate("window.scrollTo(0, 620)")
        await page.wait_for_timeout(300)
        await page.screenshot(path=f"{OUT}/d-index-m-filter.png")

        page2 = await m.new_page()
        await page2.goto("file://" + SITE + "/recipes/kimchi-container-stain.html")
        await page2.wait_for_timeout(400)
        await page2.screenshot(path=f"{OUT}/d-recipe-m-top.png")
        await page2.evaluate("window.scrollTo(0, 900)")
        await page2.wait_for_timeout(300)
        await page2.screenshot(path=f"{OUT}/d-recipe-m-mid.png")
        await page2.evaluate("window.scrollTo(0, 2100)")
        await page2.wait_for_timeout(300)
        await page2.screenshot(path=f"{OUT}/d-recipe-m-kit.png")
        await page2.evaluate("window.scrollTo(0, 3100)")
        await page2.wait_for_timeout(300)
        await page2.screenshot(path=f"{OUT}/d-recipe-m-faq.png")

        d = await b.new_context(viewport={"width": 1280, "height": 900})
        p3 = await d.new_page()
        await p3.goto("file://" + SITE + "/index.html")
        await p3.wait_for_timeout(400)
        await p3.screenshot(path=f"{OUT}/d-index-d-top.png")
        await p3.evaluate("window.scrollTo(0, 700)")
        await p3.wait_for_timeout(300)
        await p3.screenshot(path=f"{OUT}/d-index-d-cards.png")
        p4 = await d.new_page()
        await p4.goto("file://" + SITE + "/recipes/kimchi-container-stain.html")
        await p4.wait_for_timeout(400)
        await p4.screenshot(path=f"{OUT}/d-recipe-d-top.png")
        await p4.evaluate("window.scrollTo(0, 800)")
        await p4.wait_for_timeout(300)
        await p4.screenshot(path=f"{OUT}/d-recipe-d-mid.png")
        await b.close()

asyncio.run(main())
