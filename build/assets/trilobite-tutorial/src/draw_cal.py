#!/usr/bin/env python3
"""Draws Cal, the guide in the Trilobite OS tutorial: one still SVG per pose.

    python3 draw_cal.py OUT_DIR

Cal is a Calymene (the trilobite that rolls up into a ball) in the flat browns of the icon set.
Every still shares one 400x400 canvas (user space from -40,-48) with the feet at y=334, so shots can be swapped in place.
"""
import math
import os
import sys

INK = "#3A2515"
SHELL, SHELL_DK, SHELL_LT = "#9B7149", "#7E5B38", "#BB9062"
BELLY, BELLY_LINE, FACE = "#F3E4C3", "#D2B684", "#DABF92"
WHITE, IRIS = "#FFFAEC", "#C9853F"
RED, OCHRE, TEAL = "#B86A52", "#E0AF62", "#6E97A6"
MOUTH, TONGUE, BLUSH = "#5A2A20", "#D98A72", "#D98A6A"
W = 5  # weight of the dark line


def path(d, fill="none", w=W, ink=INK, extra=""):
    return (f'<path d="{d}" fill="{fill}" stroke="{ink}" stroke-width="{w}" '
            f'stroke-linejoin="round" stroke-linecap="round" {extra}/>')


def ell(x, y, rx, ry=None, fill="none", w=W, ink=INK, extra=""):
    stroke = f'stroke="{ink}" stroke-width="{w}"' if w else ""
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry or rx}" fill="{fill}" {stroke} {extra}/>'


def tube(d, width, fill):
    """A noodle limb: a fat dark line with a thinner coloured one inside."""
    return path(d, w=width + 2 * W) + path(d, w=width, ink=fill)


def group(body, transform):
    return f'<g transform="{transform}">{body}</g>'


# ------------------------------------------------------------------ body

def feet(kind):
    if kind == "jump":
        return (tube("M138 268 Q134 306 116 310", 17, SHELL) + tube("M182 268 Q186 306 204 310", 17, SHELL)
                + ell(110, 312, 18, 11, SHELL_DK) + ell(210, 312, 18, 11, SHELL_DK))
    if kind == "wide":
        return (tube("M138 290 L126 316", 17, SHELL) + tube("M182 290 L194 316", 17, SHELL)
                + ell(118, 324, 21, 11, SHELL_DK) + ell(202, 324, 21, 11, SHELL_DK))
    return (tube("M142 290 L140 316", 17, SHELL) + tube("M178 290 L180 316", 17, SHELL)
            + ell(134, 324, 21, 11, SHELL_DK) + ell(186, 324, 21, 11, SHELL_DK))


def torso():
    out = ""
    # pleurae: the ribbed, pointed shell showing on both sides, lowest first so the front overlaps the back
    out += path("M112 270 Q104 304 160 308 Q216 304 208 270 Z", SHELL_DK)
    for i in range(4, -1, -1):
        y, r = 194 + i * 21, (80, 84, 80, 72, 60)[i]
        out += path(f"M160 {y - 12} H{160 - r + 18} Q{160 - r - 2} {y - 8} {160 - r - 4} {y + 19} Q{160 - r + 12} {y + 13} 160 {y + 16} "
                    f"Q{160 + r - 12} {y + 13} {160 + r + 4} {y + 19} Q{160 + r + 2} {y - 8} {160 + r - 18} {y - 12} Z",
                    SHELL if i % 2 else SHELL_LT)
    out += path("M160 184 C194 184 202 222 200 250 C198 284 182 300 160 300 C138 300 122 284 120 250 "
                "C118 222 126 184 160 184 Z", BELLY)
    for y, r in ((222, 31), (242, 33), (262, 31), (281, 23)):
        out += path(f"M{160 - r} {y - 4} Q160 {y + 8} {160 + r} {y - 4}", w=3, ink=BELLY_LINE)
    return out


