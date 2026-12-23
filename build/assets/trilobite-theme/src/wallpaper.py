#!/usr/bin/env python3
"""Cambrian sea over fossil-bearing rock strata. Original, procedural.

usage: wallpaper.py ROOTFS WORKDIR
Writes /usr/share/backgrounds/trilobite/cambrian-strata-{1366x768,1920x1080,2560x1440}.png,
and login.png (default.png -> 1920 file is made by postinst) (blurred, darker greeter background).
"""
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

from palette import (BONE, SANDSTONE, SAND_DEEP, SLATE, NACRE, NACRE_LIGHT, NACRE_PINK, OCHRE, mix)
import fossils as F
from trilo import trilobite_group

W, H = 1920, 1080
SEA_BOTTOM = 372          # ~35 %
CALM_TOP = H - 60         # bottom band stays plain (panel)
SEED = 20261222


def f(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def boundary(base, amp, k, phase, tilt=0.0):
    """y(x) for a strata boundary: gentle fold + ripples."""
    def y(x):
        fold = -26 * math.exp(-((x - 1280) / 640.0) ** 2)  # soft anticline right of centre
        return (base + tilt * (x - W / 2) + amp * math.sin(x * k + phase)
                + amp * 0.35 * math.sin(x * k * 2.7 + phase * 1.7) + fold * (base - SEA_BOTTOM) / 700.0)
    return y


def poly_between(y_top, y_bot, step=24):
    xs = list(range(-20, W + 41, step))
    d = "M" + " L".join("%s,%s" % (x, f(y_top(x))) for x in xs)
    d += " L" + " L".join("%s,%s" % (x, f(y_bot(x))) for x in reversed(xs))
    return d + " Z"


def line_path(yf, step=24):
    xs = list(range(-20, W + 41, step))
    return "M" + " L".join("%s,%s" % (x, f(yf(x))) for x in xs)


def build_svg():
    rnd = random.Random(SEED)
    P = []
    defs = []
    defs.append('<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">'
                '<stop offset="0" stop-color="%s"/><stop offset="0.45" stop-color="%s"/>'
                '<stop offset="1" stop-color="%s"/></linearGradient>' % (
                    mix(NACRE_LIGHT, BONE, 0.25), mix(NACRE, NACRE_LIGHT, 0.35), mix(NACRE, SLATE, 0.30)))
    defs.append('<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1">'
                '<stop offset="0" stop-color="#FFFFFF" stop-opacity="0.34"/>'
                '<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>')
    defs.append('<filter id="blur8" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="10"/></filter>')
    defs.append('<filter id="blur2"><feGaussianBlur stdDeviation="1.6"/></filter>')
    defs.append('<filter id="blur4" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="3.5"/></filter>')
    defs.append('<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1">'
                '<stop offset="0" stop-color="%s" stop-opacity="0"/>'
                '<stop offset="1" stop-color="%s" stop-opacity="0.22"/></linearGradient>' % (SLATE, SLATE))
    defs.append('<clipPath id="seaclip"><rect x="0" y="0" width="%d" height="%d"/></clipPath>' % (W, SEA_BOTTOM + 40))

    # ---------------------------------------------------------------- sea
    P.append('<rect x="0" y="0" width="%d" height="%d" fill="url(#sea)"/>' % (W, SEA_BOTTOM + 40))
    # light rays
    rays = []
    for i in range(9):
        x0 = 120 + i * 205 + rnd.uniform(-60, 60)
        w0 = rnd.uniform(40, 110)
        spread = rnd.uniform(1.6, 2.6)
        skew = 0.22 * (SEA_BOTTOM + 40)
        rays.append('<path d="M%s,-10 L%s,-10 L%s,%d L%s,%d Z" opacity="%s"/>' % (
            f(x0), f(x0 + w0), f(x0 + w0 * spread + skew), SEA_BOTTOM + 30, f(x0 - w0 * 0.3 + skew), SEA_BOTTOM + 30,
            f(rnd.uniform(0.45, 1.0))))
    P.append('<g clip-path="url(#seaclip)" fill="url(#ray)" filter="url(#blur8)">%s</g>' % "".join(rays))
    # surface shimmer band
    P.append('<rect x="0" y="0" width="%d" height="26" fill="#FFFFFF" opacity="0.10"/>' % W)
    sh = []
    for i in range(70):
        x = rnd.uniform(0, W)
        y = rnd.uniform(4, 34)
        sh.append('<ellipse cx="%s" cy="%s" rx="%s" ry="1.6"/>' % (f(x), f(y), f(rnd.uniform(14, 60))))
    P.append('<g fill="#FFFFFF" opacity="0.16">%s</g>' % "".join(sh))

    # distant swimmer (faint) and a nearer one (still soft), upper right, away from desktop icons
    far = mix(NACRE, SLATE, 0.25)
    P.append('<g filter="url(#blur2)">%s</g>' % F.anomalocarid(1010, 120, 150, -6, far, op=0.28, flip=True))
    P.append(F.anomalocarid(1520, 175, 290, 8, mix(NACRE, SLATE, 0.45), op=0.55))

    # marine snow
    ms = []
    for i in range(160):
        ms.append('<circle cx="%s" cy="%s" r="%s"/>' % (f(rnd.uniform(0, W)), f(rnd.uniform(30, SEA_BOTTOM)),
                                                        f(rnd.uniform(0.8, 2.2))))
    P.append('<g fill="#FFFFFF" opacity="0.22">%s</g>' % "".join(ms))

    # seafloor top boundary
    floor = boundary(SEA_BOTTOM, 6, 0.006, 0.4)
    # back row of sponges (behind floor edge, softened)
    back = []
    for x in (230, 470, 760, 1180, 1700, 1860):
        h = rnd.uniform(40, 80)
        back.append(F.sponge_vase(x + rnd.uniform(-30, 30), floor(x) + 6, h, h * 0.6,
                                  mix(NACRE, SLATE, 0.35), mix(NACRE, SLATE, 0.15), op=0.55))
    P.append('<g filter="url(#blur2)">%s</g>' % "".join(back))

    # ---------------------------------------------------------------- strata
    bands = [
        # (thickness, colour, lamination colour)
        (34, mix(SANDSTONE, BONE, 0.30), SAND_DEEP),   # seafloor sand
        (58, BONE, SAND_DEEP),
        (70, mix(SANDSTONE, OCHRE, 0.35), mix(SAND_DEEP, SLATE, 0.1)),
        (46, mix(BONE, SANDSTONE, 0.55), SAND_DEEP),
        (88, SANDSTONE, SAND_DEEP),
        (40, mix(SAND_DEEP, SANDSTONE, 0.45), mix(SAND_DEEP, SLATE, 0.2)),
        (80, mix(BONE, SANDSTONE, 0.35), SAND_DEEP),
        (62, mix(OCHRE, SANDSTONE, 0.50), mix(SAND_DEEP, SLATE, 0.15)),
        (96, mix(SANDSTONE, SAND_DEEP, 0.30), mix(SAND_DEEP, SLATE, 0.2)),
        (60, mix(SAND_DEEP, SANDSTONE, 0.25), mix(SAND_DEEP, SLATE, 0.25)),
        (400, mix(SAND_DEEP, SANDSTONE, 0.45), mix(SAND_DEEP, SLATE, 0.2)),  # calm base
    ]
    tops = []
    y = SEA_BOTTOM
    bnds = [floor]
    for i, (th, col, lam) in enumerate(bands):
        y += th
        amp = 4 + (i % 3) * 3
        bnds.append(boundary(y, amp, 0.0035 + 0.0011 * (i % 4), rnd.uniform(0, 6.28), tilt=-0.012))
    strata = []
    for i, (th, col, lam) in enumerate(bands):
        top, bot = bnds[i], bnds[i + 1]
        strata.append('<path d="%s" fill="%s"/>' % (poly_between(top, bot), col))
        # thin laminations inside thicker beds
        nl = int(th / 14)
        for k in range(1, nl):
            t = k / float(nl)
            lf = (lambda tt, a=top, b=bot: (lambda x: a(x) + (b(x) - a(x)) * tt))(t)
            strata.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" opacity="%s"/>' % (
                line_path(lf), lam, f(rnd.uniform(0.6, 1.4)), f(rnd.uniform(0.10, 0.22))))
        # dark contact line at each bed top
        strata.append('<path d="%s" fill="none" stroke="%s" stroke-width="2" opacity="0.28"/>' % (
            line_path(top), mix(SAND_DEEP, SLATE, 0.35)))
        strata.append('<path d="%s" fill="none" stroke="%s" stroke-width="1.2" opacity="0.35" transform="translate(0,2)"/>' % (
            line_path(top), BONE))
    P.append("\n".join(strata))
    # deeper = slightly darker
    P.append('<rect x="0" y="%d" width="%d" height="%d" fill="url(#shade)"/>' % (SEA_BOTTOM, W, H - SEA_BOTTOM))

    def mid(i, x, t=0.5):
        return bnds[i](x) + (bnds[i + 1](x) - bnds[i](x)) * t

    def tones(col_bg, depth):
        dark = mix(col_bg, SLATE, 0.30 + 0.05 * depth)
        light = mix(col_bg, "#FFFFFF", 0.35)
        return dark, light

    # ---------------------------------------------------------------- life on the seafloor
    life = []
    # sponges standing on the floor
    for x, h in ((140, 95), (330, 60), (610, 120), (905, 70), (1330, 105), (1610, 64), (1790, 130), (1860, 75)):
        life.append(F.sponge_vase(x, floor(x) + 5, h, h * 0.62, mix(NACRE, SLATE, 0.55), mix(NACRE_LIGHT, NACRE, 0.4),
                                  op=0.92, lean=rnd.uniform(-0.12, 0.12)))
    for x, h, s in ((520, 110, 3), (1100, 90, 5), (1450, 140, 7)):
        life.append(F.sponge_branch(x, floor(x) + 4, h, mix(NACRE_PINK, SLATE, 0.35), op=0.85, seed=s))
    # small trilobites crawling on the sand (squashed = perspective)
    for k, (x, s, r) in enumerate(((410, 52, -70), (700, 40, 100), (1240, 58, 80), (1560, 44, -95), (980, 34, 60))):
        yy = floor(x) + 14
        life.append('<g transform="translate(%s %s) scale(1 0.55)">%s</g>' % (
            f(x), f(yy), trilobite_group("sf%d" % k, body=mix(SLATE, NACRE, 0.25), groove=NACRE_LIGHT, sheen=False,
                                         segments=7, detail=2.5,
                                         transform="rotate(%s) scale(%s) translate(-128 -130)" % (r, s / 220.0))))
    P.append("\n".join(life))

    # ---------------------------------------------------------------- fossils in the rock
    fos = []
    uid = [0]

    def nid():
        uid[0] += 1
        return "fx%d" % uid[0]

    # band index -> list of fossils; positions spread, keep left-top (desktop icons) light
    b = bands
    # band 2 (ochre): trilobites + brachiopods
    d, l = tones(b[2][1], 1)
    fos.append(F.fossil_trilobite(560, mid(2, 560), 84, 18, d, l, op=0.75, uid=nid()))
    fos.append(F.fossil_trilobite(1420, mid(2, 1420, 0.55), 74, -24, d, l, op=0.72, uid=nid()))
    fos.append(F.brachiopod(980, mid(2, 980, 0.5), 28, 12, d, l, op=0.7))
    fos.append(F.brachiopod(1765, mid(2, 1765, 0.5), 26, -30, d, l, op=0.7))
    # band 4 (sandstone, thick): ammonites, crinoid with calyx, trilobite
    d, l = tones(b[4][1], 2)
    fos.append(F.ammonite(1180, mid(4, 1180), 46, 0.6, d, l, op=0.72))
    fos.append(F.ammonite(330, mid(4, 330, 0.55), 32, 2.2, d, l, op=0.65))
    pts = [(700 + i * 30, mid(4, 700 + i * 30, 0.78) - 6 * math.sin(i / 1.6)) for i in range(9)]
    fos.append(F.crinoid(pts, 9, d, l, op=0.70, calyx=True))
    fos.append(F.fossil_trilobite(1640, mid(4, 1640), 96, 96, d, l, op=0.72, uid=nid()))
    # band 6
    d, l = tones(b[6][1], 3)
    fos.append(F.brachiopod(200, mid(6, 200), 28, -8, d, l, op=0.7))
    fos.append(F.brachiopod(250, mid(6, 250, 0.6), 20, 28, d, l, op=0.65))
    fos.append(F.fossil_trilobite(880, mid(6, 880), 70, -150, d, l, op=0.6, segs=7, uid=nid()))
    pts = [(1300 + i * 26, mid(6, 1300 + i * 26, 0.35 + 0.03 * i)) for i in range(11)]
    fos.append(F.crinoid(pts, 7, d, l, op=0.62))
    fos.append(F.ammonite(1840, mid(6, 1840), 28, 4.0, d, l, op=0.65))
    # band 7 (ochre)
    d, l = tones(b[7][1], 3)
    fos.append(F.ammonite(620, mid(7, 620), 26, 1.0, d, l, op=0.65))
    fos.append(F.fossil_trilobite(1520, mid(7, 1520), 60, 40, d, l, op=0.6, segs=7, uid=nid()))
    # band 8 (deep): fish skeleton + broken crinoid stems
    d, l = tones(b[8][1], 4)
    fos.append(F.fish_skeleton(1130, mid(8, 1130, 0.5), 300, -4, d, l, op=0.62))
    for x0 in (360, 1690):
        pts = [(x0 + i * 22, mid(8, x0 + i * 22, 0.45) + 3 * math.sin(i)) for i in range(6)]
        fos.append(F.crinoid(pts, 6, d, l, op=0.55))
    # band 9: few small shells only
    d, l = tones(b[9][1], 4)
    for x in (520, 940, 1460):
        fos.append(F.brachiopod(x, mid(9, x), 20, rnd.uniform(-40, 40), d, l, op=0.5))
    P.append("\n".join(fos))

    body = "<defs>%s</defs>\n%s" % ("".join(defs), "\n".join(P))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">\n%s\n</svg>\n'
            % (W, H, W, H, body))


