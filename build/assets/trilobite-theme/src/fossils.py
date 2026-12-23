"""Original fossil and Cambrian-life drawings as SVG fragments (all procedural)."""
import math

from trilo import trilobite_group


def f(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def ammonite(cx, cy, r, rot, dark, light, sw=1.6, op=0.8, ribs=True):
    """Coiled shell: logarithmic spiral whorls with ribs."""
    b = 0.20  # growth per radian
    turns = 3.2
    th_max = turns * 2 * math.pi
    a = r / math.exp(b * th_max)

    def pt(th, rr=None):
        rr = a * math.exp(b * th) if rr is None else rr
        ang = th + rot
        return cx + rr * math.cos(ang), cy + rr * math.sin(ang)

    out = ['<g opacity="%s">' % f(op)]
    # body disc
    out.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (f(cx), f(cy), f(r), dark))
    # whorl suture spiral
    d = []
    steps = 180
    for i in range(steps + 1):
        th = 1.2 + (th_max - 1.2) * i / steps
        x, y = pt(th)
        d.append(("M" if i == 0 else "L") + "%s,%s" % (f(x), f(y)))
    out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (
        " ".join(d), light, f(sw * 1.2)))
    if ribs:
        rr = []
        th = th_max
        while th > 2 * math.pi + 1.2:
            ro = a * math.exp(b * th)
            ri = a * math.exp(b * (th - 2 * math.pi))
            x1, y1 = pt(th - 0.04, ri + (ro - ri) * 0.08)
            xm, ym = pt(th - 0.10, ri + (ro - ri) * 0.55)
            x2, y2 = pt(th, ro * 0.98)
            rr.append("M%s,%s Q%s,%s %s,%s" % (f(x1), f(y1), f(xm), f(ym), f(x2), f(y2)))
            th -= 0.21
        out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" opacity="0.75"/>' % (
            " ".join(rr), light, f(sw * 0.8)))
    out.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="%s" opacity="0.6"/>' % (
        f(cx), f(cy), f(r), light, f(sw)))
    out.append('</g>')
    return "\n".join(out)


def crinoid(points, w, dark, light, op=0.8, calyx=False):
    """Stem of disc-shaped columnals along a polyline, optional cup with arms at the end."""
    out = ['<g opacity="%s">' % f(op)]
    # resample polyline
    segs = []
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        n = max(1, int(L / (w * 0.55)))
        for i in range(n):
            t = i / n
            segs.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, math.atan2(y2 - y1, x2 - x1)))
    for (x, y, ang) in segs:
        deg = math.degrees(ang) + 90
        out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="0.9" '
                   'transform="rotate(%s %s %s)"/>' % (
                       f(x - w / 2), f(y - w * 0.22), f(w), f(w * 0.44), f(w * 0.2), dark, light, f(deg), f(x), f(y)))
    if calyx:
        x, y, ang = segs[-1]
        ex, ey = points[-1]
        deg = math.degrees(ang) - 90
        g = ['<g transform="translate(%s %s) rotate(%s)">' % (f(ex), f(ey), f(deg))]
        g.append('<path d="M%s,0 C%s,%s %s,%s 0,%s C%s,%s %s,%s %s,0 Z" fill="%s"/>' % (
            f(-w * 0.6), f(-w * 1.2), f(w * 0.8), f(-w * 0.8), f(w * 1.8), f(w * 1.9),
            f(w * 0.8), f(w * 1.8), f(w * 1.2), f(w * 0.8), f(w * 0.6), dark))
        for k in range(-3, 4):
            a0 = k * 0.22
            L = w * (6.5 - abs(k) * 0.6)
            sx, sy = 0, w * 1.6
            cx1, cy1 = sx + math.sin(a0) * L * 0.5, sy + math.cos(a0) * L * 0.5
            ex2, ey2 = sx + math.sin(a0 * 1.6) * L, sy + math.cos(a0 * 1.6) * L
            g.append('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (
                f(sx), f(sy), f(cx1), f(cy1), f(ex2), f(ey2), dark, f(w * 0.45)))
            # pinnules
            for j in range(1, 7):
                t = j / 7.0
                px = sx + (ex2 - sx) * t
                py = sy + (ey2 - sy) * t
                g.append('<path d="M%s,%s l%s,%s M%s,%s l%s,%s" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (
                    f(px), f(py), f(w * 0.5), f(w * 0.5), f(px), f(py), f(-w * 0.5), f(w * 0.5), light, f(w * 0.18)))
        g.append('</g>')
        out += g
    out.append('</g>')
    return "\n".join(out)


