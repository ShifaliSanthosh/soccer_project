function flattenObject(obj, parentKey = "", result = {}) {
  for (const key in obj) {
    if (!Object.hasOwn(obj, key)) continue;

    const newKey = parentKey ? `${parentKey}.${key}` : key;
    const val = obj[key];

    if (val && typeof val === "object" && !Array.isArray(val)) {
      flattenObject(val, newKey, result);
    } else {
      result[newKey] = val;
    }
  }
  return result;
}

document.addEventListener("DOMContentLoaded", () => {
  const content = document.getElementById("content");
  const grid = document.getElementById("grid");
  const titleEl = content.querySelector(".page-title");
  const API_BASE = "http://127.0.0.1:8090/";
  const pageSize = 10;
  let currentPage = 1;

  const fetchSimple = async (endpoint) => {
    const r = await fetch(`${API_BASE}${endpoint}`);
    if (!r.ok) throw new Error(r.status);
    const j = await r.json();
    return j && typeof j === "object" && "data" in j ? j.data : j;
  };

const itemsFrom = (j) => {
  if (Array.isArray(j)) return j;
  if (j && Array.isArray(j.data)) return j.data;
  return [];
};

const fetchPage = async (endpoint, page, size) => {
  const r = await fetch(`${API_BASE}${endpoint}?page=${page}&page_size=${size}`);
  if (!r.ok) throw new Error(r.status);
  const j = await r.json();

  const hasPaging = j && typeof j === "object" && "data" in j && "total_pages" in j;
  const items = itemsFrom(j);

  if (hasPaging) {
    const tp = (typeof j.total_pages === "number" && j.total_pages > 0) ? j.total_pages : null;
    return { page: j.page ?? page, totalPages: tp, items };
  }

  const last = items.length < size ? page : null;
  return { page, totalPages: last ?? null, items };
};


 const renderCards = (items, render) => {
  grid.innerHTML = "";
  if (!Array.isArray(items) || items.length === 0) {
    grid.innerHTML = "<p>No data available.</p>";
    return;
  }
  for (const item of items) {
    const box = document.createElement("div");
    box.className = "box";
    box.innerHTML = render(item);
    grid.appendChild(box);
  }
};

const renderTable = (container, headers, rows) => {
  container.innerHTML = "";
  const wrap = document.createElement("div");
  wrap.className = "table-scroll-container";
  const table = document.createElement("table");
  table.className = "data-table";
  const thead = document.createElement("thead");
  const trh = document.createElement("tr");

  for (const h of headers) {
    const th = document.createElement("th");
    th.textContent = h;
    trh.appendChild(th);
  }

  thead.appendChild(trh);
  table.appendChild(thead);

  const tbody = document.createElement("tbody");

  for (const row of rows) {
    const flat = flattenObject(row);
    const tr = document.createElement("tr");
    for (const h of headers) {
      const td = document.createElement("td");
      const v = flat[h];
      td.textContent = Array.isArray(v) ? v.join(", ") : (v ?? "");
      tr.appendChild(td);
    }
    tbody.appendChild(tr);
  }

  table.appendChild(tbody);
  wrap.appendChild(table);
  container.appendChild(wrap);
}



  const renderPager = (container, page, totalPages, onPrev, onNext) => {
    container.innerHTML = "";
    const bar = document.createElement("div"); bar.className = "pagination";
    const prev = document.createElement("button"); prev.type = "button"; prev.textContent = "Previous"; prev.disabled = page <= 1; prev.onclick = onPrev;
    const info = document.createElement("span"); info.className = "page-info"; info.textContent = totalPages ? `Page ${page} of ${totalPages}` : `Page ${page}`;
    const next = document.createElement("button"); next.type = "button"; next.textContent = "Next"; next.disabled = !!totalPages && page >= totalPages; next.onclick = onNext;
    bar.append(prev, info, next); container.appendChild(bar);
  };

 const loadSummary = async () => {
  titleEl.textContent = "Dashboard Summary";
  const data = await fetchSimple("summary");
  renderCards(data, item => {
    const leaguesText = Array.isArray(item.leagues) ? item.leagues.join(", ") : (item.leagues ?? "");
    let html = "<h3>" + item.team_name + " (" + item.team_short_name + ")</h3>";
    html += "<p>Matches Played: " + item.matches_played + "</p>";
    if (leaguesText) html += "<p>Leagues: " + leaguesText + "</p>";
    return html;
  });
};

  const loadCountriesLeagues = async () => {
    titleEl.textContent = "Countries & Leagues";
    const data = await fetchSimple("countries-leagues");
    renderCards(data, (item) => `<h3>${item.country}</h3><p>League: ${item.league}</p>`);
  };

  const loadTable = async (endpoint, title) => {
    titleEl.textContent = title;
    grid.classList.add("table-mode");
    grid.innerHTML = "";
    const tableWrap = document.createElement("div"); tableWrap.className = "table-wrapper full-height";
    const pagerWrap = document.createElement("div"); pagerWrap.className = "controls-bottom";
    grid.append(tableWrap, pagerWrap);
    let headers = null;

    const fetchAndRender = async (page) => {
      currentPage = Math.max(1, page);
      const { items, page: srvPage, totalPages } = await fetchPage(endpoint, currentPage, pageSize);
      const rows = Array.isArray(items) ? items : [];
      if (!rows.length) { tableWrap.innerHTML = "<p>No data available.</p>"; pagerWrap.innerHTML = ""; return; }
      if (!headers) headers = Object.keys(flattenObject(rows[0]));
      renderTable(tableWrap, headers || [], rows);
      renderPager(pagerWrap, srvPage, totalPages, () => fetchAndRender(srvPage - 1), () => { if (!totalPages || srvPage < totalPages) fetchAndRender(srvPage + 1); });
    };

    fetchAndRender(currentPage);
  };

const loadSearch = () => {
  titleEl.textContent = "Search";
  grid.classList.add("table-mode");
  grid.innerHTML = "";
  const wrap = document.createElement("div");
  wrap.className = "search-wrapper";
  wrap.innerHTML = `
    <form class="search-form">
      <div class="search-row">
        <select name="mode">
          <option value="player">Player</option>
          <option value="team">Team</option>
          <option value="match">Match</option>
        </select>
        <input type="text" name="q1" placeholder="Player/Team name" required />
        <input type="text" name="q2" placeholder="Away team" style="display:none" />
        <button type="submit">Search</button>
      </div>
    </form>
    <div class="results"></div>`;
  grid.appendChild(wrap);

  const form = wrap.querySelector(".search-form"), results = wrap.querySelector(".results");
  const modeSel = form.querySelector('select[name="mode"]'), q1 = form.querySelector('input[name="q1"]'), q2 = form.querySelector('input[name="q2"]');

  const updateInputs = () => {
    if (modeSel.value === "match") { q1.placeholder = "Home team"; q2.style.display = ""; q2.required = true; q2.placeholder = "Away team"; }
    else { q1.placeholder = modeSel.value === "player" ? "Player name" : "Team name"; q2.style.display = "none"; q2.required = false; q2.value = ""; }
  };
  modeSel.addEventListener("change", updateInputs); updateInputs();

const fetchSearch = async (mode, a, b) => {
  let url;
  if (mode === "player") {
    url = `${API_BASE}players/${encodeURIComponent(a)}`;
  } else if (mode === "team") {
    url = `${API_BASE}teams/${encodeURIComponent(a)}`;
  } else {
    url = `${API_BASE}matches/search?home_team=${encodeURIComponent(a)}&away_team=${encodeURIComponent(b)}`;
  }

  const r = await fetch(url);
  if (!r.ok) {
    throw new Error(r.status);
  }
  const j = await r.json();
  return j.data ?? j;
};
  const renderKVEntry = ([k, v]) =>
  `<div><strong>${k}:</strong> ${Array.isArray(v) ? v.join(", ") : (v ?? "")}</div>`;

  const renderKV = (obj) =>
  Object.entries(obj || {})
    .map(renderKVEntry)
    .join("");

function buildAttrsDetails(attrs, idx) {
  if (!attrs?.length) return "";
  const open = idx === 0 ? " open" : "";
  let html = "";
  for (let i = 0; i < attrs.length; i++) {
    if (i) html += '<hr class="divider">';
    html += '<div class="attr">' + renderKV(attrs[i]) + '</div>';
  }
  return `<details${open}><summary>${attrs.length} Attribute Records</summary>${html}</details>`;
}

const renderResults = (mode, data) => {
  results.innerHTML = "";
  const items = Array.isArray(data) ? data : [data];
  if (!items.length) { results.innerHTML = "<p>No results found.</p>"; return; }

  if (mode !== "player" && mode !== "team") {
    const header = document.createElement("div");
    header.className = "count-header";
    header.innerHTML = `<h4>${items.length} matches found</h4>`;
    results.appendChild(header);
  }

  for (const [idx, item] of items.entries()) {
    const card = document.createElement("div");
    card.className = "card";
    let html = "";

    if (mode === "player") {
      const p = item.player || {};
      html = `<h3>${p["Player Name"] || ""}</h3>
        <p>Player API ID: ${p["Player API ID"] ?? ""} | FIFA API ID: ${p["Player FIFA API ID"] ?? ""} | ID: ${p["ID"] ?? ""}</p>
        <p>Age: ${p["Age"] ?? ""} | Birthday: ${p["Birthday"] ?? ""} | Height: ${p["Height"] ?? ""} | Weight: ${p["Weight"] ?? ""}</p>
        ${buildAttrsDetails(item.player_attributes || [], idx)}`;
    } else if (mode === "team") {
      const t = item.team || {};
      html = `<h3>${t["Team Long Name"] || t["Team Name"] || ""}</h3>
        <p>Short: ${t["Team Short Name"] ?? ""} | Team API ID: ${t["Team API ID"] ?? ""} | FIFA API ID: ${t["Team FIFA API ID"] ?? ""} | ID: ${t["ID"] ?? ""}</p>
        ${buildAttrsDetails(item.team_attributes || [], idx)}`;
    } else {
      const m = item.match || {}, home = item.home_team || {}, away = item.away_team || {};
      html = `<h3>${home["Team Short Name"] || home["Team Long Name"] || "Home"} vs ${away["Team Short Name"] || away["Team Long Name"] || "Away"}</h3>
        <p>Date: ${m["Date"] ?? ""} | Score: ${m["Match Score"] ?? ""}</p>
        <p>League: ${item.league ?? ""} | Country: ${item.country ?? ""}</p>
        <p>Stage: ${m["Stage"] ?? ""} | League ID: ${m["League ID"] ?? ""} | ID: ${m["ID"] ?? ""} | Home Team Goal: ${m["Home Team Goal"] ?? ""} | Away Team Goal: ${m["Away Team Goal"] ?? ""} | Season: ${m["Season"] ?? ""} | Country ID: ${m["Country ID"] ?? ""}</p>`;
    }

    card.innerHTML = html;
    results.appendChild(card);
  }
};

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const mode = modeSel.value, a = q1.value.trim(), b = q2.value.trim();
    if (!a || (mode === "match" && !b)) { results.innerHTML = "<p>Please enter required fields.</p>"; return; }
    results.innerHTML = "<p>Loading...</p>";
    try { const data = await fetchSearch(mode, a, b); renderResults(mode, data); }
    catch (err) { results.innerHTML = `<p>Error: ${err.message}</p>`; }
  });
};

  const loadSection = (section) => {
    grid.classList.remove("table-mode");
    currentPage = 1;
    if (section === "summary") return loadSummary();
    if (section === "countries-leagues") return loadCountriesLeagues();
    if (section === "teams") return loadTable("teams", "Teams");
    if (section === "players") return loadTable("players", "Players");
    if (section === "matches") return loadTable("matches", "Matches");
    if (section === "search") return loadSearch();
  };
    const navLinks = document.querySelectorAll("nav a");
    for (const a of navLinks) {
      a.addEventListener("click", (e) => {
        e.preventDefault();
        const sec = a.dataset.section;
        loadSection(sec);
      });
    }
    loadSection("summary");
});
