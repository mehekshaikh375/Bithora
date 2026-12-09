const coinId = $("coin-root").dataset.coin;
let chart = null, watching = false;

function setWatch(on) {
  watching = on;
  $("watch-toggle").innerHTML = `<i class="bi bi-star${on ? "-fill" : ""}"></i> ${on ? "Watching" : "Watch"}`;
  $("watch-toggle").classList.toggle("active", on);
}

async function loadCoin() {
  try {
    const { coin: c } = await api("GET", "/api/market/coins/" + encodeURIComponent(coinId));
    document.title = `Bithora | ${c.name}`;
    $("coin-title").innerHTML = `<span class="coin-badge">${esc(c.symbol.slice(0, 4))}</span>${esc(c.name)} <span class="text-secondary fs-6">${esc(c.symbol)}${c.rank ? " · Rank #" + c.rank : ""}</span>`;
    $("coin-price").textContent = usd(c.price);
    $("coin-change").innerHTML = pct(c.change_24h);
    $("d-high").textContent = usd(c.high_24h); $("d-low").textContent = usd(c.low_24h);
    $("d-cap").textContent = compact(c.market_cap); $("d-vol").textContent = compact(c.volume);
    $("c-1h").innerHTML = pct(c.change_1h); $("c-24h").innerHTML = pct(c.change_24h);
    $("c-7d").innerHTML = pct(c.change_7d); $("c-30d").innerHTML = pct(c.change_30d);
    $("trade-link").href = "/trade?coin=" + encodeURIComponent(c.id);
    return true;
  } catch (e) {
    $("coin-title").textContent = "Coin not found";
    showAlert(e.message);
    return false;
  }
}

async function loadChart(days) {
  $("chart-note").textContent = "Loading chart…";
  try {
    const d = await api("GET", `/api/market/coins/${encodeURIComponent(coinId)}/history?days=${days}`);
    const labels = d.prices.map(([t]) => { const x = new Date(t); return days === 1 ? x.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : x.toLocaleDateString([], { month: "short", day: "numeric" }); });
    const values = d.prices.map(([, p]) => p);
    const up = values[values.length - 1] >= values[0];
    const color = up ? "#16c784" : "#ea3943";
    if (chart) chart.destroy();
    chart = new Chart($("price-chart"), {
      type: "line",
      data: { labels, datasets: [{ data: values, borderColor: color, backgroundColor: color + "22", borderWidth: 2, pointRadius: 0, pointHoverRadius: 4, fill: true, tension: 0.25 }] },
      options: {
        responsive: true, maintainAspectRatio: false, interaction: { mode: "index", intersect: false },
        plugins: { legend: { display: false }, tooltip: { callbacks: { label: (ctx) => usd(ctx.parsed.y) } } },
        scales: { x: { ticks: { maxTicksLimit: 6, color: "#8b95b3" }, grid: { display: false } },
                  y: { ticks: { color: "#8b95b3", callback: (v) => usd(v) }, grid: { color: "#232d4a" } } },
      },
    });
    $("chart-note").textContent = d.source === "live" ? "Source: CoinGecko" : "Illustrative sample data — CoinGecko is currently unavailable.";
  } catch (e) { $("chart-note").textContent = ""; showAlert(e.message); }
}

document.querySelectorAll("#range-buttons button").forEach((b) => b.addEventListener("click", () => {
  document.querySelectorAll("#range-buttons button").forEach((x) => x.classList.remove("active"));
  b.classList.add("active");
  loadChart(Number(b.dataset.days));
}));

$("watch-toggle").addEventListener("click", async () => {
  if (!window.CX.loggedIn) { location.href = "/login?next=" + encodeURIComponent(location.pathname); return; }
  try {
    if (watching) await api("DELETE", "/api/watchlist/" + encodeURIComponent(coinId));
    else await api("POST", "/api/watchlist", { coin_id: coinId });
    setWatch(!watching);
  } catch (e) { showAlert(e.message); }
});

(async () => {
  if (!(await loadCoin())) return;
  if (window.CX.loggedIn) {
    try { setWatch((await api("GET", "/api/watchlist")).coins.some((c) => c.id === coinId)); } catch { /* ignore */ }
  }
  loadChart(7);
})();