def brachiopod(cx, cy, s, rot, dark, light, op=0.8):
    """Ribbed lamp-shell valve."""
    out = ['<g transform="translate(%s %s) rotate(%s) scale(%s)" opacity="%s">' % (f(cx), f(cy), f(rot), f(s / 40.0), f(op))]
    out.append('<path d="M0,-38 C14,-38 40,-22 40,4 C40,26 22,38 0,38 C-22,38 -40,26 -40,4 '
               'C-40,-22 -14,-38 0,-38 Z" fill="%s"/>' % dark)
    out.append('<path d="M-9,-38 Q0,-48 9,-38 Z" fill="%s"/>' % dark)
    ribs = []
    for k in range(-7, 8):
        a = k * 0.19
        ribs.append("M0,-36 L%s,%s" % (f(math.sin(a) * 44), f(-36 + math.cos(a) * 72)))
    out.append('<g clip-path="none"><path d="%s" stroke="%s" stroke-width="2.2" opacity="0.7"/></g>' % (" ".join(ribs), light))
    for k, sc in enumerate((0.45, 0.68, 0.88)):
        out.append('<path d="M%s,%s C%s,%s %s,%s 0,%s C%s,%s %s,%s %s,%s" fill="none" stroke="%s" stroke-width="1.6" opacity="0.6"/>' % (
            f(-40 * sc), f(4 * sc - 36 * (1 - sc)), f(-40 * sc), f(26 * sc), f(-22 * sc), f(38 * sc), f(38 * sc - 36 * (1 - sc) * 0),
            f(22 * sc), f(38 * sc), f(40 * sc), f(26 * sc), f(40 * sc), f(4 * sc - 36 * (1 - sc)), light))
    out.append('</g>')
    return "\n".join(out)


def fish_skeleton(cx, cy, L, rot, dark, light, op=0.75):
    """Simple bony-fish skeleton (deep layer)."""
    s = L / 300.0
    out = ['<g transform="translate(%s %s) rotate(%s) scale(%s)" opacity="%s" fill="none" stroke="%s" '
           'stroke-linecap="round" stroke-linejoin="round">' % (f(cx), f(cy), f(rot), f(s), f(op), dark)]
    # spine
    spine = [(x, 6 * math.sin(x / 60.0)) for x in range(-90, 131, 10)]
    out.append('<path d="M%s" stroke-width="6"/>' % " L".join("%s,%s" % (f(x), f(y)) for x, y in spine))
    # vertebrae ticks + ribs
    rib = []
    for x, y in spine[1:-2]:
        h = 46 * (1 - abs(x - 0) / 170.0) ** 0.7
        rib.append("M%s,%s q8,%s 14,%s" % (f(x), f(y), f(-h * 0.6), f(-h)))
        rib.append("M%s,%s q8,%s 14,%s" % (f(x), f(y), f(h * 0.6), f(h)))
    out.append('<path d="%s" stroke-width="3"/>' % " ".join(rib))
    # skull
    out.append('<path d="M-90,0 C-100,-30 -130,-40 -160,-14 C-170,-4 -170,6 -160,14 C-130,38 -100,30 -90,0 Z" '
               'fill="%s" stroke-width="2"/>' % dark)
    out.append('<circle cx="-138" cy="-6" r="8" fill="%s" stroke="none"/>' % light)
    out.append('<path d="M-150,10 L-120,14 M-110,-24 C-100,-10 -100,10 -110,26" stroke="%s" stroke-width="3"/>' % light)
    # tail fin rays
    tail = []
    for k in range(-5, 6):
        tail.append("M130,%s L%s,%s" % (f(spine[-1][1]), f(168 + abs(k) * 3), f(k * 9)))
    out.append('<path d="%s" stroke-width="2.4"/>' % " ".join(tail))
    # dorsal fin rays
    fin = []
    for k in range(8):
        x = -30 + k * 11
        fin.append("M%s,-40 l%s,-22" % (f(x), f(6 + k)))
    out.append('<path d="%s" stroke-width="2"/>' % " ".join(fin))
    out.append('</g>')
    return "\n".join(out)


def fossil_trilobite(cx, cy, s, rot, dark, light, op=0.8, segs=8, uid="ft"):
    return trilobite_group(uid, body=dark, groove=light, eye=light, sheen=False, segments=segs, detail=1.4,
                           transform="translate(%s %s) rotate(%s) scale(%s) translate(-128 -130)" % (
                               f(cx), f(cy), f(rot), f(s / 220.0)), opacity=op)


def sponge_vase(x, base, h, w, col, stripe, op=1.0, lean=0.0):
    """Flared vase sponge with a narrow foot, vertical canals and an open osculum."""
    top = base - h
    lx = lean * h  # top offset
    out = ['<g opacity="%s">' % f(op)]
    out.append('<path d="M%s,%s C%s,%s %s,%s %s,%s Q%s,%s %s,%s C%s,%s %s,%s %s,%s Z" fill="%s"/>' % (
        f(x - w * 0.12), f(base),
        f(x - w * 0.18), f(base - h * 0.45), f(x - w * 0.62 + lx), f(top + h * 0.35), f(x - w * 0.55 + lx), f(top),
        f(x + lx), f(top + w * 0.16), f(x + w * 0.55 + lx), f(top),
        f(x + w * 0.62 + lx), f(top + h * 0.35), f(x + w * 0.18), f(base - h * 0.45), f(x + w * 0.12), f(base), col))
    out.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/>' % (
        f(x + lx), f(top + w * 0.04), f(w * 0.5), f(w * 0.11), stripe))
    st = []
    for k in (-0.34, -0.12, 0.12, 0.34):
        st.append("M%s,%s Q%s,%s %s,%s" % (f(x + k * w * 0.25), f(base - 3), f(x + k * w * 0.9 + lx * 0.4),
                                          f(base - h * 0.5), f(x + k * w * 1.25 + lx), f(top + w * 0.1)))
    out.append('<path d="%s" fill="none" stroke="%s" stroke-width="1.5" stroke-linecap="round" opacity="0.45"/>' % (
        " ".join(st), stripe))
    out.append('</g>')
    return "\n".join(out)


