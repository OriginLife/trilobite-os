"""Original top-down trilobite drawn as SVG paths (shared by icons, logo, wallpaper).

Coordinates are in a 256x256 design box, head up, centred on x=128.
`trilobite_group(...)` returns an SVG <g> fragment.
"""
from palette import SLATE, SLATE_DARK, NACRE, NACRE_LIGHT, NACRE_PINK

CX = 128.0


def _f(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


def cephalon_path():
    # outer rim, genal spines sweeping back, straight-ish rear margin
    return ("M128,24 C172,24 204,52 210,94 C216,124 222,156 228,196 "
            "C216,168 208,132 196,107 L60,107 "
            "C48,132 40,168 28,196 C34,156 40,124 46,94 C52,52 84,24 128,24 Z")


def thorax_segments(n=8, y0=111.0, y1=204.0, hw0=64.0, hw1=50.0, gap=3.0):
    """Return list of (path, ytop, ybot, halfwidth) for thoracic segments."""
    segs = []
    h = (y1 - y0 - gap * (n - 1)) / n
    for i in range(n):
        top = y0 + i * (h + gap)
        bot = top + h
        t = i / max(1, n - 1)
        hw = hw0 + (hw1 - hw0) * t
        tip = 5.0 + 2.0 * (1 - t)          # pleural tips point backwards
        p = ("M{l1},{top} L{r1},{top} Q{r0},{top} {rt},{tipy} "
             "L{r2},{bot} L{l2},{bot} L{lt},{tipy} Q{l0},{top} {l1},{top} Z").format(
            l1=_f(CX - hw + 7), r1=_f(CX + hw - 7), top=_f(top), bot=_f(bot),
            r0=_f(CX + hw), rt=_f(CX + hw + 1.5), tipy=_f(bot + tip),
            r2=_f(CX + hw - 9), l2=_f(CX - hw + 9),
            l0=_f(CX - hw), lt=_f(CX - hw - 1.5))
        segs.append((p, top, bot, hw))
    return segs


def pygidium_path(top=207.0, hw=52.0, bottom=240.0):
    return ("M{l},{t} L{r},{t} C{r},{m} {rb},{b} {c},{b} C{lb},{b} {l},{m} {l},{t} Z").format(
        l=_f(CX - hw), r=_f(CX + hw), t=_f(top), m=_f(top + 20), b=_f(bottom),
        rb=_f(CX + hw * 0.55), lb=_f(CX - hw * 0.55), c=_f(CX))


def trilobite_group(uid="t", body=SLATE, groove=NACRE, sheen=True, segments=8,
                    transform="", eye=NACRE_LIGHT, detail=1.0, opacity=1.0, pleural=True):
    """Full-detail trilobite. `detail` scales groove stroke widths."""
    sw = 2.2 * detail
    out = []
    out.append('<g%s%s>' % ((' transform="%s"' % transform) if transform else "",
                           (' opacity="%s"' % _f(opacity)) if opacity < 1 else ""))
    if sheen:
        out.append(
            '<defs>'
            '<linearGradient id="{u}b" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="{b2}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
            '<linearGradient id="{u}s" x1="0.1" y1="0" x2="0.9" y2="1">'
            '<stop offset="0" stop-color="{nl}" stop-opacity="0.55"/>'
            '<stop offset="0.35" stop-color="{np}" stop-opacity="0.22"/>'
            '<stop offset="0.6" stop-color="{n}" stop-opacity="0.0"/>'
            '<stop offset="1" stop-color="{np}" stop-opacity="0.18"/></linearGradient>'
            '</defs>'.format(u=uid, b=body, b2="#3E525C", nl=NACRE_LIGHT, np=NACRE_PINK, n=NACRE))
        fill = "url(#%sb)" % uid
    else:
        fill = body
    shapes = [cephalon_path()]
    segs = thorax_segments(n=segments, gap=3.0 if segments > 6 else 6.0)
    shapes += [s[0] for s in segs]
    shapes.append(pygidium_path())
    out.append('<g fill="%s">' % fill)
    for s in shapes:
        out.append('<path d="%s"/>' % s)
    out.append('</g>')
    if sheen:
        out.append('<g fill="url(#%ss)">' % uid)
        for s in shapes:
            out.append('<path d="%s"/>' % s)
        out.append('</g>')
    # grooves: glabella outline, axial furrows, pleural furrows, eyes
    g = []
    g.append('<path d="M128,34 C143,34 150,46 150,60 C150,78 143,92 138,104 '
             'L118,104 C113,92 106,78 106,60 C106,46 113,34 128,34 Z" fill="none"/>')
    # cephalic border furrow
    g.append('<path d="M56,97 C62,58 90,36 128,36 C166,36 194,58 200,97" fill="none" stroke-opacity="0.55"/>')
    # axial furrows through thorax + pygidium
    g.append('<path d="M106,111 C108,150 111,192 114,207 C117,220 122,228 128,232 '
             'C134,228 139,220 142,207 C145,192 148,150 150,111" fill="none"/>')
    # pleural furrows (one per segment, each side)
    for (p, top, bot, hw) in (segs if pleural else []):
        yy = (top + bot) / 2
        g.append('<path d="M{a},{y} L{b},{y2} M{c},{y} L{d},{y2}" fill="none" stroke-opacity="0.6"/>'.format(
            a=_f(CX - 26), b=_f(CX - hw + 11), c=_f(CX + 26), d=_f(CX + hw - 11),
            y=_f(yy - 0.5), y2=_f(yy + 1.5)))
    # pygidium rings
    g.append('<path d="M90,218 C102,220 112,219 117,216 M166,218 C154,220 144,219 139,216" fill="none" stroke-opacity="0.6"/>')
    out.append('<g stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round">' % (groove, _f(sw)))
    out += g
    out.append('</g>')
    # eyes (crescents)
    out.append('<g fill="%s">' % eye)
    out.append('<path d="M84,86 C85,72 94,63 103,66 C97,70 92,79 91,91 Z"/>')
    out.append('<path d="M172,86 C171,72 162,63 153,66 C159,70 164,79 165,91 Z"/>')
    out.append('</g>')
    out.append('</g>')
    return "\n".join(out)


def svg_doc(w, h, body, vb=None):
    vb = vb or "0 0 %d %d" % (w, h)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%s">\n%s\n</svg>\n'
            % (w, h, vb, body))
