#!/usr/bin/env python3
"""Generate trilobite-menu and trilobite-logo icons (SVG + hicolor PNGs).

usage: icons.py ROOTFS WORKDIR
Small sizes (16/22/24) use hand-built pixel-grid SVGs so they stay crisp.
"""
import os
import subprocess
import sys

from palette import (SLATE, SLATE_DARK, NACRE, NACRE_LIGHT, NACRE_PINK, SANDSTONE,
                     SAND_DEEP, BONE, OCHRE)
from trilo import trilobite_group, svg_doc

SIZES = [16, 22, 24, 32, 48, 64, 128, 256]


def menu_svg():
    # tight crop of the 256 design box: trilobite spans x 26..230, y 24..236
    return svg_doc(256, 256, trilobite_group("m", transform="translate(0,2)"))


# ---- pixel-grid small icons -------------------------------------------------
AX = "#557482"  # axial lobe tone (slate tinted with nacre) for small sizes


SMALL = {
    # n: head (l, r, top, rear), spine (outer-x at tip, tip-y, width), bars [(top, bot, halfw)],
    #    tail (top, bot, halfw), glabella (w, h), eyes (dx from centre, y, w, h), axial w
    16: dict(head=(2.0, 14.0, 1.0, 6.5), spine=(1.0, 11.6, 1.3), bars=[(7.4, 9.0, 4.0), (10.0, 11.6, 3.5)],
             tail=(12.6, 15.2, 3.2), gl=(2.0, 4.4), eye=(3.6, 3.2, 1.6, 1.4), ax=2.0),
    22: dict(head=(2.5, 19.5, 1.5, 9.0), spine=(1.4, 15.8, 1.6),
             bars=[(10.0, 11.8, 5.7), (12.8, 14.6, 5.2), (15.6, 17.4, 4.7)],
             tail=(18.4, 21.2, 4.3), gl=(3.0, 6.6), eye=(5.0, 4.6, 2.0, 1.8), ax=3.0),
    24: dict(head=(2.5, 21.5, 1.5, 10.0), spine=(1.4, 17.2, 1.7),
             bars=[(11.0, 13.0, 6.2), (14.0, 16.0, 5.6), (17.0, 19.0, 5.0)],
             tail=(20.0, 23.0, 4.6), gl=(3.2, 7.4), eye=(5.6, 5.0, 2.2, 2.0), ax=3.2),
}


def small_menu_svg(n):
    """Hand-tuned trilobite on an n x n pixel grid (few segments, free-standing genal spines)."""
    P = SMALL[n]
    c = n / 2.0
    hl, hr, ht, hb = P["head"]
    sx, sy, sw = P["spine"]
    r = []
    r.append('<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
             '<stop offset="0" stop-color="#45606B"/><stop offset="1" stop-color="%s"/></linearGradient></defs>' % SLATE)
    r.append('<g fill="url(#g)">')
    hh = hb - ht
    # cephalon dome with genal spines (outer edge continues down to the tip)
    r.append(('<path d="M{c},{ht} C{r1},{ht} {hr},{m1} {hr},{hb} L{rt2},{sy} L{rt},{sy} L{ri},{hb} '
              'L{li},{hb} L{lt},{sy} L{lt2},{sy} L{hl},{hb} C{hl},{m1} {l1},{ht} {c},{ht} Z"/>').format(
        c=c, ht=ht, hb=hb, hl=hl, hr=hr, r1=c + (hr - c) * 0.62, l1=c - (c - hl) * 0.62, m1=ht + hh * 0.35,
        sy=sy, rt2=n - sx, rt=n - sx - sw * 0.7, ri=hr - sw, lt=sx + sw * 0.7, lt2=sx, li=hl + sw))
    for (t, b, hw) in P["bars"]:
        tip = 0.6
        r.append('<path d="M{l},{t} L{rr},{t} L{rt},{bt} L{r2},{b} L{l2},{b} L{lt},{bt} Z"/>'.format(
            l=c - hw, rr=c + hw, t=t, b=b, rt=c + hw + 0.3, bt=b + tip,
            r2=c + hw - 0.8, l2=c - hw + 0.8, lt=c - hw - 0.3))
    tt, tb, thw = P["tail"]
    r.append('<path d="M{l},{t} L{rr},{t} C{rr},{m} {r2},{b} {c},{b} C{l2},{b} {l},{m} {l},{t} Z"/>'.format(
        l=c - thw, rr=c + thw, t=tt, b=tb, m=tt + (tb - tt) * 0.55, r2=c + thw * 0.6, l2=c - thw * 0.6, c=c))
    r.append('</g>')
    # axial lobe: lighter column through thorax and tail -> the three lobes read even at 16 px
    aw = P["ax"]
    for (t, b, hw) in P["bars"]:
        r.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (c - aw / 2, t, aw, b - t, AX))
    r.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>' % (
        c - aw * 0.4, tt, aw * 0.8, (tb - tt) * 0.6, aw * 0.3, AX))
    gw, gh = P["gl"]
    r.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>' % (
        c - gw / 2, ht + 0.8, gw, gh, gw / 2, AX))
    dx, ey, ew, eh = P["eye"]
    for x in (c - dx - ew / 2, c + dx - ew / 2):
        r.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>' % (x, ey, ew, eh, eh / 2.5, NACRE_LIGHT))
    return svg_doc(n, n, "\n".join(r))


