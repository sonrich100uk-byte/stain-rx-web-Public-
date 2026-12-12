# -*- coding: utf-8 -*-
"""전 페이지 렌더링 점검: 가로 넘침·콘솔 오류·이미지 로드 실패·title/meta/h1 존재."""
import os, asyncio, glob
from playwright.async_api import async_playwright

SITE = "/workspace/downloads/stain_rx_web"
files = ["index.html"] + sorted(os.path.relpath(p, SITE) for p in glob.glob(SITE + "/recipes/*.html"))

JS = """() => {
  const d = document.documentElement;
  const over = [];
  document.querySelectorAll('body *').forEach(el => {
    if (el.closest('.chips')) return;             // 가로 스크롤/랩 되는 칩은 제외
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > d.clientWidth + 1.5) over.push(el.tagName + '.' + (el.className || '') + ':' + Math.round(r.right));
  });
  const badImg = [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.src);
  return {
    sw: d.scrollWidth, cw: d.clientWidth,
    over: over.slice(0, 5), badImg,
    h1: (document.querySelector('h1') || {}).innerText || '',
    title: document.title,
    desc: (document.querySelector('meta[name=description]') || {}).content || '',
  };
}"""


async def main():
    problems = 0
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for vp, (w, h) in {"m": (390, 844), "d": (1280, 900)}.items():
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=(vp == "m"), has_touch=(vp == "m"))
            for rel in files:
                pg = await ctx.new_page()
                errs = []
                pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                pg.on("pageerror", lambda e: errs.append(str(e)))
                await pg.goto("file://" + os.path.join(SITE, rel), wait_until="load")
                await pg.wait_for_timeout(150)
                r = await pg.evaluate(JS)
                bad = []
                if r["sw"] > r["cw"] + 1:
                    bad.append(f"h-overflow {r['sw']}>{r['cw']}" + (f" {r['over']}" if r["over"] else ""))
                if r["over"]:
                    bad.append(f"elem overflow {r['over']}")
                if r["badImg"]:
                    bad.append(f"broken img {r['badImg']}")
                if not r["h1"]:
                    bad.append("no h1")
                if not r["desc"]:
                    bad.append("no description")
                if errs:
                    bad.append(f"console {errs[:2]}")
                if bad:
                    problems += 1
                    print(f"[{vp}] {rel}: " + " | ".join(bad))
                await pg.close()
            await ctx.close()
        await b.close()
    print("점검 페이지:", len(files) * 2, "| 문제:", problems)

asyncio.run(main())
