document.addEventListener("DOMContentLoaded", () => {
    const content = document.getElementById("content");
    const grid = document.getElementById("grid");
    const navLinks = document.querySelectorAll("nav a");

    let currentPage = 1;
    const pageSize = 10;
    let totalItems = null;

    const API_BASE = "http://127.0.0.1:8000/";

    navLinks.forEach(link => {
        link.addEventListener("click", (e) => {
            e.preventDefault();
            const section = link.dataset.section;
            currentPage = 1; // reset pagination when switching sections
            loadSection(section);
        });
    });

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
            default:
                grid.innerHTML = "<p>Section not found.</p>";
        }
    }

    async function fetchData(endpoint) {
        try {
            const res = await fetch(`${API_BASE}${endpoint}?page=${currentPage}&page_size=${pageSize}`);
            if (!res.ok) throw new Error(`Error: ${res.status}`);
            const json = await res.json();

            // If backend returns {data, total}, handle it
            if (json.data && json.total !== undefined) {
                totalItems = json.total;
                return json.data;
            }
            return json; // fallback for old API
        } catch (err) {
            console.error("Fetch failed:", err.message);
            return [];
        }
    }

    async function loadSummary() {
        const data = await fetchData("summary");
        if (!data || data.length === 0) {
            grid.innerHTML = "<p>No summary data available.</p>";
            return;
        }

        content.querySelector(".page-title").textContent = "Dashboard Summary";

        data.forEach(item => {
            const box = document.createElement("div");
            box.className = "box";

            const leaguesText = Array.isArray(item.leagues) ? item.leagues.join(", ") : item.leagues;

            box.innerHTML = `
                <h3>${item.team_name} (${item.team_short_name})</h3>
                <p>Matches Played: ${item.matches_played}</p>
                <p>Leagues: ${leaguesText}</p>
            `;
            grid.appendChild(box);
        });
    }

    async function loadCountriesLeagues() {
        const data = await fetchData("countries-leagues");
        if (!data) {
            grid.innerHTML = "<p>Failed to load countries & leagues.</p>";
            return;
        }

        content.querySelector(".page-title").textContent = "Countries & Leagues";

        data.forEach(item => {
            const box = document.createElement("div");
            box.className = "box";
            box.innerHTML = `<h3>${item.country}</h3><p>League: ${item.league}</p>`;
            grid.appendChild(box);
        });
    }

    function addPaginationControls(endpoint, title, dataLength) {
        const paginationDiv = document.createElement("div");
        paginationDiv.className = "pagination";

        const prevBtn = document.createElement("button");
        prevBtn.textContent = "Previous";
        prevBtn.disabled = currentPage === 1;
        prevBtn.onclick = () => {
            if (currentPage > 1) {
                currentPage--;
                loadTable(endpoint, title);
            }
        };

        const nextBtn = document.createElement("button");
        nextBtn.textContent = "Next";

        if ((totalItems && currentPage * pageSize >= totalItems) || dataLength < pageSize) {
            nextBtn.disabled = true;
        }

        nextBtn.onclick = () => {
            currentPage++;
            loadTable(endpoint, title);
        };

        paginationDiv.appendChild(prevBtn);
        paginationDiv.appendChild(nextBtn);
        return paginationDiv;
    }

    async function loadTable(endpoint, title) {
        grid.innerHTML = ""; // clear previous content
        const data = await fetchData(endpoint);
        if (!data || data.length === 0) {
            grid.innerHTML = `<p>No ${title.toLowerCase()} data available.</p>`;
            return;
        }

        content.querySelector(".page-title").textContent = title;

        const table = document.createElement("table");
        table.className = "data-table";

        const firstItem = data[0];
        const flattenedFirst = flattenObject(firstItem);
        const headers = Object.keys(flattenedFirst);

        const thead = document.createElement("thead");
        const headerRow = document.createElement("tr");
        headers.forEach(h => {
            const th = document.createElement("th");
            th.textContent = h;
            headerRow.appendChild(th);
        });
        thead.appendChild(headerRow);
        table.appendChild(thead);

        const tbody = document.createElement("tbody");
        data.forEach(item => {
            const flattened = flattenObject(item);
            const tr = document.createElement("tr");
            headers.forEach(h => {
                const td = document.createElement("td");
                const value = flattened[h];
                td.textContent = Array.isArray(value) ? value.join(", ") : value;
                tr.appendChild(td);
            });
            tbody.appendChild(tr);
        });
        table.appendChild(tbody);

        const wrapper = document.createElement("div");
        wrapper.className = "table-wrapper";
        wrapper.appendChild(table);
        wrapper.appendChild(addPaginationControls(endpoint, title, data.length));

        grid.appendChild(wrapper);
    }

    function flattenObject(obj, parentKey = "", result = {}) {
        for (let key in obj) {
            if (typeof obj[key] === "object" && !Array.isArray(obj[key])) {
                flattenObject(obj[key], parentKey ? `${parentKey}.${key}` : key, result);
            } else {
                result[parentKey ? `${parentKey}.${key}` : key] = obj[key];
            }
        }
        return result;
    }

    loadSection("home");
});