function flattenObject(obj, parentKey = "", result = {}) {
  for (let key in obj) {
    if (!Object.prototype.hasOwnProperty.call(obj, key)) continue;
    const value = obj[key], newKey = parentKey ? `${parentKey}.${key}` : key;
    if (value && typeof value === "object" && !Array.isArray(value)) flattenObject(value, newKey, result);
    else result[newKey] = value;
  }
  return result;
}
document.addEventListener("DOMContentLoaded", () => {
  const content = document.getElementById("content");
  const grid = document.getElementById("grid");
  const API_BASE = "http://127.0.0.1:8090/";
  const pageSize = 10;
  let currentPage = 1;

  const fetchSimple = async (endpoint) => {
    const r = await fetch(`${API_BASE}${endpoint}`);
    if (!r.ok) throw new Error(r.status);
    const j = await r.json();
    return j.data || j;
  };

  const fetchPage = async (endpoint, page, size) => {
    const r = await fetch(`${API_BASE}${endpoint}?page=${page}&page_size=${size}`);
    if (!r.ok) throw new Error(r.status);
    const j = await r.json();
    if (j && typeof j === "object" && "data" in j && "total_pages" in j) {
      return { page: j.page ?? page, totalPages: j.total_pages ?? 1, items: j.data || [] };
    }
    const items = Array.isArray(j) ? j : (Array.isArray(j.data) ? j.data : []);
    const last = items.length < size ? page : null;
    return { page, totalPages: last ?? null, items };
  };

  const renderCards = (items, render) => {
    grid.innerHTML = "";
    if (!Array.isArray(items) || items.length === 0) {
      grid.innerHTML = "<p>No data available.</p>";
      return;
    }
    items.forEach(item => {
      const box = document.createElement("div");
      box.className = "box";
      box.innerHTML = render(item);
      grid.appendChild(box);
    });
  };

  const renderTable = (container, headers, rows) => {
    container.innerHTML = "";
    const wrap = document.createElement("div"); wrap.className = "table-scroll-container";
    const table = document.createElement("table"); table.className = "data-table";
    const thead = document.createElement("thead"); const trh = document.createElement("tr");
    headers.forEach(h => { const th = document.createElement("th"); th.textContent = h; trh.appendChild(th); });
    thead.appendChild(trh); table.appendChild(thead);
    const tbody = document.createElement("tbody");
    rows.forEach(row => {
      const flat = flattenObject(row); const tr = document.createElement("tr");
      headers.forEach(h => { const td = document.createElement("td"); const v = flat[h]; td.textContent = Array.isArray(v) ? v.join(", ") : (v ?? ""); tr.appendChild(td); });
      tbody.appendChild(tr);
    });
    table.appendChild(tbody); wrap.appendChild(table); container.appendChild(wrap);
  };

  const renderPager = (container, page, totalPages, onPrev, onNext) => {
    container.innerHTML = "";
    const bar = document.createElement("div"); bar.className = "pagination";
    const prev = document.createElement("button"); prev.type = "button"; prev.textContent = "Previous"; prev.disabled = page <= 1; prev.onclick = onPrev;
    const info = document.createElement("span"); info.className = "page-info"; info.textContent = totalPages ? `Page ${page} of ${totalPages}` : `Page ${page}`;
    const next = document.createElement("button"); next.type = "button"; next.textContent = "Next"; next.disabled = !!totalPages && page >= totalPages; next.onclick = onNext;
    bar.append(prev, info, next); container.appendChild(bar);
  };

  const loadSummary = async () => {
    content.querySelector(".page-title").textContent = "Dashboard Summary";
    const data = await fetchSimple("summary");
    renderCards(data, (item) => {
      const leaguesText = Array.isArray(item.leagues) ? item.leagues.join(", ") : (item.leagues ?? "");
      return `<h3>${item.team_name} (${item.team_short_name})</h3><p>Matches Played: ${item.matches_played}</p>${leaguesText ? `<p>Leagues: ${leaguesText}</p>` : ""}`;
    });
  };

  const loadCountriesLeagues = async () => {
    content.querySelector(".page-title").textContent = "Countries & Leagues";
    const data = await fetchSimple("countries-leagues");
    renderCards(data, (item) => `<h3>${item.country}</h3><p>League: ${item.league}</p>`);
  };

  const loadTable = async (endpoint, title) => {
    content.querySelector(".page-title").textContent = title;
    grid.classList.add("table-mode");
    grid.innerHTML = "";
    const tableWrap = document.createElement("div"); tableWrap.className = "table-wrapper full-height";
    const pagerWrap = document.createElement("div"); pagerWrap.className = "controls-bottom";
    grid.append(tableWrap, pagerWrap);
    let headers = null;

    const fetchAndRender = async (page) => {
      currentPage = Math.max(1, page);
      const { items, page: srvPage, totalPages } = await fetchPage(endpoint, currentPage, pageSize);
      if (!headers && items.length) headers = Object.keys(flattenObject(items[0]));
      if (!items.length) { tableWrap.innerHTML = "<p>No data available.</p>"; pagerWrap.innerHTML = ""; return; }
      renderTable(tableWrap, headers || [], items);
      renderPager(pagerWrap, srvPage, totalPages, () => fetchAndRender(srvPage - 1), () => { if (!totalPages || srvPage < totalPages) fetchAndRender(srvPage + 1); });
    };

    fetchAndRender(currentPage);
  };

  const loadSection = (section) => {
    grid.classList.remove("table-mode");
    currentPage = 1;
    if (section === "summary") return loadSummary();
    if (section === "countries-leagues") return loadCountriesLeagues();
    if (section === "teams") return loadTable("teams", "Teams");
    if (section === "players") return loadTable("players", "Players");
    if (section === "matches") return loadTable("matches", "Matches");
  };

  document.querySelectorAll("nav a").forEach(a => a.addEventListener("click", (e) => { e.preventDefault(); loadSection(a.dataset.section); }));
  loadSection("summary");
});