HAND = {  # arm shapes for the right-hand side of the picture; the other side is mirrored
    "down": ("M204 212 Q256 222 248 262", 248, 266),
    "hip": ("M204 212 Q276 226 214 258", 212, 259),
    "up": ("M204 216 Q290 222 296 128", 297, 122),
    "wave": ("M204 216 Q300 228 304 136", 305, 130),
    "out": ("M204 214 Q250 240 292 214", 297, 211),
    "chin": ("M204 218 Q246 238 192 192", 190, 190),
    "cheek": ("M204 222 Q276 232 252 176", 251, 172),
    "belly": ("M204 214 Q240 246 186 250", 184, 250),
    "salute": ("M204 216 Q318 204 262 100", 258, 96),
    "thumb": ("M204 216 Q262 256 288 222", 290, 217),
    "tool": ("M204 214 Q246 248 272 238", 274, 236),
}


def hand(x, y, kind):
    if kind == "thumb":
        return path(f"M{x - 4} {y - 6} Q{x - 9} {y - 28} {x + 2} {y - 29} Q{x + 10} {y - 28} {x + 7} {y - 6} Z", SHELL_LT) \
            + ell(x, y, 15, 13, SHELL_LT) + path(f"M{x + 2} {y - 3} h9 M{x + 2} {y + 4} h8", w=3)
    if kind in ("wave", "up", "salute"):
        tilt = {"wave": 18, "up": 4, "salute": -62}[kind]
        fingers = "".join(path(f"M0 0 L{dx} {dy}", w=13 + 2 * 4) for dx, dy in ((-13, -14), (0, -21), (13, -14)))
        fingers += "".join(path(f"M0 0 L{dx} {dy}", w=13, ink=SHELL_LT) for dx, dy in ((-13, -14), (0, -21), (13, -14)))
        return group(fingers + ell(0, 0, 13, 13, SHELL_LT) + ell(0, -1, 10.5, 10.5, SHELL_LT, 0), f"translate({x} {y}) rotate({tilt})")
    return ell(x, y, 14, 13, SHELL_LT)


def arm(kind, side):
    d, x, y = HAND[kind]
    body = tube(d, 14, SHELL) + hand(x, y, kind)
    return body if side > 0 else group(body, "translate(320 0) scale(-1 1)")


def leglets():
    out = ""
    for y in (244, 262):
        for s in (1, -1):
            out += path(f"M{160 + s * 42} {y} q{s * 12} 1 {s * 15} 9", w=8) + path(f"M{160 + s * 42} {y} q{s * 12} 1 {s * 15} 9", w=3, ink=SHELL_LT)
    return out


# ------------------------------------------------------------------ head

ANTENNA = {  # (left, right) curves and tips
    "perky": (("M126 62 Q112 20 74 26", 72, 27), ("M194 62 Q208 20 246 26", 248, 27)),
    "up": (("M130 60 Q128 24 108 6", 107, 8), ("M190 60 Q192 24 212 6", 213, 8)),
    "shock": (("M130 60 L122 38 L132 26 L118 8", 118, 9), ("M190 60 L198 38 L188 26 L202 8", 202, 9)),
    "droop": (("M126 64 Q66 26 50 98", 50, 102), ("M194 64 Q254 26 270 98", 270, 102)),
    "ask": (("M126 62 Q112 20 74 26", 72, 27), ("M194 62 Q222 40 204 20 Q190 6 184 22", 184, 23)),
    "point": (("M126 62 Q150 14 198 18", 201, 19), ("M194 62 Q226 28 270 40", 273, 41)),
    "sway": (("M126 62 Q90 50 92 14", 92, 12), ("M194 62 Q214 50 236 58 Q256 60 262 36", 263, 34)),
}


def antennae(kind):
    return "".join(tube(d, 4, SHELL_LT) + ell(x, y, 8, 8, OCHRE, 4) for d, x, y in ANTENNA[kind])


