"""Estilo do Plasma "ChromeOS": herda tudo do Breeze e troca só o fundo do painel por uma pílula."""
import json
import pathlib

RADIUS = 24   # metade da altura do painel (48 px): pílula
EDGE = 10
MARGIN_X = 10
MARGIN_Y = 0
TASK_MARGIN_Y = 1

# (pasta, opacidade do fundo): Plasma usa translucent/ com blur, opaque/ sem composição
VARIANTS = [("widgets", 0.86), ("translucent/widgets", 0.72), ("opaque/widgets", 1.0)]


def _pieces(prefix, fill):
    R, E = RADIUS, EDGE
    p = f"{prefix}-" if prefix else ""
    shapes = {
        "topleft": f'<path d="M0 {R} A{R} {R} 0 0 1 {R} 0 L{R} {R} Z" {fill}/>',
        "top": f'<rect width="{E}" height="{R}" {fill}/>',
        "topright": f'<path d="M0 0 A{R} {R} 0 0 1 {R} {R} L0 {R} Z" {fill}/>',
        "left": f'<rect width="{R}" height="{E}" {fill}/>',
        "center": f'<rect width="{E}" height="{E}" {fill}/>',
        "right": f'<rect width="{R}" height="{E}" {fill}/>',
        "bottomleft": f'<path d="M0 0 L{R} 0 L{R} {R} A{R} {R} 0 0 1 0 0 Z" {fill}/>',
        "bottom": f'<rect width="{E}" height="{R}" {fill}/>',
        "bottomright": f'<path d="M0 0 L{R} 0 A{R} {R} 0 0 1 0 {R} Z" {fill}/>',
    }
    out, x = [], 0
    for name, body in shapes.items():
        out.append(f'<g id="{p}{name}" transform="translate({x},{0 if not prefix else 60})">{body}</g>')
        x += R + 6
    return "\n".join(out)


