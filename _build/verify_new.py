# -*- coding: utf-8 -*-
"""029~032화 추가 검수: 카드 수·필터·검색·신규 페이지 렌더·이미지 로드."""
import os, asyncio
from playwright.async_api import async_playwright

SITE = "/workspace/downloads/stain_rx_web"
OUT = "/workspace/tmp_preview/shots_new"
os.makedirs(OUT, exist_ok=True)

NEW = ["suede-water-stain", "humidifier-pink-biofilm", "wool-knit-shrink", "freezer-frost"]


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True)
        page = await ctx.new_page()
        errs = []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto("file://" + os.path.join(SITE, "index.html"), wait_until="load")
        await page.wait_for_timeout(400)

        cards = await page.eval_on_selector_all("#grid .card", "e => e.length")
        print("index 카드:", cards, "| 콘솔오류:", errs)

        # 카드 이미지 로드 확인
        broken = await page.evaluate("""() => Array.from(document.querySelectorAll('#grid .card img'))
            .filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src'))""")
        print("카드 이미지 깨짐:", broken)

        # 신규 카드 노출/링크
        for slug in NEW:
            n = await page.eval_on_selector_all(f'#grid .card[href="recipes/{slug}.html"]', "e => e.length")
            print("카드 존재", slug, n)

        # 필터
        for cat in ["주방", "욕실", "세탁·의류", "생활"]:
            await page.click(f'#catChips .chip[data-value="{cat}"]')
            await page.wait_for_timeout(120)
            v = await page.eval_on_selector_all("#grid .card", "e => e.filter(x => !x.hidden).length")
            print("필터", cat, v)
        await page.click('#catChips .chip[data-value="전체"]')
        for grp in ["급할 때", "담가두기", "주말 정비"]:
            await page.click(f'#grpChips .chip[data-value="{grp}"]')
            await page.wait_for_timeout(120)
            v = await page.eval_on_selector_all("#grid .card", "e => e.filter(x => !x.hidden).length")
            print("상황", grp, v)
        await page.click('#grpChips .chip[data-value="전체"]')

        # 검색
        for kw in ["어그부츠", "스웨이드", "가습기", "구연산", "니트", "성에", "냉동실", "린스", "없는검색어zz"]:
            await page.fill("#q", kw)
            await page.wait_for_timeout(150)
            v = await page.eval_on_selector_all("#grid .card", "e => e.filter(x => !x.hidden).map(x => x.getAttribute('href'))")
            print(f"검색 {kw}: {len(v)} {[x.split('/')[-1] for x in v]}")
        empty = await page.eval_on_selector("#empty", "e => !e.hidden")
        print("빈 결과 안내:", empty)
        await page.fill("#q", "")
        await page.wait_for_timeout(150)
        await page.screenshot(path=f"{OUT}/index-mobile.png", full_page=True)

        # 신규 상세 페이지
        for slug in NEW:
            pg = await ctx.new_page()
            e2 = []
            pg.on("console", lambda m: e2.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: e2.append(str(e)))
            await pg.goto("file://" + os.path.join(SITE, "recipes", slug + ".html"), wait_until="load")
            await pg.wait_for_timeout(300)
            info = await pg.evaluate("""() => {
                const d = document.documentElement;
                const over = [];
                document.querySelectorAll('body *').forEach(el => {
                  const r = el.getBoundingClientRect();
                  if (r.width > 0 && r.right > d.clientWidth + 1.5) over.push(el.tagName + '.' + (el.className || ''));
                });
                const im = document.querySelector('.hero-img img');
                return {
                  sw: d.scrollWidth, cw: d.clientWidth, over: over.slice(0, 5),
                  img: im ? [im.complete, im.naturalWidth] : null,
                  h2: Array.from(document.querySelectorAll('.section h2')).length,
                  kit: document.querySelectorAll('.kit-item').length,
                  faq: document.querySelectorAll('.faq details').length,
                  rel: document.querySelectorAll('.related a').length,
                  ratio: (document.querySelector('.ratio .v') || {}).textContent || '',
                  warn: document.querySelectorAll('.warnbox li').length,
                };
            }""")
            print(slug, info, "| 오류:", e2)
            await pg.screenshot(path=f"{OUT}/{slug}-mobile.png", full_page=True)
            await pg.close()

        await b.close()


asyncio.run(main())
