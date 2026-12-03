"use strict";

const DAY_MS = 86_400_000;
const KST_MS = 9 * 3_600_000;
const DAY_NAMES = ["일", "월", "화", "수", "목", "금", "토"];
const board = document.querySelector("#board");
const viewport = document.querySelector(".viewport");
const details = document.querySelector("#details");
const activeCountries = new Set(["한국", "미국"]);
const inlineData = document.querySelector("#calendar-data");
const inlinePublications = document.querySelector("#publications-data");
let publications = inlinePublications ? JSON.parse(inlinePublications.textContent) : {};
let snapshot;
let weekOffset = 0;

function kstNow() {
  return new Date(Date.now() + KST_MS);
}

function dayKey(day) {
  return day.toISOString().slice(0, 10);
}

function weekStart(now) {
  return new Date(Date.parse(dayKey(now)) - now.getUTCDay() * DAY_MS);
}

function shiftedDay(day, offset) {
  return new Date(day.valueOf() + offset * DAY_MS);
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function countryStyle(country) {
  return country === "미국" ? "us" : "kr";
}

function eventCountry(row) {
  return row.country === "대한민국" ? "한국" : row.country;
}

function showDetails(rows) {
  document.querySelector("#details-title").textContent = "일정";
  const target = document.querySelector("#details-list");
  target.replaceChildren();
  for (const row of rows) {
    const article = element("article");
    article.append(element("h3", "", row.symbol ? row.title + " (" + row.symbol + ")" : row.title));
    if (row.local_date) {
      const timing = [row.local_date + " " + row.timezone];
      if (row.confirmation === "issuer_released") {
        timing.push("실적 공시 접수일");
        if (row.report_title) article.append(element("p", "metadata", row.report_title));
      } else {
        timing.push(row.session === "미정" ? "시각 미정" : row.session);
        timing.push(row.confirmation === "issuer_notice" ? "기업 공시 예고" : "Nasdaq 추정 일정");
      }
      article.append(element("p", "metadata", timing.join(" · ")));
      if (row.eps_forecast != null) {
        article.append(element("p", "metadata", "예상 EPS " + row.eps_forecast));
      }
    } else {
      article.append(element("p", "metadata", [row.when.slice(0, 10),
        row.when.slice(11, 16), eventCountry(row)].join(" · ")));
    }
    if (!row.local_date && [row.actual, row.forecast, row.previous].some(value => value != null)) {
      const values = element("dl", "release-values");
      for (const [key, label] of [["actual", "실제"], ["forecast", "예상"], ["previous", "이전"]]) {
        const item = element("div");
        item.append(element("dt", "", label), element("dd", "", row[key] ?? "—"));
        values.append(item);
      }
      article.append(values);
    } else if (!row.local_date && Date.parse(row.when) > Date.now()) {
      article.append(element("p", "metadata", "발표 예정"));
    }
    const link = element("a", "", row.source);
    const url = new URL(row.url);
    if (url.protocol === "https:") {
      link.href = url.href;
      link.rel = "noopener";
      link.target = "_blank";
      article.append(link);
    }
    target.append(article);
  }
  details.showModal();
}

function dailyLinks(date) {
  const cell = element("div", "publications-cell");
  const issue = publications[date];
  if (!issue) return cell;
  function link(label, url) {
    const anchor = element("a", "publication", label);
    anchor.href = url;
    anchor.setAttribute("aria-label", `${date} ${label}`);
    return anchor;
  }
  if (issue.miffy) cell.append(link("7AM 리포트", issue.miffy));
  const briefs = [["미국 07시 브리핑", issue.us], ["한국 16시 브리핑", issue.kr]].filter(([, url]) => url);
  if (briefs.length === 1) cell.append(link(briefs[0][0], briefs[0][1]));
  if (briefs.length === 2) {
    const button = element("button", "publication", "브리핑 2건");
    button.type = "button";
    button.setAttribute("aria-label", `${date} 미국·한국 브리핑 2건`);
    button.onclick = () => {
      document.querySelector("#details-title").textContent = `${date} 데일리 브리핑`;
      const content = briefs.map(([label, url]) => {
        const article = element("article");
        article.append(link(label, url));
        return article;
      });
      document.querySelector("#details-list").replaceChildren(...content);
      details.showModal();
    };
    cell.append(button);
  }
  return cell;
}

function eventButton(rows) {
  const first = rows[0];
  const market = rows.every(row => eventCountry(row) === eventCountry(first))
    ? countryStyle(eventCountry(first)) : "mixed";
  const card = element("button", "event " + market);
  const released = rows.every(row => row.confirmation === "issuer_released");
  const scheduled = rows.every(row => row.confirmation === "issuer_notice");
  const timeLabel = first.local_date ?
    (released ? "실적 공시" : scheduled ? "발표 예정" : "기업 실적") : first.when.slice(11, 16);
  const title = first.country === "한국" && first.local_date ? first.title : first.symbol || first.title;
  const label = rows.length === 1 ? title : title + " 외 " + (rows.length - 1) + "건";
  card.type = "button";
  card.title = [timeLabel, ...rows.map(row => row.title)].join("\n");
  card.setAttribute("aria-label", timeLabel + " " + label);
  card.append(element("span", "event-time", timeLabel), element("span", "event-title", label));
  card.addEventListener("click", () => showDetails(rows));
  return card;
}

function renderKoreanEarnings(earnings) {
  const summary = document.querySelector("#korean-earnings");
  summary.hidden = !snapshot || !activeCountries.has("한국");
  if (summary.hidden) return;
  const korean = earnings.filter(row => eventCountry(row) === "한국");
  const published = korean.filter(row => row.confirmation === "issuer_released");
  const notices = korean.filter(row => row.confirmation === "issuer_notice");
  const status = snapshot.earnings_status?.["한국"];
  const qualifier = status && status !== "collected" ? " · 일부 확인" : "";
  const button = document.querySelector("#view-korean-earnings");
  button.textContent = `한국 기업 실적 · 발표 ${published.length}건 · 예정 ${notices.length}건${qualifier}`;
  button.disabled = !korean.length;
  button.onclick = () => showDetails(korean);
  const latestDate = published.at(-1)?.date;
  const latest = published.filter(row => row.date === latestDate).map(row => row.title);
  document.querySelector("#recent-korean-earnings").textContent = latest.length ?
    `${latestDate.slice(5).replace("-", "/")} ${latest.slice(0, 2).join(" · ")}` : "";
}

function render(scrollToWeek = false) {
  const now = kstNow();
  const today = dayKey(now);
  const start = shiftedDay(weekStart(now), weekOffset * 7);
  const end = shiftedDay(start, 6);
  const events = (snapshot?.events ?? []).filter(row => {
    const date = row.when.slice(0, 10);
    return date >= dayKey(start) && date <= dayKey(end) && activeCountries.has(eventCountry(row));
  });
  const earnings = (snapshot?.earnings ?? []).filter(row =>
    row.date >= dayKey(start) && row.date <= dayKey(end) && activeCountries.has(eventCountry(row)));
  const startLabel = start.getUTCFullYear() + "." + (start.getUTCMonth() + 1) + "." + start.getUTCDate();
  const endLabel = (end.getUTCFullYear() === start.getUTCFullYear() ? "" : end.getUTCFullYear() + ".") +
    (end.getUTCMonth() + 1) + "." + end.getUTCDate();
  document.querySelector("#week-title").textContent = startLabel + " – " + endLabel;
  document.querySelector("#event-count").textContent = snapshot ?
    "경제 " + events.length + "건 · 실적 " + earnings.length + "건" : "";
  renderKoreanEarnings(earnings);
  document.querySelector("#back").disabled = !snapshot || dayKey(shiftedDay(start, -7)) < snapshot.start;
  document.querySelector("#forward").disabled = !snapshot || dayKey(shiftedDay(end, 7)) > snapshot.end;
  document.querySelector("#this-week").disabled = weekOffset === 0;

  const groups = new Map();
  for (const event of events) {
    const key = event.when.slice(0, 13);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(event);
  }
  const nodes = [element("div", "corner")];
  const dailyCells = [element("div", "publications-label", "데일리")];
  const earningsRows = ["한국", "미국"].filter(country => activeCountries.has(country)).map((country, index) => {
    const secondary = index === 1 ? " earnings-secondary" : "";
    return {country, secondary, cells: [element("div", "earnings-label" + secondary, country + " 실적")]};
  });
  const columns = [];
  const axis = element("div", "time-axis");
  for (let hour = 0; hour < 24; hour += 1) {
    axis.append(element("div", "tick", String(hour).padStart(2, "0") + ":00"));
  }
  for (let index = 0; index < 7; index += 1) {
    const day = shiftedDay(start, index);
    const key = dayKey(day);
    const isToday = today === key;
    const style = (isToday ? " today" : "") + (index === 0 || index === 6 ? " weekend" : "");
    const heading = element("div", "day-head" + style);
    heading.append(element("strong", "", String(day.getUTCDate())), element("span", "", DAY_NAMES[index]));
    if (isToday) heading.setAttribute("aria-current", "date");
    nodes.push(heading);
    dailyCells.push(dailyLinks(key));
    for (const row of earningsRows) {
      const earningsCell = element("div", "earnings-cell" + row.secondary);
      const companyEvents = earnings.filter(item => item.date === key && eventCountry(item) === row.country);
      if (companyEvents.length) earningsCell.append(eventButton(companyEvents));
      row.cells.push(earningsCell);
    }

    const column = element("div", "day-column" + style);
    for (let hour = 0; hour < 24; hour += 1) {
      const slot = element("div", "slot");
      const rows = groups.get(key + "T" + String(hour).padStart(2, "0"));
      if (rows) {
        const ordered = [...rows].sort((a, b) => a.when.localeCompare(b.when) || b.importance - a.importance);
        slot.append(eventButton(ordered));
      }
      column.append(slot);
    }
    if (isToday) {
      const line = element("div", "now-line");
      line.style.top = (100 * (now.getUTCHours() * 60 + now.getUTCMinutes()) / 1440) + "%";
      column.append(line);
    }
    columns.push(column);
  }
  board.replaceChildren(...nodes, ...dailyCells, ...earningsRows.flatMap(row => row.cells), axis, ...columns);
  if (scrollToWeek) {
    const hour = inlineData ? 0 : weekOffset === 0 ? Math.max(0, now.getUTCHours() - 4) : 6;
    viewport.scrollTop = hour * axis.firstElementChild.offsetHeight;
    if (weekOffset === 0 && viewport.clientWidth < board.clientWidth) {
      viewport.scrollLeft = columns[now.getUTCDay()].offsetLeft - board.offsetLeft - axis.offsetWidth;
    } else {
      viewport.scrollLeft = 0;
    }
  }
}

async function refreshPublications() {
  try {
    const response = await fetch("publications.json", {cache: "no-cache"});
    if (!response.ok) return;
    const incoming = await response.json();
    if (JSON.stringify(publications) !== JSON.stringify(incoming)) {
      publications = incoming;
      render();
    }
  } catch {
    // Keep the last available links during a temporary network failure.
  }
}
async function refresh() {
  const status = document.querySelector("#updated");
  try {
    const response = inlineData ? null : await fetch("calendar.json", {cache: "no-cache"});
    if (response && !response.ok) throw new Error("Calendar unavailable");
    const incoming = inlineData ? JSON.parse(inlineData.textContent) : await response.json();
    if (!Array.isArray(incoming.events) || typeof incoming.updated_at !== "string") {
      throw new Error("Invalid calendar");
    }
    const first = !snapshot;
    const changed = snapshot?.updated_at !== incoming.updated_at;
    snapshot = incoming;
    status.textContent = "갱신 " + snapshot.updated_at.slice(0, 16).replace("T", " ") + " KST" +
      (snapshot.partial ? " · 일부 자료만 수집" : "");
    if (changed) render(first);
  } catch {
    status.textContent = snapshot ? "새 데이터 조회 실패 · 마지막 갱신 " +
      snapshot.updated_at.slice(0, 16).replace("T", " ") + " KST" : "일정을 불러오지 못했습니다.";
    if (!snapshot) render();
  }
}

document.querySelector("#back").addEventListener("click", () => { weekOffset -= 1; render(true); });
document.querySelector("#forward").addEventListener("click", () => { weekOffset += 1; render(true); });
document.querySelector("#this-week").addEventListener("click", () => { weekOffset = 0; render(true); });
document.querySelector("#close-details").addEventListener("click", () => details.close());
for (const button of document.querySelectorAll(".market")) {
  button.addEventListener("click", () => {
    const country = button.dataset.country;
    if (activeCountries.has(country)) activeCountries.delete(country);
    else activeCountries.add(country);
    button.setAttribute("aria-pressed", String(activeCountries.has(country)));
    render();
  });
}
document.querySelector("#share").addEventListener("click", async (event) => {
  const button = event.currentTarget;
  try {
    await navigator.clipboard.writeText(location.origin + location.pathname);
    button.textContent = "복사됨";
    window.setTimeout(() => { button.textContent = "링크 복사"; }, 1800);
  } catch {
    window.prompt("공유할 캘린더 주소", location.origin + location.pathname);
  }
});

render();
refresh();
window.setInterval(refresh, 5 * 60 * 1000);
if (!inlinePublications) {
  refreshPublications();
  window.setInterval(refreshPublications, 5 * 60 * 1000);
}
