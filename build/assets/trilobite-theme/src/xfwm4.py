#!/usr/bin/env python3
"""xfwm4 theme "Trilobite": sandstone titlebar with a fine strata line, PNG parts.

usage: xfwm4.py OUT_THEME_DIR   (writes OUT/xfwm4/*)
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palette import (BONE, SANDSTONE, SAND_DEEP, SLATE, SLATE_DARK, NACRE, NACRE_LIGHT, TERRACOTTA,
                     hex2rgb, mix)

TH = 26          # title height
BW = 2           # border width (left/right/bottom)
CW = 6           # corner width (top-left/top-right)
SS = 4           # supersampling for glyphs
BTN_W = 24


def state_cols(active):
    if active:
        return dict(top=mix(SANDSTONE, BONE, 0.30), bot=mix(SANDSTONE, SAND_DEEP, 0.18),
                    line=mix(SAND_DEEP, SLATE, 0.20), line2=mix(SANDSTONE, BONE, 0.55),
                    edge=mix(SAND_DEEP, SLATE, 0.30), border=SAND_DEEP, glyph=SLATE, hi=(255, 255, 255, 90))
    return dict(top=mix(BONE, SANDSTONE, 0.35), bot=mix(BONE, SANDSTONE, 0.60),
                line=mix(SAND_DEEP, BONE, 0.30), line2=mix(BONE, "#FFFFFF", 0.4),
                edge=mix(SAND_DEEP, BONE, 0.15), border=mix(SAND_DEEP, BONE, 0.35),
                glyph=mix(SLATE, SANDSTONE, 0.55), hi=(255, 255, 255, 60))


def title_column(active, w):
    """Vertical gradient + strata lines, `w` px wide."""
    c = state_cols(active)
    im = Image.new("RGB", (w, TH))
    d = ImageDraw.Draw(im, "RGBA")   # blend the translucent strata lines onto an opaque RGB strip
    t, b = hex2rgb(c["top"]), hex2rgb(c["bot"])
    for y in range(TH):
        k = y / (TH - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(t[i] + (b[i] - t[i]) * k) for i in range(3)) + (255,))
    # top highlight, fine strata line pair near the bottom, bottom edge
    d.line([(0, 1), (w, 1)], fill=c["hi"])
    d.line([(0, TH - 8), (w, TH - 8)], fill=hex2rgb(c["line"]) + (70,))
    d.line([(0, TH - 5), (w, TH - 5)], fill=hex2rgb(c["line"]) + (170,))
    d.line([(0, TH - 4), (w, TH - 4)], fill=hex2rgb(c["line2"]) + (200,))
    d.line([(0, TH - 1), (w, TH - 1)], fill=hex2rgb(c["edge"]) + (255,))
    d.line([(0, 0), (w, 0)], fill=hex2rgb(c["edge"]) + (255,))
    return im.convert("RGBA")


def corner(active, right=False):
    """Top corner: rounded (radius 6) with outer border line."""
    c = state_cols(active)
    col = title_column(active, CW)
    big = Image.new("L", (CW * SS * 2, TH * SS), 0)
    d = ImageDraw.Draw(big)
    r = 6 * SS
    d.rounded_rectangle([0, 0, CW * SS * 2 - 1, TH * SS + r], radius=r, fill=255)
    mask = big.resize((CW * 2, TH), Image.LANCZOS).crop((0, 0, CW, TH))
    # outline: draw border along the rounded edge
    ob = Image.new("L", (CW * SS * 2, TH * SS), 0)
    od = ImageDraw.Draw(ob)
    od.rounded_rectangle([0, 0, CW * SS * 2 - 1, TH * SS + r], radius=r, outline=255, width=SS)
    omask = ob.resize((CW * 2, TH), Image.LANCZOS).crop((0, 0, CW, TH))
    edge = Image.new("RGBA", (CW, TH), hex2rgb(c["edge"]) + (255,))
    col = Image.composite(edge, col, omask)
    # border continuation at the very bottom-left of corner piece (meets the side border)
    # binary alpha: without a compositor xfwm4 shows partial alpha against black
    mask = mask.point(lambda v: 255 if v >= 110 else 0)
    out = Image.new("RGBA", (CW, TH), (0, 0, 0, 0))
    out.paste(col, (0, 0), mask)
    if right:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    return out


def side(active, kind):
    c = state_cols(active)
    edge = hex2rgb(c["edge"]) + (255,)
    inner = hex2rgb(c["border"]) + (255,)
    if kind in ("left", "right"):
        im = Image.new("RGBA", (BW, 8), inner)
        d = ImageDraw.Draw(im)
        x = 0 if kind == "left" else BW - 1
        d.line([(x, 0), (x, 8)], fill=edge)
    elif kind == "bottom":
        im = Image.new("RGBA", (8, BW), inner)
        ImageDraw.Draw(im).line([(0, BW - 1), (8, BW - 1)], fill=edge)
    else:  # bottom-left / bottom-right
        im = Image.new("RGBA", (BW, BW), inner)
        d = ImageDraw.Draw(im)
        d.line([(0, BW - 1), (BW, BW - 1)], fill=edge)
        x = 0 if kind == "bottom-left" else BW - 1
        d.line([(x, 0), (x, BW)], fill=edge)
    return im


def glyph(name, toggled, size, col, width):
    """Draw a glyph centred on a (size x size) supersampled canvas; returns RGBA."""
    g = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    s = size
    c = s / 2
    w = width
    u = s / 24.0  # unit
    if name == "close":
        a = 4.2 * u
        d.line([(c - a, c - a), (c + a, c + a)], fill=col, width=w)
        d.line([(c - a, c + a), (c + a, c - a)], fill=col, width=w)
        for (x, y) in ((c - a, c - a), (c + a, c + a), (c - a, c + a), (c + a, c - a)):
            d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=col)
    elif name == "hide":
        y = c + 3.5 * u
        d.rounded_rectangle([c - 4.5 * u, y - w / 2, c + 4.5 * u, y + w / 2], radius=w / 2, fill=col)
    elif name == "maximize":
        if toggled:
            d.rounded_rectangle([c - 4.6 * u, c - 2.0 * u, c + 2.4 * u, c + 4.8 * u], radius=1.6 * u, outline=col, width=w)
            d.line([(c - 2.0 * u, c - 4.8 * u), (c + 4.8 * u, c - 4.8 * u)], fill=col, width=w)
            d.line([(c + 4.8 * u, c - 4.8 * u), (c + 4.8 * u, c + 2.0 * u)], fill=col, width=w)
        else:
            d.rounded_rectangle([c - 4.8 * u, c - 4.8 * u, c + 4.8 * u, c + 4.8 * u], radius=2 * u, outline=col, width=w)
    elif name == "menu":
        for dy in (-3.4, 0, 3.4):
            d.rounded_rectangle([c - 4.6 * u, c + dy * u - w / 2.2, c + 4.6 * u, c + dy * u + w / 2.2], radius=w / 2.2, fill=col)
    elif name == "shade":
        if toggled:
            pts = [(c - 4.5 * u, c - 2 * u), (c, c + 2.6 * u), (c + 4.5 * u, c - 2 * u)]
        else:
            pts = [(c - 4.5 * u, c + 2 * u), (c, c - 2.6 * u), (c + 4.5 * u, c + 2 * u)]
        d.line(pts, fill=col, width=w, joint="curve")
    elif name == "stick":
        r = 2.4 * u if not toggled else 3.2 * u
        if toggled:
            d.ellipse([c - r, c - r, c + r, c + r], fill=col)
        else:
            d.ellipse([c - r - w / 2, c - r - w / 2, c + r + w / 2, c + r + w / 2], outline=col, width=w)
    return g


def button(name, active, state, toggled=False):
    """state: normal | prelight | pressed  (inactive windows only use normal look)."""
    c = state_cols(active)
    bg = title_column(active, BTN_W)
    S = SS
    big = Image.new("RGBA", (BTN_W * S, TH * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    cx, cy = BTN_W * S / 2, (TH - 2) * S / 2
    R = 8.5 * S
    glyph_col = hex2rgb(c["glyph"]) + (255,)
    if state in ("prelight", "pressed"):
        if name == "close":
            fill = hex2rgb(TERRACOTTA if state == "prelight" else mix(TERRACOTTA, SLATE, 0.25))
            glyph_col = (255, 255, 255, 255)
        else:
            fill = hex2rgb(NACRE_LIGHT if state == "prelight" else NACRE)
            glyph_col = hex2rgb(SLATE_DARK if state == "prelight" else "#FFFFFF") + (255,)
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=fill + (255,))
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=hex2rgb(mix(SLATE, SANDSTONE, 0.5)) + (60,), width=S)
    gs = 24 * S
    gl = glyph(name, toggled, gs, glyph_col, int(1.7 * S + 0.5))
    big.alpha_composite(gl, (int(cx - gs / 2), int(cy - gs / 2)))
    small = big.resize((BTN_W, TH), Image.LANCZOS)
    bg.alpha_composite(small)
    return bg


THEMERC = """# Trilobite xfwm4 theme (generated by src/xfwm4.py)
button_offset=4
button_spacing=1
full_width_title=true
title_alignment=center
title_horizontal_offset=4
title_vertical_offset_active=-1
title_vertical_offset_inactive=-1
title_shadow_active=false
title_shadow_inactive=false
active_text_color=%s
inactive_text_color=%s
show_app_icon=false
maximized_offset=0
shadow_delta_height=2
shadow_delta_width=0
shadow_delta_x=0
shadow_delta_y=-4
shadow_opacity=40
""" % (SLATE, mix(SLATE, SANDSTONE, 0.45))


def main():
    out = os.path.join(sys.argv[1], "xfwm4")
    os.makedirs(out, exist_ok=True)
    for active in (True, False):
        sfx = "active" if active else "inactive"
        for i in range(1, 6):
            title_column(active, 8).save(os.path.join(out, "title-%d-%s.png" % (i, sfx)), optimize=True)
        corner(active).save(os.path.join(out, "top-left-%s.png" % sfx), optimize=True)
        corner(active, right=True).save(os.path.join(out, "top-right-%s.png" % sfx), optimize=True)
        for k in ("left", "right", "bottom", "bottom-left", "bottom-right"):
            side(active, k).save(os.path.join(out, "%s-%s.png" % (k, sfx)), optimize=True)
    for name in ("close", "hide", "maximize", "menu", "shade", "stick"):
        for tog in ((False, True) if name in ("maximize", "shade", "stick") else (False,)):
            base = name + ("-toggled" if tog else "")
            button(name, True, "normal", tog).save(os.path.join(out, "%s-active.png" % base), optimize=True)
            button(name, False, "normal", tog).save(os.path.join(out, "%s-inactive.png" % base), optimize=True)
            button(name, True, "prelight", tog).save(os.path.join(out, "%s-prelight.png" % base), optimize=True)
            button(name, True, "pressed", tog).save(os.path.join(out, "%s-pressed.png" % base), optimize=True)
    with open(os.path.join(out, "themerc"), "w") as fh:
        fh.write(THEMERC)


if __name__ == "__main__":
    main()
