function flattenObject(obj, parentKey = "", result = {}) {
    for (let key in obj) {
        if (typeof obj[key] === "object" && obj[key] !== null && !Array.isArray(obj[key])) {
            flattenObject(obj[key], parentKey ? `${parentKey}.${key}` : key, result);
        } else {
            result[parentKey ? `${parentKey}.${key}` : key] = obj[key];
        }
    }
    return result;
}
document.addEventListener("DOMContentLoaded", () => {
    const content = document.getElementById("content");
    const grid = document.getElementById("grid");
    const navLinks = document.querySelectorAll("nav a");
    const API_BASE = "http://127.0.0.1:8000/";

    for (const link of navLinks) {
    link.addEventListener("click", (e) => {
        e.preventDefault();
        const section = link.dataset.section;
        loadSection(section);
    });
}
    async function loadSection(section) {
        grid.innerHTML = "";
        switch (section) {
            case "home":
                await loadSummary();
                break;
            case "countries-leagues":
                await loadCountriesLeagues();
                break;
            case "teams":
                await loadTable("teams", "Teams");
                break;
            case "players":
                await loadTable("players", "Players");
                break;
            case "matches":
                await loadTable("matches", "Matches");
                break;
        }
    }
async function fetchData(endpoint) {
        const res = await fetch(`${API_BASE}${endpoint}`);
        if (!res.ok) throw new Error(`Error: ${res.status}`);
        const json = await res.json();
        return json.data || json;
}

async function loadSummary() {
    const data = await fetchData("summary");
    content.querySelector(".page-title").textContent = "Dashboard Summary";
    for (const item of data) {
        const box = document.createElement("div");
        box.className = "box";
        const leaguesText = Array.isArray(item.leagues) ? item.leagues.join(", ") : item.leagues;
        box.innerHTML = `
            <h3>${item.team_name} (${item.team_short_name})</h3>
            <p>Matches Played: ${item.matches_played}</p><p>League: ${leaguesText}</p>`;
        grid.appendChild(box);
    }
}

async function loadCountriesLeagues() {
    const data = await fetchData("countries-leagues");
    content.querySelector(".page-title").textContent = "Countries & Leagues";
    for (const item of data) {
        const box = document.createElement("div");
        box.className = "box";
        box.innerHTML = `<h3>${item.country}</h3><p>League: ${item.league}</p>`;
        grid.appendChild(box);
    }
}

async function loadTable(endpoint, title) {
    grid.innerHTML = "";
    const data = await fetchData(endpoint);
    content.querySelector(".page-title").textContent = title;
    const wrapper = document.createElement("div");
    wrapper.className = "table-wrapper";
    const table = document.createElement("table");
    table.className = "data-table";

    const firstItem = data[0];
    const flattenedFirst = flattenObject(firstItem);
    const headers = Object.keys(flattenedFirst);

    const thead = document.createElement("thead");
    const headerRow = document.createElement("tr");

    for (const h of headers) {
        const th = document.createElement("th");
        th.textContent = h;
        headerRow.appendChild(th);
    }
    thead.appendChild(headerRow);
    table.appendChild(thead);

    const tbody = document.createElement("tbody");

    for (const item of data) {
        const flattened = flattenObject(item);
        const tr = document.createElement("tr");
        for (const h of headers) {
            const td = document.createElement("td");
            const value = flattened[h];
            td.textContent = Array.isArray(value) ? value.join(", ") : value;
            tr.appendChild(td);
        }
        tbody.appendChild(tr);
    }
    table.appendChild(tbody);

    wrapper.appendChild(table);
    grid.appendChild(wrapper);
}

    loadSection("home");
});