def star(x, y, r, fill, w=3, points=5, inner=.48):
    pts = []
    for i in range(points * 2):
        a, q = math.pi * i / points - math.pi / 2, r if i % 2 == 0 else r * inner
        pts.append(f"{x + math.cos(a) * q:.1f} {y + math.sin(a) * q:.1f}")
    return path("M" + " L".join(pts) + " Z", fill, w)


def eye(x, side, kind, look):
    y, r = 112, 31
    lx, ly = look
    if kind == "happy":
        return ell(x, y, r, r, SHELL_LT) + path(f"M{x - 17} {y + 8} Q{x} {y - 20} {x + 17} {y + 8}", w=7)
    if kind == "calm":
        return ell(x, y, r, r, SHELL_LT) + path(f"M{x - 17} {y} Q{x} {y + 17} {x + 17} {y}", w=7)
    if kind == "squeeze":
        return ell(x, y, r, r, SHELL_LT) + path(f"M{x - side * -14} {y - 13} L{x - side * 11} {y + 1} L{x + side * 14} {y + 14}", w=7)
    out = ell(x, y, r, r, WHITE)
    if kind == "star":
        return out + star(x, y + 1, 24, OCHRE, 3.5)
    if kind == "heart":
        return out + path(f"M{x} {y + 20} C{x - 34} {y - 2} {x - 15} {y - 26} {x} {y - 8} C{x + 15} {y - 26} {x + 34} {y - 2} {x} {y + 20} Z", RED, 3.5)
    if kind == "shock":
        return out + ell(x + lx * 6, y + ly * 6, 8, 8, INK, 0) + ell(x + lx * 6 + 3, y + ly * 6 - 3, 2.5, 2.5, WHITE, 0)
    px, py = x + lx * 10, y + 2 + ly * 9
    out += ell(px, py, 20, 20, IRIS, 0)
    # the facets of a compound eye
    for i in range(12):
        a = math.tau * i / 12
        out += ell(round(px + math.cos(a) * 16.2, 1), round(py + math.sin(a) * 16.2, 1), 2.1, 2.1, OCHRE, 0)
    out += ell(px, py, 12.5, 12.5, INK, 0) + ell(px + 5, py - 6, 5, 5, WHITE, 0) + ell(px - 5, py + 5, 2.4, 2.4, WHITE, 0)
    if kind in ("sleepy", "smug"):
        lid = 6 if kind == "sleepy" else -8
        out += path(f"M{x - r} {y - 1} A{r} {r} 0 0 1 {x + r} {y - 1} L{x + r - 1} {y + lid} Q{x} {y + lid + 7} {x - r + 1} {y + lid} Z", SHELL_LT, 4.5)
    return out + ell(x, y, r, r)


def brow(x, side, kind):
    if kind == "none":
        return ""
    dy, tilt = {"up": (-46, -3), "worried": (-42, -10), "keen": (-39, 9), "one": (-48 if side > 0 else -36, 0)}[kind]
    y = 112 + dy
    return path(f"M{x - 14} {y + tilt * -side * .5 + 4} Q{x} {y - 5} {x + 14} {y + tilt * side * .5 + 4}", w=7, ink=SHELL_DK) if kind != "keen" else \
        path(f"M{x - 15} {y - side * 5} L{x + 15} {y + side * -5 + side * 10 * -1 + (10 if side < 0 else 10) * 0}", w=7, ink=SHELL_DK)


