#!/usr/bin/env bash
# Restaura as configurações do KDE guardadas antes do tema.
# Uso: ./restore.sh [pasta-de-backup]   (padrão: o backup mais recente)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
B="${1:-$(ls -d "$HERE"/backup/*/ 2>/dev/null | sort | tail -1)}"
B="${B%/}"
[ -n "$B" ] && [ -d "$B" ] || { echo "Nenhum backup em $HERE/backup: o tema nunca foi aplicado por este apply.sh." >&2; exit 1; }
QDBUS="$(command -v qdbus-qt6 || command -v qdbus6 || command -v qdbus)"
CHANGEICONS="$(command -v plasma-changeicons || ls /usr/libexec/plasma-changeicons /usr/lib/*/libexec/plasma-changeicons /usr/lib/plasma-changeicons /usr/lib/libexec/plasma-changeicons 2>/dev/null | head -1 || true)"
echo "Restaurando de $B"

systemctl --user stop plasma-plasmashell.service
for f in "$B"/*; do [ -f "$f" ] && cp -a "$f" "$HOME/.config/"; done
for f in breezerc katerc kwriterc; do [ -e "$B/$f" ] || rm -f "$HOME/.config/$f"; done

rm -f "$HOME/.local/share/kxmlgui5/kate/kateui.rc"
rm -rf "$HOME/.local/share/icons/ChromeOS"  # gerado a cada aplicação
kpackagetool6 -t Plasma/Applet -r luisbocanegra.panel.colorizer >/dev/null 2>&1 || true
python3 "$HERE/desktop_labels.py" --remove "${XDG_DATA_HOME:-$HOME/.local/share}"
rm -rf "$HOME/.config/panel-colorizer/presets/ChromeOS flutuante" "$HOME/.config/panel-colorizer/presets/ChromeOS encostado"
STATE="${XDG_STATE_HOME:-$HOME/.local/state}"
kwriteconfig6 --file "$STATE/katestaterc" --group MainWindow --key MenuBar --delete
[ -f "$HOME/.local/share/kate/anonymous.katesession" ] && kwriteconfig6 --file "$HOME/.local/share/kate/anonymous.katesession" --group MainWindow0 --key MenuBar --delete

SCHEME="$(kreadconfig6 --file "$B/kdeglobals" --group General --key ColorScheme)"
[ -n "$SCHEME" ] && plasma-apply-colorscheme "$SCHEME" || true
ICONS="$(kreadconfig6 --file "$B/kdeglobals" --group Icons --key Theme)"
[ -n "$ICONS" ] && [ -n "$CHANGEICONS" ] && "$CHANGEICONS" "$ICONS" || true
GTK="$(cat "$B/extra/gtk-theme" 2>/dev/null || true)"
"$QDBUS" org.kde.kded6 /modules/gtkconfig org.kde.GtkConfig.setGtkTheme "${GTK:-Breeze}" >/dev/null 2>&1 || true
for v in 3.0 4.0; do [ -d "$HOME/.config/gtk-$v" ] && echo "@import 'colors.css';" > "$HOME/.config/gtk-$v/gtk.css"; done
sed -i -E 's#xdg-config/gtk-[34]\.0:ro;##g' "$HOME/.local/share/flatpak/overrides/global" 2>/dev/null || true
PSTYLE="$(kreadconfig6 --file "$B/plasmarc" --group Theme --key name)"
plasma-apply-desktoptheme "${PSTYLE:-default}" || true
"$QDBUS" org.kde.KWin /KWin reconfigure || true
systemctl --user start plasma-plasmashell.service
echo "Pronto."
