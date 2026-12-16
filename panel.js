// Barra única de ponta a ponta (estilo Windows) com pílulas dentro, via Panel Colorizer.
//   [lançador] espaço [apps] espaço [bandeja, relógio, clima] + Colorizer (escondido)
// Os espaçadores separam as "ilhas" do Colorizer: cada grupo vira uma pílula.
// Executado por apply.sh via org.kde.PlasmaShell.evaluateScript. Idempotente.
const HEIGHT = 54;
const LAUNCHER_PAD_LEFT = 6;
const LAUNCHER_PAD_RIGHT = -8;  // negativo: aproxima o lançador do primeiro app
const CLOCK_PAD_RIGHT = 14;
const LAUNCHER_ICON = "@LAUNCHER@";
const COLORIZER = "luisbocanegra.panel.colorizer";
const COLORIZER_SETTINGS = @COLORIZER_SETTINGS@;
const ALWAYS_HIDE = ["org.kde.plasma.volume", "plasmashell_microphone", "Discover Notifier_org.kde.DiscoverNotifier"];
const SHOWN = ["org.kde.plasma.networkmanagement", "org.kde.plasma.battery"];

const bottom = panels().filter(p => p.location === "bottom");
const has = (p, type) => p.widgets().some(w => w.type === type);
// O painel com a bandeja vira a barra; sem ele (layout diferente do padrão), cria um painel inferior novo
let bar = bottom.find(p => has(p, "org.kde.plasma.systemtray"));
if (!bar) {
  bar = new Panel();
  bar.location = "bottom";
  bar.addWidget("org.kde.plasma.systemtray");
  bar.addWidget("org.kde.plasma.digitalclock");
  bottom.push(bar);
}

// Guarda os lançadores dos apps antes de mexer nos painéis
let launchers = "";
for (const p of bottom) for (const w of p.widgets()) {
  if (w.type === "org.kde.plasma.icontasks") {
    w.currentConfigGroup = ["General"];
    launchers = launchers || w.readConfig("launchers", "");
  }
}

// Junta tudo num painel só: remove os outros painéis inferiores (lançador e apps)
for (const p of bottom) if (p !== bar) p.remove();

const one = type => bar.widgets().find(w => w.type === type) || bar.addWidget(type);
const kickoff = one("org.kde.plasma.kickoff");
kickoff.currentConfigGroup = ["General"];
kickoff.writeConfig("icon", LAUNCHER_ICON);

