#!/usr/bin/env bash
# Instala e aplica o tema ChromeOS no KDE Plasma 6.
# Uso: ./apply.sh [light|dark]
set -euo pipefail

VARIANT="${1:-light}"
case "$VARIANT" in
  light) NAME=Light ;;
  dark)  NAME=Dark ;;
  *) echo "uso: $0 [light|dark]" >&2; exit 1 ;;
esac

HERE="$(cd "$(dirname "$0")" && pwd)"
THEME="$HERE/theme"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
QDBUS="$(command -v qdbus-qt6 || command -v qdbus6 || command -v qdbus || true)"
CHANGEICONS="$(command -v plasma-changeicons || ls /usr/libexec/plasma-changeicons /usr/lib/*/libexec/plasma-changeicons /usr/lib/plasma-changeicons /usr/lib/libexec/plasma-changeicons 2>/dev/null | head -1 || true)"

# Dependências: Plasma 6 e as ferramentas de linha de comando dele
missing=()
for cmd in python3 kwriteconfig6 kreadconfig6 kpackagetool6 plasma-apply-desktoptheme plasma-apply-colorscheme plasma-apply-wallpaperimage kscreen-doctor; do
  command -v "$cmd" >/dev/null || missing+=("$cmd")
done
[ -n "$QDBUS" ] || missing+=("qdbus (qt6-tools)")
[ -n "$CHANGEICONS" ] || missing+=("plasma-changeicons")
if [ ${#missing[@]} -gt 0 ]; then
  echo "Faltam: ${missing[*]}" >&2
  echo "Este tema é para o KDE Plasma 6; veja as dependências no README." >&2
  exit 1
fi
"$QDBUS" org.kde.plasmashell /PlasmaShell >/dev/null 2>&1 || { echo "O plasmashell não está rodando: aplique de dentro de uma sessão Plasma." >&2; exit 1; }
python3 -c "import PIL" 2>/dev/null || echo "Aviso: sem python3-pillow os ícones dos apps fixados não são ajustados." >&2
command -v magick >/dev/null || command -v convert >/dev/null || echo "Aviso: sem ImageMagick os ícones SVG dos apps fixados não são ajustados." >&2

# Backup das configurações atuais na primeira aplicação (é o que restore.sh devolve)
if ! ls -d "$HERE"/backup/*/ >/dev/null 2>&1; then
  B="$HERE/backup/$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$B/extra"
  for f in kdeglobals kwinrc plasmarc plasmashellrc plasma-org.kde.plasma.desktop-appletsrc dolphinrc katerc kwriterc breezerc; do
    [ -f "$HOME/.config/$f" ] && cp -a "$HOME/.config/$f" "$B/"
  done
  "$QDBUS" org.kde.kded6 /modules/gtkconfig org.kde.GtkConfig.gtkTheme > "$B/extra/gtk-theme" 2>/dev/null || true
  echo "Backup das configurações atuais em $B"
fi

python3 "$HERE/build.py"
for svg in "$THEME"/wallpapers/*.svg; do
  png="${svg%.svg}.png"
  [ -f "$png" ] || inkscape "$svg" -o "$png" >/dev/null 2>&1 || magick "$svg" "$png" 2>/dev/null || true
done

mkdir -p "$DATA/plasma/desktoptheme" "$DATA/aurorae/themes" "$DATA/color-schemes" "$DATA/org.kde.syntax-highlighting/themes" "$DATA/wallpapers/ChromeOS"
cp "$THEME"/color-schemes/*.colors "$DATA/color-schemes/"
cp "$THEME"/kate-themes/*.theme "$DATA/org.kde.syntax-highlighting/themes/"
cp "$THEME"/wallpapers/*.png "$DATA/wallpapers/ChromeOS/"
rm -rf "$DATA/icons/ChromeOS" && cp -r "$THEME/icons/ChromeOS" "$DATA/icons/"
cp -r "$THEME"/aurorae/* "$DATA/aurorae/themes/"
rm -rf "$DATA/plasma/desktoptheme/ChromeOS" && cp -r "$THEME/desktoptheme/ChromeOS" "$DATA/plasma/desktoptheme/"
# Cores próprias do estilo: a tela de logout e outros diálogos do Plasma usam o grupo Complementary daqui
cp "$THEME/desktoptheme/colors-${NAME,,}" "$DATA/plasma/desktoptheme/ChromeOS/colors"

# Estilo do Plasma: Breeze com painel em pílula
rm -f "${XDG_CACHE_HOME:-$HOME/.cache}"/plasma_theme_ChromeOS*
plasma-apply-desktoptheme ChromeOS || true

# Cores
# troca rápida para outro esquema: o Plasma não recarrega um esquema que já está em uso
plasma-apply-colorscheme BreezeLight >/dev/null 2>&1 || true
plasma-apply-colorscheme "ChromeOS$NAME"

# Wallpaper no tamanho da tela principal
RES="$(kscreen-doctor -j 2>/dev/null | python3 -c '
import json,sys
o=[x for x in json.load(sys.stdin)["outputs"] if x.get("enabled")]
o.sort(key=lambda x: x.get("priority", 99))
m={x["id"]:x for x in o[0]["modes"]}[o[0]["currentModeId"]]
s=m["size"]; print(str(s["width"])+"x"+str(s["height"]))' 2>/dev/null || echo 3840x2160)"
WALL="$DATA/wallpapers/ChromeOS/chromeos-$VARIANT-$RES.png"
[ -f "$WALL" ] || WALL="$DATA/wallpapers/ChromeOS/chromeos-$VARIANT-3840x2160.png"
plasma-apply-wallpaperimage "$WALL"

# Janelas: decoração Aurorae ChromeOS, sem bordas, botões à direita (minimizar, maximizar, fechar)
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "__aurorae__svg__ChromeOS-$NAME"
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSize None
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto false
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft "M"  # ícone do app (menu da janela)
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight IAX
kwriteconfig6 --file breezerc --group Common --key OutlineIntensity OutlineOff
kwriteconfig6 --file breezerc --group Common --key ShadowSize ShadowLarge
kwriteconfig6 --file breezerc --group Common --key ShadowStrength 90
kwriteconfig6 --file breezerc --group Windeco --key DrawTitleBarSeparator false
kwriteconfig6 --file breezerc --group Windeco --key ButtonSize ButtonLarge
"$QDBUS" org.kde.KWin /KWin reconfigure || true

# Fontes: Inter na interface e JetBrains Mono no texto fixo, quando instaladas
has_font() { fc-list : family | grep -x "$1" >/dev/null; }
qfont() { echo "$1,$2,-1,5,$3,0,0,0,0,0,0,0,0,0,0,1"; }
if has_font Inter; then
  kwriteconfig6 --notify --file kdeglobals --group General --key font "$(qfont Inter 10 400)"
  kwriteconfig6 --notify --file kdeglobals --group General --key menuFont "$(qfont Inter 10 400)"
  kwriteconfig6 --notify --file kdeglobals --group General --key toolBarFont "$(qfont Inter 10 400)"
  kwriteconfig6 --notify --file kdeglobals --group General --key smallestReadableFont "$(qfont Inter 8 400)"
  kwriteconfig6 --notify --file kdeglobals --group WM --key activeFont "$(qfont Inter 10 500)"
fi
MONO=""
has_font "JetBrains Mono" && MONO="$(qfont 'JetBrains Mono' 10 400)"
[ -n "$MONO" ] && kwriteconfig6 --notify --file kdeglobals --group General --key fixed "$MONO"

# Kate e KWrite: tema de editor combinando
for rc in katerc kwriterc; do
  kwriteconfig6 --file "$rc" --group "KTextEditor Renderer" --key "Auto Color Theme Selection" false
  kwriteconfig6 --file "$rc" --group "KTextEditor Renderer" --key "Color Theme" "ChromeOS $NAME"
  [ -n "$MONO" ] && kwriteconfig6 --file "$rc" --group "KTextEditor Renderer" --key "Text Font" "$MONO"
done

# Ícones: com o Tela circle instalado, herda dele (variante com ícones de bandeja escuros no claro e
# claros no escuro) e só troca o botão do menu; sem ele, Breeze com os apps do KDE em círculos coloridos
# e os ícones dos apps fixados reescalados para o tamanho desses círculos
TELA="Tela-circle-${VARIANT}"
DARK_FLAG=""; [ "$VARIANT" = dark ] && DARK_FLAG="--dark"
if [ -f "$DATA/icons/$TELA/index.theme" ] || [ -f "/usr/share/icons/$TELA/index.theme" ] || [ -f "$HOME/.icons/$TELA/index.theme" ]; then
  rm -rf "$DATA/icons/ChromeOS"
  python3 "$HERE/icons.py" "$DATA/icons" "$TELA" ${DARK_FLAG}
else
  python3 "$HERE/icons.py" --start-here "$DATA/icons/ChromeOS" ${DARK_FLAG}
  python3 "$HERE/app_icons.py" "$DATA/icons/ChromeOS" || true
fi
rm -f "${XDG_CACHE_HOME:-$HOME/.cache}/icon-cache.kcache"
"$CHANGEICONS" ChromeOS >/dev/null 2>&1 || true

# Apps GTK 3 com Adwaita (os de GTK 4 + libadwaita já usam); o modo claro/escuro segue o esquema
"$QDBUS" org.kde.kded6 /modules/gtkconfig org.kde.GtkConfig.setGtkTheme Adwaita >/dev/null 2>&1 || true
for v in 3.0 4.0; do
  mkdir -p "$HOME/.config/gtk-$v"
  { echo "@import 'colors.css';"; cat "$HERE/gtk-titlebuttons.css"; } > "$HOME/.config/gtk-$v/gtk.css"
done
flatpak override --user --filesystem=xdg-config/gtk-3.0:ro --filesystem=xdg-config/gtk-4.0:ro 2>/dev/null || true

# Dolphin em lista com colunas, ícones pequenos, sem setas de expandir
kwriteconfig6 --file dolphinrc --group General --key GlobalViewProps true
mkdir -p "$DATA/dolphin/view_properties/global"
kwriteconfig6 --file "$DATA/dolphin/view_properties/global/.directory" --group Dolphin --key ViewMode 1
kwriteconfig6 --file "$DATA/dolphin/view_properties/global/.directory" --group Dolphin --key Version 4
kwriteconfig6 --file dolphinrc --group DetailsMode --key IconSize 32
kwriteconfig6 --file dolphinrc --group DetailsMode --key PreviewSize 32
kwriteconfig6 --file dolphinrc --group DetailsMode --key ExpandableFolders false

# Kate sem barra de menu nem barra de ferramentas (fica só o botão de menu ☰)
python3 "$HERE/kate_ui.py" || true
# o estado salvo das barras vence o arquivo de interface: limpa com o Kate fechado
pgrep -x kate >/dev/null || kwriteconfig6 --file "${XDG_STATE_HOME:-$HOME/.local/state}/katestaterc" --group MainWindow --key State --delete
STATE="${XDG_STATE_HOME:-$HOME/.local/state}"
kwriteconfig6 --file katerc --group MainWindow --key MenuBar Disabled
kwriteconfig6 --file "$STATE/katestaterc" --group MainWindow --key MenuBar Disabled
[ -f "$DATA/kate/anonymous.katesession" ] && kwriteconfig6 --file "$DATA/kate/anonymous.katesession" --group MainWindow0 --key MenuBar Disabled
for svc in $("$QDBUS" | grep -o 'org.kde.kate-[0-9]*'); do
  for w in $("$QDBUS" "$svc" | grep -o '^/kate/MainWindow_[0-9]*$'); do
    a="$w/actions/options_show_menubar"
    [ "$("$QDBUS" "$svc" "$a" org.qtproject.Qt.QAction.checked 2>/dev/null)" = true ] && "$QDBUS" "$svc" "$a" org.qtproject.Qt.QAction.trigger || true
  done
done

# Nomes dos ícones da área de trabalho sem sombra, na cor do texto do esquema
DESKTOP_LABELS="$(python3 "$HERE/desktop_labels.py" "$DATA")"

# Painel: o layout fica como está; o Panel Colorizer põe cada widget numa pílula
COLORIZER_PKG="$HERE/vendor/plasmoid-panel-colorizer-v8.3.0.plasmoid"
if [ ! -d "$DATA/plasma/plasmoids/luisbocanegra.panel.colorizer" ] && [ -f "$COLORIZER_PKG" ]; then
  kpackagetool6 -t Plasma/Applet -i "$COLORIZER_PKG"
fi
python3 -c "import sys; sys.path.insert(0, '$HERE'); import colorizer, pathlib; sys.exit(0 if colorizer.write(pathlib.Path('$THEME/colorizer.json'), '$VARIANT' == 'dark') else 1)" \
  || { echo "Panel Colorizer não instalado: rode com vendor/plasmoid-panel-colorizer-*.plasmoid" >&2; exit 1; }
# Ícones de status dos apps abertos agora, para a bandeja escondê-los
STATUS_ITEMS="$(for item in $("$QDBUS" org.kde.StatusNotifierWatcher /StatusNotifierWatcher org.kde.StatusNotifierWatcher.RegisteredStatusNotifierItems 2>/dev/null); do
  dbus-send --session --print-reply=literal --dest="${item%%/*}" "/${item#*/}" org.freedesktop.DBus.Properties.Get \
    string:org.kde.StatusNotifierItem string:Id 2>/dev/null | sed 's/^ *variant *//'
  echo  # o dbus-send não termina a linha
done)"
SCRIPT="$(STATUS_ITEMS="$STATUS_ITEMS" python3 - "$HERE/panel.js" "$THEME/colorizer.json" <<'PY'
import json, os, sys
js, cfg = sys.argv[1:3]
items = [i.strip() for i in os.environ["STATUS_ITEMS"].splitlines() if i.strip()]
print(open(js).read().replace("@COLORIZER_SETTINGS@", open(cfg).read()).replace("@STATUS_ITEMS@", json.dumps(items)))
PY
)"
OUT="$("$QDBUS" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$SCRIPT")"
echo "$OUT"
# espaçadores novos só se acomodam quando o painel é recarregado
# o componente da área de trabalho também só é relido quando o plasmashell reinicia
case "$OUT$DESKTOP_LABELS" in *reiniciar*|*mudou*) systemctl --user restart plasma-plasmashell.service ;; esac

echo "Tema ChromeOS $NAME aplicado."
