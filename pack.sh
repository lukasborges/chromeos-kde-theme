#!/usr/bin/env bash
# Gera dist/chromeos-kde-theme.tar.gz para instalar em outro desktop.
# Leva o código, o Panel Colorizer e os wallpapers já em PNG (assim o outro lado não precisa do Inkscape);
# deixa de fora o backup e tudo que é desta máquina.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
NAME=chromeos-kde-theme
mkdir -p "$HERE/dist"
tar -C "$HERE" --transform "s#^#$NAME/#" -czf "$HERE/dist/$NAME.tar.gz" \
  README.md apply.sh restore.sh pack.sh panel.js gtk-titlebuttons.css \
  build.py aurorae.py icons.py app_icons.py plasma_style.py colorizer.py desktop_labels.py kate_ui.py \
  vendor theme/wallpapers/*.png
echo "$HERE/dist/$NAME.tar.gz"
