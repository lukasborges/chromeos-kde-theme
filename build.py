#!/usr/bin/env python3
"""Gera os arquivos do tema ChromeOS para KDE Plasma a partir de uma paleta única."""
import json
import pathlib

import aurorae
import icons
import plasma_style

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "theme"

PALETTES = {
    "Light": {
        "window": "248,249,252", "window_alt": "238,241,247",
        "view": "255,255,255", "view_alt": "244,246,250",
        "button": "232,238,248", "button_alt": "222,230,244",
        "header": "232,240,254", "header_inactive": "248,249,252",
        "fg": "31,31,31", "fg_inactive": "91,95,102",
        "accent": "59,111,216", "hover": "120,160,235",
        "sel_bg": "59,111,216", "sel_fg": "255,255,255",
        "link": "26,95,196", "visited": "123,72,196",
        "negative": "197,34,31", "neutral": "176,96,0", "positive": "24,128,56",
        "tooltip": "60,64,67", "tooltip_fg": "241,243,244",
        "compl": "32,33,36", "compl_fg": "232,234,237",
    },
    "Dark": {
        "window": "32,33,36", "window_alt": "41,42,45",
        "view": "40,41,44", "view_alt": "45,46,50",
        "button": "53,54,58", "button_alt": "60,64,67",
        "header": "47,59,82", "header_inactive": "32,33,36",
        "fg": "232,234,237", "fg_inactive": "189,193,198",
        "accent": "138,180,248", "hover": "174,203,250",
        "sel_bg": "138,180,248", "sel_fg": "32,33,36",
        "link": "138,180,248", "visited": "197,138,249",
        "negative": "242,139,130", "neutral": "253,214,99", "positive": "129,201,149",
        "tooltip": "232,234,237", "tooltip_fg": "32,33,36",
        "compl": "32,33,36", "compl_fg": "232,234,237",
    },
}


def group(p, bg, bg_alt, fg, fg_inactive=None):
    return {
        "BackgroundNormal": bg, "BackgroundAlternate": bg_alt,
        "DecorationFocus": p["accent"], "DecorationHover": p["hover"],
        "ForegroundNormal": fg, "ForegroundInactive": fg_inactive or p["fg_inactive"],
        "ForegroundActive": p["accent"], "ForegroundLink": p["link"],
        "ForegroundVisited": p["visited"], "ForegroundNegative": p["negative"],
        "ForegroundNeutral": p["neutral"], "ForegroundPositive": p["positive"],
    }


def color_scheme(variant, p, plasma_style=False):
    # No estilo do Plasma o fundo da dica vem do grupo Window, então o texto tem que vir de lá também
    tooltip = (p["window"], p["window_alt"], p["fg"]) if plasma_style else (p["tooltip"], p["tooltip"], p["tooltip_fg"])
    groups = {
        "Colors:Window": group(p, p["window"], p["window_alt"], p["fg"]),
        "Colors:View": group(p, p["view"], p["view_alt"], p["fg"]),
        "Colors:Button": group(p, p["button"], p["button_alt"], p["fg"]),
        "Colors:Header": group(p, p["header"], p["window_alt"], p["fg"]),
        "Colors:Header][Inactive": group(p, p["header_inactive"], p["window_alt"], p["fg"]),
        "Colors:Selection": group(p, p["sel_bg"], p["sel_bg"], p["sel_fg"], p["sel_fg"]),
        "Colors:Tooltip": group(p, *tooltip),
        "Colors:Complementary": group(p, p["compl"], p["compl"], p["compl_fg"], p["compl_fg"]),
    }
    lines = []
    for name, keys in groups.items():
        lines.append(f"[{name}]")
        lines += [f"{k}={v}" for k, v in keys.items()]
        lines.append("")
    lines += [
        "[General]", f"ColorScheme=ChromeOS{variant}", f"Name=ChromeOS {variant}", "shadeSortColumn=true", "",
        "[KDE]", "contrast=4", "",
        "[WM]",
        f"activeBackground={p['header']}", f"activeForeground={p['fg']}", f"activeBlend={p['fg']}",
        f"inactiveBackground={p['header_inactive']}", f"inactiveForeground={p['fg_inactive']}", f"inactiveBlend={p['fg_inactive']}",
        "",
    ]
    return "\n".join(lines)


def hexc(rgb):
    return "#" + "".join(f"{int(x):02x}" for x in rgb.split(","))


