#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""배포 주소를 한 번에 바꿉니다.

사용법:
    python3 set_domain.py https://내주소.workers.dev

이 폴더의 index.html, recipes/*.html, sitemap.xml, robots.txt 안에 있는
기존 주소(https://stain-rx-web.sonrich100uk.workers.dev, https://stain-rx-web.pages.dev,
https://YOUR-SITE.pages.dev)를 입력한 주소로 바꿉니다.
"""
import sys, os, glob

OLD_LIST = ["https://stain-rx-web.sonrich100uk.workers.dev",
            "https://stain-rx-web.pages.dev",
            "https://YOUR-SITE.pages.dev"]


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 set_domain.py https://내주소.workers.dev")
        return 1
    new = sys.argv[1].strip().rstrip("/")
    if not new.startswith(("http://", "https://")):
        print("주소는 http:// 또는 https:// 로 시작해야 합니다.")
        return 1

    here = os.path.dirname(os.path.abspath(__file__))
    targets = [os.path.join(here, "index.html"), os.path.join(here, "sitemap.xml"),
               os.path.join(here, "robots.txt")] + sorted(glob.glob(os.path.join(here, "recipes", "*.html")))
    changed = 0
    for path in targets:
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            src = f.read()
        out = src
        for old in OLD_LIST:
            if old != new:
                out = out.replace(old, new)
        if out != src:
            with open(path, "w", encoding="utf-8") as f:
                f.write(out)
            changed += 1

    print(f"{changed}개 파일의 주소를 {new} 로 바꿨습니다.")
    print("이제 이 폴더를 커밋·푸시(또는 다시 업로드)하세요.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