def mouth(kind):
    y = 160
    if kind == "smile":
        return path(f"M140 {y - 4} Q160 {y + 15} 180 {y - 4}", w=5)
    if kind == "smirk":
        return path(f"M144 {y + 3} Q166 {y + 12} 180 {y - 6}", w=5)
    if kind == "flat":
        return path(f"M147 {y + 3} Q156 {y - 3} 163 {y + 3} T177 {y + 2}", w=5)
    if kind == "oh":
        return ell(160, y + 4, 11, 14, MOUTH, 4.5) + ell(160, y + 11, 6, 5, TONGUE, 0)
    if kind == "yawn":
        return ell(160, y + 3, 19, 17, MOUTH, 4.5) + ell(160, y + 12, 11, 6, TONGUE, 0)
    if kind == "tongue":
        return path(f"M168 {y + 3} q2 17 11 15 q9 -3 3 -20 Z", TONGUE, 4) + path(f"M142 {y} Q160 {y + 11} 182 {y - 4}", w=5)
    size = {"open": 20, "big": 27}[kind]
    return (path(f"M{160 - size} {y - 8} Q160 {y - 1} {160 + size} {y - 8} Q{160 + size - 2} {y + size - 2} 160 {y + size - 1} "
                 f"Q{160 - size + 2} {y + size - 2} {160 - size} {y - 8} Z", MOUTH, 4.5)
            + path(f"M{160 - size * .52:.1f} {y + size * .62:.1f} Q160 {y + size * .12:.1f} {160 + size * .52:.1f} {y + size * .62:.1f} Q160 {y + size * 1.02:.1f} {160 - size * .52:.1f} {y + size * .62:.1f} Z", TONGUE, 0))


def cap(kind):
    if kind == "hard":
        return (path("M106 74 Q104 26 160 24 Q216 26 214 74 Z", OCHRE) + path("M148 26 Q146 50 148 72 M172 26 Q174 50 172 72", w=4)
                + path("M94 76 Q160 54 226 76 Q228 86 218 86 Q160 68 102 86 Q92 86 94 76 Z", OCHRE))
    if kind == "night":
        return (path("M106 74 Q112 28 164 22 Q236 14 254 74 Q222 54 212 74 Q160 56 106 74 Z", TEAL)
                + path("M132 40 Q146 50 146 62 M170 24 Q186 40 188 62", w=4, ink="#A9C7CF")
                + ell(256, 82, 13, 13, BELLY) + path("M100 78 Q160 56 218 78", w=17) + path("M100 78 Q160 56 218 78", w=9, ink=BELLY))
    return (path("M112 58 Q92 30 122 22 Q160 8 198 22 Q228 30 208 58 Q160 42 112 58 Z", RED)
            + path("M111 56 Q160 38 209 56 L209 74 Q160 56 111 74 Z", BELLY)
            + path("M113 61 Q160 44 207 61", w=4, ink=OCHRE) + path("M113 67.5 Q160 50 207 67.5", w=4, ink=TEAL)
            + path("M108 74 Q160 50 212 74 Q204 90 160 78 Q116 90 108 74 Z", INK, 4)
            + ell(160, 37, 13, 13, OCHRE, 4) + path("M160 37 q4 -1 3 -5 q-3 -5 -8 -1 q-4 6 1 11 q7 4 12 -2", w=3))


def headphones():
    return (path("M52 112 Q46 14 160 14 Q274 14 268 112", w=15) + path("M52 112 Q46 14 160 14 Q274 14 268 112", w=6, ink=RED)
            + path("M38 96 h20 v44 h-20 q-10 -22 0 -44 Z", OCHRE) + path("M282 96 h-20 v44 h20 q10 -22 0 -44 Z", OCHRE))


def head(p):
    eyes, look = p.get("eyes", "open"), p.get("look", (0, 0))
    left, right = eyes if isinstance(eyes, tuple) else (eyes, eyes)
    out = antennae(p.get("antennae", "perky"))
    # cephalon: a wide half-moon shield with a pale rim and a short spine at each corner
    out += path("M160 46 C232 46 272 92 276 142 Q278 168 296 186 Q270 192 250 180 Q214 200 160 200 "
                "Q106 200 70 180 Q50 192 24 186 Q42 168 44 142 C48 92 88 46 160 46 Z", SHELL_LT)
    out += path("M160 58 C222 58 258 98 262 142 Q262 158 250 167 Q212 187 160 187 Q108 187 70 167 Q58 158 58 142 "
                "C62 98 98 58 160 58 Z", SHELL, 3)
    # glabella: the lobed bulge down the middle, with its side furrows
    out += path("M160 62 C186 62 184 100 190 126 C214 136 212 187 160 187 C108 187 106 136 130 126 C136 100 134 62 160 62 Z", FACE, 3)
    if p.get("blush", True):
        out += ell(88, 156, 13, 8, BLUSH, 0, extra='opacity=".75"') + ell(232, 156, 13, 8, BLUSH, 0, extra='opacity=".75"')
    out += eye(108, -1, left, look) + eye(212, 1, right, look)
    if p.get("headphones"):
        out += headphones()
    else:
        out += cap(p.get("cap", "guide"))
    out += brow(108, -1, p.get("brow", "none")) + brow(212, 1, p.get("brow", "none"))
    out += path("M153 137 q7 5 14 0", w=4) + mouth(p.get("mouth", "smile"))
    return group(out, f"translate(0 {p.get('dy', 0)}) rotate({p.get('tilt', 0)} 160 180)")


