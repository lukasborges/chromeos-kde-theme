"""Configuração do Panel Colorizer: painel translúcido com cada widget numa pílula.

Parte do preset Default que vem com o próprio Colorizer e liga só o fundo do painel e o dos widgets,
com cores do esquema atual; não depende de quais widgets o painel tem nem da ordem deles.
"""
import copy
import json
import pathlib

PRESET = pathlib.Path.home() / ".local/share/plasma/plasmoids/luisbocanegra.panel.colorizer/contents/ui/presets/Default/settings.json"
PILL_RADIUS = 999  # o Colorizer limita à metade da altura: pílula completa
PANEL_RADIUS = 16


def settings():
    g = copy.deepcopy(json.loads(PRESET.read_text())["globalSettings"])

    panel = g["panel"]["normal"]
    panel["enabled"] = True
    panel["blurBehind"] = True
    panel["backgroundColor"].update(enabled=True, sourceType=1, systemColor="backgroundColor",
                                    systemColorSet="Window", alpha=0.6)
    panel["radius"] = {"enabled": True, "corner": {k: PANEL_RADIUS for k in ("topLeft", "topRight", "bottomRight", "bottomLeft")}}
    g["nativePanel"]["background"].update(enabled=True, opacity=0, shadow=False)

    pill = g["widgets"]["normal"]
    pill["enabled"] = True
    pill["backgroundColor"].update(enabled=True, sourceType=1, systemColor="textColor",
                                   systemColorSet="View", alpha=0.06)
    pill["radius"] = {"enabled": True, "corner": {k: PILL_RADIUS for k in ("topLeft", "topRight", "bottomRight", "bottomLeft")}}
    pill["margin"] = {"enabled": True, "side": {"left": 2, "right": 2, "top": 4, "bottom": 4}}
    return g


def write(out: pathlib.Path):
    if not PRESET.exists():
        return False
    out.write_text(json.dumps(settings(), separators=(",", ":")))
    return True
