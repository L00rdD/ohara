// Prowlarr from Ohara's settings (Nami, nami.py, does the asking): the installation's
// checks, and the indexers to add from Prowlarr's catalog, each with the form it asks
// for, so that Prowlarr itself need hardly ever be opened.
const Nami = (() => {
  const { el, button, api } = UI;
  const W = () => I18n.words();
  const { installCheck, pickIndexers, indexerFacts, fieldControl, fieldValue } = Words;

  // each thing Ohara needs, ✓ or what is wrong and what to do
  function installBox() {
    const box = el("div", "install");
    box.append(el("p", "note", W().installChecking));
    api("/api/health").then((h) => {
      box.replaceChildren(...h.checks.map(checkRow));
    }, (err) => box.replaceChildren(el("p", "error", err.message)));
    return box;
  }

  function checkRow(c) {
    const said = installCheck(c);
    const row = el("div", "option install-check");
    row.append(el("b", said.cls, said.title), el("small", said.cls, said.text));
    if (said.detail) row.append(el("code", "detail", said.detail));
    return row;
  }

  // Prowlarr's catalog, filtered as one types; a site chosen opens its form
  function picker(added) {
    const box = el("div", "picker");
    const input = el("input");
    input.type = "search";
    input.placeholder = W().indexerSearch;
    const list = el("div", "picker-list", "…");
    box.append(input, list);
    let all = [];
    const draw = () => list.replaceChildren(...pickIndexers(all, input.value).map((ix) => {
      const b = button("", "option pick", () => open(ix.definition));
      b.disabled = ix.added;
      b.append(el("b", "", ix.name), el("small", "", indexerFacts(ix)));
      return b;
    }));
    input.oninput = draw;
    api("/api/prowlarr/catalog").then((found) => {
      all = found;
      draw();
      input.focus();
    }, (err) => list.replaceChildren(el("p", "error", err.message)));
    async function open(definition) {
      try {
        const form = await api("/api/prowlarr/form?name=" + encodeURIComponent(definition));
        box.replaceChildren(indexerForm(form, added, () => box.replaceWith(picker(added))));
      } catch (err) {
        list.replaceChildren(el("p", "error", err.message));
      }
    }
    return box;
  }

  // the fields Prowlarr asks for a site (a passkey, a login…); Prowlarr tries the site
  // before taking it, and says why when it does not
  function indexerForm(f, added, back) {
    const form = el("form", "indexer-form");
    form.append(el("h4", "", f.name));
    if (f.description) form.append(el("p", "note", f.description));
    if (f.captcha) form.append(el("p", "error", W().indexerCaptcha));
    const fields = f.fields.map(fieldRow);
    form.append(...fields.map((x) => x.row));
    const said = el("p", "note");
    const go = button(W().indexerAdd, "button main", null);
    go.type = "submit";
    form.append(said, go, button(W().indexerBack, "button quiet", back));
    form.onsubmit = async (e) => {
      e.preventDefault();
      go.disabled = true;
      said.className = "note";
      said.textContent = W().indexerTrying;
      const values = Object.fromEntries(fields.filter((x) => x.read).map((x) => [x.name, x.read()]));
      try {
        added(await api("/api/prowlarr/add", { name: f.definition, values }));
      } catch (err) {
        said.className = "error";
        said.textContent = err.message;
        go.disabled = false;
      }
    };
    return form;
  }

  function fieldRow(field) {
    if (field.type === "info") return { row: infoRow(field) };
    const row = el("label", "field");
    row.append(el("span", "", field.label));
    const input = fieldInput(field);
    row.append(input);
    if (field.help) row.append(el("small", "note", field.help));
    const raw = () => (field.type === "checkbox" ? input.checked : input.value);
    return { row, name: field.name, read: () => fieldValue(field, raw()) };
  }

  // a text the site's definition gives, with its link (a guide, the site's page)
  function infoRow(field) {
    const row = el("div", "field");
    row.append(el("span", "", field.label), el("small", "note", field.value || ""));
    if (field.link) row.append(link(field.link, field.link));
    return row;
  }

  function fieldInput(field) {
    const c = fieldControl(field);
    const input = el(c.tag);
    if (c.type) input.type = c.type;
    for (const o of c.options) {
      const option = el("option", "", o.name);
      option.value = o.value;
      option.selected = o.selected;
      input.append(option);
    }
    input.checked = c.checked;
    if (c.value) input.value = c.value;
    return input;
  }

  function link(text, href) {
    const a = el("a", "", text);
    a.href = href;
    a.target = "_blank";
    a.rel = "noopener";
    return a;
  }

  return { installBox, picker, link };
})();
