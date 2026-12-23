#!/usr/bin/env python3
"""Contact sheet: icon sizes, palette swatches, wallpaper thumbnail, mock xfwm4 titlebars.

usage: preview.py ROOTFS OUT.png
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palette import (BONE, SANDSTONE, SAND_DEEP, SLATE, SLATE_DARK, NACRE, NACRE_LIGHT, NACRE_PINK, hex2rgb)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(sz, bold=False):
    try:
        return ImageFont.truetype(FONTB if bold else FONT, sz)
    except OSError:
        return ImageFont.load_default()


def mock_titlebar(xd, width, active=True, hover_close=False, title="Thunar — Home"):
    sfx = "active" if active else "inactive"
    L = lambda n: Image.open(os.path.join(xd, n)).convert("RGBA")
    tl, tr = L("top-left-%s.png" % sfx), L("top-right-%s.png" % sfx)
    th = tl.height
    bar = Image.new("RGBA", (width, th + 30), (0, 0, 0, 0))
    t3 = L("title-3-%s.png" % sfx)
    for x in range(0, width, t3.width):
        bar.paste(t3, (x, 0))
    bar.paste(tl, (0, 0))
    bar.paste(tr, (width - tr.width, 0))
    menu = L("menu-%s.png" % sfx)
    bar.paste(menu, (tl.width, 0))
    x = width - tr.width
    names = ["close", "maximize", "hide"]
    for n in names:
        if n == "close" and hover_close:
            im = L("close-prelight.png")
        else:
            im = L("%s-%s.png" % (n, sfx))
        x -= im.width
        bar.paste(im, (x, 0))
    d = ImageDraw.Draw(bar)
    f = font(12, True)
    col = hex2rgb(SLATE) if active else (140, 135, 120)
    tw = d.textlength(title, font=f)
    d.text(((width - tw) / 2, (th - 16) / 2), title, font=f, fill=col)
    # window body with borders
    left, right, bottom = L("left-%s.png" % sfx), L("right-%s.png" % sfx), L("bottom-%s.png" % sfx)
    body = Image.new("RGBA", (width, 30), hex2rgb("#FBF8F1") + (255,))
    for y in range(0, 30, left.height):
        body.paste(left, (0, y))
        body.paste(right, (width - right.width, y))
    bar.paste(body, (0, th))
    return bar


def main():
    root, outp = sys.argv[1], sys.argv[2]
    W, H = 1400, 1120
    sheet = Image.new("RGB", (W, H), hex2rgb(BONE))
    d = ImageDraw.Draw(sheet)
    d.text((30, 20), "Trilobite OS 0.1 — theme preview", font=font(28, True), fill=hex2rgb(SLATE))
    hic = os.path.join(root, "usr/share/icons/hicolor")
    # icons on a sandstone panel strip, native size
    y0 = 80
    for row, name in enumerate(("trilobite-menu", "trilobite-logo")):
        y = y0 + row * 320
        d.rectangle([30, y, 1370, y + 310], fill=hex2rgb(SANDSTONE))
        d.text((44, y + 8), name, font=font(16, True), fill=hex2rgb(SLATE))
        x = 44
        for n in (16, 22, 24, 32, 48, 64, 128, 256):
            im = Image.open(os.path.join(hic, "%dx%d/apps/%s.png" % (n, n, name))).convert("RGBA")
            yy = y + 34
            sheet.paste(im, (x, yy), im)
            d.text((x, y + 292), "%d" % n, font=font(12), fill=hex2rgb(SLATE))
            if n <= 24:  # magnified copy for inspection
                big = im.resize((n * 5, n * 5), Image.NEAREST)
                sheet.paste(big, (x, y + 80), big)
                x += n * 5 + 18
            else:
                x += n + 26
    # mock panel strip with the 22 px menu icon in place
    py = y0 + 660
    d.rectangle([30, py, 700, py + 30], fill=hex2rgb(SANDSTONE))
    d.line([30, py, 700, py], fill=hex2rgb(SAND_DEEP))
    ic = Image.open(os.path.join(hic, "22x22/apps/trilobite-menu.png")).convert("RGBA")
    sheet.paste(ic, (38, py + 4), ic)
    d.text((66, py + 7), "Applications", font=font(12), fill=hex2rgb(SLATE))
    d.text((600, py + 7), "14:05", font=font(12, True), fill=hex2rgb(SLATE))
    # palette swatches
    pal = [("bone", BONE), ("sandstone", SANDSTONE), ("sand-deep", SAND_DEEP), ("slate", SLATE),
           ("slate-dark", SLATE_DARK), ("nacre", NACRE), ("nacre-light", NACRE_LIGHT), ("nacre-pink", NACRE_PINK)]
    sy = py + 50
    for i, (n, c) in enumerate(pal):
        x = 30 + i * 84
        d.rectangle([x, sy, x + 76, sy + 60], fill=hex2rgb(c), outline=hex2rgb(SAND_DEEP))
        d.text((x, sy + 64), n, font=font(11), fill=hex2rgb(SLATE))
        d.text((x, sy + 78), c, font=font(11), fill=hex2rgb(SLATE))
    # mock titlebars
    xd = os.path.join(root, "usr/share/themes/Trilobite/xfwm4")
    ty = sy + 110
    mt = mock_titlebar(xd, 660, True)
    sheet.paste(mt, (30, ty), mt)
    mt = mock_titlebar(xd, 660, False, title="Mousepad (inactive)")
    sheet.paste(mt, (30, ty + 64), mt)
    hv = mock_titlebar(xd, 660, True, True, title="close hover")
    hv = hv.crop((0, 0, 660, 26))
    sheet.paste(hv, (30, ty + 128), hv)
    # wallpaper thumbnail
    wp = Image.open(os.path.join(root, "usr/share/backgrounds/trilobite/cambrian-strata-1920x1080.png")).convert("RGB")
    wp = wp.resize((640, 360), Image.LANCZOS)
    sheet.paste(wp, (730, py - 10))
    d.text((730, py + 356), "cambrian-strata wallpaper (1920x1080 scaled)", font=font(12), fill=hex2rgb(SLATE))
    sheet.save(outp, optimize=True)


if __name__ == "__main__":
    main()