def sponge_branch(x, base, h, col, op=1.0, seed=0):
    """Branching finger sponge."""
    out = ['<g opacity="%s" fill="none" stroke="%s" stroke-linecap="round">' % (f(op), col)]
    import random
    rnd = random.Random(seed)

    def br(x0, y0, ang, L, w, depth):
        x1 = x0 + math.sin(ang) * L
        y1 = y0 - math.cos(ang) * L
        out.append('<path d="M%s,%s Q%s,%s %s,%s" stroke-width="%s"/>' % (
            f(x0), f(y0), f(x0 + math.sin(ang) * L * 0.3), f(y0 - L * 0.6), f(x1), f(y1), f(w)))
        if depth > 0:
            br(x1, y1, ang - 0.35 - rnd.random() * 0.2, L * 0.7, w * 0.78, depth - 1)
            br(x1, y1, ang + 0.3 + rnd.random() * 0.2, L * 0.72, w * 0.78, depth - 1)
    br(x, base, rnd.uniform(-0.1, 0.1), h * 0.36, h * 0.11, 3)
    out.append('</g>')
    return "\n".join(out)


def anomalocarid(cx, cy, L, rot, col, op=0.6, flip=False):
    """Original radiodont-like swimmer silhouette: lobed flaps, frontal curled appendages, tail fan.
    Head points to -x (left) unless flip."""
    s = L / 300.0
    sx = -s if flip else s
    out = ['<g transform="translate(%s %s) rotate(%s) scale(%s %s)" opacity="%s" fill="%s">' % (
        f(cx), f(cy), f(rot), f(sx), f(s), f(op), col)]
    # body
    out.append('<path d="M-120,0 C-120,-22 -80,-26 -20,-22 C40,-18 90,-12 120,-4 C124,0 124,2 120,6 '
               'C90,14 40,20 -20,22 C-80,26 -120,22 -120,0 Z"/>')
    # lateral swimming flaps (both sides, decreasing)
    for i in range(11):
        x = -90 + i * 19
        w = 30 - i * 1.6
        ln = 34 - i * 1.8
        for sg, o in ((-1, 1.0), (1, 0.85)):
            out.append('<path d="M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z" opacity="%s"/>' % (
                f(x - w / 2), f(sg * 12), f(x - w * 0.35), f(sg * (12 + ln * 0.95)), f(x + w * 0.55), f(sg * (12 + ln)),
                f(x + w * 0.2), f(sg * (12 + ln * 0.45)), f(x + w * 0.6), f(sg * 10), f(o)))
    # tail fan
    for k, (dy, ang) in enumerate(((-10, -28), (0, -10), (10, 10), (0, 28))):
        out.append('<path d="M118,%s C150,%s 176,%s 184,%s C170,%s 150,%s 118,%s Z"/>' % (
            f(dy - 3), f(dy + ang * 0.4 - 8), f(dy + ang - 6), f(dy + ang), f(dy + ang + 4), f(dy + ang * 0.4 + 6), f(dy + 3)))
    # eyes on stalks
    out.append('<path d="M-104,-16 L-112,-34" stroke="%s" stroke-width="5" stroke-linecap="round"/>' % col)
    out.append('<ellipse cx="-114" cy="-38" rx="9" ry="7"/>')
    out.append('<path d="M-104,16 L-112,32" stroke="%s" stroke-width="5" stroke-linecap="round"/>' % col)
    out.append('<ellipse cx="-114" cy="35" rx="9" ry="7"/>')
    # frontal appendages: segmented, curling down/back with spines
    for side in (-1, 1):
        x, y = -118.0, 6.0 * side
        ang = math.pi  # pointing left
        x, y = -116.0, 2.0 + 7.0 * side
        ang = math.pi - 0.15
        w = 12.0 if side > 0 else 10.0
        for j in range(10):
            nx = x + math.cos(ang) * 11
            ny = y + math.sin(ang) * 11
            out.append('<circle cx="%s" cy="%s" r="%s"/>' % (f(nx), f(ny), f(w / 2)))
            # ventral spine
            out.append('<path d="M%s,%s l%s,%s" stroke="%s" stroke-width="2.2" stroke-linecap="round"/>' % (
                f(nx), f(ny), f(math.cos(ang - 1.9) * 9), f(math.sin(ang - 1.9) * 9), col))
            x, y = nx, ny
            ang -= 0.25  # curl down and back under the head
            w *= 0.93
    out.append('</g>')
    return "\n".join(out)
