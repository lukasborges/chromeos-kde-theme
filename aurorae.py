"""Gera um tema Aurorae (decoração de janela SVG) no estilo ChromeOS."""
import pathlib

PAD = 20          # espaço da sombra em volta da janela
RADIUS = 14       # cantos superiores
EDGE = 10         # comprimento das peças que esticam
BTN = 24          # botões redondos (barra de 32 px com as bordas de 4)

VARIANTS = {
    "Light": dict(active="#e8f0fe", inactive="#f8f9fc", fg="#1f1f1f", fg_inactive="#5b5f66",
                  hover="#1f1f1f", hover_op=0.08, pressed_op=0.14,
                  shadow_active=0.10, shadow_inactive=0.05, outline="#000000", outline_op=0.08),
    "Dark": dict(active="#2f3b52", inactive="#202124", fg="#e8eaed", fg_inactive="#bdc1c6",
                 hover="#ffffff", hover_op=0.12, pressed_op=0.2,
                 shadow_active=0.28, shadow_inactive=0.16, outline="#ffffff", outline_op=0.08),
}


def _stops(a, start=0.0, reverse=False):
    """Paradas com queda rápida perto da borda (ease-out), em vez de linear."""
    curve = [(0, 1), (0.15, 0.55), (0.35, 0.25), (0.6, 0.08), (1, 0)]
    pts = [(start + (1 - start) * t, a * k) for t, k in curve]
    if start > 0:
        pts = [(0, a)] + pts
    if reverse:
        pts = [(1 - o, v) for o, v in reversed(pts)]
    return "".join(f'<stop offset="{o:.3f}" stop-color="#000" stop-opacity="{v:.4f}"/>' for o, v in pts)


def _frame(prefix, bg, shadow, uid):
    """Nove peças de FrameSvg: sombra em gradiente + fundo com cantos superiores arredondados."""
    P, R, E = PAD, RADIUS, EDGE
    M = P + R
    a = shadow
    defs = f"""
<linearGradient id="{uid}-v-down" x1="0" y1="0" x2="0" y2="{P}" gradientUnits="userSpaceOnUse">{_stops(a, reverse=True)}</linearGradient>
<linearGradient id="{uid}-v-up" x1="0" y1="{R}" x2="0" y2="{R + P}" gradientUnits="userSpaceOnUse">{_stops(a)}</linearGradient>
<linearGradient id="{uid}-h-right" x1="0" y1="0" x2="{P}" y2="0" gradientUnits="userSpaceOnUse">{_stops(a, reverse=True)}</linearGradient>
<linearGradient id="{uid}-h-left" x1="{R}" y1="0" x2="{R + P}" y2="0" gradientUnits="userSpaceOnUse">{_stops(a)}</linearGradient>
<radialGradient id="{uid}-tl" cx="{M}" cy="{M}" r="{M}" gradientUnits="userSpaceOnUse">{_stops(a, R / M)}</radialGradient>
<radialGradient id="{uid}-tr" cx="0" cy="{M}" r="{M}" gradientUnits="userSpaceOnUse">{_stops(a, R / M)}</radialGradient>
<radialGradient id="{uid}-bl" cx="{P}" cy="{R}" r="{P}" gradientUnits="userSpaceOnUse">{_stops(a)}</radialGradient>
<radialGradient id="{uid}-br" cx="{R}" cy="{R}" r="{P}" gradientUnits="userSpaceOnUse">{_stops(a)}</radialGradient>
"""
    def g(name, x, y, body):
        return f'<g id="{prefix}-{name}" transform="translate({x},{y})">{body}</g>\n'

    ox = 0
    parts = []
    # topleft: sombra radial + quarto de círculo
    parts.append(g("topleft", ox, 0,
        f'<rect width="{M}" height="{M}" fill="url(#{uid}-tl)"/>'
        f'<path d="M{P} {M} A{R} {R} 0 0 1 {M} {P} L{M} {M} Z" fill="{bg}"/>'))
    ox += M + 4
    parts.append(g("top", ox, 0,
        f'<rect width="{E}" height="{P}" fill="url(#{uid}-v-down)"/>'
        f'<rect y="{P}" width="{E}" height="{R}" fill="{bg}"/>'))
    ox += E + 4
    parts.append(g("topright", ox, 0,
        f'<rect width="{M}" height="{M}" fill="url(#{uid}-tr)"/>'
        f'<path d="M0 {P} A{R} {R} 0 0 1 {R} {M} L0 {M} Z" fill="{bg}"/>'))
    ox += M + 4
    parts.append(g("left", ox, 0,
        f'<rect width="{P}" height="{E}" fill="url(#{uid}-h-right)"/>'
        f'<rect x="{P}" width="{R}" height="{E}" fill="{bg}"/>'))
    ox += M + 4
    parts.append(g("center", ox, 0, f'<rect width="{E}" height="{E}" fill="{bg}"/>'))
    ox += E + 4
    parts.append(g("right", ox, 0,
        f'<rect width="{R}" height="{E}" fill="{bg}"/>'
        f'<rect x="{R}" width="{P}" height="{E}" fill="url(#{uid}-h-left)"/>'))
    ox += M + 4
    # base: cliente cobre a parte de cima (borda inferior = 0), então o canto fica reto
    parts.append(g("bottomleft", ox, 0,
        f'<rect width="{P}" height="{R}" fill="url(#{uid}-h-right)"/>'
        f'<rect x="{P}" width="{R}" height="{R}" fill="{bg}"/>'
        f'<rect y="{R}" width="{P}" height="{P}" fill="url(#{uid}-bl)"/>'
        f'<rect x="{P}" y="{R}" width="{R}" height="{P}" fill="url(#{uid}-v-up)"/>'))
    ox += M + 4
    parts.append(g("bottom", ox, 0,
        f'<rect width="{E}" height="{R}" fill="{bg}"/>'
        f'<rect y="{R}" width="{E}" height="{P}" fill="url(#{uid}-v-up)"/>'))
    ox += E + 4
    parts.append(g("bottomright", ox, 0,
        f'<rect width="{R}" height="{R}" fill="{bg}"/>'
        f'<rect x="{R}" width="{P}" height="{R}" fill="url(#{uid}-h-left)"/>'
        f'<rect y="{R}" width="{R}" height="{P}" fill="url(#{uid}-v-up)"/>'
        f'<rect x="{R}" y="{R}" width="{P}" height="{P}" fill="url(#{uid}-br)"/>'))
    return defs, "".join(parts)


