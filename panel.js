// Pílulas no painel via Panel Colorizer, sem mexer no layout: cada widget ganha o próprio fundo arredondado.
// Vale para qualquer painel inferior (o padrão do Plasma ou o que o usuário montou).
// Executado por apply.sh via org.kde.PlasmaShell.evaluateScript. Idempotente.
const COLORIZER = "luisbocanegra.panel.colorizer";
const COLORIZER_SETTINGS = @COLORIZER_SETTINGS@;

const bottom = panels().filter(p => p.location === "bottom");
const bar = bottom.find(p => p.widgets().some(w => w.type.indexOf("taskmanager") >= 0 || w.type.indexOf("icontasks") >= 0))
  || bottom[0];
if (!bar) throw new Error("nenhum painel inferior");

// Apps no centro: gerenciador de tarefas do tamanho dos ícones, com um espaçador flexível de cada lado
const SPACER = "org.kde.plasma.panelspacer";
const ordered = () => bar.widgets().sort((a, b) => a.index - b.index);
let relayout = false;

// Sem o seletor de áreas de trabalho virtuais nem o separador que o painel padrão põe antes da bandeja
const REMOVE = ["org.kde.plasma.pager", "org.kde.plasma.marginsseparator"];
for (const w of bar.widgets()) {
  if (REMOVE.indexOf(w.type) >= 0) { w.remove(); relayout = true; }
}

const tasks = ordered().find(w => w.type.indexOf("taskmanager") >= 0 || w.type.indexOf("icontasks") >= 0);
if (tasks) {
  tasks.currentConfigGroup = ["General"];
  tasks.writeConfig("fill", false);
  const neighbour = step => { const o = ordered(); return o[o.findIndex(w => w.id === tasks.id) + step]; };
  if (!neighbour(-1) || neighbour(-1).type !== SPACER) {
    bar.addWidget(SPACER).index = tasks.index;
    relayout = true;
  }
  if (!neighbour(1) || neighbour(1).type !== SPACER) {
    bar.addWidget(SPACER).index = tasks.index + 1;
    relayout = true;
  }
}

// Relógio só com a hora, na fonte do sistema em tamanho fixo (a automática estica até a altura do painel)
for (const clock of bar.widgets().filter(w => w.type === "org.kde.plasma.digitalclock")) {
  clock.currentConfigGroup = ["Appearance"];
  clock.writeConfig("showDate", false);
  clock.writeConfig("autoFontAndSize", false);
  clock.writeConfig("fontSize", 12);
  clock.writeConfig("fontWeight", 500);
}

const colorizer = bar.widgets().find(w => w.type === COLORIZER) || bar.addWidget(COLORIZER);
colorizer.currentConfigGroup = ["General"];
colorizer.writeConfig("isEnabled", true);
colorizer.writeConfig("hideWidget", true);
colorizer.writeConfig("enableDBusService", false);
colorizer.writeConfig("globalSettings", JSON.stringify(COLORIZER_SETTINGS));

print("painel=" + bar.id + (relayout ? " reiniciar" : ""));
