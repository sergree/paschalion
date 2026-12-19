"use strict";

// Years are BigInt. Month and day fit in Number, even far beyond the range of Date.
const Paschalion = (() => {
  const lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  const floor = Math.floor;
  const maxDigits = 100;
  const maxYear = 10n ** BigInt(maxDigits) - 1n;

  function parseYear(text) {
    if (typeof text !== "string" || text.length > maxDigits || !/^[0-9]+$/.test(text)) return null;
    const year = BigInt(text);
    return year === 0n ? null : year;
  }

  function gregorian([year, month, day]) {
    const y = year - 1n;
    let ordinal = day - 1;
    for (let m = 1; m < month; m++) {
      ordinal += lengths[m - 1] + (m === 2 && year % 4n === 0n ? 1 : 0);
    }
    // Count from Gregorian 1 January 1, then work within one 400-year cycle.
    const serial = 365n * y + y / 4n + BigInt(ordinal) - 2n;
    const block = serial / 146097n;
    const rest = Number(serial % 146097n);
    let index = floor(rest / 365);
    const before = n => 365 * n + floor(n / 4) - floor(n / 100) + floor(n / 400);
    if (before(index) > rest) index--;
    const civil = 400n * block + BigInt(index + 1);
    const leap = civil % 4n === 0n && (civil % 100n !== 0n || civil % 400n === 0n);
    let remaining = rest - before(index);
    for (let m = 1; m <= 12; m++) {
      const size = lengths[m - 1] + (m === 2 && leap ? 1 : 0);
      if (remaining < size) return [civil, m, remaining + 1];
      remaining -= size;
    }
    throw new RangeError("Invalid calendar day");
  }

  // Gregorian computus, for the comparison on the website only.
  function western(year) {
    if (year < 1583n) return null;
    const a = year % 19n, b = year / 100n, c = year % 100n;
    const g = (b - (b + 8n) / 25n + 1n) / 3n;
    const h = (19n * a + b - b / 4n - g + 15n) % 30n;
    const l = (32n + 2n * (b % 4n) + 2n * (c / 4n) - h - c % 4n) % 7n;
    const n = Number(h + l - 7n * ((a + 11n * h + 22n * l) / 451n)) + 114;
    return [year, floor(n / 31), n % 31 + 1];
  }

  function lookup(year, cycle) {
    const row = cycle[Number((year - 1n) % BigInt(cycle.length))];
    const julian = row.days.map(mmdd => [year, floor(mmdd / 100), mmdd % 100]);
    return { julian, civil: julian.map(gregorian), values: row.values, western: western(year) };
  }

  function upcomingYear(today, cycle) {
    const year = BigInt(today.getFullYear());
    const [, month, day] = lookup(year, cycle).civil[5];
    const currentMonth = today.getMonth() + 1;
    const passed = currentMonth > month || (currentMonth === month && today.getDate() > day);
    return passed ? year + 1n : year;
  }

  function iso(parts) {
    return parts.map((value, i) => String(value).padStart(i === 0 ? 4 : 2, "0")).join("-");
  }

  return { lookup, iso, upcomingYear, parseYear, maxYear };
})();

if (typeof module !== "undefined") module.exports = Paschalion;
