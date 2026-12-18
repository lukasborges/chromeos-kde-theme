// Painel inferior: clima à esquerda, menu e apps no centro, bandeja e relógio à direita, cada widget numa
// pílula (Panel Colorizer). Vale para o painel padrão do Plasma ou para o que o usuário montou.
// Executado por apply.sh via org.kde.PlasmaShell.evaluateScript. Idempotente.
const HEIGHT = 52;
const COLORIZER = "luisbocanegra.panel.colorizer";
const COLORIZER_SETTINGS = @COLORIZER_SETTINGS@;
const STATUS_ITEMS = @STATUS_ITEMS@;  // ícones de status dos apps abertos agora (lidos do D-Bus por apply.sh)
const TRAY_SHOWN = ["org.kde.plasma.volume", "org.kde.plasma.networkmanagement", "org.kde.plasma.battery",
                    "org.kde.plasma.notifications"];
const REMOVE = ["org.kde.plasma.pager", "org.kde.plasma.marginsseparator"];
const SPACER = "org.kde.plasma.panelspacer";
const WEATHER = "org.kde.plasma.weather";

const isTasks = w => w.type.indexOf("taskmanager") >= 0 || w.type.indexOf("icontasks") >= 0;
const bottom = panels().filter(p => p.location === "bottom");
const bar = bottom.find(p => p.widgets().some(isTasks)) || bottom[0];
if (!bar) throw new Error("nenhum painel inferior");
bar.height = HEIGHT;

let removed = false;
for (const w of bar.widgets()) if (REMOVE.indexOf(w.type) >= 0) { w.remove(); removed = true; }

const ordered = () => bar.widgets().sort((a, b) => a.index - b.index);
const one = type => bar.widgets().find(w => w.type === type) || bar.addWidget(type);
const weather = one(WEATHER);
const kickoff = bar.widgets().find(w => w.type.indexOf("kickoff") >= 0 || w.type.indexOf("kicker") >= 0);
// versões antigas gravavam o caminho de um launcher.svg fixo (sempre claro); agora o ícone vem do tema
// de ícones (start-here-kde), que muda com a variante
if (kickoff) {
  kickoff.currentConfigGroup = ["General"];
  if (String(kickoff.readConfig("icon", "")).indexOf("chromeos/launcher.svg") >= 0) {
    kickoff.writeConfig("icon", "start-here-kde");
    kickoff.reloadConfig();
  }
}
const tasks = bar.widgets().find(isTasks);
const spacers = bar.widgets().filter(w => w.type === SPACER);
while (spacers.length < 2) spacers.push(bar.addWidget(SPACER));

// Ordem: clima | espaço | menu, apps | espaço | o resto na ordem em que já estava
const head = [weather, spacers[0], kickoff, tasks, spacers[1]].filter(Boolean);
const headIds = head.map(w => w.id);
const want = head.concat(ordered().filter(w => headIds.indexOf(w.id) < 0 && w.type !== SPACER))
  .concat(spacers.slice(2));
const before = ordered().map(w => w.id).join(",");
want.forEach((w, i) => { w.index = i; });
const relayout = removed || before !== want.map(w => w.id).join(",");

weather.currentConfigGroup = ["Appearance"];
weather.writeConfig("showTemperatureInCompactMode", false);  // só o ícone; a temperatura fica no tooltip
if (tasks) {
  tasks.currentConfigGroup = ["General"];
  tasks.writeConfig("fill", false);  // do tamanho dos ícones, para os espaçadores centralizarem
}

// Bandeja: só o essencial à vista; o resto, inclusive os ícones dos apps, fica na seta
for (const tray of bar.widgets().filter(w => w.type === "org.kde.plasma.systemtray")) {
  tray.currentConfigGroup = ["General"];
  const list = key => tray.readConfig(key, "").toString().split(",").filter(Boolean);
  const all = list("knownItems").concat(list("extraItems"), list("hiddenItems"), list("shownItems"), STATUS_ITEMS);
  const hidden = all.filter((id, i) => all.indexOf(id) === i && TRAY_SHOWN.indexOf(id) < 0);
  tray.writeConfig("shownItems", TRAY_SHOWN.join(","));
  tray.writeConfig("hiddenItems", hidden.join(","));
  tray.writeConfig("showAllItems", false);
}

// Relógio só com a hora, na fonte do sistema em tamanho fixo (a automática estica até a altura do painel)
for (const clock of bar.widgets().filter(w => w.type === "org.kde.plasma.digitalclock")) {
  clock.currentConfigGroup = ["Appearance"];
  clock.writeConfig("showDate", false);
  clock.writeConfig("autoFontAndSize", false);
  clock.writeConfig("fontSize", 12);
  clock.writeConfig("fontWeight", 500);
}

const colorizer = one(COLORIZER);
colorizer.currentConfigGroup = ["General"];
colorizer.writeConfig("isEnabled", true);
colorizer.writeConfig("hideWidget", true);
colorizer.writeConfig("enableDBusService", false);
colorizer.writeConfig("globalSettings", JSON.stringify(COLORIZER_SETTINGS.globalSettings));
colorizer.writeConfig("presetAutoloading", JSON.stringify(COLORIZER_SETTINGS.presetAutoloading));
// versões antigas ligavam as "ilhas", que juntam os widgets entre espaçadores numa pílula só
colorizer.writeConfig("islandsEnabled", false);
// versões antigas davam ao lançador e ao relógio uma pílula própria (6% da cor do texto), que no escuro
// fica mais clara que as outras; tira essas sobras e mantém o que o usuário tiver criado
const OLD_OVERRIDES = ["Lançador", "Relógio"];
try {
  const ov = JSON.parse(colorizer.readConfig("configurationOverrides", "") || "{}");
  if (ov.overrides && OLD_OVERRIDES.some(n => n in ov.overrides)) {
    OLD_OVERRIDES.forEach(n => delete ov.overrides[n]);
    ov.associations = (ov.associations || []).map(a => Object.assign({}, a, {
      presets: (a.presets || []).filter(p => OLD_OVERRIDES.indexOf(p) < 0)
    })).filter(a => a.presets.length);
    colorizer.writeConfig("configurationOverrides", JSON.stringify(ov));
  }
} catch (e) {}

print("painel=" + bar.id + (relayout ? " reiniciar" : ""));
