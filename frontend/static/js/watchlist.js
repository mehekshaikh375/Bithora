async function load() {
  try {
    const { coins } = await api("GET", "/api/watchlist");
    if (!coins.length) { $("rows").innerHTML = '<tr><td colspan="5" class="empty-state">Your watchlist is empty. Star coins on the <a href="/">market page</a> to follow them.</td></tr>'; return; }
    $("rows").innerHTML = coins.map((c) => `<tr><td>${coinCell(c)}</td><td class="text-end">${usd(c.price)}</td>
      <td class="text-end">${pct(c.change_24h)}</td><td class="text-end">${compact(c.market_cap)}</td>
      <td class="text-end"><a class="btn btn-ghost btn-sm" href="/trade?coin=${encodeURIComponent(c.id)}">Trade</a>
      <button class="btn btn-ghost btn-sm remove" data-id="${esc(c.id)}">Remove</button></td></tr>`).join("");
  } catch (e) { $("rows").innerHTML = `<tr><td colspan="5" class="empty-state text-down">${esc(e.message)}</td></tr>`; }
}
$("rows").addEventListener("click", async (e) => {
  const btn = e.target.closest(".remove");
  if (!btn) return;
  try { await api("DELETE", "/api/watchlist/" + encodeURIComponent(btn.dataset.id)); load(); } catch (err) { showAlert(err.message); }
});
load();
