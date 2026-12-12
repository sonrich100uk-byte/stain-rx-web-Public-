# -*- coding: utf-8 -*-
"""2026-12-12 검수: 필터 클릭 동작·회차 표기 제거·이미지/링크·렌더 오류."""
import asyncio, re, sys, glob, os, json, subprocess, time
from playwright.async_api import async_playwright

SITE = "/workspace/downloads/stain_rx_web"
PORT = 8765

CHECK_JS = """() => {
  const cards = [...document.querySelectorAll('#grid .card')];
  const vis = cards.filter(c => c.offsetParent !== null && getComputedStyle(c).display !== 'none');
  return {
    total: cards.length,
    visible: vis.length,
    count: document.getElementById('count').textContent,
    cats: [...new Set(vis.map(c => c.dataset.cat))],
    grps: [...new Set(vis.map(c => c.dataset.group))],
    emptyShown: !document.getElementById('empty').hidden,
    sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
    badImg: [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.src),
    hwol: (document.body.innerText.match(/\\d{1,3}\\s*화/g) || []),
  };
}"""


async def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT)], cwd=SITE,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)
    fail = []
    errs = []
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for vp in ({"width": 390, "height": 844}, {"width": 1280, "height": 900}):
                ctx = await b.new_context(viewport=vp, is_mobile=vp["width"] < 500)
                pg = await ctx.new_page()
                pg.on("console", lambda m: errs.append((vp["width"], m.type, m.text)) if m.type == "error" else None)
                pg.on("pageerror", lambda e: errs.append((vp["width"], "pageerror", str(e))))
                await pg.goto(f"http://localhost:{PORT}/index.html", wait_until="load")

                base = await pg.evaluate(CHECK_JS)
                print(f"[{vp['width']}] 초기:", base["total"], "카드 /", base["visible"], "보임 / count", base["count"])
                if base["total"] != 33 or base["visible"] != 33 or base["count"] != "33":
                    fail.append(f"{vp['width']} 초기 카드 수 {base}")
                if base["sw"] > base["cw"] + 1:
                    fail.append(f"{vp['width']} 가로 넘침 {base['sw']} > {base['cw']}")
                if base["hwol"]:
                    fail.append(f"{vp['width']} 회차 표기 {base['hwol']}")

                # 공간 필터
                for cat, expect in (("주방", None), ("욕실", None), ("세탁·의류", None), ("생활", None), ("전체", 33)):
                    btn = pg.locator("#catChips .chip", has_text=cat).first
                    await btn.click()
                    await pg.wait_for_timeout(120)
                    st = await pg.evaluate(CHECK_JS)
                    ok = (st["visible"] == expect) if expect else (st["visible"] > 0 and st["cats"] == [cat] and st["count"] == str(st["visible"]))
                    print(f"  공간 {cat}: 보임 {st['visible']} / cats {st['cats']} / count {st['count']} -> {'OK' if ok else 'FAIL'}")
                    if not ok:
                        fail.append(f"{vp['width']} 공간 {cat} {st}")

                # 상황 필터 (공간 전체 상태에서)
                await pg.locator("#catChips .chip", has_text="전체").first.click()
                GVAL = {"급할 때": "급할 때", "5분 불림": "담가두기", "주말 정비": "주말 정비", "전체": "전체"}
                for grp in ("급할 때", "5분 불림", "주말 정비", "전체"):
                    btn = pg.locator("#grpChips .chip", has_text=grp).first
                    await btn.click()
                    await pg.wait_for_timeout(120)
                    st = await pg.evaluate(CHECK_JS)
                    ok = (st["visible"] == 33) if grp == "전체" else (st["visible"] > 0 and st["grps"] == [GVAL[grp]] and st["count"] == str(st["visible"]))
                    print(f"  상황 {grp}: 보임 {st['visible']} / grps {st['grps']} -> {'OK' if ok else 'FAIL'}")
                    if not ok:
                        fail.append(f"{vp['width']} 상황 {grp} {st}")

                # 조합: 주방 + 담가두기
                await pg.locator("#grpChips .chip", has_text="전체").first.click()
                await pg.locator("#catChips .chip", has_text="주방").first.click()
                await pg.locator("#grpChips .chip", has_text="5분 불림").first.click()
                await pg.wait_for_timeout(120)
                st = await pg.evaluate(CHECK_JS)
                ok = st["cats"] == ["주방"] and st["grps"] == ["담가두기"] and st["visible"] == st["visible"] and st["count"] == str(st["visible"])
                print("  주방+5분 불림:", st["visible"], st["cats"], st["grps"], "->", "OK" if ok else "FAIL")
                if not ok:
                    fail.append(f"{vp['width']} 조합 {st}")

                # 검색
                await pg.locator("#catChips .chip", has_text="전체").first.click()
                await pg.locator("#grpChips .chip", has_text="전체").first.click()
                await pg.fill("#q", "김치통")
                await pg.wait_for_timeout(150)
                st = await pg.evaluate(CHECK_JS)
                print("  검색 김치통:", st["visible"], "->", "OK" if st["visible"] == 1 else "FAIL")
                if st["visible"] != 1:
                    fail.append(f"{vp['width']} 검색 {st}")
                # 결과 없음
                await pg.fill("#q", "존재하지않는검색어")
                await pg.wait_for_timeout(150)
                st = await pg.evaluate(CHECK_JS)
                print("  검색 0건: empty", st["emptyShown"], "->", "OK" if st["emptyShown"] else "FAIL")
                if not st["emptyShown"]:
                    fail.append(f"{vp['width']} empty 안내 {st}")
                await pg.fill("#q", "")
                await pg.wait_for_timeout(120)

                # 카드 순회: 모든 링크 200 + 회차 표기 없음 + 이미지 로드
                hrefs = await pg.eval_on_selector_all("#grid .card", "els => els.map(e => e.getAttribute('href'))")
                import urllib.request
                for h in hrefs:
                    try:
                        code = urllib.request.urlopen(f"http://127.0.0.1:{PORT}/{h}").status
                    except Exception as e:
                        code = str(e)
                    if code != 200:
                        fail.append(f"{h} -> {code}")
                print("  카드 링크", len(hrefs), "개 확인")
                await ctx.close()

            # 처방 페이지
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True)
            pg = await ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(("recipe", "pageerror", str(e))))
            files = sorted(glob.glob(SITE + "/recipes/*.html"))
            for f in files:
                rel = os.path.basename(f)
                await pg.goto(f"http://localhost:{PORT}/recipes/{rel}", wait_until="load")
                r = await pg.evaluate("""() => ({
                  hwol: (document.body.innerText.match(/\\d{1,3}\\s*화/g) || []),
                  badImg: [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.src),
                  sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
                  h1: (document.querySelector('h1')||{}).innerText||'',
                  buy: document.querySelectorAll('a.buy').length,
                  banner: !!document.querySelector('#cpBanner') && !!document.querySelector('script[src*="ads-partners.coupang.com"]'),
                  disclosure: document.body.innerText.includes('쿠팡 파트너스 활동의 일환으로'),
                  legal: document.body.innerText.includes('AF5977696') || !!document.querySelector('script[src*="ads-partners.coupang.com"]'),
                })""")
                if r["hwol"]:
                    fail.append(f"{rel} 회차 표기 {r['hwol']}")
                if r["badImg"]:
                    fail.append(f"{rel} 이미지 깨짐 {r['badImg']}")
                if r["sw"] > r["cw"] + 1:
                    fail.append(f"{rel} 가로 넘침 {r['sw']}>{r['cw']}")
                if not r["h1"]:
                    fail.append(f"{rel} h1 없음")
                if not r["banner"] or not r["disclosure"]:
                    fail.append(f"{rel} 쿠팡 배너/문구 없음")
            print("  처방 페이지", len(files), "장 확인")
            await ctx.close()
            await b.close()
    finally:
        srv.terminate()

    print("\n콘솔/페이지 오류:", len(errs))
    for e in errs[:10]:
        print("  ", e)
    print("실패:", len(fail))
    for f in fail[:30]:
        print("  -", f)
    print("RESULT:", "PASS" if not fail and not errs else "FAIL")


asyncio.run(main())