# ------------------------------------------------------------------ props and marks

def torch(angle):
    """A flashlight held at the hand; `angle` is where it shines, in degrees, 0 = right, 90 = down."""
    body = (path("M-22 -9 h34 v18 h-34 q-6 -9 0 -18 Z", TEAL) + path("M12 -9 L28 -17 V17 L12 9 Z", OCHRE)
            + ell(28, 0, 6, 17, "#FFF3C4") + ell(-4, -9, 5, 3, RED, 3))
    return group(body, f"translate(274 236) rotate({angle})") + ell(270, 239, 14, 13, SHELL_LT)


def shovel():
    return group(path("M0 -74 V50", w=15) + path("M0 -74 V50", w=6, ink=SHELL_LT) + path("M-14 -76 H14", w=15) + path("M-14 -76 H14", w=6, ink=RED)
                 + path("M-19 46 H19 V72 Q16 94 0 100 Q-16 94 -19 72 Z", TEAL), "translate(280 226) rotate(-7)") + ell(278, 232, 14, 13, SHELL_LT)


def text_mark(ch, x, y, size, fill, rot=0):
    marks = {"!": "M-7 -50 H9 L5 -16 H-4 Z M1 -8 a7 7 0 1 0 .1 0 Z",
             "?": "M-18 -36 Q-17 -56 2 -56 Q22 -55 21 -38 Q20 -28 8 -22 V-14 H-6 V-26 Q8 -33 7 -39 Q4 -45 -3 -42 L-6 -34 Z M1 -9 a7 7 0 1 0 .1 0 Z",
             "z": "M-14 -28 H14 V-20 L-2 -8 H14 V2 H-15 V-6 L1 -18 H-14 Z",
             "note": "M-4 -46 L20 -52 V-12 a10 8 0 1 1 -7 -8 V-36 L3 -33 V-6 a10 8 0 1 1 -7 -8 Z"}
    return group(path(marks[ch], fill, 4), f"translate({x} {y}) rotate({rot}) scale({size})")


def sparkle(x, y, r):
    return star(x, y, r, "#FFE9A8", 3, 4, .34)


