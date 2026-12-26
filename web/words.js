// Ohara's pure parts: the words of the page (in the language chosen, see i18n.js)
// and what each thing looks like, decided from the data. Tested in node; the page
// itself is library.js.
const Words = (() => {
  function W() {
    return (typeof I18n !== "undefined" ? I18n : require("./i18n.js")).words();
  }

  // ---- words (pure, tested in node) ----
  // what the server said: its JSON, or the error to show; an answer that is not
  // JSON (a page of the gate or the tunnel, a cut) did not come from Ohara, and a
  // 401 or 403 of the gate means this browser is refused: the page shuts
  function answer(status, ok, text) {
    let data;
    try {
      data = JSON.parse(text);
    } catch {
      const refused = status === 401 || status === 403;
      return { error: refused ? W().refused : W().noAnswer(status), fromOhara: false, refused };
    }
    if (ok) return { data };
    return { error: (data && data.error) || W().noAnswer(status), fromOhara: true };
  }

  function size(bytes) {
    return (bytes >= 1e9 ? W().gb(bytes / 1e9) : W().mb(Math.max(1, Math.round(bytes / 1e6))));
  }

  function tomes(range) {
    return (range ? W().tomes(range[0], range[1]) : W().tomesUnknown);
  }

  // language, size and speed of a release, and the indexer it comes from when known
  function describe(r) {
    const said = W().release(W().langs[r.lang], size(r.size), W().speeds[r.speed] || r.speed);
    return r.indexer ? `${said}, ${W().from(r.indexer)}` : said;
  }

  function readingState(v) {
    if (!v.readable) return W().openInBrowser;
    if (v.done) return W().done;
    if (v.pages) return W().page(v.page + 1, v.pages);
    return v.new ? W().newVol : W().begin;
  }

  function eta(seconds) {
    return (seconds > 0 ? W().left(Math.ceil(seconds / 60)) : "");
  }

  function downloadState(d) {
    if (d.state === "error") return W().stuck(d.error);
    if (d.state === "done") return W().filing;
    if (d.state === "unknown") return W().waiting;
    return [`${d.pct} %`, eta(d.eta)].filter(Boolean).join(", ");
  }

  // [1, 2, 3, 5, 7, 8] → "1 à 3, 5, 7 et 8"
  function spans(numbers) {
    const parts = [];
    for (const n of numbers) {
      const last = parts[parts.length - 1];
      if (last && n === last[1] + 1) last[1] = n;
      else parts.push([n, n]);
    }
    const words = parts.flatMap(([a, b]) => (a === b ? [`${a}`] : b === a + 1 ? [`${a}`, `${b}`] : [`${a} ${W().to} ${b}`]));
    return words.length > 1 ? words.slice(0, -1).join(", ") + ` ${W().and} ` + words[words.length - 1] : words[0] || "";
  }

  function tomesWord(numbers) {
    return `${W().missingWord(numbers.length)} ${spans(numbers)}`;
  }

  function completeText(r) {
    return W().completed(r.sent.length, r.sent.map((x) => tomes(x.range).toLowerCase()).join(", "), r.nowhere.length ? spans(r.nowhere) : "");
  }

  function seriesFacts(s, meta) {
    const out = [];
    if (meta.status) out.push(W().status[meta.status] || meta.status);
    if (meta.volumes) out.push(W().out(meta.volumes));
    if (s) out.push(W().here(s.volumes.length));
    return out;
  }

  // the volume to open from a series: the one being read, the next one not read, the first
  function nextToRead(s) {
    return s.volumes.find((v) => v.readable && v.pages && !v.done) || s.volumes.find((v) => v.readable && !v.done) || s.volumes[0];
  }

  // a volume in words: "tome 5", a webtoon's "chapitre 5", or "tome" and its file's name
  function volumeWord(v) {
    return v.chapter && v.number ? W().chapters(v.number, v.number) : W().volume(v.number || v.label);
  }

  // a volume's name in the language chosen: "Tome 5", "Volume 5", "Chapter 5", or its file's name
  function volumeName(v) {
    if (!v.number) return v.label;
    const w = volumeWord(v);
    return w.charAt(0).toUpperCase() + w.slice(1);
  }

  function readLabel(v) {
    const what = volumeWord(v);
    if (v.done) return `${W().reread} ${what}`;
    return `${v.pages ? W().readOn : W().readFirst} ${what}`;
  }

  function openUrl(v) {
    return (v.readable ? "/read?vol=" : "/api/file?vol=") + encodeURIComponent(v.id);
  }
  function coverUrl(id) {
    return "/api/cover?vol=" + encodeURIComponent(id);
  }
  function pageUrl(id, n) {
    return `/api/page?vol=${encodeURIComponent(id)}&n=${n}`;
  }

  // how much the lantern holds: the mean progress of the downloads, 0 to 1
  function lanternLevel(downloads) {
    return (downloads.length ? downloads.reduce((a, d) => a + d.pct, 0) / downloads.length / 100 : 0);
  }

  // a spine's colours: those Robin read on the volume's cover, else the series' own
  function spineColours(v, colour) {
    const c = v.spine;
    if (c) return { edge: c.edge, main: c.main, accent: c.accent, ink: c.ink };
    return { edge: colour, main: colour, accent: colour, ink: "#fdf6e6" };
  }

  // everything a spine needs to be drawn: classes, CSS variables, images, number
  function spineDraw(v, s, reading, colour) {
    const look = spineLook(v, s, reading);
    const vars = { "--c": colour };
    for (const [k, value] of Object.entries(spineColours(v, colour))) vars["--" + k] = value;
    return {
      cls: look.cls,
      vars,
      cover: look.cover ? coverUrl(v.id) : null,
      height: look.height ? look.height + "%" : null,
      art: v.spine ? `/api/crop?vol=${encodeURIComponent(v.id)}` : null,
      number: v.number ? String(v.number) : "",
    };
  }

  // what a download is called in the lantern: tomes, or a series' music
  function downloadName(d) {
    if (d.kind === "ost") return W().musicDownload(d.series);
    return d.range ? `${d.series}, ${tomes(d.range).toLowerCase()}` : d.series;
  }

  // the bay of a series in the contents: the first one it stands on
  function contents(bays) {
    const seen = new Map();
    bays.forEach((b, i) => {
      for (const s of b.shelves ? b.shelves.filter(Boolean) : [b.series]) if (!seen.has(s.name)) seen.set(s.name, { series: s, bay: i });
    });
    return [...seen.values()].sort((a, b) => a.series.name.localeCompare(b.series.name, undefined, { sensitivity: "base", numeric: true }));
  }

  // the look of a volume's spine on the shelf
  function spineLook(v, s, readingId) {
    const face = v.id === readingId;
    const started = Boolean(v.pages) && !v.done;
    // "new" marks volumes added to a series you had, not a whole series just come
    const fresh = v.new && s.new < s.volumes.length;
    const cls = ["vol", face && "face", v.done && "done", fresh && "fresh", started && !face && "marked"].filter(Boolean).join(" ");
    return { cls, cover: face && v.readable, height: started ? 86 + (v.number % 5) : null };
  }

  // what the lectern shows: nothing (a library but nothing read yet), an invitation
  // (an empty library) or the volume being read, open at its page
  // what the lectern shows: the volume being read, or "away" when it was put away (a
  // button then brings it back), an invitation to search when the library is empty,
  // or nothing
  function lecternState(last, series, away = null) {
    if (last) return last.id === away ? "away" : "reading";
    return series.length ? "hidden" : "empty";
  }
  // the two pages open on the lectern, as the reader shows them two by two: the
  // cover alone (on the right, facing a blank page), then 1-2, 3-4…
  function lecternPages(v) {
    if (!v.readable) return [null, null];
    if (v.page === 0) return [null, pageUrl(v.id, 0)];
    const first = v.page % 2 ? v.page : v.page - 1;
    const count = v.pages || Infinity;
    return [pageUrl(v.id, first), first + 1 < count ? pageUrl(v.id, first + 1) : null];
  }

  // a series' tomes: a tome kept in several formats (an EPUB and a PDF) counts once,
  // read when one of its files is
  function tomesOf(s) {
    const by = new Map();
    s.volumes.forEach((v, i) => {
      const key = v.number ? Math.floor(v.number) : `#${i}`;
      const was = by.get(key);
      by.set(key, was ? { done: was.done || v.done, pages: was.pages || v.pages } : v);
    });
    return [...by.values()];
  }

  // how much of a series is read: tomes done, started, still to read
  function readCounts(s) {
    const tomes = tomesOf(s);
    const done = tomes.filter((v) => v.done).length;
    const started = tomes.filter((v) => v.pages && !v.done).length;
    return { done, started, unread: tomes.length - done - started, total: tomes.length };
  }

  // what a bay's plaque says: the series, how much is read, and which tomes when it
  // takes several bays
  function plaqueText(bay) {
    const s = bay.series;
    const c = readCounts(s);
    const whole = c.done ? W().readOf(c.done, c.total) : W().volumes(c.total);
    const sub = bay.parts > 1 && bay.span ? W().tomes(bay.span[0], bay.span[1]) : whole;
    return { title: s.name, sub: sub + (s.follow && bay.part === 0 ? ` · ${W().followed}` : "") };
  }

  // the volumes of a series up to v (its number, or its place when it has none)
  function upTo(s, v) {
    const at = s.volumes.indexOf(v);
    return s.volumes.filter((x, i) => (v.number && x.number ? x.number <= v.number : i <= at)).map((x) => x.id);
  }

  // the volume the lectern shows: the last one read, or the next one when it is finished
  function lecternVolume(last, series) {
    if (!last || !last.done) return last;
    const s = series.find((x) => x.name === last.series);
    const next = s && s.volumes.find((v) => v.readable && !v.done && (!last.number || !v.number || v.number > last.number));
    return next ? { ...next, page: 0, series: s.name, meta: s.meta } : last;
  }

  // what is said under the lectern of the place selected on a shelf: a volume, where
  // you are in it and the chapters it holds when Wikipedia lists them
  function selectionText(place, series) {
    const v = place.vol;
    if (v) {
      const said = [readingState(v), v.chapters && W().chapters(v.chapters[0], v.chapters[1])].filter(Boolean);
      return { title: `${series.name}, ${volumeName(v).toLowerCase()}`, state: said.join(" · ") };
    }
    const [a, b] = place.run || [place.gap, place.gap];
    return { title: `${series.name}, ${W().tomes(a, b).toLowerCase()}`, state: W().toGet };
  }

  // the image on the back of a series' bays: the decor chosen on its sheet, its AniList
  // banner by default; null for bare wood
  function decorUrl(s, decor = s.decor || "banner") {
    if (decor.startsWith("vol:")) return coverUrl(decor.slice(4));
    if (decor.startsWith("own:")) return `/api/decor?series=${encodeURIComponent(s.name)}&v=${decor.slice(4)}`;
    if (decor.startsWith("url:")) return decor.slice(4);
    return { banner: s.meta.banner, cover: s.meta.cover }[decor] || null;
  }

  // the decors a series' sheet offers: its banner and cover when AniList has them, bare
  // wood, its own image kept on the server, and the volume chosen
  function decorChoices(s) {
    const all = ["banner", "cover"].filter((d) => decorUrl(s, d)).concat("none", s.kept ? [`own:${s.kept}`] : []);
    return s.decor && !all.includes(s.decor) ? all.concat(s.decor) : all;
  }

  function decorName(s, decor) {
    const v = decor.startsWith("vol:") && s.volumes.find((x) => x.id === decor.slice(4));
    if (v) return volumeName(v);
    return W().decors[decor.split(":")[0]];
  }

  // how far Franky has gone through the library, and the room he made
  function lighterText(l) {
    return l.done ? W().lighterProgress(l.done, l.total, size(l.saved)) : W().lighterNone(l.total);
  }

  // the library kept in the browser, or null when there is none or it cannot be read
  // ---- readers: each one their own reading ----
  // a reader's name, the first one (from before there were readers) unnamed until renamed
  const readerName = (r) => (r && r.name) || W().firstReader;

  // the round badge of a reader: their initial on a colour of their own
  function readerLook(r) {
    let h = 0;
    for (const c of r.id) h = (h * 31 + c.charCodeAt(0)) % 360;
    return { initial: [...readerName(r)][0].toUpperCase(), colour: `hsl(${h}, 45%, 42%)` };
  }

  // who reads, from the library's answer: me (shown in the header once there are
  // several readers), asked when the server could not tell
  function whoReads(lib) {
    const readers = lib.readers || [];
    const me = readers.length > 1 ? readers.find((r) => r.id === lib.reader) || null : null;
    return { me, asked: Boolean(readers.length) && !lib.reader };
  }

  // the cookie that tells the server who reads in this browser, kept for years
  const readerCookie = (id) => `ohara-reader=${encodeURIComponent(id)}; max-age=${10 * 365 * 86400}; path=/; samesite=lax`;

  // the library kept in the browser, unless it was kept while nobody said who reads
  // (it would show someone's ribbons under « Qui lit ? »)
  function keptLibrary(text) {
    try {
      const kept = JSON.parse(text);
      return kept && Array.isArray(kept.series) && !whoReads(kept).asked ? kept : null;
    } catch {
      return null;
    }
  }

  // the ailments by series, in the order they come: [[series ("" for the whole
  // library), [ailment…]]…]
  function bySeries(list) {
    const groups = new Map();
    for (const a of list) groups.set(a.series || "", [...(groups.get(a.series || "") || []), a]);
    return [...groups];
  }

  // what becomes of a series' sheet after the library reloads: closed when the series
  // is gone (deleted, or its last volume), drawn again only when it changed and not
  // while you are on it (typing, an image on its way), else kept
  function sheetAfter(s, drawn, busy, typing) {
    if (!s) return "close";
    return JSON.stringify(s) !== drawn && !busy && !typing ? "draw" : "keep";
  }

  // what the card of a place selected on a shelf offers: a volume can be read, marked
  // read unless it is, back to unread once started or read, and lead to its series'
  // sheet; a missing
  // tome only to the sheet, where it can be fetched
  function selectionActions(place) {
    if (!place.vol) return ["sheet"];
    const v = place.vol;
    return ["open", ...(v.done ? [] : ["markRead"]), ...(v.done || v.pages ? ["markUnread"] : []), "sheet"];
  }

  // the lantern's glass filled from y 34 (empty) up to y 10 (full); never quite empty while it burns
  function lanternFill(downloads) {
    return 34 - 24 * (downloads.length ? Math.max(0.15, lanternLevel(downloads)) : 0);
  }

  // the look of a volume's tile on a series' sheet
  function tileLook(v) {
    return { cls: v.done ? "tome done" : "tome", cover: v.readable, bar: v.pages && !v.done ? ((v.page + 1) / v.pages) * 100 : null, state: v.new ? "new" : "" };
  }

  // a speck of dust rising in the light; its brightness is how much light it is in
  function moteStep(p, w, h, t) {
    p.y -= p.v;
    p.x += Math.sin(t / 1500 + p.p) * 0.15;
    if (p.y < -5) p.y = h + 5;
    return Math.max(0, 1 - Math.abs(p.x - w / 2) / (w * 0.38)) * (1 - (p.y / h) * 0.6);
  }

  // what is said of an indexer in the settings, and whether it is a problem
  function indexerNotes(ix) {
    const notes = [!ix.on && W().indexerOff, ix.failing && W().indexerFailing, !ix.books && W().indexerNoBooks].filter(Boolean);
    return { text: notes.join(", "), bad: !ix.on || ix.failing };
  }

  // a line of the settings' Installation: what it is, and all is well or what to do
  function installCheck(c) {
    const title = W().installParts[c.what] || c.what;
    if (c.ok) return { title: "✓ " + title, text: W().installOk[c.what] || "", cls: "good", detail: "" };
    const text = W().installWhy[`${c.what}.${c.why}`];
    const said = { text: typeof text === "function" ? text(c.detail) : text || W().installWhy.error, detail: c.detail || "" };
    return c.advice ? { title: "⚠ " + title, cls: "warn", ...said } : { title: "✗ " + title, cls: "bad", ...said };
  }

  // the indexers of Prowlarr's catalog whose name holds what is typed (the first 40)
  function pickIndexers(all, typed, most = 40) {
    const q = (typed || "").trim().toLowerCase();
    return all.filter((ix) => !q || ix.name.toLowerCase().includes(q)).slice(0, most);
  }

  function indexerFacts(ix) {
    return [ix.language, ix.privacy === "public" ? W().indexerPublic : W().indexerPrivate, ix.books && W().indexerBooks,
      ix.added && W().indexerAdded].filter(Boolean).join(" · ");
  }

  // how a field of an indexer's form is drawn: a list of options, a box, or a text,
  // number or password, filled with what Prowlarr proposes
  function fieldControl(field) {
    const shown = field.value === null || field.value === undefined ? "" : String(field.value);
    if (field.type === "select") {
      const options = (field.options || []).map((o) => ({ value: String(o.value), name: o.name, selected: String(o.value) === shown }));
      return { tag: "select", type: "", options, checked: false, value: shown };
    }
    const type = { password: "password", number: "number", checkbox: "checkbox" }[field.type] || "text";
    return { tag: "input", type, options: [], checked: type === "checkbox" && Boolean(field.value), value: type === "checkbox" ? "" : shown };
  }

  // what a field of an indexer's form sends to Prowlarr: a number, a box ticked, the
  // option chosen (as Prowlarr gave it), or the text typed
  function fieldValue(field, raw) {
    if (field.type === "checkbox") return Boolean(raw);
    if (field.type === "number") return raw === "" ? null : Number(raw);
    if (field.type === "select") {
      const option = (field.options || []).find((o) => String(o.value) === String(raw));
      return option ? option.value : raw;
    }
    return raw;
  }

  // what a key does: in a text field only Escape counts
  function keyAction(key, inField) {
    if (inField) return key === "Escape" ? "close" : null;
    return { Escape: "close", ArrowLeft: "left", ArrowRight: "right", Enter: "open", "/": "search" }[key] || null;
  }

  return { answer, size, tomes, describe, readingState, eta, downloadState, spans, tomesWord, completeText, seriesFacts, nextToRead, readLabel, openUrl, lanternLevel,
    spineLook, lecternState, lecternPages, plaqueText, selectionText, lanternFill, tileLook, moteStep, keyAction, indexerNotes, installCheck, pickIndexers, indexerFacts, fieldControl, fieldValue, coverUrl, pageUrl, volumeName, volumeWord, spineColours, contents, spineDraw, downloadName, readCounts, upTo, lecternVolume, selectionActions, decorUrl, decorChoices, decorName, lighterText, bySeries, sheetAfter, keptLibrary, readerName, readerLook, readerCookie, whoReads };
})();

if (typeof module !== "undefined") module.exports = Words;
