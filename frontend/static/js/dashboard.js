const state = { sort: "rank", order: "asc", search: "", watch: new Set() };

function moverList(coins) {
  if (!coins.length) return '<div class="text-secondary">No data</div>';
  return coins.map((c) => `<div class="d-flex justify-content-between align-items-center py-2">${coinCell(c)}<span class="num">${usd(c.price)} &nbsp;${pct(c.change_24h)}</span></div>`).join("");
}

async function loadOverview() {
  try {
    const o = await api("GET", "/api/market/overview");
    $("source-badge").innerHTML = badge(o.source);
    $("stat-count").textContent = o.total_tracked;
    $("stat-cap").textContent = compact(o.market_cap_total);
    $("stat-vol").textContent = compact(o.volume_total);
    $("stat-time").textContent = new Date(o.updated_at).toLocaleTimeString();
    $("gainers").innerHTML = moverList(o.top_gainers);
    $("losers").innerHTML = moverList(o.top_losers);
  } catch (e) { showAlert(e.message); }
}

function renderRows(coins) {
  if (!coins.length) { $("coin-rows").innerHTML = '<tr><td colspan="9" class="empty-state">No coins match your search.</td></tr>'; return; }
  $("coin-rows").innerHTML = coins.map((c) => `<tr>
    <td><button class="watch-btn ${state.watch.has(c.id) ? "on" : ""}" data-id="${esc(c.id)}" title="Toggle watchlist" aria-label="Toggle watchlist for ${esc(c.name)}"><i class="bi bi-star${state.watch.has(c.id) ? "-fill" : ""}"></i></button></td>
    <td class="text-secondary">${c.rank ?? "—"}</td><td>${coinCell(c)}</td>
    <td class="text-end">${usd(c.price)}</td><td class="text-end">${pct(c.change_24h)}</td><td class="text-end">${pct(c.change_7d)}</td>
    <td class="text-end">${compact(c.market_cap)}</td><td class="text-end">${compact(c.volume)}</td>
    <td class="text-end"><a class="btn btn-ghost btn-sm" href="/trade?coin=${encodeURIComponent(c.id)}">Trade</a></td></tr>`).join("");
}

async function loadCoins() {
  try {
    const q = new URLSearchParams({ search: state.search, sort: state.sort, order: state.order });
    renderRows((await api("GET", "/api/market/coins?" + q)).coins);
  } catch (e) {
    $("coin-rows").innerHTML = `<tr><td colspan="9" class="empty-state text-down">${esc(e.message)}</td></tr>`;
  }
}

async function loadWatchlist() {
  if (!window.CX.loggedIn) return;
  try { state.watch = new Set((await api("GET", "/api/watchlist")).coins.map((c) => c.id)); } catch { /* non-fatal */ }
}

async function loadAll() { await Promise.all([loadOverview(), loadWatchlist()]); await loadCoins(); }

document.querySelectorAll("th[data-sort]").forEach((th) => th.addEventListener("click", () => {
  const key = th.dataset.sort;
  state.order = state.sort === key && state.order === "asc" ? "desc" : "asc";
  state.sort = key;
  loadCoins();
}));
let timer;
$("search").addEventListener("input", (e) => { clearTimeout(timer); timer = setTimeout(() => { state.search = e.target.value; loadCoins(); }, 250); });
$("refresh").addEventListener("click", loadAll);
$("coin-rows").addEventListener("click", async (e) => {
  const btn = e.target.closest(".watch-btn");
  if (!btn) return;
  if (!window.CX.loggedIn) { location.href = "/login?next=/"; return; }
  const id = btn.dataset.id;
  try {
    if (state.watch.has(id)) { await api("DELETE", "/api/watchlist/" + encodeURIComponent(id)); state.watch.delete(id); }
    else { await api("POST", "/api/watchlist", { coin_id: id }); state.watch.add(id); }
    loadCoins();
  } catch (err) { showAlert(err.message); }
});

loadAll();
setInterval(loadAll, 60000);
