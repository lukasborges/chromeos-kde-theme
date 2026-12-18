"""Nomes dos ícones da área de trabalho sem a sombra preta e na cor do texto do esquema.

O Plasma fixa no código o texto branco com sombra e não tem opção para isso; aqui vai uma cópia do
componente da área de trabalho instalado, com essas duas linhas trocadas, na pasta do usuário, que
tem prioridade sobre a do sistema. A cópia é refeita a cada aplicação, a partir da versão instalada.
Imprime "mudou" quando a cópia mudou, para o apply.sh recarregar o plasmashell.
"""
import pathlib
import shutil
import sys

PACKAGE = "org.kde.desktopcontainment"
SYSTEM_DIRS = [pathlib.Path("/usr/share/plasma/plasmoids"), pathlib.Path("/usr/local/share/plasma/plasmoids")]
DELEGATE = "contents/ui/FolderItemDelegate.qml"

ROOT_VIEW_WHITE = '''                        if (main.isOnRootView) {
                            // In this situation there's a shadow or a background rect, both of which are always black
                            return "white";
                        }

'''
SHADOW = "renderShadow: main.isOnRootView && !renaming"


def patched(text):
    if ROOT_VIEW_WHITE not in text or SHADOW not in text:
        return None
    return (text.replace(ROOT_VIEW_WHITE, "")
                .replace(SHADOW, "renderShadow: false\n                    font.weight: Font.Medium"))


def snapshot(directory):
    return {p.relative_to(directory): p.read_bytes() for p in directory.rglob("*") if p.is_file()} if directory.exists() else {}


def install(data_dir):
    source = next((d / PACKAGE for d in SYSTEM_DIRS if (d / PACKAGE).exists()), None)
    target = data_dir / "plasma/plasmoids" / PACKAGE
    before = snapshot(target)
    shutil.rmtree(target, ignore_errors=True)
    text = patched((source / DELEGATE).read_text()) if source else None
    if text is not None:
        shutil.copytree(source, target)
        (target / DELEGATE).write_text(text)
    else:
        print("área de trabalho: versão do Plasma não reconhecida, nomes dos ícones ficam como estão", file=sys.stderr)
    if snapshot(target) != before:
        print("mudou")


def remove(data_dir):
    shutil.rmtree(data_dir / "plasma/plasmoids" / PACKAGE, ignore_errors=True)


if __name__ == "__main__":
    (remove if sys.argv[1:2] == ["--remove"] else install)(pathlib.Path(sys.argv[-1]))
