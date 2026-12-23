#!/usr/bin/env python3
"""Build the "Trilobite" GTK3 theme by recolouring GTK3's built-in Adwaita (light).

usage: recolor_gtk3.py LIBGTK3_SO OUT_THEME_DIR
  LIBGTK3_SO     path to libgtk-3.so.0 (ideally the target system's; needs `gresource` on PATH)
  OUT_THEME_DIR  e.g. ROOTFS/usr/share/themes/Trilobite

Every colour literal inside declaration values (hex, rgb(), rgba(), white/black) is mapped by role:
  * neutral greys  -> warm ramp keyed on lightness (bone / sandstone / sand-deep / slate)
  * blues          -> nacre family, keeping lightness (accent #3584e4 -> nacre exactly)
  * reds/oranges/greens -> muted terracotta / ochre / moss, keeping lightness
  * white text stays white; white backgrounds become warm paper; black text becomes slate-dark
Assets referenced with url("assets/...") are pointed at GTK's own resource:// copies (no files shipped).
"""
import colorsys
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palette import (BONE, SANDSTONE, SAND_DEEP, SLATE, SLATE_DARK, NACRE, NACRE_LIGHT, NACRE_PINK,
                     hex2rgb, rgb2hex, mix)

RES = "/org/gtk/libgtk/theme/Adwaita/gtk-contained.css"
PAPER = "#FBF8F1"

# neutral ramp: (source lightness 0..1, target colour)
RAMP = [
    (0.00, "#000000"),
    (0.07, "#141A1D"),
    (0.13, SLATE_DARK),
    (0.20, SLATE),
    (0.33, "#4A545A"),
    (0.45, "#6A6A62"),
    (0.57, "#8C8170"),
    (0.66, "#A08A6A"),
    (0.72, SAND_DEEP),
    (0.785, mix(SAND_DEEP, BONE, 0.38)),
    (0.83, SANDSTONE),
    (0.87, mix(SANDSTONE, BONE, 0.45)),
    (0.93, mix(BONE, SANDSTONE, 0.30)),
    (0.96, BONE),
    (0.985, "#F6F0E2"),
    (1.00, PAPER),
]

ACCENT_SRC_L = colorsys.rgb_to_hls(*[v / 255 for v in hex2rgb("#3584e4")])[1]


def ramp(L):
    for (l0, c0), (l1, c1) in zip(RAMP, RAMP[1:]):
        if L <= l1:
            t = 0 if l1 == l0 else (L - l0) / (l1 - l0)
            return hex2rgb(mix(c0, c1, t))
    return hex2rgb(RAMP[-1][1])


def hue_family(target_hex, L, src_L_anchor, sat_scale=1.0):
    """Recolour keeping relative lightness: src lightness == src_L_anchor maps to target exactly."""
    th, tl, ts = colorsys.rgb_to_hls(*[v / 255 for v in hex2rgb(target_hex)])
    if L >= src_L_anchor:
        nl = tl + (L - src_L_anchor) / (1 - src_L_anchor + 1e-9) * (0.985 - tl)
    else:
        nl = tl * (L / (src_L_anchor + 1e-9))
    s = min(1.0, ts * sat_scale)
    r, g, b = colorsys.hls_to_rgb(th, max(0, min(1, nl)), s)
    return (r * 255, g * 255, b * 255)


def map_rgb(rgb, prop):
    r, g, b = [v / 255 for v in rgb[:3]]
    h, L, s = colorsys.rgb_to_hls(r, g, b)
    hd = h * 360
    is_text = prop in ("color", "caret-color", "-gtk-secondary-caret-color")
    # pure white / black special cases
    if rgb[:3] == (255, 255, 255):
        if prop.startswith("background") or prop in ("border-color",):
            return hex2rgb(PAPER)
        return (255, 255, 255)
    if rgb[:3] == (0, 0, 0):
        return hex2rgb(SLATE_DARK) if is_text else (0, 0, 0)
    chroma = max(r, g, b) - min(r, g, b)
    if chroma < 0.09 or s < 0.12:
        return ramp(L)
    if 195 <= hd <= 240:                     # Adwaita blues -> nacre
        return hue_family(NACRE, L, ACCENT_SRC_L)
    if hd < 20 or hd >= 330:                 # reds -> muted terracotta
        return hue_family("#B5563F", L, 0.47, 0.9)
    if 20 <= hd < 50:                        # orange -> ochre
        return hue_family("#C98A3A", L, 0.48)
    if 70 <= hd < 170:                       # greens -> moss
        return hue_family("#6E8F45", L, 0.42)
    if 260 <= hd < 330:                      # purples -> nacre pink
        return hue_family(NACRE_PINK, L, 0.74)
    return ramp(L)


HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
RGBA = re.compile(r"rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*([\d.]+)\s*)?\)")
NAMED = re.compile(r"\b(white|black)\b")
DECL = re.compile(r"([-\w]+)(\s*:\s*)([^;{}]+)")


def recolor_value(prop, val):
    def hx(m):
        s = m.group(1)
        if len(s) == 3:
            s = "".join(c * 2 for c in s)
        return rgb2hex(map_rgb(hex2rgb(s), prop)).lower()

    def rg(m):
        rgb = tuple(int(float(m.group(i))) for i in (1, 2, 3))
        nr = tuple(int(round(v)) for v in map_rgb(rgb, prop))
        if m.group(4) is not None:
            return "rgba(%d, %d, %d, %s)" % (nr + (m.group(4),))
        return "rgb(%d, %d, %d)" % nr

    def nm(m):
        rgb = (255, 255, 255) if m.group(1) == "white" else (0, 0, 0)
        out = map_rgb(rgb, prop)
        if tuple(int(v) for v in out) == rgb:
            return m.group(1)
        return rgb2hex(out).lower()

    if "url(" in val:
        val = val.replace('url("assets/', 'url("resource:///org/gtk/libgtk/theme/Adwaita/assets/')
    val = HEX.sub(hx, val)
    val = RGBA.sub(rg, val)
    val = NAMED.sub(nm, val)
    return val


def recolor_css(css):
    out = []
    pos = 0
    # walk blocks: selector { declarations }
    for m in re.finditer(r"\{([^{}]*)\}", css):
        out.append(css[pos:m.start()])
        body = m.group(1)

        def dsub(d):
            prop = d.group(1).lower()
            return d.group(1) + d.group(2) + recolor_value(prop, d.group(3))
        out.append("{" + DECL.sub(dsub, body) + "}")
        pos = m.end()
    out.append(css[pos:])
    # @define-color lines (none in gtk-contained, but be safe)
    res = "".join(out)
    res = re.sub(r"(@define-color\s+[-\w]+\s+)([^;]+)", lambda m: m.group(1) + recolor_value("color", m.group(2)), res)
    return res


