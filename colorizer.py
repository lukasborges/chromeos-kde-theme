"""Configuração do Panel Colorizer: painel translúcido com cada widget numa pílula.

Parte do preset Default que vem com o próprio Colorizer e liga só o fundo do painel e o dos widgets,
com cores do esquema atual; não depende de quais widgets o painel tem nem da ordem deles.
"""
import copy
import json
import pathlib

PRESET = pathlib.Path.home() / ".local/share/plasma/plasmoids/luisbocanegra.panel.colorizer/contents/ui/presets/Default/settings.json"
USER_PRESETS = pathlib.Path.home() / ".config/panel-colorizer/presets"
FLOATING_PRESET = USER_PRESETS / "ChromeOS flutuante"
DOCKED_PRESET = USER_PRESETS / "ChromeOS encostado"
PILL_RADIUS = 999  # o Colorizer limita à metade da altura: pílula completa
PANEL_RADIUS = 16


def settings(panel_radius, dark=False):
    g = copy.deepcopy(json.loads(PRESET.read_text())["globalSettings"])

    panel = g["panel"]["normal"]
    panel["enabled"] = True
    panel["blurBehind"] = True
    if dark:
        # mesmo padrão do claro: a barra clareia um pouco o que está atrás e as pílulas escurecem a barra
        # (a cor da janela no escuro é a mesma do fundo do wallpaper e o painel sumiria)
        panel["backgroundColor"].update(enabled=True, sourceType=0, custom="#ffffff", alpha=0.07)
    else:
        panel["backgroundColor"].update(enabled=True, sourceType=1, systemColor="backgroundColor",
                                        systemColorSet="Window", alpha=0.6)
    panel["radius"] = {"enabled": True, "corner": {k: panel_radius for k in ("topLeft", "topRight", "bottomRight", "bottomLeft")}}
    g["nativePanel"]["background"].update(enabled=True, opacity=0, shadow=False)

    pill = g["widgets"]["normal"]
    pill["enabled"] = True
    if dark:
        pill["backgroundColor"].update(enabled=True, sourceType=0, custom="#000000", alpha=0.22)
    else:
        pill["backgroundColor"].update(enabled=True, sourceType=1, systemColor="textColor",
                                       systemColorSet="View", alpha=0.06)
    pill["radius"] = {"enabled": True, "corner": {k: PILL_RADIUS for k in ("topLeft", "topRight", "bottomRight", "bottomLeft")}}
    pill["margin"] = {"enabled": True, "side": {"left": 2, "right": 2, "top": 4, "bottom": 4}}
    return g


def write(out: pathlib.Path, dark=False):
    """Grava um preset para o painel flutuante (cantos arredondados) e outro para o encostado
    na borda (cantos retos); o Colorizer troca entre eles sozinho quando o painel flutua ou não."""
    if not PRESET.exists():
        return False
    for directory, radius in ((FLOATING_PRESET, PANEL_RADIUS), (DOCKED_PRESET, 0)):
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "settings.json").write_text(json.dumps({"globalSettings": settings(radius, dark)}, separators=(",", ":")))
    out.write_text(json.dumps({
        "globalSettings": settings(PANEL_RADIUS, dark),
        "presetAutoloading": {"enabled": True, "floating": str(FLOATING_PRESET), "normal": str(DOCKED_PRESET)},
    }, separators=(",", ":")))
    return True