POSES = {
    "wave": dict(arms=("hip", "wave"), mouth="open", antennae="perky", brow="up", tilt=-3),
    "happy": dict(arms=("down", "down"), eyes="happy", mouth="open", antennae="perky"),
    "excited": dict(arms=("up", "up"), feet="jump", lift=-22, eyes="star", mouth="big", antennae="up", marks=[sparkle(2, 40, 15), sparkle(318, 30, 18), sparkle(0, 226, 11)]),
    "curious": dict(arms=("down", "chin"), mouth="flat", brow="one", antennae="ask", look=(.6, -.7), tilt=6, marks=[text_mark("?", 316, 66, 1, OCHRE, 12)]),
    "proud": dict(arms=("hip", "hip"), feet="wide", eyes="happy", mouth="smirk", antennae="up", dy=-3, marks=[sparkle(14, 78, 14), sparkle(312, 96, 17)]),
    "surprised": dict(arms=("cheek", "cheek"), eyes="shock", mouth="oh", brow="up", antennae="shock", blush=False, marks=[text_mark("!", 312, 62, 1.2, RED, 10)]),
    "wink": dict(arms=("hip", "thumb"), eyes=("open", "happy"), mouth="open", antennae="perky", tilt=4),
    "music": dict(arms=("out", "out"), eyes="happy", mouth="smile", headphones=True, antennae="sway", tilt=-7, marks=[text_mark("note", 0, 70, .95, TEAL, -10), text_mark("note", 326, 92, .9, RED, 12)]),
    "sleepy": dict(arms=("down", "belly"), eyes="sleepy", mouth="yawn", cap="night", antennae="droop", tilt=5, dy=4, marks=[text_mark("z", 294, 40, .9, BELLY), text_mark("z", 322, 12, .65, BELLY)]),
    "laugh": dict(arms=("belly", "belly"), eyes="squeeze", mouth="big", antennae="up", tilt=-6),
    "love": dict(arms=("cheek", "cheek"), eyes="heart", mouth="open", antennae="perky", marks=[]),
    "salute": dict(arms=("hip", "salute"), mouth="smile", brow="up", antennae="up"),
    "dig": dict(arms=("hip", "tool"), feet="wide", mouth="tongue", cap="hard", antennae="droop", brow="none", look=(.5, .5), prop=shovel()),
    "point-up": dict(arms=("hip", "tool"), mouth="open", antennae="point", look=(.7, -.8), prop=torch(-42)),
    "point-side": dict(arms=("hip", "tool"), mouth="open", antennae="point", look=(1, .1), prop=torch(0)),
    "point-down": dict(arms=("hip", "tool"), mouth="open", antennae="point", look=(.7, .9), prop=torch(38)),
}


def draw(p):
    lift = p.get("lift", 0)
    out = ell(160, 336, 62 if not lift else 46, 8, "#000000", 0, extra='opacity=".28"')
    left, right = p["arms"]
    front = {"cheek", "chin", "salute", "up", "wave", "thumb"}  # these hands go over the face
    body = feet(p.get("feet", "stand")) + torso() + leglets()
    body += "".join(arm(k, s) for k, s in ((left, -1), (right, 1)) if k not in front)
    body += head(p)
    body += "".join(arm(k, s) for k, s in ((left, -1), (right, 1)) if k in front)
    body += p.get("prop", "")
    return out + group(body, f"translate(0 {lift})") + "".join(p.get("marks", []))


def ball():
    """Rolled up tight, the way a Calymene hides. Eyes peeking out."""
    out = ell(160, 336, 78, 9, "#000000", 0, extra='opacity=".28"')
    out += '<clipPath id="b"><circle cx="160" cy="248" r="84"/></clipPath>'
    out += ell(160, 248, 84, 84, SHELL)
    bands = ""
    for i, r in enumerate((150, 126, 102, 78, 54)):
        bands += ell(160, 372, r + 14, r + 4, SHELL_LT if i % 2 == 0 else SHELL, 4.5)
    out += f'<g clip-path="url(#b)">{bands}</g>'
    face = path("M82 226 Q90 164 160 164 Q230 164 238 226 Q206 252 160 252 Q114 252 82 226 Z", SHELL)
    eyes = eye(115, -1, "open", (0, .5)) + eye(205, 1, "open", (0, .5))
    out += face + group(eyes, "translate(24 122) scale(.85)") + ell(160, 248, 84, 84)
    out += group(cap("guide"), "translate(22 118) scale(.86)")
    return out


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="-40 -48 400 400">{body}</svg>\n'


if __name__ == "__main__":
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    for name, pose in POSES.items():
        with open(os.path.join(out_dir, name + ".svg"), "w") as f:
            f.write(svg(draw(pose)))
    with open(os.path.join(out_dir, "ball.svg"), "w") as f:
        f.write(svg(ball()))
    # the app icon: just his head
    with open(os.path.join(out_dir, "trilobite-tutorial.svg"), "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="18 -20 284 230">'
                + head(dict(mouth="open", antennae="perky")) + "</svg>\n")
