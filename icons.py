"""Tema de ícones "ChromeOS": herda o Breeze e troca os ícones dos apps do KDE por círculos coloridos."""
import pathlib

from app_icons import SIZES as APP_SIZES  # tamanhos dos ícones de outros apps gerados por app_icons.py

# nome do ícone -> (cor do círculo, desenho em 24x24, traço branco)
GLYPHS = {
    "folder": ("#3b6fd8", "M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"),
    "editor": ("#0f9d8a", "M4 20l4-1 11-11-3-3L5 16zM14 6l3 3"),
    "terminal": ("#3c4043", "M5 8l4 4-4 4M12 16h7"),
    "settings": ("#7b61c9", "M10.51 5.78 L10.86 3.48 L13.14 3.48 L13.49 5.78 L15.34 6.54 L17.22 5.16 L18.84 6.78 L17.46 8.66 L18.22 10.51 L20.52 10.86 L20.52 13.14 L18.22 13.49 L17.46 15.34 L18.84 17.22 L17.22 18.84 L15.34 17.46 L13.49 18.22 L13.14 20.52 L10.86 20.52 L10.51 18.22 L8.66 17.46 L6.78 18.84 L5.16 17.22 L6.54 15.34 L5.78 13.49 L3.48 13.14 L3.48 10.86 L5.78 10.51 L6.54 8.66 L5.16 6.78 L6.78 5.16 L8.66 6.54Z M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0z"),
    "store": ("#d9822b", "M6 3L4 6.5V19a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V6.5L18 3zM4 6.5h16M15.5 10a3.5 3.5 0 0 1-7 0"),
}

ICONS = {
    "org.kde.dolphin": "folder", "system-file-manager": "folder",
    "kate": "editor", "org.kde.kate": "editor",
    "utilities-terminal": "terminal", "org.kde.konsole": "terminal",
    "preferences-system": "settings", "systemsettings": "settings",
    "plasmadiscover": "store", "org.kde.discover": "store",
}


def icon_svg(color, path):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
<circle cx="24" cy="24" r="22" fill="{color}"/>
<g transform="translate(12,12)" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
<path d="{path}"/>
</g>
</svg>
"""

# Botão do menu: anel do lançador do ChromeOS, na cor do texto do esquema (segue claro e escuro).
# Os nomes cobrem o padrão do Kickoff no Plasma e o que as distribuições usam no lugar do logo delas.
START_HERE = ("start-here", "start-here-kde", "start-here-kde-symbolic", "start-here-symbolic")
# anel do lançador; a cor muda com a variante, porque o painel não recolore esse ícone
START_HERE_COLORS = {False: "#1f1f1f", True: "#e3e3e3"}
START_HERE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">
<style id="current-color-scheme">.ColorScheme-Text { color: @COLOR@; }</style>
<circle class="ColorScheme-Text" cx="12" cy="12" r="7.5" fill="none" stroke="currentColor" stroke-width="2.2"/>
</svg>
"""


# Bateria da bandeja só em contorno, com o mesmo traço dos ícones de volume e rede; o nível não é
# desenhado, só o raio quando carrega e o contorno vermelho quando está no fim
BATTERY_LEVELS = [f"{n:03d}" for n in range(0, 101, 10)]
BATTERY_PROFILES = ("", "-profile-performance", "-profile-balanced", "-profile-powersave")
BATTERY_LOW = ("000", "010")
BATTERY_BOLT = "M10.9 8.4 8.5 11.4h2l-.7 2.4 2.4-3.1h-2z"


def battery_svg(charging=False, low=False):
    color_class = "ColorScheme-NegativeText" if low else "ColorScheme-Text"
    bolt = f'<path class="ColorScheme-Text" fill="currentColor" d="{BATTERY_BOLT}"/>' if charging else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">
