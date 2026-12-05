"""Vytvoří statickou přehledovou stránku site/index.html (+ site/nabidky.json)."""
from __future__ import annotations

import json
from pathlib import Path

from .kategorie import KATEGORIE

TEMPLATE = r"""<!DOCTYPE html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hlídač slev – domácí posilovna</title>
<style>
:root{color-scheme:light dark;--bg:light-dark(#f6f7f9,#12151b);--card:light-dark(#fff,#1b2029);--ink:light-dark(#1d2433,#e8ebf1);--muted:light-dark(#5f6878,#98a1b3);--line:light-dark(#e3e6ec,#2b3240);--accent:light-dark(#0b7a4b,#34c38a);--warn:light-dark(#a14a07,#f0a43a);--sale:light-dark(#c81e3a,#ff5a72);--star:light-dark(#8a5a00,#f5c451)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;font:15px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--ink);overflow-x:clip}
header{padding:20px 20px 4px;max-width:1240px;margin:auto}h1{margin:0 0 4px;font-size:24px}.sub{color:var(--muted);font-size:13px}
.tabs{max-width:1240px;margin:10px auto 0;padding:0 20px;display:flex;gap:4px;flex-wrap:wrap}
.tabs button{font:inherit;font-weight:600;border:1px solid var(--line);border-bottom:none;background:transparent;color:var(--muted);padding:10px 16px;border-radius:10px 10px 0 0;cursor:pointer;min-height:44px}
.tabs button[aria-selected=true]{background:var(--card);color:var(--ink)}
.bar{position:sticky;top:0;background:var(--bg);z-index:2;padding:10px 20px;max-width:1240px;margin:auto;display:flex;flex-wrap:wrap;gap:8px;align-items:center;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
input,select{font:inherit;font-size:16px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);min-height:40px}
input[type=search]{flex:1;min-width:180px}label{font-size:14px;display:flex;gap:6px;align-items:center;color:var(--muted)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.count{font-size:13px;color:var(--muted);margin-left:auto}
main{max-width:1240px;margin:auto;padding:16px 20px 40px;display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:6px}
.card img{width:100%;height:150px;object-fit:contain;background:#fff;border-radius:8px}
.shop{font-size:12px;color:var(--muted);display:flex;justify-content:space-between;gap:6px}
.name{font-weight:600;color:inherit;text-decoration:none}.name:hover{text-decoration:underline}
.price{display:flex;gap:8px;align-items:baseline;flex-wrap:wrap;white-space:nowrap}.now{font-size:20px;font-weight:700}.old{color:var(--muted);text-decoration:line-through}
.tags{display:flex;flex-wrap:wrap;gap:4px}.tag{font-size:12px;padding:2px 7px;border-radius:99px;background:color-mix(in srgb,var(--accent) 14%,transparent);color:var(--accent)}
.tag.sale{background:color-mix(in srgb,var(--sale) 14%,transparent);color:var(--sale)}.tag.warn{background:color-mix(in srgb,var(--warn) 16%,transparent);color:var(--warn)}.tag.star{background:color-mix(in srgb,var(--star) 18%,transparent);color:var(--star)}
.avail{font-size:12px;color:var(--muted)}.desc{font-size:13px;color:var(--muted)}
button.spark{all:unset;cursor:pointer;display:block;border-radius:6px}button.spark:focus-visible{outline:2px solid var(--accent)}
svg.spark{width:100%;height:34px;display:block}svg.spark path{fill:none;stroke:var(--accent);stroke-width:1.5}svg.spark text{fill:var(--muted)}
.empty{grid-column:1/-1;text-align:center;color:var(--muted);padding:40px}
.status{font-size:12px;color:var(--muted);margin-top:6px}.status b{color:var(--ink)}
.help{grid-column:1/-1;background:var(--card);border:1px dashed var(--line);border-radius:12px;padding:12px 14px;font-size:14px;color:var(--muted)}
.help code{background:color-mix(in srgb,var(--ink) 8%,transparent);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}
dialog{border:none;border-radius:14px;padding:0;width:min(720px,94vw);background:var(--card);color:var(--ink)}
dialog::backdrop{background:rgb(0 0 0 / .45)}
.dlg{padding:18px;position:relative}.dlg h2{font-size:18px;margin:0 40px 4px 0}.dlg .x{position:absolute;top:6px;right:6px;font:inherit;font-size:22px;background:none;border:none;color:var(--muted);cursor:pointer;width:44px;height:44px}
.fig{position:relative;height:260px;margin-top:10px}.fig svg{position:absolute;inset:0;width:100%;height:100%}
.fig text{fill:var(--muted);font-size:11px}.fig .ln{fill:none;stroke:var(--accent);stroke-width:2}.fig .ar{fill:color-mix(in srgb,var(--accent) 12%,transparent)}.fig .gr{stroke:var(--line)}.fig .tg{stroke:var(--star);stroke-dasharray:4 4}
.facts{display:flex;flex-wrap:wrap;gap:16px;margin-top:10px;font-size:14px}.facts b{display:block;font-size:18px;white-space:nowrap}
@media (max-width:600px){.bar{position:static}main{grid-template-columns:minmax(0,1fr)}}
</style>
</head>
<body>
<header>
  <h1>Hlídač slev – domácí posilovna</h1>
  <div class="sub">Aktualizováno <span id="upd"></span>. Ceny se kontrolují automaticky a ukládají do historie, takže je vidět i falešná sleva. Klikni na křivku u produktu pro graf vývoje ceny.</div>
  <div class="status" id="status"></div>
  __NOTE__
</header>
<nav class="tabs" role="tablist">
  <button role="tab" data-tab="eshop" aria-selected="true">Slevy v e-shopech</button>
  <button role="tab" data-tab="prani" aria-selected="false">Seznam přání <span id="nPrani"></span></button>
  <button role="tab" data-tab="bazar" aria-selected="false">Bazar <span id="nBazar"></span></button>
</nav>
<div class="bar" id="bar">
  <input type="search" id="q" placeholder="Hledat (např. kotouč, lavice, rack)">
  <select id="kat" data-only="eshop"><option value="">Všechny kategorie</option></select>
  <select id="shop" data-only="eshop"><option value="">Všechny obchody</option></select>
  <select id="sort">
    <option value="skore">Nejvýhodnější</option>
    <option value="sleva">Největší sleva</option>
    <option value="cena">Nejlevnější</option>
    <option value="nove">Nejnovější</option>
  </select>
  <input type="number" id="max" placeholder="Cena do (Kč)" min="0" step="500" style="width:150px">
  <select id="jakost" data-only="eshop">
    <option value="">Nové i 2. jakost</option>
    <option value="bez">Jen nové zboží</option>
    <option value="jen">Jen 2. jakost / vrácené</option>
  </select>
  <label data-only="eshop"><input type="checkbox" id="only" checked> jen výhodné</label>
  <label data-only="eshop"><input type="checkbox" id="stock"> jen skladem</label>
  <span class="count" id="count"></span>
</div>
<main id="list"></main>
<dialog id="dlg"><div class="dlg"><button class="x" id="dlgX" aria-label="Zavřít">×</button><h2 id="dTitle"></h2><div class="shop" id="dShop"></div><div class="facts" id="dFacts"></div><div class="fig"><svg id="dChart" role="img" aria-label="Vývoj ceny"></svg></div><p class="desc" id="dNote"></p></div></dialog>
<script>
{
const DATA = __DATA__;
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt = n => n == null ? "–" : Math.round(n).toLocaleString("cs-CZ") + " Kč";
const dt = s => s ? new Date(s + "T12:00:00").toLocaleDateString("cs-CZ") : "";
let tab = "eshop";
try { tab = location.hash.slice(1) || sessionStorage.getItem("tab") || "eshop" } catch (e) {}
if (!["eshop", "prani", "bazar"].includes(tab)) tab = "eshop";
$("#upd").textContent = new Date(DATA.aktualizovano).toLocaleString("cs-CZ");
const shops = [...new Set(DATA.nabidky.map(d => d.obchod))].sort();
shops.forEach(s => $("#shop").insertAdjacentHTML("beforeend", `<option>${esc(s)}</option>`));
DATA.kategorie.forEach(k => { const n = DATA.nabidky.filter(d => d.kategorie === k && d.vyhodna).length; if (n) $("#kat").insertAdjacentHTML("beforeend", `<option value="${esc(k)}">${esc(k)} (${n})</option>`) });
const st = Object.values(DATA.stav || {});
if (st.length) $("#status").innerHTML = "Poslední běh: " + st.map(s => `<b>${esc(s.nazev)}</b> ${s.produktu}${s.chyb ? ` (${s.chyb} chyb)` : ""}`).join(" · ");
$("#nPrani").textContent = DATA.prani.length ? `(${DATA.prani.filter(p => p.duvody.length).length}/${DATA.prani.length})` : "";
$("#nBazar").textContent = DATA.bazar.length ? `(${DATA.bazar.length})` : "";
const BY = {};
function spark(id, h) {
  if (!h || h.length < 2) return `<button class="spark" data-id="${id}" aria-label="Vývoj ceny"><svg class="spark" viewBox="0 0 200 32"><text x="0" y="20" font-size="11">graf ceny: historie se teprve sbírá</text></svg></button>`;
  const ps = h.map(x => x[1]), mn = Math.min(...ps), mx = Math.max(...ps), r = (mx - mn) || 1;
  const pts = ps.map((p, i) => `${(i / (ps.length - 1) * 100).toFixed(1)},${(30 - (p - mn) / r * 26).toFixed(1)}`);
  return `<button class="spark" data-id="${id}" aria-label="Graf vývoje ceny"><svg class="spark" viewBox="0 0 100 32" preserveAspectRatio="none"><path d="M${pts.join(" L")}"/></svg></button>`;
}
const img = d => d.obrazek ? `<img loading="lazy" src="${esc(d.obrazek)}" alt="" onerror="this.remove()">` : "";
const oldp = d => d.puvodni_cena && d.puvodni_cena > d.cena ? `<span class="old">${fmt(d.puvodni_cena)}</span>` : "";
function cardEshop(d, i) {
  BY["e" + i] = d;
  return `<article class="card">${img(d)}
    <div class="shop"><span>${esc(d.obchod)}</span><span>${esc(d.kategorie)}</span></div>
    <a class="name" href="${esc(d.url)}" target="_blank" rel="noopener">${esc(d.nazev)}</a>
    <div class="price"><span class="now">${fmt(d.cena)}</span>${oldp(d)}</div>
    <div class="tags">${d.sleva_obchodu ? `<span class="tag sale">−${d.sleva_obchodu} %</span>` : ""}${d.duvody.map(r => `<span class="tag">${esc(r)}</span>`).join("")}${d.druha_jakost ? `<span class="tag warn">2. jakost / vrácené</span>` : ""}${d.podezrela_sleva ? `<span class="tag warn">dřív bylo levněji</span>` : ""}${d.nove ? `<span class="tag">nové</span>` : ""}</div>
    ${spark("e" + i, d.historie)}<div class="avail">${esc(d.dostupnost)}</div></article>`;
}
function cardPrani(d, i) {
  BY["p" + i] = d;
  return `<article class="card">${img(d)}
    <div class="shop"><span>${esc(d.obchod)}</span>${d.cilova_cena ? `<span>cíl ${fmt(d.cilova_cena)}</span>` : ""}</div>
    <a class="name" href="${esc(d.url)}" target="_blank" rel="noopener">${esc(d.nazev)}</a>
    <div class="price"><span class="now">${fmt(d.cena)}</span>${oldp(d)}</div>
    <div class="tags">${d.duvody.length ? d.duvody.map(r => `<span class="tag star">${esc(r)}</span>`).join("") : `<span class="tag">zatím bez slevy</span>`}${d.nejnizsi && d.cena > d.nejnizsi ? `<span class="tag">nejníž ${fmt(d.nejnizsi)}</span>` : ""}</div>
    ${d.poznamka ? `<div class="desc">${esc(d.poznamka)}</div>` : ""}${d.chyba ? `<div class="avail" style="color:var(--warn)">${esc(d.chyba)}</div>` : ""}
    ${spark("p" + i, d.historie)}</article>`;
}
function cardBazar(d) {
  return `<article class="card">${img(d)}
    <div class="shop"><span>Bazoš · ${esc(d.lokalita)}</span><span>${dt(d.vlozeno)}</span></div>
    <a class="name" href="${esc(d.url)}" target="_blank" rel="noopener">${esc(d.nazev)}</a>
    <div class="price"><span class="now">${d.cena == null ? "Dohodou" : fmt(d.cena)}</span>${d.puvodni_cena ? `<span class="old">${fmt(d.puvodni_cena)}</span>` : ""}</div>
    <div class="tags">${d.nove ? `<span class="tag">nový inzerát</span>` : ""}${d.zlevneno ? `<span class="tag sale">zlevněno</span>` : ""}${d.hledane ? `<span class="tag star">hledáš</span>` : ""}</div>
    <div class="desc">${esc(d.popis)}</div></article>`;
}
const HELP_PRANI = `<div class="help">Produkt do seznamu přání přidáš tak, že jeho adresu vložíš do souboru <code>seznam_prani.yaml</code> v repozitáři (na GitHubu ikonou tužky). Cílová cena je nepovinná:<br><code>- url: https://www.obchod.cz/produkt</code><br><code>&nbsp;&nbsp;cilova_cena: 4000</code><br>Hlídač ohlásí, když bude produkt ve slevě, zlevní, nebo klesne pod cílovou cenu.</div>`;
const HELP_BAZAR = `<div class="help">Inzeráty z rubriky Fitness na Bazoši, jen vybavení do posilovny, odděleně od e-shopů. Sbazar automatické procházení zakazuje, proto tu není. Slova, na která chceš upozornit, nastavíš v <code>config.yaml</code> v části <code>bazar → upozornit_na</code>.</div>`;
function render() {
  document.querySelectorAll(".tabs button").forEach(b => b.setAttribute("aria-selected", b.dataset.tab === tab));
  document.querySelectorAll("[data-only]").forEach(e => e.style.display = e.dataset.only === tab ? "" : "none");
  const max = +$("#max").value || Infinity, q = $("#q").value.trim().toLowerCase(), sort = $("#sort").value;
  const textOk = d => !q || (d.nazev || "").toLowerCase().includes(q);
  const cheap = (a, b) => (a.cena ?? 1e12) - (b.cena ?? 1e12);
  let xs, html;
  if (tab === "eshop") {
    const shop = $("#shop").value, kat = $("#kat").value, only = $("#only").checked, stock = $("#stock").checked, jak = $("#jakost").value;
    xs = DATA.nabidky.filter(d => (!only || d.vyhodna) && (!shop || d.obchod === shop) && (!kat || d.kategorie === kat) && textOk(d) && (!stock || /skladem/i.test(d.dostupnost || "")) && d.cena <= max && (!jak || (jak === "jen") === !!d.druha_jakost));
    xs.sort({skore: (a, b) => b.skore - a.skore, sleva: (a, b) => b.sleva_obchodu - a.sleva_obchodu, cena: cheap, nove: (a, b) => b.poprve_videno.localeCompare(a.poprve_videno)}[sort]);
    html = xs.map(cardEshop).join("");
  } else if (tab === "prani") {
    xs = DATA.prani.filter(d => textOk(d) && (d.cena ?? 0) <= max);
    if (sort === "cena") xs.sort(cheap);
    html = HELP_PRANI + xs.map(cardPrani).join("");
  } else {
    xs = DATA.bazar.filter(d => textOk(d) && (d.cena ?? 0) <= max);
    if (sort === "cena") xs.sort(cheap);
    if (sort === "sleva") xs.sort((a, b) => b.zlevneno - a.zlevneno);
    html = HELP_BAZAR + xs.map(cardBazar).join("");
  }
  $("#count").textContent = `${xs.length} položek`;
  $("#list").innerHTML = xs.length ? html : html + `<div class="empty">${tab === "prani" ? "Seznam přání je zatím prázdný." : "Nic neodpovídá filtru."}</div>`;
}
function chart(d) {
  const s = $("#dChart"), W = s.clientWidth || 600, H = s.clientHeight || 260, L = 64, R = 12, T = 12, B = 28;
  const h = d.historie || [];
  if (h.length < 2) { s.innerHTML = `<text x="${W / 2}" y="${H / 2}" text-anchor="middle">Zatím jen jedna cena, graf se vykreslí po dalších bězích.</text>`; return }
  const t0 = new Date(h[0][0]).getTime(), t1 = new Date(h[h.length - 1][0]).getTime();
  const ps = h.map(x => x[1]).concat(d.cilova_cena ? [d.cilova_cena] : []);
  let mn = Math.min(...ps), mx = Math.max(...ps); const pad = (mx - mn) * .1 || mx * .05; mn -= pad; mx += pad;
  const X = t => L + (W - L - R) * ((new Date(t).getTime() - t0) / ((t1 - t0) || 1)), Y = p => T + (H - T - B) * (1 - (p - mn) / (mx - mn));
  let o = "";
  for (let i = 0; i <= 3; i++) { const p = mn + (mx - mn) * i / 3; o += `<line class="gr" x1="${L}" x2="${W - R}" y1="${Y(p)}" y2="${Y(p)}"/><text x="${L - 6}" y="${Y(p) + 4}" text-anchor="end">${Math.round(p).toLocaleString("cs-CZ")}</text>` }
  const pts = []; h.forEach((x, i) => { if (i) pts.push(`${X(x[0])},${Y(h[i - 1][1])}`); pts.push(`${X(x[0])},${Y(x[1])}`) });
  o += `<path class="ar" d="M${X(h[0][0])},${H - B} L${pts.join(" L")} L${X(h[h.length - 1][0])},${H - B}Z"/><path class="ln" d="M${pts.join(" L")}"/>`;
  if (d.cilova_cena) o += `<line class="tg" x1="${L}" x2="${W - R}" y1="${Y(d.cilova_cena)}" y2="${Y(d.cilova_cena)}"/><text x="${W - R}" y="${Y(d.cilova_cena) - 4}" text-anchor="end">cílová cena</text>`;
  o += `<text x="${L}" y="${H - 8}">${dt(h[0][0])}</text><text x="${W - R}" y="${H - 8}" text-anchor="end">${dt(h[h.length - 1][0])}</text>`;
  s.innerHTML = o;
}
function openDlg(d) {
  const ps = (d.historie || []).map(x => x[1]);
  $("#dTitle").textContent = d.nazev; $("#dShop").textContent = d.obchod || "";
  $("#dFacts").innerHTML = `<div>Teď<b>${fmt(d.cena)}</b></div><div>Nejníž<b>${fmt(ps.length ? Math.min(...ps) : d.cena)}</b></div><div>Nejvýš<b>${fmt(ps.length ? Math.max(...ps) : d.cena)}</b></div>${d.puvodni_cena ? `<div>Přeškrtnutá cena<b>${fmt(d.puvodni_cena)}</b></div>` : ""}`;
  $("#dNote").textContent = `Sledováno od ${dt((d.historie || [])[0]?.[0]) || "dneška"}, ${ps.length} záznamů ceny.`;
  $("#dlg").showModal(); requestAnimationFrame(() => chart(d));
}
$("#list").addEventListener("click", e => { const b = e.target.closest("button.spark"); if (b && BY[b.dataset.id]) openDlg(BY[b.dataset.id]) });
$("#dlgX").addEventListener("click", () => $("#dlg").close());
$("#dlg").addEventListener("click", e => { if (e.target === $("#dlg")) $("#dlg").close() });
document.querySelectorAll(".tabs button").forEach(b => b.addEventListener("click", () => { tab = b.dataset.tab; try { sessionStorage.setItem("tab", tab) } catch (e) {} render() }));
["#q", "#shop", "#kat", "#sort", "#only", "#stock", "#max", "#jakost"].forEach(s => $(s).addEventListener("input", render));
render();
}
</script>
</body>
</html>
"""


def build_site(out_dir: Path, deals: list[dict], status: dict, updated: str,
               prani: list[dict] | None = None, bazar: list[dict] | None = None, note: str = "") -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = {"aktualizovano": updated, "stav": status, "nabidky": deals, "prani": prani or [],
               "bazar": bazar or [], "kategorie": [k for k, _ in KATEGORIE] + ["Ostatní"]}
    data = json.dumps(payload, ensure_ascii=False)
    (out_dir / "nabidky.json").write_text(data, encoding="utf-8")
    html = TEMPLATE.replace("__DATA__", data.replace("</", "<\\/")).replace("__NOTE__", note)
    (out_dir / "index.html").write_text(html, encoding="utf-8")
