let pie = null;
const COLORS = ["#f0b90b", "#16c784", "#3b82f6", "#a855f7", "#ea3943", "#14b8a6", "#f97316", "#64748b", "#ec4899", "#84cc16"];

async function load() {
  try {
    const p = await api("GET", "/api/portfolio");
    $("source-badge").innerHTML = badge(p.price_source);
    $("p-total").textContent = usd(p.total_value); $("p-cash").textContent = usd(p.cash_balance);
    $("p-invested").textContent = usd(p.total_invested);
    $("p-pnl").innerHTML = signedUsd(p.total_pnl); $("p-pnl-pct").innerHTML = pct(p.total_pnl_pct) + ' <span class="text-secondary">vs starting balance</span>';
    $("p-unreal").innerHTML = signedUsd(p.unrealized_pnl); $("p-real").innerHTML = signedUsd(p.realized_pnl);
    $("holdings").innerHTML = p.holdings.length ? p.holdings.map((h) => `<tr>
      <td>${coinCell({ id: h.coin_id, symbol: h.symbol, name: h.name })}</td><td class="text-end">${qty(h.quantity)}</td>
      <td class="text-end">${usd(h.avg_buy_price)}</td><td class="text-end">${usd(h.current_price)}${h.price_available ? "" : " *"}</td>
      <td class="text-end">${usd(h.value)}</td><td class="text-end">${signedUsd(h.pnl)}<div class="small">${pct(h.pnl_pct)}</div></td>
      <td class="text-end"><a class="btn btn-ghost btn-sm" href="/trade?coin=${encodeURIComponent(h.coin_id)}&side=sell">Sell</a></td></tr>`).join("")
      : '<tr><td colspan="7" class="empty-state">No holdings yet. <a href="/trade">Place your first simulated trade</a>.</td></tr>';
    const slices = p.allocation.filter((a) => Number(a.value) > 0);
    if (pie) pie.destroy();
    pie = new Chart($("alloc-chart"), {
      type: "pie",
      data: { labels: slices.map((a) => a.label), datasets: [{ data: slices.map((a) => Number(a.value)), backgroundColor: COLORS, borderColor: "#11172b", borderWidth: 2 }] },
      options: { responsive: true, maintainAspectRatio: false,
        plugins: { legend: { position: "bottom", labels: { color: "#e6e8f0" } }, tooltip: { callbacks: { label: (c) => `${c.label}: ${usd(c.parsed)}` } } } },
    });
  } catch (e) { showAlert(e.message); $("holdings").innerHTML = ""; }
}
load();