<style id="current-color-scheme">.ColorScheme-Text {{ color: #1f1f1f; }} .ColorScheme-NegativeText {{ color: #d93025; }}</style>
<g class="{color_class}">
<rect x="4.25" y="7.25" width="12" height="7.5" rx="2" fill="none" stroke="currentColor" stroke-width="1.5"/>
<rect x="17" y="9.25" width="1.5" height="3.5" rx=".6" fill="currentColor"/>
</g>{bolt}
</svg>
"""


def battery_icons():
    icons = {"battery-missing": battery_svg(), "battery-100-charged": battery_svg(charging=True),
             "battery-full-charged": battery_svg(charging=True)}
    # nomes antigos, por faixa, que o widget ainda usa quando não acha bateria no sistema
    for word in ("full", "good", "medium", "low", "caution", "empty"):
        icons[f"battery-{word}"] = battery_svg(low=word in ("caution", "empty"))
        icons[f"battery-{word}-charging"] = battery_svg(charging=True)
    icons["battery-charged"] = battery_svg(charging=True)
    for profile in BATTERY_PROFILES[1:]:
        icons[f"battery{profile}"] = battery_svg(charging=True)
    for level in BATTERY_LEVELS:
        for profile in BATTERY_PROFILES:
            icons[f"battery-{level}{profile}"] = battery_svg(low=level in BATTERY_LOW)
            icons[f"battery-{level}-charging{profile}"] = battery_svg(charging=True)
    return {**icons, **{f"{name}-symbolic": svg for name, svg in icons.items()}}


def write(out_dir: pathlib.Path, base=None, dark=False):
    """Sem base: Breeze com os apps do KDE em círculos. Com base (ex.: Tela-circle-light): herda dela e
    acrescenta só o anel do menu, porque a base já desenha os apps em círculo."""
    root = out_dir / "ChromeOS"
    apps = root / "apps" / "scalable"
    apps.mkdir(parents=True, exist_ok=True)
    inherits = f"{base},breeze,hicolor" if base else "breeze,hicolor"
    comment = f"{base} com o botão do menu do ChromeOS" if base else "Breeze com apps do KDE em círculos coloridos"
    (root / "index.theme").write_text(
        f"[Icon Theme]\nName=ChromeOS\nComment={comment}\n"
        f"Inherits={inherits}\nFollowsColorScheme=true\n"
        f"Directories=apps/scalable,status/scalable,{','.join(f'apps/{n}' for n in APP_SIZES)}\n\n"
        "[status/scalable]\nSize=22\nMinSize=16\nMaxSize=512\nType=Scalable\nContext=Status\n\n"
        "[apps/scalable]\nSize=48\nMinSize=16\nMaxSize=512\nType=Scalable\nContext=Applications\n"
        + "".join(f"\n[apps/{n}]\nSize={n}\nType=Fixed\nContext=Applications\n" for n in APP_SIZES))
    if not base:
        for name, glyph in ICONS.items():
            color, path = GLYPHS[glyph]
            (apps / f"{name}.svg").write_text(icon_svg(color, path))
    start_here(root, dark)
    status = root / "status" / "scalable"
    status.mkdir(parents=True, exist_ok=True)
    for name, svg in battery_icons().items():
        (status / f"{name}.svg").write_text(svg)


def start_here(root: pathlib.Path, dark=False):
    apps = root / "apps" / "scalable"
    apps.mkdir(parents=True, exist_ok=True)
    for name in START_HERE:
        (apps / f"{name}.svg").write_text(START_HERE_SVG.replace("@COLOR@", START_HERE_COLORS[dark]))


if __name__ == "__main__":
    # uso: icons.py PASTA [BASE] [--dark]   |   icons.py --start-here PASTA_DO_TEMA [--dark]
    import sys
    dark = "--dark" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--start-here" in sys.argv:
        start_here(pathlib.Path(args[0]), dark)
    else:
        write(pathlib.Path(args[0]), args[1] if len(args) > 1 else None, dark)