EXTRA = """
/* ===================== Trilobite OS additions ===================== */
/* Headerbars and CSD titlebars: sandstone with a fine strata line */
.titlebar:not(headerbar), headerbar {
  background: %(sand)s linear-gradient(to top, %(sand_d)s, %(sand_l)s);
  border-color: %(deep)s;
  box-shadow: inset 0 1px rgba(255, 255, 255, 0.35), inset 0 -2px rgba(184, 155, 114, 0.35);
  color: %(slate)s;
}
.titlebar:backdrop:not(headerbar), headerbar:backdrop {
  background: %(sand_l)s; border-color: %(deep)s; color: %(slate_dim)s;
}
headerbar .title, .titlebar .title { color: %(slate)s; font-weight: bold; }
headerbar .subtitle { color: %(slate_dim)s; }

/* Selections keep white text on nacre */
selection, *:selected, .view:selected, treeview.view:selected, iconview:selected,
row:selected, flowbox flowboxchild:selected, entry selection, label selection {
  background-color: %(nacre)s; color: #ffffff;
}
row:hover:not(:selected) { background-color: rgba(169, 199, 207, 0.35); }

/* Scrollbars in sand-deep */
scrollbar slider { background-color: %(deep)s; }
scrollbar slider:hover { background-color: %(deep_d)s; }
scrollbar slider:active { background-color: %(nacre)s; }

/* Links */
*:link, button:link, button:link > label { color: #3f6f7e; }
*:visited, button:visited, button:visited > label { color: #7d5f7a; }

/* ------------------------------ XFCE panel ------------------------------ */
.xfce4-panel.background, .xfce4-panel.background.marching-ants {
  background-color: %(sand)s; background-image: none; color: %(slate)s;
  border-color: %(deep)s;
}
.xfce4-panel.background { border-top: 1px solid %(deep)s; }
.xfce4-panel button.flat, .xfce4-panel .tasklist button, .xfce4-panel #whiskermenu-button {
  color: %(slate)s; text-shadow: none; -gtk-icon-shadow: none; border-radius: 4px;
  background: transparent; border-color: transparent; box-shadow: none;
}
.xfce4-panel button.flat:hover, .xfce4-panel .tasklist button:hover, .xfce4-panel #whiskermenu-button:hover {
  background-color: rgba(255, 255, 255, 0.28); border-color: rgba(184, 155, 114, 0.6);
}
.xfce4-panel button.flat:checked, .xfce4-panel .tasklist button:checked,
.xfce4-panel button.flat:active, .xfce4-panel #whiskermenu-button:checked {
  background-color: rgba(110, 151, 166, 0.35); border-color: %(nacre)s; color: %(slate_dark)s;
}
.xfce4-panel label, .xfce4-panel .tasklist button label { color: %(slate)s; }
.xfce4-panel menu, .xfce4-panel .menu { background-color: %(bone)s; }
#XfcePanelWindow, XfcePanelWindow { background-color: %(sand)s; }
.xfce4-panel #pager, .xfce4-panel wnck-pager { background-color: %(sand)s; }

/* --------------------------- Whisker menu ---------------------------- */
#whiskermenu-window, #whiskermenu-window > *, window#whiskermenu-window {
  background-color: %(bone)s; color: %(slate)s;
}
#whiskermenu-window entry { background-color: #FBF8F1; color: %(slate_dark)s; border-color: %(deep)s; }
#whiskermenu-window treeview, #whiskermenu-window iconview, #whiskermenu-window .view {
  background-color: %(bone)s; color: %(slate)s;
}
#whiskermenu-window treeview:hover, #whiskermenu-window .view:hover { background-color: rgba(169, 199, 207, 0.45); }
#whiskermenu-window treeview:selected, #whiskermenu-window .view:selected,
#whiskermenu-window iconview:selected { background-color: %(nacre)s; color: #ffffff; }
#whiskermenu-window button { color: %(slate)s; }
#whiskermenu-window button:checked { background-color: rgba(110, 151, 166, 0.35); color: %(slate_dark)s; }
#whiskermenu-window scrollbar slider { background-color: %(deep)s; }

/* --------------------------- Desktop icon labels --------------------------- */
XfdesktopIconView.view, .xfdesktop-icon-view.view {
  background-color: transparent; color: #ffffff; text-shadow: 0 1px 2px rgba(31, 39, 43, 0.9);
}
XfdesktopIconView.view:selected, .xfdesktop-icon-view.view:selected {
  background-color: rgba(110, 151, 166, 0.85); color: #ffffff;
}
XfdesktopIconView.view.label, .xfdesktop-icon-view.view.label {
  background-color: transparent; color: #ffffff; text-shadow: 0 1px 2px rgba(31, 39, 43, 0.9);
}
XfdesktopIconView.view.label:selected, .xfdesktop-icon-view.view.label:selected {
  background-color: rgba(110, 151, 166, 0.85); color: #ffffff;
}

/* ------------------------------- Notifications ------------------------------ */
#XfceNotifyWindow { background-color: %(bone)s; color: %(slate)s; border: 1px solid %(deep)s; border-radius: 6px; }
#XfceNotifyWindow progressbar progress { background-color: %(nacre)s; }

/* ------------------------------- Terminal tabs ------------------------------ */
vte-terminal { padding: 4px; }
""" % dict(sand=SANDSTONE, sand_d=mix(SANDSTONE, SAND_DEEP, 0.25), sand_l=mix(SANDSTONE, BONE, 0.35),
           deep=SAND_DEEP, deep_d=mix(SAND_DEEP, SLATE, 0.25), slate=SLATE, slate_dark=SLATE_DARK,
           slate_dim=mix(SLATE, SANDSTONE, 0.35), nacre=NACRE, bone=BONE)


def main():
    lib, out = sys.argv[1], sys.argv[2]
    css = subprocess.check_output(["gresource", "extract", lib, RES]).decode("utf-8")
    ver = ""
    try:
        ver = subprocess.check_output(["sh", "-c", "strings -n 6 '%s' | grep -m1 -E '^3\\.24\\.[0-9]+$' || true" % lib]).decode().strip()
    except Exception:
        pass
    res = recolor_css(css)
    gdir = os.path.join(out, "gtk-3.0")
    os.makedirs(gdir, exist_ok=True)
    header = ("/* Trilobite GTK3 theme for Trilobite OS.\n"
              " * Generated by assets/trilobite-theme/src/recolor_gtk3.py from GTK %s built-in Adwaita (LGPL-2.1+),\n"
              " * recoloured to the Trilobite palette. Do not edit by hand; re-run the generator. */\n" % (ver or "3.24"))
    with open(os.path.join(gdir, "gtk.css"), "w") as fh:
        fh.write(header + res + EXTRA)
    with open(os.path.join(out, "index.theme"), "w") as fh:
        fh.write("[Desktop Entry]\nType=X-GNOME-Metatheme\nName=Trilobite\n"
                 "Comment=Fossil-toned theme for Trilobite OS (bone, sandstone, slate, nacre)\n"
                 "Encoding=UTF-8\n\n[X-GNOME-Metatheme]\nGtkTheme=Trilobite\n")
    # report leftovers that look Adwaita-blue
    left = [c for c in set(re.findall(r"#[0-9a-f]{6}", res)) if c in ("#3584e4", "#f6f5f4", "#2e3436", "#cdc7c2")]
    print("gtk.css written (%d bytes); untouched Adwaita key colours: %s" % (len(res) + len(EXTRA), left or "none"))


if __name__ == "__main__":
    main()
