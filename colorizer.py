"""Configuração do Panel Colorizer: barra única translúcida com cada grupo de widgets numa pílula.

Parte do preset Default que vem com o próprio Colorizer e muda só o necessário.
"""
import copy
import json
import pathlib

PRESET = pathlib.Path.home() / ".local/share/plasma/plasmoids/luisbocanegra.panel.colorizer/contents/ui/presets/Default/settings.json"
PILL_RADIUS = 999  # o Colorizer limita à metade da altura: pílula completa
PILL_INSET = 5
BAR_PADDING = 12
BAR_ALPHA = 0.6   # fundo da barra; o desfoque fica ligado


def settings():
    g = copy.deepcopy(json.loads(PRESET.read_text())["globalSettings"])

    panel = g["panel"]["normal"]
    panel["enabled"] = True
    panel["blurBehind"] = True
    panel["backgroundColor"].update(enabled=True, sourceType=1, systemColor="backgroundColor",
                                    systemColorSet="Window", alpha=BAR_ALPHA)
    panel["radius"]["enabled"] = False
    panel["padding"] = {"enabled": True, "side": {"left": BAR_PADDING, "right": BAR_PADDING, "top": 0, "bottom": 0}}
    panel["border"]["enabled"] = False

    pill = g["widgets"]["normal"]
    pill["enabled"] = True
    pill["backgroundColor"].update(enabled=True, sourceType=1, systemColor="textColor",
                                   systemColorSet="View", alpha=0.06)
    pill["radius"] = {"enabled": True, "corner": {k: PILL_RADIUS for k in ("topLeft", "topRight", "bottomRight", "bottomLeft")}}
    pill["margin"] = {"enabled": True, "side": {"left": 4, "right": 4, "top": PILL_INSET, "bottom": PILL_INSET}}
    pill["border"]["enabled"] = False
    pill["borderSecondary"] = copy.deepcopy(pill["border"])  # sem isso o override do clima ganha contorno

    g["trayWidgets"]["normal"]["enabled"] = False
    g["nativePanel"]["background"].update(enabled=True, opacity=0, shadow=False)
    return {"globalSettings": g}


def write(out: pathlib.Path):
    if not PRESET.exists():
        return False
    out.write_text(json.dumps(settings()["globalSettings"], separators=(",", ":")))
    return True