const tasks = one("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
if (launchers) tasks.writeConfig("launchers", launchers);

let spacers = bar.widgets().filter(w => w.type === "org.kde.plasma.panelspacer");
while (spacers.length < 2) { spacers.push(bar.addWidget("org.kde.plasma.panelspacer")); }
for (const s of spacers.slice(2)) s.remove();
spacers = spacers.slice(0, 2);

for (const w of bar.widgets()) {
  if (["org.kde.plasma.marginsseparator", "org.kde.plasma.showdesktop"].indexOf(w.type) >= 0) w.remove();
}

const colorizer = one(COLORIZER);
colorizer.currentConfigGroup = ["General"];
colorizer.writeConfig("isEnabled", true);
colorizer.writeConfig("hideWidget", true);
colorizer.writeConfig("islandsEnabled", true);
colorizer.writeConfig("islandSeparatorWidget", "org.kde.plasma.panelspacer");
colorizer.writeConfig("blacklistSpacers", true);
colorizer.writeConfig("enableDBusService", false);
colorizer.writeConfig("globalSettings", JSON.stringify(COLORIZER_SETTINGS));

bar.location = "bottom";
bar.alignment = "center";
bar.lengthMode = "fill";
bar.floating = false;
bar.height = HEIGHT;

for (const w of bar.widgets()) {
  if (w.type === "org.kde.plasma.systemtray") {
    w.currentConfigGroup = ["General"];
    const known = String(w.readConfig("knownItems", "")).split(",").filter(Boolean);
    const hidden = String(w.readConfig("hiddenItems", "")).split(",").filter(Boolean);
    const hide = hidden.concat(known, ALWAYS_HIDE).filter((x, i, a) => a.indexOf(x) === i && SHOWN.indexOf(x) < 0);
    w.writeConfig("hiddenItems", hide);
    w.writeConfig("shownItems", SHOWN.filter(x => hidden.indexOf(x) < 0));
    w.writeConfig("scaleIconsToFit", false);
  }
  if (w.type === "org.kde.plasma.digitalclock") {
    w.currentConfigGroup = ["Appearance"];
    w.writeConfig("showDate", false);
    w.writeConfig("showSeconds", 0);
    w.writeConfig("autoFontAndSize", false);
    w.writeConfig("fontFamily", "Inter");
    w.writeConfig("fontSize", 12);
    w.writeConfig("fontWeight", 500);
  }
}

// Ordem: se o usuário já arrumou a barra (lançador, apps e os dois espaços presentes), mantém a dele;
// senão: lançador | espaço | apps | espaço | resto (bandeja, relógio) | Colorizer
bar.currentConfigGroup = ["General"];
const saved = String(bar.readConfig("AppletOrder", "")).split(";").filter(Boolean).map(Number)
  .filter(id => bar.widgetIds.indexOf(id) >= 0 && id !== colorizer.id);
const needed = [kickoff.id, tasks.id, spacers[0].id, spacers[1].id];
let order;
if (needed.every(id => saved.indexOf(id) >= 0)) {
  order = saved.concat(bar.widgetIds.filter(id => saved.indexOf(id) < 0 && id !== colorizer.id), [colorizer.id]);
} else {
  const first = [kickoff.id, spacers[0].id, tasks.id, spacers[1].id];
  const rest = bar.widgetIds.filter(id => first.indexOf(id) < 0 && id !== colorizer.id);
  order = first.concat(rest, [colorizer.id]);
}

// Clima: só o ícone na barra (a temperatura fica no tooltip e no popup)
for (const w of bar.widgets()) {
  if (w.type === "org.kde.plasma.weather") {
    w.currentConfigGroup = ["Appearance"];
    w.writeConfig("showTemperatureInCompactMode", false);
  }
}
// Lançador: mais espaço à esquerda e nenhum à direita, para ficar no meio entre a borda da pílula e o primeiro app
const launcherPill = JSON.parse(JSON.stringify(COLORIZER_SETTINGS.widgets.normal));
launcherPill.margin = {enabled: true, side: {left: LAUNCHER_PAD_LEFT, right: LAUNCHER_PAD_RIGHT, top: launcherPill.margin.side.top, bottom: launcherPill.margin.side.bottom}};
// Relógio: folga à direita, para a hora não encostar na borda da pílula
const clockPill = JSON.parse(JSON.stringify(COLORIZER_SETTINGS.widgets.normal));
clockPill.margin = {enabled: true, side: {left: clockPill.margin.side.left, right: CLOCK_PAD_RIGHT, top: clockPill.margin.side.top, bottom: clockPill.margin.side.bottom}};
const clock = bar.widgets().find(w => w.type === "org.kde.plasma.digitalclock");
const associations = [{id: kickoff.id, name: "org.kde.plasma.kickoff", presets: ["Lançador"]}];
if (clock) associations.push({id: clock.id, name: "org.kde.plasma.digitalclock", presets: ["Relógio"]});
colorizer.currentConfigGroup = ["General"];
colorizer.writeConfig("configurationOverrides", JSON.stringify({
  overrides: {"Lançador": {normal: launcherPill, disabledFallback: true}, "Relógio": {normal: clockPill, disabledFallback: true}},
  associations: associations
}));
bar.currentConfigGroup = ["General"];
bar.writeConfig("AppletOrder", order.join(";"));

print("painel=" + bar.id + " ordem=" + order.join(";"));
