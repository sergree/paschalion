"use strict";

(() => {
  const byId = id => document.getElementById(id);
  const t = JSON.parse(byId("strings").textContent);
  const cycle = JSON.parse(byId("cycle").textContent);
  const html = document.documentElement;
  const dayCount = new Intl.NumberFormat(html.lang, { style: "unit", unit: "day", unitDisplay: "long" });
  const upcomingYear = () => Paschalion.upcomingYear(new Date(), cycle);
  const url = new URL(location.href);
  const language = new URL(byId("language").href);
  if (location.protocol === "file:") {
    language.pathname += "index.html";
    document.querySelector("header .brand").href = "index.html";
  }
  const input = byId("year");
  const requested = url.searchParams.get("year");
  const initial = Paschalion.parseYear(requested);
  let year = initial ?? upcomingYear();
  let oldStyle = url.searchParams.get("style") === "old";
  let result;
  let toastTimer;

  function element(tag, value) {
    const node = document.createElement(tag);
    if (value !== undefined) node.textContent = value;
    return node;
  }

  function date([y, m, d], withYear = false) {
    const label = d + " " + t.months[m - 1];
    return withYear ? label + " " + y + t.yearSuffix : label;
  }

  function syncURL(hash) {
    if (oldStyle) url.searchParams.set("style", "old");
    else url.searchParams.delete("style");
    language.search = url.search;
    language.hash = hash;
    byId("language").href = language.href;
    if (location.protocol !== "file:") {
      url.hash = hash;
      if (url.href !== location.href) history.replaceState(null, "", url);
    }
  }

  function showEaster(day, shifted) {
    const other = (oldStyle ? result.civil : result.julian)[5];
    byId("date").textContent = date(day);
    byId("date-year").textContent = day[0] + t.yearSuffix;
    byId("subtitle").textContent = t.sunday + " · " + date(other, shifted) + " " + (oldStyle ? t.fresh : t.old);
    byId("heading-style").hidden = !oldStyle && !shifted;
    byId("heading-style").textContent = oldStyle ? t.oldStyle : t.newStyle;
    const drift = byId("drift");
    drift.hidden = !shifted;
    input.setAttribute("aria-describedby", shifted ? "error drift" : "error");
    if (shifted) {
      // Julian Easter always falls after February, so this year’s leap-day correction applies.
      const gap = year / 100n - year / 400n - 2n;
      drift.textContent = t.drift.replace("{gap}", dayCount.format(gap));
    }
  }

  function showDates() {
    const list = oldStyle ? result.julian : result.civil;
    const day = list[5];
    const shifted = result.civil[5][0] !== year;
    showEaster(day, shifted);
    const first = list[0][0];
    const last = list[list.length - 1][0];
    byId("calendar-year").textContent = first === last ? first + t.yearSuffix : first + "–" + last + t.yearsSuffix;
    byId("new-style").setAttribute("aria-pressed", String(!oldStyle));
    byId("old-style").setAttribute("aria-pressed", String(oldStyle));
    byId("days").replaceChildren(...t.events.map((name, i) => {
      const row = element("li");
      if (i === 5) row.className = "pascha";
      const label = date(list[i], first !== last);
      const when = element("strong", i === 10 ? label + " – " + date(list[i + 1], first !== last) : label);
      if (i !== 10) when.append(element("small", t.weekdays[i]));
      row.append(element("span", name), when);
      return row;
    }));
    const western = result.western;
    const note = byId("comparison");
    note.hidden = !western;
    if (western) {
      const same = Paschalion.iso(western) === Paschalion.iso(result.civil[5]);
      note.textContent = t.westernPrefix + " " + date(western, shifted) + " " + t.westernNote + "." + (same ? " " + t.westernSame : "");
    }
    const field = oldStyle ? "julian" : "gregorian";
    byId("example").textContent = `from paschalion import easter\n\nprint(easter(${year}).${field})\n# ${Paschalion.iso(day)}`;
  }

  function showYears() {
    let showBoth = false;
    const buttons = [];
    const first = year > Paschalion.maxYear - 5n ? Paschalion.maxYear - 5n : year;
    for (let y = first; y < first + 6n; y++) {
      const row = element("button");
      row.type = "button";
      const data = Paschalion.lookup(y, cycle);
      const when = (oldStyle ? data.julian : data.civil)[5];
      if (when[0] !== y) showBoth = true;
      row.append(element("span", y), element("strong", date(when, when[0] !== y)));
      if (y === year) row.setAttribute("aria-current", "true");
      row.addEventListener("click", () => {
        select(y, { hash: "" });
        byId("answer").focus({ preventScroll: true });
        window.scrollTo(0, 0);
      });
      buttons.push(row);
    }
    byId("year-style").textContent = showBoth ? t.julianToCivil : (oldStyle ? t.oldStyle : t.newStyle);
    byId("years").replaceChildren(...buttons);
  }

  function showTypikon() {
    byId("typikon-year").textContent = year + t.typikonSuffix;
    byId("values").replaceChildren(...result.values.map((value, i) => {
      const cell = element("div");
      cell.append(element("dt", t.terms[i]), element("dd", value));
      return cell;
    }));
    byId("source-note").textContent = year >= 1997n && year <= 2472n ? t.match : t.outOfTable;
  }

  function select(value, { editing = false, hash = location.hash, pin = true } = {}) {
    year = value;
    result = Paschalion.lookup(year, cycle);
    if (!editing) input.value = year;
    input.setAttribute("aria-invalid", "false");
    input.style.width = Math.max(input.value.length + .25, 5) + "ch";
    byId("error").textContent = "";
    byId("previous").disabled = year === 1n;
    byId("next").disabled = year === Paschalion.maxYear;
    byId("upcoming").disabled = !pin;
    byId("share").disabled = false;
    document.body.classList.remove("invalid");
    showDates();
    showYears();
    showTypikon();
    if (pin) url.searchParams.set("year", year);
    else url.searchParams.delete("year");
    syncURL(hash);
  }

  function scheduleMidnight() {
    const midnight = new Date();
    midnight.setHours(24, 0, 0, 0);
    setTimeout(() => {
      if (!url.searchParams.has("year") && !document.body.classList.contains("invalid")) {
        const next = upcomingYear();
        if (next !== year) select(next, { pin: false });
      }
      scheduleMidnight();
    }, midnight - Date.now());
  }

  function editYear() {
    const value = Paschalion.parseYear(input.value);
    if (value !== null) {
      select(value, { editing: true });
    } else {
      input.setAttribute("aria-invalid", "true");
      byId("error").textContent = t.badYear;
      document.body.classList.add("invalid");
      byId("upcoming").disabled = false;
      byId("share").disabled = true;
    }
  }

  function setTheme(mode) {
    html.dataset.theme = mode;
    const label = mode === "dark" ? t.light : t.dark;
    byId("theme").title = label;
    byId("theme").setAttribute("aria-label", label);
    for (const meta of document.querySelectorAll('meta[name="theme-color"]')) {
      meta.content = mode === "dark" ? "#112927" : "#fcf8ef";
    }
  }

  async function copy(value, message) {
    try {
      await navigator.clipboard.writeText(value);
      byId("toast").textContent = message;
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => { byId("toast").textContent = ""; }, 1800);
    } catch {
      window.prompt(message === t.done ? t.copy : t.share, value);
    }
  }

  setTheme(html.dataset.theme || "light");
  byId("theme").addEventListener("click", () => {
    setTheme(html.dataset.theme === "dark" ? "light" : "dark");
    try { localStorage.setItem("paschalion.theme", html.dataset.theme); } catch {}
  });
  byId("copy").addEventListener("click", () => copy("pip install paschalion", t.done));
  byId("share").addEventListener("click", () => {
    const link = new URL(document.querySelector('link[rel="canonical"]').href);
    link.searchParams.set("year", year);
    if (oldStyle) link.searchParams.set("style", "old");
    copy(link.href, t.copied);
  });
  byId("select-year").addEventListener("submit", event => {
    event.preventDefault();
    editYear();
    if (input.getAttribute("aria-invalid") === "false") input.blur();
  });
  input.addEventListener("input", editYear);
  input.addEventListener("paste", event => {
    // Browsers silently truncate pasted text at maxlength, changing the requested year.
    if (!event.clipboardData) return;
    const text = event.clipboardData.getData("text");
    const kept = input.value.length - (input.selectionEnd - input.selectionStart);
    if (kept + text.length > input.maxLength || /[\r\n]/.test(text)) {
      event.preventDefault();
      input.value = "";
      editYear();
    }
  });
  input.addEventListener("keydown", event => {
    if (event.key === "Escape") select(year, { pin: url.searchParams.has("year") });
    if (event.key === "ArrowUp" || event.key === "ArrowDown") {
      event.preventDefault();
      byId(event.key === "ArrowUp" ? "next" : "previous").click();
    }
  });
  byId("previous").addEventListener("click", () => select(year - 1n));
  byId("next").addEventListener("click", () => select(year + 1n));
  byId("upcoming").addEventListener("click", () => select(upcomingYear(), { pin: false }));
  for (const id of ["new-style", "old-style"]) {
    byId(id).addEventListener("click", () => {
      oldStyle = id === "old-style";
      select(year, { pin: url.searchParams.has("year") });
    });
  }
  window.addEventListener("hashchange", () => {
    language.hash = location.hash;
    byId("language").href = language.href;
  });
  select(year, { pin: initial !== null });
  scheduleMidnight();
  if (requested !== null && initial === null) {
    input.value = requested.length <= input.maxLength && !/[\r\n]/.test(requested) ? requested : "";
    editYear();
  }
})();