def _flat(prefix, bg, y):
    """Peças para janela maximizada: sem sombra e sem cantos."""
    names = ["topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright"]
    return "".join(
        f'<rect id="{prefix}-{n}" x="{i * 8}" y="{y}" width="{4 if n == "center" else 1}" '
        f'height="{4 if n == "center" else 1}" fill="{bg}"/>\n' for i, n in enumerate(names))


def decoration_svg(c):
    d1, a1 = _frame("decoration", c["active"], c["shadow_active"], "a")
    d2, a2 = _frame("decoration-inactive", c["inactive"], c["shadow_inactive"], "i")
    flat = _flat("decoration-maximized", c["active"], 200) + _flat("decoration-maximized-inactive", c["inactive"], 220)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="240">\n<defs>{d1}{d2}</defs>\n'
            f'{a1}<g transform="translate(0,100)">{a2}</g>\n{flat}</svg>\n')


ICONS = {
    "close": '<path d="M11 11L21 21M21 11L11 21" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>',
    "minimize": '<path d="M10.5 16H21.5" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>',
    "maximize": '<rect x="10.5" y="10.5" width="11" height="11" rx="2" fill="none" stroke="{c}" stroke-width="1.6"/>',
    "restore": ('<rect x="10" y="13" width="9" height="9" rx="1.8" fill="none" stroke="{c}" stroke-width="1.6"/>'
                '<path d="M13 10.5H20A1.8 1.8 0 0 1 21.5 12V19" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round"/>'),
}


def button_svg(kind, c):
    states = [
        ("active", c["fg"], 0), ("hover", c["fg"], c["hover_op"]), ("pressed", c["fg"], c["pressed_op"]),
        ("inactive", c["fg_inactive"], 0), ("deactivated", c["fg_inactive"], 0),
        ("hover-inactive", c["fg_inactive"], c["hover_op"]), ("pressed-inactive", c["fg_inactive"], c["pressed_op"]),
    ]
    out = []
    for i, (state, fg, op) in enumerate(states):
        glyph = ""
        if op:
            glyph += f'<circle cx="16" cy="16" r="16" fill="{c["hover"]}" fill-opacity="{op}"/>'
        glyph += ICONS[kind].format(c=fg)
        # os desenhos usam uma grade de 32 px; escala para o tamanho do botão
        body = (f'<rect width="{BTN}" height="{BTN}" fill="#000" fill-opacity="0"/>'
                f'<g transform="scale({BTN / 32:.4f})">{glyph}</g>')
        if state == "deactivated":
            body = f'<g opacity="0.4">{body}</g>'
        out.append(f'<g id="{state}-center" transform="translate({i * (BTN + 4)},0)">{body}</g>')
    w = len(states) * (BTN + 4)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{BTN}">\n' + "\n".join(out) + "\n</svg>\n"


def rc(c):
    def rgb(h):
        return ",".join(str(int(h[i:i + 2], 16)) for i in (1, 3, 5))
    return f"""[General]
ActiveTextColor={rgb(c['fg'])}
InactiveTextColor={rgb(c['fg_inactive'])}
TitleAlignment=Left
TitleVerticalAlignment=Center
Animation=120
UseTextShadow=false
HaloActive=false
HaloInactive=false

[Layout]
BorderLeft=0
BorderRight=0
BorderBottom=0
TitleEdgeTop=4
TitleEdgeBottom=4
TitleEdgeLeft=8
TitleEdgeRight=8
TitleEdgeTopMaximized=2
TitleEdgeBottomMaximized=2
TitleEdgeLeftMaximized=8
TitleEdgeRightMaximized=8
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight={BTN}
ButtonWidth={BTN}
ButtonHeight={BTN}
ButtonSpacing=4
ButtonMarginTop=0
ButtonMarginTopMaximized=0
ExplicitButtonSpacer=8
PaddingTop={PAD}
PaddingBottom={PAD}
PaddingLeft={PAD}
PaddingRight={PAD}
"""


def write(out_dir: pathlib.Path):
    for variant, c in VARIANTS.items():
        name = f"ChromeOS-{variant}"
        d = out_dir / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "metadata.desktop").write_text(
            f"[Desktop Entry]\nName=ChromeOS {variant}\nComment=Decoração inspirada no ChromeOS\n"
            f"X-KDE-PluginInfo-Name={name}\nX-KDE-PluginInfo-Version=1.0\nX-KDE-PluginInfo-License=MIT\n"
            f"X-KDE-PluginInfo-Category=\nX-KDE-ServiceTypes=\n")
        (d / f"{name}rc").write_text(rc(c))
        (d / "decoration.svg").write_text(decoration_svg(c))
        for kind in ICONS:
            (d / f"{kind}.svg").write_text(button_svg(kind, c))