def grain(im, amount=5.0, seed=1):
    """Gentle low-contrast grain; slightly clumped so PNG still compresses."""
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    rng = np.random.default_rng(seed)
    h, w = a.shape[:2]
    n = rng.normal(0, 1, (h // 2 + 1, w // 2 + 1)).astype(np.float32)
    n = np.kron(n, np.ones((2, 2), np.float32))[:h, :w]
    a += n[..., None] * amount
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def save_small_png(im, path, colors=256):
    q = im.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    q.save(path, optimize=True)


def main():
    root, work = sys.argv[1], sys.argv[2]
    os.makedirs(work, exist_ok=True)
    out = os.path.join(root, "usr/share/backgrounds/trilobite")
    os.makedirs(out, exist_ok=True)
    svgp = os.path.join(work, "wallpaper.svg")
    with open(svgp, "w") as fh:
        fh.write(build_svg())
    for (w, h) in ((1366, 768), (1920, 1080), (2560, 1440)):
        tmp = os.path.join(work, "wp-%d.png" % w)
        subprocess.check_call(["rsvg-convert", "-w", str(w), "-h", str(h), "-o", tmp, svgp])
        im = Image.open(tmp).convert("RGB")
        im = grain(im, amount=4.0 if w < 2000 else 3.2, seed=w)
        save_small_png(im, os.path.join(out, "cambrian-strata-%dx%d.png" % (w, h)))
        if w == 1920:
            base = im
    # default.png is a symlink to the 1920x1080 file; the package's postinst makes it
    # (the shared build folder cannot hold symlinks).
    dp = os.path.join(out, "default.png")
    if os.path.lexists(dp):
        os.remove(dp)
    # greeter background: blurred + darker + slightly desaturated
    lg = base.filter(ImageFilter.GaussianBlur(14))
    lg = ImageEnhance.Brightness(lg).enhance(0.72)
    lg = ImageEnhance.Color(lg).enhance(0.85)
    lg = grain(lg, amount=2.5, seed=7)
    save_small_png(lg, os.path.join(out, "login.png"), colors=128)


if __name__ == "__main__":
    main()