def logo_svg(small=False):
    """Trilobite in a stone medallion."""
    p = []
    p.append('<defs>'
             '<radialGradient id="st" cx="0.42" cy="0.36" r="0.75">'
             '<stop offset="0" stop-color="%s"/><stop offset="0.7" stop-color="%s"/>'
             '<stop offset="1" stop-color="%s"/></radialGradient>'
             '<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">'
             '<stop offset="0" stop-color="%s"/><stop offset="0.45" stop-color="%s"/>'
             '<stop offset="0.7" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
             '<clipPath id="disc"><circle cx="128" cy="128" r="106"/></clipPath>'
             '</defs>' % (BONE, SANDSTONE, SAND_DEEP, NACRE_LIGHT, NACRE, NACRE_PINK, NACRE))
    # nacre rim
    p.append('<circle cx="128" cy="128" r="122" fill="url(#rim)"/>')
    p.append('<circle cx="128" cy="128" r="122" fill="none" stroke="%s" stroke-width="3" opacity="0.6"/>' % SLATE)
    p.append('<circle cx="128" cy="128" r="108" fill="%s"/>' % SLATE_DARK)
    p.append('<circle cx="128" cy="128" r="106" fill="url(#st)"/>')
    if not small:
        # strata lines inside the medallion
        p.append('<g clip-path="url(#disc)" fill="none" stroke="%s" stroke-linecap="round">' % SAND_DEEP)
        import math
        for i, y in enumerate(range(36, 232, 17)):
            amp = 3 + (i % 3)
            d = "M10,%d" % y
            for x in range(10, 260, 20):
                d += " Q%d,%.1f %d,%d" % (x + 10, y + amp * math.sin(i + x / 37.0), x + 20, y)
            p.append('<path d="%s" stroke-width="%.1f" opacity="%.2f"/>' % (d, 1.6 + (i % 2), 0.35 + 0.1 * (i % 3)))
        p.append('</g>')
        # subtle inner shadow ring
        p.append('<circle cx="128" cy="128" r="103" fill="none" stroke="%s" stroke-width="5" opacity="0.18"/>' % SLATE)
        p.append(trilobite_group("l", transform="translate(128,131) scale(0.70) translate(-128,-130)"))
    else:
        p.append(trilobite_group("l", transform="translate(128,131) scale(0.74) translate(-128,-130)",
                                 sheen=False, segments=5, detail=3.0, pleural=False))
    return svg_doc(256, 256, "\n".join(p))


def small_logo_svg(n):
    """Pixel-tuned medallion: nacre ring, sandstone disc, small trilobite."""
    inner = small_menu_svg(n)
    body = inner.split("\n", 2)[2].rsplit("</svg>", 1)[0]
    body = body.replace('id="g"', 'id="gl"').replace("url(#g)", "url(#gl)")
    c = n / 2.0
    s = 0.66
    ring = ('<circle cx="{c}" cy="{c}" r="{r1}" fill="{n}"/>'
            '<circle cx="{c}" cy="{c}" r="{r2}" fill="{st}"/>').format(
        c=c, r1=c - 0.3, r2=c - 1.4, n=NACRE, st=SANDSTONE)
    return svg_doc(n, n, ring + '<g transform="translate({o},{o2}) scale({s})">{b}</g>'.format(
        o=c - c * s, o2=c - c * s + 0.2, s=s, b=body))


def render(svg_path, png_path, size):
    subprocess.check_call(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", png_path, svg_path])


def main():
    root, work = sys.argv[1], sys.argv[2]
    os.makedirs(work, exist_ok=True)
    hic = os.path.join(root, "usr/share/icons/hicolor")
    os.makedirs(os.path.join(hic, "scalable/apps"), exist_ok=True)
    files = {
        "trilobite-menu": (menu_svg(), small_menu_svg),
        "trilobite-logo": (logo_svg(), small_logo_svg),
    }
    for name, (svg, small) in files.items():
        sp = os.path.join(hic, "scalable/apps", name + ".svg")
        with open(sp, "w") as f:
            f.write(svg)
        for n in SIZES:
            d = os.path.join(hic, "%dx%d/apps" % (n, n))
            os.makedirs(d, exist_ok=True)
            out = os.path.join(d, name + ".png")
            if n in (16, 22, 24):
                tmp = os.path.join(work, "%s-%d.svg" % (name, n))
                with open(tmp, "w") as f:
                    f.write(small(n))
                render(tmp, out, n)
            elif name == "trilobite-menu" and n <= 48:
                tmp = os.path.join(work, "%s-medium.svg" % name)
                with open(tmp, "w") as f:
                    f.write(svg_doc(256, 256, trilobite_group("m", transform="translate(0,2)", segments=6,
                                                              detail=2.6, pleural=False)))
                render(tmp, out, n)
            elif name == "trilobite-logo" and n <= 48:
                tmp = os.path.join(work, "%s-small.svg" % name)
                with open(tmp, "w") as f:
                    f.write(logo_svg(small=True))
                render(tmp, out, n)
            else:
                render(sp, out, n)
    pm = os.path.join(root, "usr/share/pixmaps")
    os.makedirs(pm, exist_ok=True)
    render(os.path.join(hic, "scalable/apps/trilobite-logo.svg"), os.path.join(pm, "trilobite-logo.png"), 128)


if __name__ == "__main__":
    main()
