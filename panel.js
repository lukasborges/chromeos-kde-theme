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
const tasks = ordered().find(w => w.type.indexOf("taskmanager") >= 0 || w.type.indexOf("icontasks") >= 0);
let relayout = false;
if (tasks) {
  tasks.currentConfigGroup = ["General"];
  tasks.writeConfig("fill", false);
  const at = i => ordered()[i];
  if (!at(tasks.index - 1) || at(tasks.index - 1).type !== SPACER) {
    bar.addWidget(SPACER).index = tasks.index;
    relayout = true;
  }
  if (!at(tasks.index + 1) || at(tasks.index + 1).type !== SPACER) {
    bar.addWidget(SPACER).index = tasks.index + 1;
    relayout = true;
  }
}

const colorizer = bar.widgets().find(w => w.type === COLORIZER) || bar.addWidget(COLORIZER);
colorizer.currentConfigGroup = ["General"];
colorizer.writeConfig("isEnabled", true);
colorizer.writeConfig("hideWidget", true);
colorizer.writeConfig("enableDBusService", false);
colorizer.writeConfig("globalSettings", JSON.stringify(COLORIZER_SETTINGS));

print("painel=" + bar.id + (relayout ? " reiniciar" : ""));