def panel_svg(opacity):
    fill = f'class="ColorScheme-Background" fill="currentColor" fill-opacity="{opacity}"'
    mask = 'fill="#000000"'
    hints = (
        f'<rect id="hint-left-margin" x="0" y="140" width="{MARGIN_X}" height="1" fill="none"/>'
        f'<rect id="hint-right-margin" x="20" y="140" width="{MARGIN_X}" height="1" fill="none"/>'
        f'<rect id="hint-top-margin" x="40" y="140" width="1" height="{MARGIN_Y}" fill="none"/>'
        f'<rect id="hint-bottom-margin" x="50" y="140" width="1" height="{MARGIN_Y}" fill="none"/>'
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="300" height="160">
<defs><style type="text/css" id="current-color-scheme">.ColorScheme-Background {{ color:#f8f9fc; }}</style></defs>
{_pieces("", fill)}
{_pieces("mask", mask)}
{hints}
</svg>
"""


TASK_R = 20   # raio do fundo do app: ~metade da altura do botão (pílula)
TASK_E = 6
LINE = 3      # traço indicador de app aberto


def _task_frame(state, bg_op, line_class, line_op):
    """Quadro de um estado do gerenciador de tarefas: fundo arredondado opcional e traço embaixo."""
    R, E = TASK_R, TASK_E
    bg = f'class="ColorScheme-Text" fill="currentColor" fill-opacity="{bg_op}"'
    ln = f'class="{line_class}" fill="currentColor" fill-opacity="{line_op}"'
    clear = 'fill="#000" fill-opacity="0"'

    def body(shape_bg, extra=""):
        return (f'<rect width="{{w}}" height="{{h}}" {clear}/>' + (shape_bg if bg_op else "") + extra)

    pieces = {
        "topleft": (R, R, f'<path d="M0 {R} A{R} {R} 0 0 1 {R} 0 L{R} {R} Z" {bg}/>'),
        "top": (E, R, f'<rect width="{E}" height="{R}" {bg}/>'),
        "topright": (R, R, f'<path d="M0 0 A{R} {R} 0 0 1 {R} {R} L0 {R} Z" {bg}/>'),
        "left": (R, E, f'<rect width="{R}" height="{E}" {bg}/>'),
        "center": (E, E, f'<rect width="{E}" height="{E}" {bg}/>'),
        "right": (R, E, f'<rect width="{R}" height="{E}" {bg}/>'),
        "bottomleft": (R, R, f'<path d="M0 0 L{R} 0 L{R} {R} A{R} {R} 0 0 1 0 0 Z" {bg}/>'),
        "bottom": (E, R, f'<rect width="{E}" height="{R}" {bg}/>'),
        "bottomright": (R, R, f'<path d="M0 0 L{R} 0 A{R} {R} 0 0 1 0 {R} Z" {bg}/>'),
    }
    out, x = [], 0
    for name, (w, h, shape) in pieces.items():
        extra = ""
        if name == "bottom" and line_op:
            extra = f'<rect y="{h - LINE - 1}" width="{w}" height="{LINE}" rx="0" {ln}/>'
        content = body(shape, extra).replace("{w}", str(w)).replace("{h}", str(h))
        out.append(f'<g id="{state}-{name}" transform="translate({x},0)">{content}</g>')
        x += max(w, 1) + 4
    return out


def tasks_svg():
    states = [
        # estado, opacidade do fundo, classe do traço, opacidade do traço
        ("normal", 0, "ColorScheme-Text", 0.55),
        ("hover", 0.08, "ColorScheme-Text", 0.55),
        ("focus", 0, "ColorScheme-Highlight", 1),
        ("attention", 0.10, "ColorScheme-NegativeText", 1),
        ("minimized", 0, "ColorScheme-Text", 0.3),
        ("progress", 0.18, "ColorScheme-Highlight", 0),
    ]
    rows = []
    for i, (state, bg_op, cls, line_op) in enumerate(states):
        rows.append(f'<g transform="translate(0,{i * 30})">' + "".join(_task_frame(state, bg_op, cls, line_op)) + "</g>")
    # Margens explícitas em todos os estados: sem elas o Plasma usa o raio como margem e encolhe o ícone
    hints = "".join(
        f'<rect id="{state}-hint-{side}-margin" x="{j * 10}" y="{200 + k * 10}" width="{6 if side in ("left", "right") else 1}" '
        f'height="{1 if side in ("left", "right") else TASK_MARGIN_Y}" fill="none"/>'
        for k, (state, *_rest) in enumerate(states)
        for j, side in enumerate(["left", "right", "top", "bottom"]))
    expanders = (
        '<path id="group-expander-top" d="M0 290 L8 230 L4 226 Z" class="ColorScheme-Text" fill="currentColor"/>'
        '<path id="group-expander-bottom" d="M10 286 L18 286 L14 290 Z" class="ColorScheme-Text" fill="currentColor"/>'
        '<path id="group-expander-left" d="M24 286 L24 294 L20 290 Z" class="ColorScheme-Text" fill="currentColor"/>'
        '<path id="group-expander-right" d="M28 226 L28 234 L32 230 Z" class="ColorScheme-Text" fill="currentColor"/>'
    )
    style = (".ColorScheme-Text { color:#1f1f1f; } .ColorScheme-Highlight { color:#3b6fd8; } "
             ".ColorScheme-NegativeText { color:#c5221f; }")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="300" height="240">\n'
            f'<defs><style type="text/css" id="current-color-scheme">{style}</style></defs>\n'
            + "\n".join(rows) + "\n" + hints + expanders + "\n</svg>\n")


BREEZE_DIALOG = pathlib.Path("/usr/share/plasma/desktoptheme/default/translucent/dialogs/background.svgz")
DIALOG_ALPHA = 0.8  # popups (menu, bandeja, calendário) mais translúcidos; o desfoque do Plasma continua
FRAME_PIECES = ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright")


def translucent_dialog():
    """Fundo dos popups do Breeze com as peças do quadro em DIALOG_ALPHA (sombra e máscara intactas)."""
    import gzip, re
    svg = gzip.decompress(BREEZE_DIALOG.read_bytes()).decode()
    for piece in FRAME_PIECES:
        svg = re.sub(rf'<g(\s+)id="{piece}"', rf'<g\1opacity="{DIALOG_ALPHA}" id="{piece}"', svg, count=1)
    return svg


def write(out_dir: pathlib.Path):
    root = out_dir / "ChromeOS"
    root.mkdir(parents=True, exist_ok=True)
    (root / "metadata.json").write_text(json.dumps({
        "KPlugin": {
            "Id": "ChromeOS", "Name": "ChromeOS",
            "Description": "Breeze com painel em pílula, inspirado no ChromeOS",
            "License": "MIT", "Version": "1.0",
        },
        # Sem X-Plasma-API e plasmarc, a tela de logout ignora as cores Complementary (texto escuro sobre escuro)
        "X-Plasma-API": "5.0",
        "X-Plasma-API-Minimum-Version": "6.0",
    }, indent=2))
    if BREEZE_DIALOG.exists():
        (root / "translucent" / "dialogs").mkdir(parents=True, exist_ok=True)
        (root / "translucent" / "dialogs" / "background.svg").write_text(translucent_dialog())
    (root / "plasmarc").write_text("[AdaptiveTransparency]\nenabled=true\n")
    for folder, opacity in VARIANTS:
        d = root / folder
        d.mkdir(parents=True, exist_ok=True)
        (d / "panel-background.svg").write_text(panel_svg(opacity))
    (root / "widgets" / "tasks.svg").write_text(tasks_svg())
