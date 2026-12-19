// Compare browser calculations with dates from the installed Python package.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const site = path.resolve(__dirname, "../_site");
const { lookup, iso, upcomingYear, parseYear, maxYear } = require(path.join(site, "calendar.js"));
const expected = JSON.parse(fs.readFileSync(0, "utf8"));

assert.equal(parseYear("0001"), 1n);
assert.equal(parseYear("9".repeat(100)), maxYear);
for (const invalid of [null, "", "0", "00", "-1", "+5", "1_000", "٢٠٢٧", " 2027", "2027.0", "1".repeat(101)]) {
  assert.equal(parseYear(invalid), null);
}

for (const file of ["index.html", "en/index.html"]) {
  const html = fs.readFileSync(path.join(site, file), "utf8");
  const lang = file.startsWith("en/") ? "en" : "ru";
  const prefix = "https://sergree.github.io/paschalion/";
  assert.ok(html.includes(`<html lang="${lang}">`));
  const canonical = prefix + (lang === "ru" ? "" : "en/");
  const title = lang === "ru" ? "Пасхалия | Даты Пасхи до конца времён" : "Paschalion | Orthodox Easter until the end of time";
  assert.ok(html.includes(`<title>${title}</title>`));
  assert.ok(html.includes(`property="og:title" content="${title}"`));
  assert.ok(html.includes(`name="twitter:title" content="${title}"`));
  const card = prefix + "assets/card-" + lang + ".jpg";
  assert.ok(html.includes(`rel="canonical" href="${canonical}"`));
  assert.ok(html.includes(`property="og:url" content="${canonical}"`));
  assert.ok(html.includes(`property="og:image" content="${card}"`));
  assert.ok(html.includes(`name="twitter:image" content="${card}"`));
  for (const locale of ["ru", "en", "x-default"]) {
    const target = prefix + (locale === "en" ? "en/" : "");
    assert.ok(html.includes(`rel="alternate" hreflang="${locale}" href="${target}"`));
  }
  const metadata = JSON.parse(html.match(/type="application\/ld\+json">(.*?)<\/script>/)[1]);
  assert.equal(metadata.url, canonical);
  assert.equal(metadata.inLanguage, lang);
  assert.equal(metadata.image, card);
  assert.ok(!html.includes("{{"), "Unexpanded template expression");
  for (const [, ref] of html.matchAll(/(?:src|href)="([^"]+)"/g)) {
    if (ref.startsWith("#") || ref.startsWith("https:")) continue;
    const target = path.resolve(site, path.dirname(file), ref);
    assert.ok(fs.existsSync(target), `Missing ${ref} in ${file}`);
  }
  assert.match(html, /id="year"[^>]*maxlength="100"/);
  const sources = html.match(/class="spring"[^>]*srcset="([^"]+)"/)[1].split(",");
  assert.deepEqual(sources.map(source => source.trim().split(/\s+/)[1]), ["800w", "1200w", "1774w"]);
  for (const source of sources) {
    const ref = source.trim().split(/\s+/)[0];
    assert.ok(fs.statSync(path.resolve(site, path.dirname(file), ref)).size > 0);
  }
  for (const name of ["card-ru.jpg", "card-en.jpg", "icon-192.png", "icon-512.png"]) {
    assert.ok(fs.statSync(path.join(site, "assets", name)).size > 0);
  }
  const cycle = JSON.parse(html.match(/id="cycle">(.*?)<\/script>/)[1]);
  assert.equal(cycle.length, 532);
  for (const [year, dates] of expected) {
    const result = lookup(parseYear(year), cycle);
    assert.deepEqual(result.civil.map(iso), dates, year);
  }
  // Local time, including the whole of Easter Sunday (2 May 2027).
  assert.equal(upcomingYear(new Date(2027, 4, 1, 23, 59), cycle), 2027n);
  assert.equal(upcomingYear(new Date(2027, 4, 2, 23, 59, 59, 999), cycle), 2027n);
  assert.equal(upcomingYear(new Date(2027, 4, 3), cycle), 2028n);
  assert.equal(upcomingYear(new Date(2027, 11, 31), cycle), 2028n);
  const distant = lookup(200000n, cycle);
  assert.equal(iso(distant.julian[5]), "200000-04-02");
  assert.equal(iso(distant.civil[5]), "200004-05-09");
  assert.equal(lookup(1582n, cycle).western, null);
  assert.deepEqual(lookup(2024n, cycle).western, [2024n, 3, 31]);
  assert.deepEqual(lookup(2027n, cycle).western, [2027n, 3, 28]);
  console.log(file, expected.length, "years checked");
}
