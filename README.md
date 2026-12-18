# Tema ChromeOS para KDE Plasma 6

Protótipo: https://claude.ai/artifact/37AqaAM6vB8cmMtC5i113L

## Instalar em outro desktop

Pelo GitHub:

```bash
git clone https://github.com/lukasborges/chromeos-kde-theme.git
```

```bash
cd chromeos-kde-theme && ./apply.sh light
```

Ou sem git, gerando o pacote nesta máquina:

```bash
./pack.sh
```

Copie `dist/chromeos-kde-theme.tar.gz` para o outro computador e, numa sessão Plasma 6 (Wayland ou X11):

```bash
tar xzf chromeos-kde-theme.tar.gz
```

```bash
cd chromeos-kde-theme && ./apply.sh light
```

Não precisa de sudo: tudo vai para `~/.config` e `~/.local/share` do usuário. Na primeira vez, o `apply.sh` guarda as configurações atuais em `backup/`, e o `restore.sh` volta para elas.

### Dependências

Obrigatório: KDE Plasma 6 com as ferramentas de linha de comando dele e Python 3. O `apply.sh` confere e diz o que falta.

Recomendado: o tema de ícones [Tela circle](https://github.com/vinceliuice/Tela-circle-icon-theme), fontes Inter e JetBrains Mono, e Kate. Sem o Tela circle, Pillow e ImageMagick servem para igualar o tamanho dos ícones dos apps fixados no painel.

| Distribuição | Comando |
|---|---|
| Fedora | `sudo dnf install python3-pillow ImageMagick rsms-inter-fonts jetbrains-mono-fonts-all kate` |
| Debian / Ubuntu / KDE neon | `sudo apt install python3-pil imagemagick fonts-inter fonts-jetbrains-mono qdbus-qt6 kate` |
| Arch | `sudo pacman -S python-pillow imagemagick inter-font ttf-jetbrains-mono qt6-tools kate` |
| openSUSE | `sudo zypper install python3-Pillow ImageMagick google-inter-fonts jetbrains-mono-fonts qt6-tools-qdbus kate` |

Sem as fontes, a interface fica com a fonte padrão do sistema. Sem Pillow ou ImageMagick, os ícones de terceiros ficam no tamanho original.

## Aplicar

```bash
./apply.sh light   # ou: ./apply.sh dark
```

O script gera os arquivos em `theme/` (via `build.py`), instala em `~/.local/share` e aplica:

- esquemas de cores `ChromeOS Light` / `ChromeOS Dark` (titlebar e toolbar em azul-claro unificados)
- wallpaper no tamanho da tela principal (1920x1080, 2560x1080 ou 3840x2160; outra resolução usa o de 3840x2160)
- decoração Aurorae `ChromeOS Light/Dark` (gerada por `aurorae.py`): barra de 32 px com o ícone do app à esquerda, cantos superiores arredondados, sombra leve, botões redondos à direita
- tema de ícones `ChromeOS` (gerado por `icons.py`): com o [Tela circle](https://github.com/vinceliuice/Tela-circle-icon-theme) instalado, herda dele (`Tela-circle-light` no claro, `Tela-circle-dark` no escuro) e só troca o botão do menu pelo anel do ChromeOS (`start-here`, na cor do texto do esquema), no lugar do logo da distribuição. Sem o Tela circle, herda o Breeze, troca Dolphin, Kate, Konsole, Configurações e Discover por círculos coloridos e usa o mesmo anel
- sem o Tela circle, os ícones dos outros apps fixados no painel (Chrome, Bitwarden, Zed…) são recortados e reescalados por `app_icons.py` na hora de aplicar, para ficarem do tamanho dos círculos; ícone dado por caminho absoluto no `.desktop` (AppImages) não entra. Apps fixados depois só entram quando o `apply.sh` roda de novo.
- bateria da bandeja deitada, só em contorno, com o traço dos ícones de volume e rede: raio quando carrega, contorno vermelho quando está no fim (também em `icons.py`)
- Dolphin em lista com colunas, ícones de 32 px e sem setas de expandir
- tema de editor `ChromeOS Light/Dark` para Kate e KWrite; Kate sem barra de menu nem barra de ferramentas (`kate_ui.py`), fica só o botão ☰
- fontes Inter (interface) e JetBrains Mono (texto fixo e editor), se instaladas
- estilo do Plasma `ChromeOS` (gerado por `plasma_style.py`): herda o Breeze; muda o gerenciador de tarefas (traço curto sob apps abertos, traço azul no app em foco), menus e popups translúcidos, dicas legíveis
- apps GTK com Adwaita, com os botões da barra de título iguais aos do Aurorae (`gtk-titlebuttons.css`); os flatpaks ganham leitura dessa configuração
- painel inferior com 52 px: clima à esquerda (só o ícone; a cidade se escolhe no próprio widget), menu e apps no centro, bandeja, relógio e "mostrar área de trabalho" à direita; saem o seletor de áreas de trabalho virtuais e o separador antes da bandeja; a bandeja mostra só volume, rede, bateria e notificações, e o resto (inclusive os ícones dos apps abertos na hora de aplicar) fica na seta; relógio só com a hora, em 12 pt. O painel fica translúcido, com cantos arredondados (16 px) quando flutua e retos quando encosta na borda (dois presets do Colorizer que ele troca sozinho), e cada widget ganha um fundo em pílula, com o [Panel Colorizer](https://github.com/luisbocanegra/plasma-panel-colorizer) (GPL-3.0, v8.3.0 em `vendor/`, instalado só para o usuário; configuração em `colorizer.py` e `panel.js`)
- nomes dos ícones da área de trabalho na cor do texto do esquema, sem a sombra preta: o Plasma fixa isso no código, então `desktop_labels.py` põe uma cópia ajustada do componente da área de trabalho na pasta do usuário, refeita a cada aplicação a partir da versão instalada (o `restore.sh` apaga)

Vale para o painel inferior que tem o gerenciador de tarefas (ou o primeiro painel inferior). Os outros painéis não são tocados.

## Desfazer

```bash
./restore.sh            # usa o backup mais recente em backup/
```

Volta as configurações do KDE, o tema GTK e o tema de ícones de antes, e remove o Panel Colorizer.

## Limites em relação ao protótipo

- Seleção em pílula na barra de Locais do Dolphin: depende do estilo de aplicativo Breeze.
- Apps de outras marcas (Chrome, Bitwarden etc.) mantêm o próprio logo.
- Kate mantém uma faixa só com o botão ☰, para não perder o acesso aos menus.
- Cantos inferiores das janelas ficam retos: o Aurorae desenha só em volta do conteúdo; o Aurorae v2 do KWin 6.8 lê uma máscara, mas não arredondou a base em dois testes.
