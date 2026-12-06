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
<title>Garáž Gym – hlídač slev</title>
<style>
:root{--blue:#1a54a6;--blue2:#123f80;--lime:#c8f031;--paper:#f3f1ec;--ink:#121212;--muted:#5d5a52;--line:#d9d5cb;--wl:rgb(255 255 255 / .75);
  --sans:"Archivo","Helvetica Neue",Arial,sans-serif;--mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;color-scheme:light}
*{box-sizing:border-box;min-width:0}
body{margin:0;font:15px/1.45 var(--sans);color:#fff;overflow-x:clip;background-color:var(--blue);
  background-image:linear-gradient(rgb(255 255 255 / .13) 1px,transparent 1px),linear-gradient(90deg,rgb(255 255 255 / .13) 1px,transparent 1px),
  linear-gradient(rgb(255 255 255 / .05) 1px,transparent 1px),linear-gradient(90deg,rgb(255 255 255 / .05) 1px,transparent 1px);
  background-size:80px 80px,80px 80px,20px 20px,20px 20px}
.wrap{max-width:1240px;margin:auto;padding:0 24px}
header{position:relative;padding:32px 0 20px}
.brand{display:flex;align-items:center;gap:16px;font:500 14px var(--mono);letter-spacing:.18em;text-transform:uppercase;color:var(--wl)}
.brand svg{width:88px;height:36px;flex:none}
h1{margin:22px 0 14px;font:800 clamp(44px,8vw,96px)/.92 var(--sans);letter-spacing:-.02em;text-transform:uppercase}
.chip{display:inline-block;background:var(--lime);color:var(--ink);font:700 clamp(15px,2vw,20px) var(--mono);letter-spacing:.04em;padding:10px 16px;text-transform:uppercase}
.sub{font:13px/1.6 var(--mono);color:var(--wl);margin-top:18px;max-width:640px}
.status{font:12px/1.7 var(--mono);color:var(--wl);margin-top:8px;max-width:760px}.status b{color:#fff;font-weight:600}.status .err{color:var(--lime)}
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
.tabs button{font:600 13px var(--mono);letter-spacing:.12em;text-transform:uppercase;border:2px solid #fff;background:transparent;color:#fff;padding:10px 16px;cursor:pointer;min-height:44px}
.tabs button:hover{background:rgb(255 255 255 / .1)}
.tabs button[aria-selected=true]{background:var(--lime);border-color:var(--lime);color:var(--ink)}
.bar{position:sticky;top:0;z-index:2;background:var(--blue2);border-top:2px solid #fff;border-bottom:2px solid #fff;margin-top:18px}
.bar .wrap{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding-top:12px;padding-bottom:12px}
input,select,button.btn{font:15px var(--mono);padding:8px 10px;border:2px solid var(--ink);border-radius:0;background:var(--paper);color:var(--ink);min-height:42px}
input[type=search],input[type=url]{flex:1;min-width:200px}
input[type=checkbox]{min-height:auto;width:18px;height:18px;accent-color:var(--lime)}
label{font:13px var(--mono);display:flex;gap:6px;align-items:center;color:#fff;text-transform:uppercase;letter-spacing:.06em}
button.btn{background:var(--lime);font-weight:700;text-transform:uppercase;letter-spacing:.08em;cursor:pointer}
button.btn:hover{filter:brightness(1.05)}
:focus-visible{outline:3px solid var(--lime);outline-offset:2px}
.count{font:12px var(--mono);color:var(--wl);margin-left:auto;text-transform:uppercase;letter-spacing:.1em}
main{padding-top:22px;padding-bottom:48px;display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:20px}
.card{background:var(--paper);color:var(--ink);border:2px solid var(--ink);display:flex;flex-direction:column;gap:8px;padding:0 0 14px;position:relative}
.card>*:not(.pic){margin:0 14px}
.pic{position:relative;background:#fff;border-bottom:2px solid var(--ink);height:270px;display:grid;place-items:center;overflow:hidden}
.pic img{max-width:100%;max-height:100%;object-fit:contain;cursor:zoom-in;padding:8px}
.pic .nav{position:absolute;top:50%;transform:translateY(-50%);width:40px;height:52px;border:2px solid var(--ink);background:var(--paper);color:var(--ink);font:700 22px var(--mono);cursor:pointer;opacity:.85}
.pic .nav:hover{opacity:1;background:var(--lime)}.pic .prev{left:8px}.pic .next{right:8px}
.pic .cnt{position:absolute;left:10px;bottom:8px;font:700 11px var(--mono);background:var(--ink);color:#fff;padding:3px 7px;letter-spacing:.08em}
#gal{width:min(1100px,96vw);background:#fff}
.gbig{position:relative;height:min(72vh,720px);display:grid;place-items:center;background:#fff}
.gbig img{max-width:100%;max-height:100%;object-fit:contain}
.gbig .nav{position:absolute;top:50%;transform:translateY(-50%);width:52px;height:72px;border:2px solid var(--ink);background:var(--paper);font:700 28px var(--mono);cursor:pointer}
.gbig .nav:hover{background:var(--lime)}.gbig .prev{left:0}.gbig .next{right:0}
.thumbs{display:flex;gap:8px;overflow-x:auto;padding:12px 0 2px}
.thumbs button{flex:none;width:72px;height:72px;border:2px solid var(--line);background:#fff;padding:3px;cursor:pointer}
.thumbs button[aria-current=true]{border-color:var(--blue);box-shadow:0 0 0 2px var(--lime)}
.thumbs img{width:100%;height:100%;object-fit:contain}
.pic .ph{width:70px;opacity:.25}
.stamp{position:absolute;right:10px;top:12px;transform:rotate(-6deg);background:var(--lime);color:var(--ink);font:800 20px var(--mono);padding:4px 10px;border:2px solid var(--ink);box-shadow:3px 3px 0 var(--ink)}
.shop{font:11px var(--mono);color:var(--muted);display:flex;justify-content:space-between;gap:6px;text-transform:uppercase;letter-spacing:.08em;margin-top:6px!important}
.name{font:700 16px/1.25 var(--sans);color:inherit;text-decoration:none}.name:hover{text-decoration:underline;text-decoration-thickness:2px}
.price{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;white-space:nowrap}
.now{font:800 28px/1 var(--sans);letter-spacing:-.02em}.old{font:13px var(--mono);color:var(--muted);text-decoration:line-through}
.tags{display:flex;flex-wrap:wrap;gap:5px}
.tag{font:11px var(--mono);text-transform:uppercase;letter-spacing:.04em;padding:3px 7px;border:1.5px solid var(--blue);color:var(--blue)}
.tag.sale,.tag.star{background:var(--lime);border-color:var(--ink);color:var(--ink);font-weight:700}
.tag.warn{border-color:#a33a00;color:#a33a00}.tag.dim{border-color:var(--muted);color:var(--muted)}
.avail{font:11px var(--mono);color:var(--muted)}.desc{font-size:13px;color:var(--muted)}
button.spark{all:unset;cursor:pointer;display:block;margin:0 14px;border-top:1px dashed var(--line);padding-top:6px}
button.spark:focus-visible{outline:3px solid var(--blue)}
svg.spark{width:100%;height:34px;display:block}svg.spark path{fill:none;stroke:var(--blue);stroke-width:2}svg.spark text{fill:var(--muted);font-family:var(--mono)}
.del{position:absolute;top:8px;left:8px;z-index:1;font:700 12px var(--mono);background:var(--paper);border:2px solid var(--ink);color:var(--ink);padding:4px 8px;cursor:pointer;text-transform:uppercase;min-height:32px}
.empty{grid-column:1/-1;text-align:center;font:14px var(--mono);color:var(--wl);padding:48px;border:2px dashed rgb(255 255 255 / .5)}
.help{grid-column:1/-1;background:var(--paper);color:var(--ink);border:2px solid var(--ink);padding:16px 18px;font-size:14px}
.help h2{font:800 22px var(--sans);text-transform:uppercase;margin:0 0 6px}
.help p{margin:6px 0;color:var(--muted)}
.help form{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.help code{font-family:var(--mono);background:#e6e2d8;padding:1px 5px;overflow-wrap:anywhere}
.help .row{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}.help .row button{background:var(--paper);font-weight:400;text-transform:none;letter-spacing:0}
dialog{border:2px solid var(--ink);border-radius:0;padding:0;width:min(760px,94vw);background:var(--paper);color:var(--ink);box-shadow:8px 8px 0 var(--ink)}
dialog::backdrop{background:rgb(10 30 70 / .6)}
.dlg{padding:22px;position:relative}.dlg h2{font:800 22px/1.15 var(--sans);margin:0 44px 6px 0}
.dlg .x{position:absolute;top:8px;right:8px;font:22px var(--mono);background:none;border:none;color:var(--ink);cursor:pointer;width:44px;height:44px}
.dlg .shop{margin:0!important}
.fig{position:relative;height:260px;margin-top:14px}.fig svg{position:absolute;inset:0;width:100%;height:100%}
.fig text{fill:var(--muted);font:11px var(--mono)}.fig .ln{fill:none;stroke:var(--blue);stroke-width:2.5}.fig .ar{fill:rgb(26 84 166 / .12)}.fig .gr{stroke:var(--line)}.fig .tg{stroke:var(--ink);stroke-dasharray:5 4}
.facts{display:flex;flex-wrap:wrap;gap:22px;margin-top:12px;font:11px var(--mono);text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
.facts b{display:block;font:800 24px var(--sans);letter-spacing:-.01em;color:var(--ink);text-transform:none;white-space:nowrap}
footer{font:12px var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--wl);padding:20px 0 36px;border-top:2px solid rgb(255 255 255 / .4)}
@media (max-width:600px){.bar{position:static}main{grid-template-columns:minmax(0,1fr)}.wrap{padding:0 14px}}
</style>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
</head>
<body>
<header class="wrap">
  <div class="brand"><svg viewBox="0 0 120 48" aria-hidden="true" fill="#fff"><rect x="0" y="20" width="8" height="8"/><rect x="12" y="10" width="9" height="28"/><rect x="24" y="2" width="9" height="44"/><rect x="87" y="2" width="9" height="44"/><rect x="99" y="10" width="9" height="28"/><rect x="112" y="20" width="8" height="8"/><path d="M33 22 Q60 12 87 22 v4 Q60 18 33 26z"/><rect x="45" y="30" width="30" height="16"/></svg></div>
  <h1>Garáž Gym</h1>
  <div class="chip">Hlídač slev</div>
  <div class="sub">Aktualizováno <span id="upd"></span>. Ceny se kontrolují 2× denně a ukládají do historie, takže je vidět i falešná sleva. Klikni na křivku u produktu pro graf ceny.</div>
  <div class="status" id="status"></div>
  __NOTE__
  <nav class="tabs" role="tablist">
    <button role="tab" data-tab="eshop" aria-selected="true">Slevy v e-shopech</button>
    <button role="tab" data-tab="prani" aria-selected="false">Seznam přání <span id="nPrani"></span></button>
    <button role="tab" data-tab="bazar" aria-selected="false">Bazar <span id="nBazar"></span></button>
  </nav>
</header>
<div class="bar"><div class="wrap" id="bar">
  <input type="search" id="q" placeholder="Hledat: kotouč, lavice, rack…" aria-label="Hledat">
  <select id="kat" data-only="eshop" aria-label="Kategorie"><option value="">Všechny kategorie</option></select>
  <select id="shop" data-only="eshop" aria-label="Obchod"><option value="">Všechny obchody</option></select>
  <select id="sort" aria-label="Řazení">
    <option value="skore">Nejvýhodnější</option>
    <option value="sleva">Největší sleva</option>
    <option value="cena">Nejlevnější</option>
    <option value="draha">Nejdražší</option>
    <option value="nove">Nejnovější</option>
  </select>
  <input type="number" id="min" placeholder="Cena od Kč" min="0" step="1" style="width:130px" aria-label="Minimální cena">
  <input type="number" id="max" placeholder="Cena do Kč" min="0" step="1" style="width:130px" aria-label="Maximální cena">
  <select id="preset" aria-label="Cenový rozsah">
    <option value="">Jakákoli cena</option>
    <option value="0-1000">do 1 000 Kč</option>
    <option value="0-5000">do 5 000 Kč</option>
    <option value="5000-20000">5 000 – 20 000 Kč</option>
    <option value="20000-">nad 20 000 Kč</option>
  </select>
  <select id="jakost" data-only="eshop" aria-label="Jakost">
    <option value="">Nové i 2. jakost</option>
    <option value="bez">Jen nové zboží</option>
    <option value="jen">Jen 2. jakost / vrácené</option>
  </select>
  <label data-only="eshop"><input type="checkbox" id="only" checked> jen výhodné</label>
  <label data-only="eshop" id="newLbl" hidden><input type="checkbox" id="onlyNew"> jen nové od minula <span id="nNew"></span></label>
  <span class="count" id="count"></span>
</div></div>
<main class="wrap" id="list"></main>
<footer class="wrap">Garáž Gym · hlídač slev · <span id="yr"></span></footer>
<dialog id="gal"><div class="dlg"><button class="x" id="galX" aria-label="Zavřít">×</button><h2 id="gTitle"></h2><div class="shop" id="gShop"></div><div class="gbig"><img id="gImg" alt=""><button class="nav prev" id="gPrev" aria-label="Předchozí fotka">‹</button><button class="nav next" id="gNext" aria-label="Další fotka">›</button></div><div class="thumbs" id="gThumbs"></div></div></dialog>
<dialog id="dlg"><div class="dlg"><button class="x" id="dlgX" aria-label="Zavřít">×</button><h2 id="dTitle"></h2><div class="shop" id="dShop"></div><div class="facts" id="dFacts"></div><div class="fig"><svg id="dChart" role="img" aria-label="Vývoj ceny"></svg></div><p class="desc" id="dNote"></p></div></dialog>
<script>
{
const DATA = __DATA__;
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt = n => n == null ? "–" : Math.round(n).toLocaleString("cs-CZ") + " Kč";
const dt = s => s ? new Date(s + "T12:00:00").toLocaleDateString("cs-CZ") : "";
const KEY = "garazgym.prani";
let tab = "eshop";
try { tab = location.hash.slice(1) || sessionStorage.getItem("tab") || "eshop" } catch (e) {}
if (!["eshop", "prani", "bazar"].includes(tab)) tab = "eshop";
$("#upd").textContent = new Date(DATA.aktualizovano).toLocaleString("cs-CZ");
$("#yr").textContent = new Date(DATA.aktualizovano).getFullYear();
const SKLADEM = DATA.nabidky.filter(d => d.skladem !== false);
const shops = [...new Set(SKLADEM.map(d => d.obchod))].sort();
shops.forEach(s => $("#shop").insertAdjacentHTML("beforeend", `<option>${esc(s)}</option>`));
DATA.kategorie.forEach(k => { const n = SKLADEM.filter(d => d.kategorie === k && d.vyhodna).length; if (n) $("#kat").insertAdjacentHTML("beforeend", `<option value="${esc(k)}">${esc(k)} (${n})</option>`) });
const st = Object.values(DATA.stav || {});
if (st.length) $("#status").innerHTML = "Poslední běh: " + st.map(s => `<b>${esc(s.nazev)}</b> ${s.produktu}${s.chyb ? ` <span class="err">(nedostupné)</span>` : ""}`).join(" · ");
$("#nBazar").textContent = DATA.bazar.length ? `(${DATA.bazar.length})` : "";

// --- Seznam přání: uložený jen v tomto prohlížeči (localStorage), nikam se neodesílá ---
const norm = u => { try { const x = new URL(u.trim()); return (x.hostname.replace(/^www\./, "") + x.pathname.replace(/\/+$/, "")).toLowerCase() } catch (e) { return "" } };
const INDEX = new Map(DATA.nabidky.map(d => [norm(d.url), d]));
const loadW = () => { try { return JSON.parse(localStorage.getItem(KEY) || "[]") } catch (e) { return [] } };
const saveW = w => { try { localStorage.setItem(KEY, JSON.stringify(w)) } catch (e) {} };
function wishItems() {
  return loadW().map(w => {
    const d = INDEX.get(norm(w.url));
    if (!d) return {url: w.url, cil: w.cil, nenalezeno: true};
    const ps = (d.historie || []).map(x => x[1]), low = ps.length ? Math.min(...ps) : d.cena;
    const why = [];
    if (d.sleva_obchodu) why.push(`ve slevě ${d.sleva_obchodu} %`);
    if (ps.length > 1 && d.cena < ps[ps.length - 2]) why.push(`zlevněno z ${fmt(ps[ps.length - 2])}`);
    if (w.cil && d.cena <= w.cil) why.push("pod tvou cílovou cenou");
    return {...d, cil: w.cil, prani_duvody: why, nejnizsi: low};
  });
}
function updWishBadge() {
  const w = wishItems(), hot = w.filter(x => x.prani_duvody && x.prani_duvody.length).length;
  $("#nPrani").textContent = w.length ? `(${hot}/${w.length})` : "";
}
updWishBadge();

const BY = {};
// štítek podle historie cen: nejnižší cena za sledované období, nebo připomínka, že už bylo levněji
function lowTag(d) {
  if (d.min90 == null) return "";
  if (d.cena <= d.min90 && d.min_dni >= 7) return `<span class="tag star">nejnižší cena za ${d.min_dni} dní</span>`;
  if (d.cena > d.min90 * 1.03) return `<span class="tag warn">za ${d.min_dni >= 90 ? "90" : d.min_dni} dní i za ${fmt(d.min90)}</span>`;
  return "";
}
// „nové od minula“: seznam výhodných nabídek z minulé návštěvy si pamatuje jen tento prohlížeč
const SEENKEY = "garazgym.videno";
let NEW = new Set();
try {
  const prev = JSON.parse(localStorage.getItem(SEENKEY) || "null");
  const cur = SKLADEM.filter(d => d.vyhodna).map(d => d.url);
  if (prev && prev.upd !== DATA.aktualizovano) {
    const old = new Set(prev.urls); NEW = new Set(cur.filter(u => !old.has(u)));
    localStorage.setItem(SEENKEY, JSON.stringify({upd: DATA.aktualizovano, urls: cur, nove: [...NEW]}));
  } else if (prev) { NEW = new Set(prev.nove || []) }
  else localStorage.setItem(SEENKEY, JSON.stringify({upd: DATA.aktualizovano, urls: cur, nove: []}));
} catch (e) {}
if (NEW.size) { $("#newLbl").hidden = false; $("#nNew").textContent = `(${NEW.size})` }
function spark(id, h) {
  if (!h || h.length < 2) return `<button class="spark" data-id="${id}" aria-label="Vývoj ceny"><svg class="spark" viewBox="0 0 200 32"><text x="0" y="20" font-size="11">graf ceny: historie se sbírá</text></svg></button>`;
  const ps = h.map(x => x[1]), mn = Math.min(...ps), mx = Math.max(...ps), r = (mx - mn) || 1;
  const pts = ps.map((p, i) => `${(i / (ps.length - 1) * 100).toFixed(1)},${(30 - (p - mn) / r * 26).toFixed(1)}`);
  return `<button class="spark" data-id="${id}" aria-label="Graf vývoje ceny"><svg class="spark" viewBox="0 0 100 32" preserveAspectRatio="none"><path d="M${pts.join(" L")}"/></svg></button>`;
}
const PH = `<svg class="ph" viewBox="0 0 120 48" fill="#121212"><rect x="0" y="20" width="8" height="8"/><rect x="12" y="10" width="9" height="28"/><rect x="24" y="2" width="9" height="44"/><rect x="87" y="2" width="9" height="44"/><rect x="99" y="10" width="9" height="28"/><rect x="112" y="20" width="8" height="8"/><rect x="33" y="21" width="54" height="6"/></svg>`;
let GID = 0; const GAL = {};
function pic(d, stamp) {
  const f = (d.fotky && d.fotky.length ? d.fotky : (d.obrazek ? [d.obrazek] : [])).slice(0, 8);
  if (!f.length) return `<div class="pic">${PH}${stamp ? `<span class="stamp">${stamp}</span>` : ""}</div>`;
  const g = "g" + (GID++); GAL[g] = {d, f, i: 0};
  const nav = f.length > 1 ? `<button class="nav prev" data-g="${g}" data-step="-1" aria-label="Předchozí fotka">‹</button><button class="nav next" data-g="${g}" data-step="1" aria-label="Další fotka">›</button><span class="cnt" id="${g}c">1 / ${f.length}</span>` : "";
  return `<div class="pic"><img loading="lazy" id="${g}" data-g="${g}" src="${esc(f[0])}" alt="${esc(d.nazev || "")}" onerror="this.outerHTML=PH_HTML">${nav}${stamp ? `<span class="stamp">${stamp}</span>` : ""}</div>`;
}
function stepCard(g, k) {
  const G = GAL[g], img = document.getElementById(g); if (!G || !img) return;
  G.i = (G.i + k + G.f.length) % G.f.length; img.src = G.f[G.i]; document.getElementById(g + "c").textContent = `${G.i + 1} / ${G.f.length}`;
}
let CUR = null;
function showGal(i) {
  CUR.i = (i + CUR.f.length) % CUR.f.length;
  $("#gImg").src = CUR.f[CUR.i];
  $("#gThumbs").querySelectorAll("button").forEach((b, j) => b.setAttribute("aria-current", j === CUR.i));
  $("#gPrev").hidden = $("#gNext").hidden = CUR.f.length < 2;
}
function openGal(g) {
  CUR = GAL[g]; if (!CUR) return;
  $("#gTitle").textContent = CUR.d.nazev || ""; $("#gShop").textContent = [CUR.d.obchod, fmt(CUR.d.cena)].filter(Boolean).join(" · ");
  $("#gThumbs").innerHTML = CUR.f.length > 1 ? CUR.f.map((u, j) => `<button data-j="${j}" aria-label="Fotka ${j + 1}"><img src="${esc(u)}" alt="" loading="lazy" onerror="this.parentNode.remove()"></button>`).join("") : "";
  showGal(CUR.i); $("#gal").showModal();
}
window.PH_HTML = PH;
const oldp = d => d.puvodni_cena && d.puvodni_cena > d.cena ? `<span class="old">${fmt(d.puvodni_cena)}</span>` : "";
function cardEshop(d, i) {
  BY["e" + i] = d;
  return `<article class="card">${pic(d, d.sleva_obchodu ? `−${d.sleva_obchodu} %` : "")}
    <div class="shop"><span>${esc(d.obchod)}</span><span>${esc(d.kategorie)}</span></div>
    <a class="name" href="${esc(d.url)}" target="_blank" rel="noopener">${esc(d.nazev)}</a>
    <div class="price"><span class="now">${fmt(d.cena)}</span>${oldp(d)}</div>
    <div class="tags">${NEW.has(d.url) ? `<span class="tag star">nové od minula</span>` : ""}${d.duvody.filter(r => !r.startsWith("nejnižší")).map(r => `<span class="tag">${esc(r)}</span>`).join("")}${lowTag(d)}${d.druha_jakost ? `<span class="tag warn">2. jakost / vrácené</span>` : ""}${d.podezrela_sleva ? `<span class="tag warn">dřív bylo levněji</span>` : ""}</div>
    ${spark("e" + i, d.historie)}<div class="avail">${esc(d.dostupnost)}</div></article>`;
}
function cardPrani(d, i) {
  const del = `<button class="del" data-del="${esc(d.url)}" aria-label="Odebrat ze seznamu přání">× odebrat</button>`;
  if (d.nenalezeno) return `<article class="card">${del}<div class="pic">${PH}</div>
    <a class="name" href="${esc(d.url)}" target="_blank" rel="noopener" style="overflow-wrap:anywhere">${esc(d.url)}</a>
    <div class="tags"><span class="tag warn">hlídač tento produkt nevidí</span></div>
    <div class="desc">Produkt není v žádném z procházených výpisů (akce a kategorie hlídaných obchodů), nebo je z obchodu, který hlídač neprochází. Jakmile se v nich objeví, ukáže se tu i s cenou.</div></article>`;
  BY["p" + i] = {...d, cilova_cena: d.cil};
  const hot = d.prani_duvody.length;
  return `<article class="card">${del}${pic(d, hot ? "SLEVA" : "")}
    <div class="shop"><span>${esc(d.obchod)}</span>${d.cil ? `<span>cíl ${fmt(d.cil)}</span>` : ""}</div>
    <a class="name" href="${esc(d.url)}" target="_blank" rel="noopener">${esc(d.nazev)}</a>
    <div class="price"><span class="now">${fmt(d.cena)}</span>${oldp(d)}</div>
    <div class="tags">${hot ? d.prani_duvody.map(r => `<span class="tag star">${esc(r)}</span>`).join("") : `<span class="tag dim">zatím bez slevy</span>`}${d.nejnizsi && d.cena > d.nejnizsi ? `<span class="tag">nejníž ${fmt(d.nejnizsi)}</span>` : ""}${d.skladem === false ? `<span class="tag warn">není skladem</span>` : ""}</div>
    ${spark("p" + i, d.historie)}</article>`;
}
function cardBazar(d) {
  return `<article class="card">${pic(d, d.zlevneno ? "ZLEVNĚNO" : "")}
    <div class="shop"><span>Bazoš · ${esc(d.lokalita)}</span><span>${dt(d.vlozeno)}</span></div>
    <a class="name" href="${esc(d.url)}" target="_blank" rel="noopener">${esc(d.nazev)}</a>
    <div class="price"><span class="now">${d.cena == null ? "Dohodou" : fmt(d.cena)}</span>${d.puvodni_cena ? `<span class="old">${fmt(d.puvodni_cena)}</span>` : ""}</div>
    <div class="tags">${d.nove ? `<span class="tag">nový inzerát</span>` : ""}${d.hledane ? `<span class="tag star">hledáš</span>` : ""}</div>
    <div class="desc">${esc(d.popis)}</div></article>`;
}
const HELP_PRANI = `<div class="help"><h2>Seznam přání</h2>
  <p>Vlož adresu produktu z některého z hlídaných obchodů. Seznam se ukládá <b>jen v tomto prohlížeči na tvém počítači</b>, nikam se neodesílá a nikdo jiný ho nevidí. Na jiném zařízení ho přeneseš přes Export / Import.</p>
  <form id="wForm"><input type="url" id="wUrl" placeholder="https://www.obchod.cz/produkt" required aria-label="Adresa produktu"><input type="number" id="wCil" placeholder="Cílová cena Kč" min="0" step="1" style="width:230px" aria-label="Cílová cena"><button class="btn" type="submit">Přidat</button></form>
  <div class="row"><button class="btn" type="button" id="wExp">Export</button><button class="btn" type="button" id="wImp">Import</button></div></div>`;
const HELP_BAZAR = `<div class="help"><h2>Bazar</h2><p>Inzeráty z rubriky Fitness na Bazoši, jen vybavení do posilovny, odděleně od e-shopů. Sbazar automatické procházení zakazuje, proto tu není.</p></div>`;
function render() {
  GID = 0; for (const k in GAL) delete GAL[k];
  document.querySelectorAll(".tabs button").forEach(b => b.setAttribute("aria-selected", b.dataset.tab === tab));
  document.querySelectorAll("[data-only]").forEach(e => e.style.display = e.dataset.only === tab ? "" : "none");
  const max = +$("#max").value || Infinity, min = +$("#min").value || 0, q = $("#q").value.trim().toLowerCase(), sort = $("#sort").value;
  const textOk = d => !q || (d.nazev || d.url || "").toLowerCase().includes(q);
  const cheap = (a, b) => (a.cena ?? 1e12) - (b.cena ?? 1e12);
  let xs, html;
  if (tab === "eshop") {
    const shop = $("#shop").value, kat = $("#kat").value, only = $("#only").checked, jak = $("#jakost").value;
    xs = SKLADEM.filter(d => (!only || d.vyhodna) && (!shop || d.obchod === shop) && (!kat || d.kategorie === kat) && textOk(d) && d.cena <= max && d.cena >= min && (!$("#onlyNew").checked || NEW.has(d.url)) && (!jak || (jak === "jen") === !!d.druha_jakost));
    xs.sort({skore: (a, b) => b.skore - a.skore, sleva: (a, b) => b.sleva_obchodu - a.sleva_obchodu, cena: cheap, draha: (a, b) => cheap(b, a), nove: (a, b) => (NEW.has(b.url) - NEW.has(a.url)) || b.poprve_videno.localeCompare(a.poprve_videno)}[sort]);
    html = xs.map(cardEshop).join("");
  } else if (tab === "prani") {
    xs = wishItems().filter(d => textOk(d) && (d.cena ?? 0) <= max && (d.cena ?? 0) >= min);
    if (sort === "cena") xs.sort(cheap); else if (sort === "draha") xs.sort((a, b) => cheap(b, a)); else xs.sort((a, b) => (b.prani_duvody?.length || 0) - (a.prani_duvody?.length || 0));
    html = HELP_PRANI + xs.map(cardPrani).join("");
  } else {
    xs = DATA.bazar.filter(d => textOk(d) && (d.cena ?? 0) <= max && (d.cena ?? Infinity) >= min);
    if (sort === "cena") xs.sort(cheap);
    if (sort === "draha") xs.sort((a, b) => cheap(b, a));
    if (sort === "nove") xs.sort((a, b) => (b.vlozeno || "").localeCompare(a.vlozeno || ""));
    if (sort === "sleva") xs.sort((a, b) => b.zlevneno - a.zlevneno);
    html = HELP_BAZAR + xs.map(cardBazar).join("");
  }
  $("#count").textContent = `${xs.length} položek`;
  $("#list").innerHTML = xs.length ? html : html + `<div class="empty">${tab === "prani" ? "Seznam přání je zatím prázdný. Vlož adresu produktu výše." : "Nic neodpovídá filtru."}</div>`;
}
function chart(d) {
  const s = $("#dChart"), W = s.clientWidth || 600, H = s.clientHeight || 260, L = 70, R = 12, T = 12, B = 28;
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
  $("#dFacts").innerHTML = `<div>Teď<b>${fmt(d.cena)}</b></div><div>Nejníž<b>${fmt(ps.length ? Math.min(...ps) : d.cena)}</b></div><div>Nejvýš<b>${fmt(ps.length ? Math.max(...ps) : d.cena)}</b></div>${d.puvodni_cena ? `<div>Přeškrtnutá<b>${fmt(d.puvodni_cena)}</b></div>` : ""}`;
  $("#dNote").textContent = `Sledováno od ${dt((d.historie || [])[0]?.[0]) || "dneška"}, ${ps.length} záznamů ceny.`;
  $("#dlg").showModal(); requestAnimationFrame(() => chart(d));
}
$("#list").addEventListener("click", e => {
  const nv = e.target.closest(".pic .nav"); if (nv) return stepCard(nv.dataset.g, +nv.dataset.step);
  const im = e.target.closest(".pic img[data-g]"); if (im) return openGal(im.dataset.g);
  const b = e.target.closest("button.spark"); if (b && BY[b.dataset.id]) return openDlg(BY[b.dataset.id]);
  const del = e.target.closest("[data-del]");
  if (del) { saveW(loadW().filter(w => w.url !== del.dataset.del)); updWishBadge(); render(); return }
  if (e.target.id === "wExp") {
    const blob = new Blob([JSON.stringify(loadW(), null, 1)], {type: "application/json"});
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "garaz-gym-seznam-prani.json"; a.click(); URL.revokeObjectURL(a.href);
  }
  if (e.target.id === "wImp") {
    const inp = document.createElement("input"); inp.type = "file"; inp.accept = ".json,application/json";
    inp.onchange = async () => { try { const add = JSON.parse(await inp.files[0].text()); const w = loadW(); for (const x of add) if (x && x.url && !w.some(y => norm(y.url) === norm(x.url))) w.push({url: String(x.url), cil: +x.cil || null}); saveW(w); updWishBadge(); render() } catch (err) { alert("Soubor se nepodařilo načíst.") } };
    inp.click();
  }
});
$("#list").addEventListener("submit", e => {
  if (e.target.id !== "wForm") return;
  e.preventDefault();
  const url = $("#wUrl").value.trim(), cil = +$("#wCil").value || null;
  if (!norm(url)) return;
  const w = loadW().filter(x => norm(x.url) !== norm(url)); w.unshift({url, cil}); saveW(w); updWishBadge(); render();
});
$("#dlgX").addEventListener("click", () => $("#dlg").close());
$("#galX").addEventListener("click", () => $("#gal").close());
$("#gal").addEventListener("click", e => { if (e.target === $("#gal")) $("#gal").close() });
$("#gPrev").addEventListener("click", () => showGal(CUR.i - 1));
$("#gNext").addEventListener("click", () => showGal(CUR.i + 1));
$("#gThumbs").addEventListener("click", e => { const b = e.target.closest("button[data-j]"); if (b) showGal(+b.dataset.j) });
$("#gal").addEventListener("keydown", e => { if (e.key === "ArrowLeft") showGal(CUR.i - 1); if (e.key === "ArrowRight") showGal(CUR.i + 1) });
$("#dlg").addEventListener("click", e => { if (e.target === $("#dlg")) $("#dlg").close() });
document.querySelectorAll(".tabs button").forEach(b => b.addEventListener("click", () => { tab = b.dataset.tab; try { sessionStorage.setItem("tab", tab) } catch (e) {} render() }));
["#q", "#shop", "#kat", "#sort", "#only", "#onlyNew", "#min", "#max", "#jakost"].forEach(s => $(s).addEventListener("input", () => { if (s === "#min" || s === "#max") $("#preset").value = ""; render() }));
$("#preset").addEventListener("input", () => { const [a, b] = ($("#preset").value || "-").split("-"); $("#min").value = a || ""; $("#max").value = b || ""; render() });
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
               "bazar": bazar or [], "kategorie": [k for k, _ in KATEGORIE] + ["Ostatní vybavení"]}
    data = json.dumps(payload, ensure_ascii=False)
    (out_dir / "nabidky.json").write_text(data, encoding="utf-8")
    html = TEMPLATE.replace("__DATA__", data.replace("</", "<\\/")).replace("__NOTE__", note)
    (out_dir / "index.html").write_text(html, encoding="utf-8")
