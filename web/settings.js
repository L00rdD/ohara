// The settings: the readers, the interface's language, the style of spines, the lectern's ribbon,
// Brook, Franky, where to search (Prowlarr's indexers, added and removed here, see
// nami.js) and the installation's checks. library.js gives what they change on the page.
const Settings = (() => {
  const { $, el, button, twice, api } = UI;
  const W = () => I18n.words();
  const { indexerNotes, lighterText } = Words;
  let ctx = { spineStyle: () => "tome", setSpineStyle: () => {}, setRibbon: () => {}, setLanguage: () => {}, closeSheet: () => {} };

  async function openSettings() {
    const sheet = $("settings");
    const langs = languageChoices();
    const list = el("div", "", "…");
    sheet.replaceChildren(button("✕", "round close", () => ctx.closeSheet(sheet)), el("h2", "", W().settings),
      el("h3", "", W().readers), el("p", "note", W().readersHint), Readers.settingsBox(),
      el("h3", "", W().language), langs,
      el("h3", "", W().spinesTitle), el("p", "note", W().spinesHint), spineChoices(),
      el("h3", "", W().lecternTitle), settingSwitch("ribbon", W().ribbonSetting, (st) => ctx.setRibbon(st.ribbon)),
      el("h3", "", W().music), el("p", "note", W().brookHint), brookSwitch(),
      el("h3", "", W().lighterTitle), el("p", "note", W().frankyHint), ...frankySwitch(),
      el("h3", "", "Discord"), el("p", "note", W().discordHint), discordBox(),
      indexersBox(list), installFold());
    sheet.hidden = false;
    try {
      drawIndexers(list, await api("/api/indexers"));
    } catch (err) {
      list.replaceChildren(el("p", "error", err.fromOhara ? W().indexersFailed : err.message));
    }
  }

  function languageChoices() {
    const langs = el("div", "langs");
    for (const [code, label] of [["fr", "🇫🇷 Français"], ["en", "🇬🇧 English"]]) {
      langs.append(button(label, "button" + (I18n.get() === code ? " main" : ""), () => {
        ctx.setLanguage(code);
        openSettings();
      }));
    }
    return langs;
  }

  // the login Nami made for Prowlarr, asked of Ohara and shown only when touched
  function prowlarrLogin() {
    const said = el("p", "note");
    const show = button(W().prowlarrLoginShow, "button quiet small", async () => {
      try {
        const l = await api("/api/prowlarr/login");
        said.textContent = l.username ? W().prowlarrLogin(l.username, l.password) : W().prowlarrLoginNone;
      } catch (err) {
        said.textContent = err.message;
      }
      show.remove();
    });
    said.append(show);
    return said;
  }

  // where to search: folded, it is seldom changed; Prowlarr itself opened on the port
  // it is published at
  function indexersBox(list, open = false) {
    const box = el("details", "fold");
    box.open = open;
    const prowlarr = Nami.link(W().openProwlarr, `http://${location.hostname}:9696/`);
    prowlarr.className = "button quiet";
    api("/api/settings").then((st) => (prowlarr.href = `http://${location.hostname}:${st.prowlarrPort}/`), () => {});
    const tools = el("div", "fold-tools");
    const add = button(W().addIndexer, "button", () => {
      tools.replaceWith(Nami.picker((all) => {
        drawIndexers(list, all);
        box.replaceWith(indexersBox(list, true));
      }));
    });
    tools.append(add, prowlarr);
    box.append(el("summary", "", W().indexers), el("p", "note", W().indexersHint), list, tools, prowlarrLogin());
    return box;
  }

  // what Ohara needs, checked each time it is unfolded
  function installFold() {
    const box = el("details", "fold");
    box.append(el("summary", "", W().installTitle), el("p", "note", W().installHint));
    box.ontoggle = () => {
      if (!box.open) return;
      box.querySelector(".install")?.remove();
      box.append(Nami.installBox());
    };
    return box;
  }

  // the three styles of spines, each shown with a sample of three spines
  function spineChoices() {
    const box = el("div", "spine-choices");
    for (const [style, [name, hint]] of Object.entries(W().spineStyles)) {
      const b = button("", "spine-choice" + (style === ctx.spineStyle() ? " on" : ""), async () => {
        ctx.setSpineStyle((await api("/api/settings", { spines: style })).spines);
        box.replaceWith(spineChoices());
      });
      const sample = el("span", "sample");
      for (const [n, colour] of [[1, "#c7372f"], [2, "#2f6f9a"], [3, "#e2b23a"]]) {
        const v = el("span", "vol");
        v.dataset.style = style;
        for (const k of ["edge", "main", "accent", "c"]) v.style.setProperty("--" + k, colour);
        v.style.setProperty("--ink", "#fdf6e6");
        v.append(el("span", "art"), el("span", "vt", "Ohara"), el("span", "vn", String(n)));
        sample.append(v);
      }
      b.append(sample, el("b", "", name), el("small", "", hint));
      box.append(b);
    }
    return box;
  }

  function drawIndexers(list, all) {
    list.replaceChildren(...all.map((ix) => {
      const row = el("label", "option");
      const box = el("input");
      box.type = "checkbox";
      box.checked = ix.chosen;
      box.onchange = async () => {
        const chosen = [...list.querySelectorAll("input")].filter((b) => b.checked).map((b) => b.dataset.name);
        drawIndexers(list, await api("/api/indexers", { indexers: chosen }));
      };
      box.dataset.name = ix.name;
      const notes = indexerNotes(ix);
      const remove = twice(W().removeIndexer, async () => drawIndexers(list, await api("/api/prowlarr/remove", { name: ix.name })), "button quiet small");
      row.append(box, el("b", "", ix.name), el("small", notes.bad ? "bad" : "", notes.text), remove);
      return row;
    }));
  }

  // a switch for one of the settings that are on or off
  function settingSwitch(key, label, shown = () => {}) {
    const sw = el("button", "switch");
    sw.type = "button";
    sw.setAttribute("role", "switch");
    sw.append(el("span", "knob"), el("span", "", label));
    const show = (st) => {
      sw.setAttribute("aria-checked", String(st[key]));
      shown(st);
    };
    api("/api/settings").then(show, () => {});
    sw.onclick = () => api("/api/settings", { [key]: sw.getAttribute("aria-checked") !== "true" }).then(show);
    return sw;
  }

  const brookSwitch = () => settingSwitch("brook", W().brookSetting);

  // a Discord channel told when tomes come in: its webhook pasted, tried at once
  function discordBox() {
    const box = el("div", "discord-box");
    const said = el("p", "note");
    const form = el("form", "decor-link");
    const input = el("input");
    input.type = "url";
    input.placeholder = "https://discord.com/api/webhooks/…";
    const go = button(W().discordLink, "button", null);
    go.type = "submit";
    form.append(input, go);
    const off = button(W().discordUnlink, "button quiet", () => link(""));
    off.hidden = true;
    const show = (st) => {
      said.className = st.discord ? "done-note" : "note";
      said.textContent = st.discord ? W().discordLinked : W().discordNone;
      off.hidden = !st.discord;
    };
    let tried = false; // what was just tried is said, not covered by a late answer
    async function link(url) {
      tried = true;
      said.className = "note";
      said.textContent = url ? W().discordTrying : "";
      try {
        show(await api("/api/discord", { url, address: location.origin }));
        input.value = "";
      } catch (err) {
        said.className = "error";
        said.textContent = W().discordErrors(err.message);
      }
    }
    form.onsubmit = (e) => {
      e.preventDefault();
      link(input.value);
    };
    api("/api/settings").then((st) => tried || show(st), () => {});
    box.append(form, said, off);
    return box;
  }

  // Franky, and how far he has gone through the library
  function frankySwitch() {
    const said = el("p", "note");
    return [settingSwitch("franky", W().frankySetting, (st) => (said.textContent = lighterText(st.lighter))), said];
  }

  return { init: (context) => (ctx = context), open: openSettings };
})();
