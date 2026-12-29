#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""배포 주소를 한 번에 바꿉니다.

사용법:
    python3 set_domain.py https://내주소.workers.dev

이 폴더의 index.html, recipes/*.html, sitemap.xml, robots.txt, README.md, DEPLOY_GUIDE.md,
_build/build.py, _build/audit.py, _build/verify_static.py 안에 있는 기존 주소를 입력한 주소로 바꿉니다.
기존 주소는 `https://stain-rx-web.<서브도메인>.workers.dev`, `https://stain-rx-web.pages.dev`,
`https://YOUR-SITE.pages.dev` 모양을 모두 찾아 바꾸므로, 서브도메인을 또 바꿔도 그대로 쓰면 됩니다.
"""
import sys, os, glob, re

SITE_DIR = os.path.dirname(os.path.abspath(__file__))
OLD = re.compile(r"https://stain-rx-web\.[A-Za-z0-9-]+\.workers\.dev"
                 r"|https://stain-rx-web\.pages\.dev"
                 r"|https://YOUR-SITE\.pages\.dev")


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 set_domain.py https://내주소.workers.dev")
        return 1
    new = sys.argv[1].strip().rstrip("/")
    if not new.startswith(("http://", "https://")):
        print("주소는 http:// 또는 https:// 로 시작해야 합니다.")
        return 1

    targets = [os.path.join(SITE_DIR, "index.html"), os.path.join(SITE_DIR, "sitemap.xml"),
               os.path.join(SITE_DIR, "robots.txt"), os.path.join(SITE_DIR, "llms.txt"),
               os.path.join(SITE_DIR, "README.md"),
               os.path.join(SITE_DIR, "DEPLOY_GUIDE.md"),
               os.path.join(SITE_DIR, "_build", "build.py"), os.path.join(SITE_DIR, "_build", "audit.py"),
               os.path.join(SITE_DIR, "_build", "verify_static.py")] \
        + sorted(glob.glob(os.path.join(SITE_DIR, "recipes", "*.html")))
    changed = 0
    for path in targets:
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            src = f.read()
        out = OLD.sub(new, src)
        if out != src:
            with open(path, "w", encoding="utf-8") as f:
                f.write(out)
            changed += 1

    print(f"{changed}개 파일의 주소를 {new} 로 바꿨습니다.")
    print("이제 이 폴더를 커밋·푸시(또는 다시 업로드)하세요.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
