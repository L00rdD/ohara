// Small tools of Ohara's pages: find an element, make one, a button, a gauge, and
// ask the server (JSON in, JSON out, the server's error as the message).
const UI = (() => {
  const $ = (id) => document.getElementById(id);
  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function button(text, cls, onclick) {
    const b = el("button", cls, text);
    b.type = "button";
    b.onclick = onclick;
    return b;
  }
  // a button that asks to be touched twice before it does something that cannot be undone
  function twice(text, action, cls = "button") {
    const b = button(text, cls, () => {
      if (b.dataset.armed) return action();
      b.dataset.armed = "1";
      b.textContent = I18n.words().sure;
      setTimeout(() => {
        delete b.dataset.armed;
        b.textContent = text;
      }, 3000);
    });
    return b;
  }

  function bar(pct) {
    const b = el("span", "bar");
    b.append(el("i"));
    b.firstChild.style.width = Math.round(pct) + "%";
    return b;
  }
  // refused by the gate: nothing of the library stays on the screen, only a cell of
  // Impel Down, the prison under the sea
  function shut(message) {
    const W = I18n.words();
    const box = el("div", "shut");
    const plaque = el("div", "shut-card");
    plaque.append(el("p", "shut-level", W.jailFloor), el("h1", "", "Impel Down"), el("p", "shut-refused", message), el("p", "", W.jailText),
      button("↻ " + W.jailRetry, "button", () => location.reload()));
    box.append(plaque);
    document.body.replaceChildren(box);
    localStorage.removeItem("ohara-library"); // the copy of the library kept here, drawn before the server answers
  }
  async function api(path, body) {
    const r = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
    const said = Words.answer(r.status, r.ok, await r.text());
    if (said.error === undefined) return said.data;
    if (said.refused) shut(said.error);
    throw Object.assign(new Error(said.error), { fromOhara: said.fromOhara });
  }

  return { $, el, button, twice, bar, api };
})();
