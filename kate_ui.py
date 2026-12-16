#!/usr/bin/env python3
"""Esconde a barra de ferramentas principal do Kate (o botão de menu ☰ fica).

Extrai o kateui.rc embutido no Kate instalado, marca mainToolBar como hidden e grava a
cópia local em ~/.local/share/kxmlgui5/kate/. O KXmlGui só usa a cópia local enquanto a
versão dela for igual ou maior que a do Kate, então uma atualização do Kate a anula sozinha.
"""
import glob
import os
import pathlib
import re
import subprocess
import sys


def extract():
    for lib in sorted(glob.glob("/usr/lib64/libkateprivate.so.*") + glob.glob("/usr/lib/*/libkateprivate.so.*")):
        data = pathlib.Path(lib).read_bytes()
        for m in re.finditer(rb"\x28\xb5\x2f\xfd", data):
            out = subprocess.run(["zstd", "-dc", "--no-check"], input=data[m.start():m.start() + 300000],
                                 capture_output=True).stdout
            if b'<gui name="kate"' in out[:400] and b"mainToolBar" in out:
                return out.decode("utf-8")
    return None


def main():
    ui = extract()
    if not ui:
        print("kateui.rc não encontrado; barra de ferramentas do Kate fica como está", file=sys.stderr)
        return 0
    patched = re.sub(r'<ToolBar name="mainToolBar"', '<ToolBar hidden="true" name="mainToolBar"', ui, count=1)
    dest = pathlib.Path(os.environ.get("XDG_DATA_HOME", pathlib.Path.home() / ".local/share")) / "kxmlgui5/kate/kateui.rc"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(patched)
    print(f"barra de ferramentas do Kate escondida ({dest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
