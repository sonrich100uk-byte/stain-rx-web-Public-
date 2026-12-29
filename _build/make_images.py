# -*- coding: utf-8 -*-
"""썸네일(001~028)을 웹용 이미지로 변환한다.

- assets/img/{slug}.jpg  : 세로 원본 720px 폭 (카드·본문 상단용)
- assets/og/{slug}.jpg   : 1200x630 공유 카드 (제목 + 썸네일 합성)
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(ROOT)
DL = os.path.dirname(SITE)  # .../downloads (예전 배치)
if not os.path.isdir(os.path.join(DL, "fonts")):
    _alt = os.path.join(os.path.dirname(DL), "downloads")
    if os.path.isdir(_alt):
        DL = _alt  # 저장소가 repos/ 로 옮겨진 뒤: 워크스페이스 downloads/ 를 쓴다
IMG_DIR = os.path.join(SITE, "assets", "img")
OG_DIR = os.path.join(SITE, "assets", "og")
FONT_EB = os.path.join(DL, "fonts", "NanumSquareRoundEB.ttf")
FONT_B = os.path.join(DL, "fonts", "NanumSquareRoundB.ttf")

sys.path.insert(0, ROOT)
from data_a import A
from data_b import B
from data_c import C
from data_d import D
from data_e import E
from data_f import F
from data_g import G

from build import short_time

ITEMS = A + B + C + D + E + F + G

BRAND = (14, 143, 102)
INK = (20, 24, 31)
MUTED = (98, 108, 122)
SOFT = (244, 250, 247)


_SRC_INDEX = None


def _index_sources():
    global _SRC_INDEX
    if _SRC_INDEX is None:
        _SRC_INDEX = {}
        for base, _, files in os.walk(DL):
            if "short" not in base:
                continue
            for fn in files:
                _SRC_INDEX.setdefault(fn, os.path.join(base, fn))
    return _SRC_INDEX


def find_src(name):
    hit = _index_sources().get(name)
    if hit:
        return hit
    p = os.path.join(DL, name)
    return p if os.path.exists(p) else None


def hero(src, dst):
    im = Image.open(src).convert("RGB")
    w = 720
    h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    im.save(dst, "JPEG", quality=80, optimize=True, progressive=True)
    return im


def wrap(draw, text, font, max_w):
    words = text.split(" ")
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    # 아주 긴 단어 줄바꿈
    out = []
    for ln in lines:
        if draw.textlength(ln, font=font) <= max_w:
            out.append(ln)
            continue
        buf = ""
        for ch in ln:
            if draw.textlength(buf + ch, font=font) > max_w and buf:
                out.append(buf)
                buf = ch
            else:
                buf += ch
        if buf:
            out.append(buf)
    return out


def og(hero_im, item, dst):
    W, H = 1200, 630
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(canvas)
    # 배경: 아주 옅은 그린 + 오른쪽 이미지
    d.rectangle([0, 0, W, H], fill=SOFT)
    d.rectangle([0, 0, W, 10], fill=BRAND)

    # 오른쪽 세로 이미지 (폭 372, 높이 630 전체)
    tw = 372
    th = H
    cover = hero_im.copy()
    scale = max(tw / cover.width, th / cover.height)
    cover = cover.resize((round(cover.width * scale) + 1, round(cover.height * scale) + 1), Image.LANCZOS)
    left = (cover.width - tw) // 2
    top = 0
    cover = cover.crop((left, top, left + tw, top + th))
    # 왼쪽 경계에 옅은 그림자
    canvas.paste(cover, (W - tw, 0))
    shadow = Image.new("RGBA", (40, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for i in range(40):
        sd.line([(i, 0), (i, H)], fill=(20, 24, 31, int(26 * (1 - i / 40))))
    canvas.paste(Image.alpha_composite(canvas.crop((W - tw - 40, 0, W - tw, H)).convert("RGBA"), shadow).convert("RGB"),
                 (W - tw - 40, 0))

    f_brand = ImageFont.truetype(FONT_B, 25)
    f_meta = ImageFont.truetype(FONT_B, 26)

    x = 64
    d.text((x, 62), "1분 살림치트키 · 살림 처방기", font=f_brand, fill=BRAND)
    d.rounded_rectangle([x, 118, x + 62, 126], radius=4, fill=BRAND)

    # 제목: 기본 54px에서 2줄 안에 들어오고 마지막 줄이 한 글자 고아가 아니면 그 크기를 쓴다.
    # (예: 075화 '… 카드로 쓱' 고아 줄은 50px에서 2줄로 정리됨)
    title = item["title"]
    title_max_w = W - tw - 150
    title_size, title_lines = None, None
    for size in (54, 50, 46, 42):
        f_try = ImageFont.truetype(FONT_EB, size)
        ls = wrap(d, title, f_try, title_max_w)
        last_w = d.textlength(ls[-1], font=f_try) if ls else 0
        if len(ls) <= 2 and last_w >= 110:
            title_size, title_lines = size, ls
            break
        if title_lines is None and len(ls) <= 3 and last_w >= 110:
            title_size, title_lines = size, ls
    if title_lines is None:
        title_size = 54
        title_lines = wrap(d, title, ImageFont.truetype(FONT_EB, 54), title_max_w)
    if len(title_lines) > 3:
        title_lines = title_lines[:3]
        title_lines[-1] = title_lines[-1][:-1] + "…"
    f_title = ImageFont.truetype(FONT_EB, title_size)
    y = 168
    for ln in title_lines:
        d.text((x, y), ln, font=f_title, fill=INK)
        y += round(title_size * 1.37)

    # 메타 줄: 폭을 넘치면 ① 짧은 소요 시간으로 바꾸고 ② 폰트 축소 ③ 단어 경계 말줄임.
    # 오른쪽 그림은 x=W-tw 부터 시작하므로 그 앞 20px 여백까지가 가용 폭이다.
    meta_max_w = W - tw - x - 20
    meta = "%s · %s" % (item["cat"], item["time"])
    if d.textlength(meta, font=f_meta) > meta_max_w:
        meta = "%s · %s" % (item["cat"], short_time(item["time"]))
        if d.textlength(meta, font=f_meta) > meta_max_w:
            size = 26
            while size > 18 and d.textlength(meta, font=ImageFont.truetype(FONT_B, size)) > meta_max_w:
                size -= 2
            f_meta = ImageFont.truetype(FONT_B, size)
        if d.textlength(meta, font=f_meta) > meta_max_w:
            while len(meta) > 4 and d.textlength(meta + "…", font=f_meta) > meta_max_w:
                meta = meta[:-1]
            if " " in meta:
                meta = meta.rsplit(" ", 1)[0]
            meta = meta.rstrip(" ·,") + "…"
    d.text((x, H - 96), meta, font=f_meta, fill=MUTED)
    d.text((x, H - 58), "2D 생활툰 처방", font=f_meta, fill=BRAND)

    canvas.save(dst, "JPEG", quality=86, optimize=True, progressive=True)


def main():
    og_only = "--og-only" in sys.argv
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--only="):
            only = {int(x) for x in a.split("=", 1)[1].split(",")}
    os.makedirs(IMG_DIR, exist_ok=True)
    os.makedirs(OG_DIR, exist_ok=True)
    for it in ITEMS:
        if only and it["no"] not in only:
            continue
        dst = os.path.join(IMG_DIR, it["slug"] + ".jpg")
        if og_only:
            him = Image.open(dst).convert("RGB")
        else:
            src = find_src(it.get("img", ""))
            if not src:
                print("MISSING", it.get("img"), file=sys.stderr)
                continue
            him = hero(src, dst)
        og(him, it, os.path.join(OG_DIR, it["slug"] + ".jpg"))
        print("ok", it["no"], it["slug"])


if __name__ == "__main__":
    main()
