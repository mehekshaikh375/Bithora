/* Shared helpers: fetch wrapper, formatting, alerts. Loaded on every page. */
class ApiError extends Error {
  constructor(message, status, data) { super(message); this.status = status; this.data = data; }
}

async function api(method, url, body) {
  const opts = { method, headers: { Accept: "application/json" }, credentials: "same-origin" };
  if (body !== undefined) { opts.headers["Content-Type"] = "application/json"; opts.body = JSON.stringify(body); }
  let res;
  try { res = await fetch(url, opts); }
  catch { throw new ApiError("Cannot reach the server. Check that it is running and try again.", 0); }
  let data = null;
  try { data = await res.json(); } catch { /* non-JSON body */ }
  if (!res.ok) {
    if (res.status === 401 && !url.startsWith("/api/auth/")) {
      location.href = "/login?next=" + encodeURIComponent(location.pathname);
    }
    const detail = data && data.details ? " " + Object.values(data.details).join(" · ") : "";
    throw new ApiError(((data && data.message) || res.statusText) + detail, res.status, data);
  }
  return data;
}

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const num = (v) => (v === null || v === undefined || v === "" ? null : Number(v));

function usd(v) {
  const n = num(v);
  if (n === null || Number.isNaN(n)) return "—";
  const max = Math.abs(n) >= 1 ? 2 : Math.abs(n) >= 0.01 ? 4 : 8;
  return n.toLocaleString("en-US", { style: "currency", currency: "USD", minimumFractionDigits: 2, maximumFractionDigits: max });
}
function compact(v) {
  const n = num(v);
  return n === null ? "—" : "$" + new Intl.NumberFormat("en-US", { notation: "compact", maximumFractionDigits: 2 }).format(n);
}
function pct(v) {
  const n = num(v);
  if (n === null || Number.isNaN(n)) return '<span class="text-secondary">—</span>';
  return `<span class="${n >= 0 ? "text-up" : "text-down"}">${n >= 0 ? "▲" : "▼"} ${Math.abs(n).toFixed(2)}%</span>`;
}
function qty(v) { const n = num(v); return n === null ? "—" : n.toLocaleString("en-US", { maximumFractionDigits: 8 }); }
function signedUsd(v) {
  const n = num(v);
  if (n === null) return "—";
  return `<span class="${n >= 0 ? "text-up" : "text-down"}">${n >= 0 ? "+" : "−"}${usd(Math.abs(n))}</span>`;
}
function badge(source) {
  const map = { live: ["success", "Live data · CoinGecko"], stale: ["warning", "Cached data · CoinGecko unreachable"],
                sample: ["warning", "Sample data · CoinGecko unavailable"] };
  const [cls, text] = map[source] || ["secondary", source];
  return `<span class="badge text-bg-${cls}">${text}</span>`;
}
function showAlert(message, type = "danger") {
  $("alerts").innerHTML = `<div class="alert alert-${type} alert-dismissible" role="alert">${esc(message)}<button class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button></div>`;
  window.scrollTo({ top: 0, behavior: "smooth" });
}
function coinCell(c) {
  return `<a class="d-flex align-items-center text-decoration-none" href="/coin/${encodeURIComponent(c.id)}"><span class="coin-badge">${esc(c.symbol.slice(0, 4))}</span><span>${esc(c.name)} <span class="text-secondary">${esc(c.symbol)}</span></span></a>`;
}
async function logout() { try { await api("POST", "/api/auth/logout"); } finally { location.href = "/login"; } }
