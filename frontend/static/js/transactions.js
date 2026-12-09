function row(t) {
  const ok = t.status === "success";
  const status = ok ? '<span class="badge text-bg-success">Successful</span>' : `<span class="badge text-bg-danger">Failed</span><div class="small text-secondary">${esc(t.failure_reason || "")}</div>`;
  return `<tr><td class="text-nowrap">${new Date(t.created_at).toLocaleString()}</td><td>${coinCell({ id: t.coin_id, symbol: t.symbol, name: t.name })}</td>
    <td><span class="${t.type === "buy" ? "text-up" : "text-down"} text-uppercase fw-semibold">${t.type}</span></td>
    <td class="text-end">${ok || Number(t.quantity) > 0 ? qty(t.quantity) : "—"}</td><td class="text-end">${usd(t.price)}</td>
    <td class="text-end">${ok ? usd(t.total) : '<span class="text-secondary">—</span>'}</td>
    <td class="text-end">${t.realized_pnl === null ? "—" : signedUsd(t.realized_pnl)}</td>
    <td>${status} ${t.simulated ? '<span class="badge text-bg-secondary">Simulated</span>' : ""}</td></tr>`;
}

async function loadSummary() {
  try {
    const s = await api("GET", "/api/transactions/summary");
    $("m-ok").textContent = s.successful; $("m-fail").textContent = s.failed; $("m-sim").textContent = s.simulated;
    $("m-rate").textContent = s.simulated ? `${Number(s.success_rate).toFixed(0)}% success rate` : "";
    $("m-split").textContent = `${s.buys} buys · ${s.sells} sells filled`;
    $("m-vol").textContent = usd(s.volume);
  } catch (e) { showAlert(e.message); }
}

async function loadRows() {
  const q = new URLSearchParams();
  [["coin_id", "f-coin"], ["type", "f-type"], ["status", "f-status"]].forEach(([k, id]) => { if ($(id).value) q.set(k, $(id).value); });
  try {
    const { transactions } = await api("GET", "/api/transactions?" + q);
    $("rows").innerHTML = transactions.length ? transactions.map(row).join("")
      : '<tr><td colspan="8" class="empty-state">No transactions match. <a href="/trade">Place a simulated trade</a>.</td></tr>';
  } catch (e) { $("rows").innerHTML = `<tr><td colspan="8" class="empty-state text-down">${esc(e.message)}</td></tr>`; }
}

(async () => {
  try {
    (await api("GET", "/api/market/coins")).coins.forEach((c) => $("f-coin").insertAdjacentHTML("beforeend", `<option value="${esc(c.id)}">${esc(c.name)}</option>`));
  } catch { /* filter stays "All coins" */ }
  ["f-coin", "f-type", "f-status"].forEach((id) => $(id).addEventListener("change", loadRows));
  loadSummary(); loadRows();
})();
