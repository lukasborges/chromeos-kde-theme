"""Ícones de terceiros fixados no painel com o mesmo tamanho visual dos círculos do tema.

Cada app traz a sua própria margem (o Chrome ocupa o quadro todo, o Bitwarden e o Zed bem menos), então
o ícone original é recortado na parte visível e reescalado: um círculo chega ao diâmetro dos nossos
(44 de 48) e um quadrado fica só um pouco menor, para não parecer maior que os círculos.
"""
import configparser
import io
import pathlib
import shutil
import subprocess
import sys


CANVAS = 48
SIZES = (16, 22, 24, 32, 48, 64, 96, 128, 256)
CIRCLE = 44
CIRCLE_FILL = 0.785          # área de um círculo dentro do seu quadrado
HOME = pathlib.Path.home()
ICON_ROOTS = [
    HOME / ".local/share/icons/hicolor",
    HOME / ".local/share/flatpak/exports/share/icons/hicolor",
    pathlib.Path("/var/lib/flatpak/exports/share/icons/hicolor"),
    pathlib.Path("/usr/local/share/icons/hicolor"),
    pathlib.Path("/usr/share/icons/hicolor"),
]
DESKTOP_DIRS = [
    HOME / ".local/share/applications",
    HOME / ".local/share/flatpak/exports/share/applications",
    pathlib.Path("/var/lib/flatpak/exports/share/applications"),
    pathlib.Path("/usr/share/applications"),
]


def pinned_icon_names():
    rc = configparser.RawConfigParser(strict=False, interpolation=None)
    rc.optionxform = str
    rc.read(HOME / ".config/plasma-org.kde.plasma.desktop-appletsrc")
    names = []
    for section in rc.sections():
        launchers = rc.get(section, "launchers", fallback="")
        for entry in filter(None, launchers.split(",")):
            if not entry.startswith("applications:"):
                continue
            desktop = next((d / entry.removeprefix("applications:") for d in DESKTOP_DIRS
                            if (d / entry.removeprefix("applications:")).exists()), None)
            if not desktop:
                continue
            for line in desktop.read_text(errors="ignore").splitlines():
                if line.startswith("Icon="):
                    icon = line[5:].strip()
                    if icon and "/" not in icon:
                        names.append(icon)
                    break
    return names


def find_icon(name):
    for root in ICON_ROOTS:
        svg = root / "scalable/apps" / f"{name}.svg"
        if svg.exists():
            return svg
    pngs = [p for root in ICON_ROOTS for p in root.glob(f"*/apps/{name}.png")]
    pngs.sort(key=lambda p: int(p.parent.parent.name.split("x")[0]) if "x" in p.parent.parent.name else 0)
    return pngs[-1] if pngs else None


def render(path):
    from PIL import Image
    if path.suffix == ".png":
        return Image.open(path).convert("RGBA")
    magick = shutil.which("magick") or shutil.which("convert") or "magick"  # ImageMagick 7 ou 6
    png = subprocess.run([magick, "-background", "none", "-density", "600", str(path),
                          "-resize", "512x512", "png:-"], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")


def normalized_pngs(image):
    """Um PNG por tamanho, reduzido direto do original com Lanczos: o Plasma usa o tamanho exato e não reescala."""
    from PIL import Image
    alpha = image.getchannel("A").point(lambda a: 255 if a > 24 else 0)
    box = alpha.getbbox()
    if not box:
        return {}
    image = image.crop(box)
    w, h = image.size
    fill = alpha.crop(box).histogram()[255] / (w * h)
    side = CIRCLE * min(1.0, (CIRCLE_FILL / fill) ** 0.25) / CANVAS
    out = {}
    for size in SIZES:
        scale = side * size / max(w, h)
        dw, dh = max(1, round(w * scale)), max(1, round(h * scale))
        canvas = Image.new("RGBA", (size, size))
        canvas.alpha_composite(image.resize((dw, dh), Image.LANCZOS), ((size - dw) // 2, (size - dh) // 2))
        out[size] = canvas
    return out


def main(theme_root):
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("python3-pillow ausente: ícones dos apps fixados ficam no tamanho original", file=sys.stderr)
        return
    root = pathlib.Path(theme_root)
    own = {p.stem for p in (root / "apps/scalable").glob("*.svg")}
    for name in dict.fromkeys(pinned_icon_names()):
        if name in own:
            continue
        src = find_icon(name)
        if not src:
            continue
        try:
            image = render(src)
        except (OSError, subprocess.CalledProcessError):  # SVG precisa do ImageMagick
            continue
        for size, png in normalized_pngs(image).items():
            (root / "apps" / str(size)).mkdir(parents=True, exist_ok=True)
            png.save(root / "apps" / str(size) / f"{name}.png")
        print(f"{name}: {src}")


if __name__ == "__main__":
    main(sys.argv[1])
