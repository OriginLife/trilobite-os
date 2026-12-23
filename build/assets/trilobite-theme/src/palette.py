"""Trilobite OS palette (SPEC.md). Single source of truth for all generators."""
BONE = "#EFE6D2"
SANDSTONE = "#D8C29D"
SAND_DEEP = "#B89B72"
SLATE = "#2F3A40"
SLATE_DARK = "#1F272B"
NACRE = "#6E97A6"
NACRE_LIGHT = "#A9C7CF"
NACRE_PINK = "#C9B3C6"
# extra derived tones (not part of the public palette)
OCHRE = "#C9A066"
TERRACOTTA = "#B86A52"   # muted terracotta (close hover)
SEA_DEEP = "#24414C"
SEA_MID = "#3F6F7E"
SEA_TOP = "#8FB8C2"


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(c):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(v)))) for v in c[:3])


def mix(a, b, t):
    a, b = hex2rgb(a), hex2rgb(b)
    return rgb2hex(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))
