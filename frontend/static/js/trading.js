let coins = [], portfolio = null;
const side = () => document.querySelector("input[name=side]:checked").value;
const selected = () => coins.find((c) => c.id === $("coin").value);
const holding = () => portfolio && portfolio.holdings.find((h) => h.coin_id === $("coin").value);

function refreshView() {
  const c = selected(), h = holding();
  $("t-price").textContent = c ? usd(c.price) : "—";
  const q = parseFloat($("quantity").value);
  $("t-total").textContent = c && c.price && q > 0 ? "≈ " + usd(q * c.price) : "—";
  if (portfolio) {
    $("b-cash").textContent = usd(portfolio.cash_balance);
    $("b-owned").textContent = h ? `${qty(h.quantity)} ${h.symbol}` : "0";
    $("b-avg").textContent = h ? usd(h.avg_buy_price) : "—";
  }
  const b = $("submit"), s = side();
  b.textContent = (s === "buy" ? "Buy" : "Sell") + (c ? " " + c.symbol : "") + " (simulated)";
  b.className = "btn w-100 py-2 " + (s === "buy" ? "btn-up" : "btn-down");
  $("max-btn").style.display = s === "sell" ? "" : "none";
}

async function loadPortfolio() { portfolio = await api("GET", "/api/portfolio"); refreshView(); }

async function init() {
  try {
    coins = (await api("GET", "/api/market/coins")).coins;
    $("coin").innerHTML = coins.map((c) => `<option value="${esc(c.id)}">${esc(c.name)} (${esc(c.symbol)})</option>`).join("");
    const params = new URLSearchParams(location.search);
    if (coins.some((c) => c.id === params.get("coin"))) $("coin").value = params.get("coin");
    if (params.get("side") === "sell") $("side-sell").checked = true;
    await loadPortfolio();
  } catch (e) { showAlert(e.message); }
}

document.querySelectorAll("input[name=side]").forEach((r) => r.addEventListener("change", refreshView));
["coin", "quantity"].forEach((id) => $(id).addEventListener("input", refreshView));
$("max-btn").addEventListener("click", () => { const h = holding(); $("quantity").value = h ? h.quantity.replace(/\.?0+$/, "") : ""; refreshView(); });

$("submit").addEventListener("click", async () => {
  const b = $("submit"); b.disabled = true;
  try {
    // quantity is sent as a string so the server parses it as an exact Decimal
    const r = await api("POST", "/api/trade/" + side(), { coin_id: $("coin").value, quantity: $("quantity").value.trim() });
    showAlert(`${r.message} · total ${usd(r.transaction.total)}${r.price_source !== "live" ? " · price from " + r.price_source + " data" : ""}`, "success");
    $("quantity").value = "";
  } catch (e) { showAlert(e.message); }
  finally { b.disabled = false; try { await loadPortfolio(); } catch { /* ignore */ } }
});
init();