def kate_theme(variant, p):
    light = variant == "Light"
    kw, s, com, num, fn, typ = (
        ("#1f55c4", "#17783f", "#6b6f76", "#b3261e", "#7b3fbf", "#0b7285") if light
        else ("#8ab4f8", "#81c995", "#9aa0a6", "#f28b82", "#c58af9", "#78d9ec")
    )
    fg = hexc(p["fg"])
    sub = hexc(p["fg_inactive"])
    st = lambda c, **kw_: {"text-color": c, **kw_}
    styles = {
        "Normal": st(fg), "Keyword": st(kw, bold=True), "ControlFlow": st(kw, bold=True),
        "Function": st(fn), "Variable": st(typ), "Operator": st(fg), "BuiltIn": st(kw),
        "Extension": st(typ), "Preprocessor": st(fn), "Attribute": st(typ),
        "Char": st(s), "SpecialChar": st(num), "String": st(s), "VerbatimString": st(s),
        "SpecialString": st(num), "Import": st(fn), "DataType": st(fg), "DecVal": st(num),
        "BaseN": st(num), "Float": st(num), "Constant": st(num),
        "Comment": st(com, italic=True), "Documentation": st(com, italic=True),
        "Annotation": st(fn), "CommentVar": st(fn), "RegionMarker": st(kw),
        "Information": st(hexc(p["neutral"])), "Warning": st(hexc(p["negative"])),
        "Alert": st(hexc(p["negative"]), bold=True), "Error": st(hexc(p["negative"]), underline=True),
        "Others": st(fg),
    }
    accent = hexc(p["accent"])
    bg = hexc(p["view"])
    cur = "#eef3fd" if light else "#2f3440"
    sel = "#cfdcf7" if light else "#3a4a6b"
    editor = {
        "BackgroundColor": bg, "CodeFolding": cur, "BracketMatching": sel, "CurrentLine": cur,
        "IconBorder": bg, "IndentationLine": hexc(p["window_alt"]), "LineNumbers": sub,
        "CurrentLineNumber": accent, "MarkBookmark": accent, "MarkBreakpointActive": hexc(p["negative"]),
        "MarkBreakpointReached": hexc(p["neutral"]), "MarkBreakpointDisabled": sub,
        "MarkExecution": hexc(p["positive"]), "MarkWarning": hexc(p["neutral"]), "MarkError": hexc(p["negative"]),
        "ModifiedLines": hexc(p["neutral"]), "ReplaceHighlight": "#c8e6c9" if light else "#2e4a36",
        "SavedLines": hexc(p["positive"]), "SearchHighlight": "#fde293" if light else "#5c4a14",
        "TextSelection": sel, "Separator": hexc(p["window_alt"]), "SpellChecking": hexc(p["negative"]),
        "TabMarker": hexc(p["window_alt"]), "TemplateBackground": cur, "TemplatePlaceholder": sel,
        "TemplateFocusedPlaceholder": sel, "TemplateReadOnlyPlaceholder": cur, "WordWrapMarker": hexc(p["window_alt"]),
    }
    return {
        "metadata": {"name": f"ChromeOS {variant}", "revision": 1, "license": "MIT"},
        "text-styles": styles, "editor-colors": editor,
    }


WALLPAPER = {
    "Light": dict(base="#cfe0f7", a="#a9c7f2", b="#b7e2d2", c="#f6d7a7", d="#f3b8a8", wave="#ffffff", wave_op=0.35),
    "Dark": dict(base="#1b2433", a="#2b4a7e", b="#24515a", c="#3b3f6b", d="#5a4a2f", wave="#0f141e", wave_op=0.45),
}


def wallpaper_svg(w, h, c):
    sx, sy = w / 1440, h / 900
    s = min(sx, sy)
    def X(v): return round(v * sx)
    def Y(v): return round(v * sy)
    def R(v): return round(v * s * 1.15)
    wave = (f"M0 {Y(420)} C {X(300)} {Y(300)}, {X(520)} {Y(560)}, {X(900)} {Y(380)} "
            f"S {X(1300)} {Y(260)}, {w} {Y(360)} L{w} {h} L0 {h} Z")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<rect width="{w}" height="{h}" fill="{c['base']}"/>
<circle cx="{X(1180)}" cy="{Y(120)}" r="{R(360)}" fill="{c['a']}"/>
<circle cx="{X(260)}" cy="{Y(860)}" r="{R(420)}" fill="{c['b']}"/>
<circle cx="{X(820)}" cy="{Y(520)}" r="{R(220)}" fill="{c['c']}"/>
<circle cx="{X(1320)}" cy="{Y(780)}" r="{R(160)}" fill="{c['d']}"/>
<path d="{wave}" fill="{c['wave']}" fill-opacity="{c['wave_op']}"/>
</svg>
"""


# Anel deslocado ~4 px para a direita: o lançador fica com o mesmo espaçamento dos apps na pílula
LAUNCHER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">
<circle cx="15" cy="12" r="7" fill="none" stroke="#3b6fd8" stroke-width="2.4"/>
</svg>
"""


def main():
    (OUT / "color-schemes").mkdir(parents=True, exist_ok=True)
    (OUT / "kate-themes").mkdir(parents=True, exist_ok=True)
    (OUT / "wallpapers").mkdir(parents=True, exist_ok=True)
    (OUT / "desktoptheme").mkdir(parents=True, exist_ok=True)
    for variant, p in PALETTES.items():
        (OUT / "color-schemes" / f"ChromeOS{variant}.colors").write_text(color_scheme(variant, p))
        (OUT / "desktoptheme" / f"colors-{variant.lower()}").write_text(color_scheme(variant, p, plasma_style=True))
        (OUT / "kate-themes" / f"chromeos-{variant.lower()}.theme").write_text(json.dumps(kate_theme(variant, p), indent=2))
        for w, h in [(2560, 1080), (3840, 2160), (1920, 1080)]:
            (OUT / "wallpapers" / f"chromeos-{variant.lower()}-{w}x{h}.svg").write_text(wallpaper_svg(w, h, WALLPAPER[variant]))
    for name, pal in PALETTES.items():
        (OUT / f"launcher-{name.lower()}.svg").write_text(LAUNCHER_SVG.replace("#3b6fd8", "#%02x%02x%02x" % tuple(int(v) for v in pal["fg"].split(","))))
    aurorae.write(OUT / "aurorae")
    plasma_style.write(OUT / "desktoptheme")
    icons.write(OUT / "icons")


if __name__ == "__main__":
    main()
