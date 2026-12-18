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
START_HERE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">
<style id="current-color-scheme">.ColorScheme-Text { color: #1f1f1f; }</style>
<circle class="ColorScheme-Text" cx="12" cy="12" r="7.5" fill="none" stroke="currentColor" stroke-width="2.2"/>
</svg>
"""


def write(out_dir: pathlib.Path, base=None):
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
        f"Directories=apps/scalable,{','.join(f'apps/{n}' for n in APP_SIZES)}\n\n"
        "[apps/scalable]\nSize=48\nMinSize=16\nMaxSize=512\nType=Scalable\nContext=Applications\n"
        + "".join(f"\n[apps/{n}]\nSize={n}\nType=Fixed\nContext=Applications\n" for n in APP_SIZES))
    if not base:
        for name, glyph in ICONS.items():
            color, path = GLYPHS[glyph]
            (apps / f"{name}.svg").write_text(icon_svg(color, path))
    for name in START_HERE:
        (apps / f"{name}.svg").write_text(START_HERE_SVG)


if __name__ == "__main__":
    import sys
    write(pathlib.Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None)
