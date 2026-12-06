"""Hlídač slev na vybavení do domácí posilovny.

Spuštění:  python -m hlidac.main            (stáhne data, uloží historii, vytvoří web)
           python -m hlidac.main --offline  (jen přepočítá web z uložené historie)
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib import robotparser
from urllib.parse import urlparse

import requests
import yaml

from . import bazar as bz
from . import upozorneni
from . import fotky
from .kategorie import druha_jakost, kategorie, kategorie_vypisu, neni_vybaveni, skladem
from .parsers import PARSERS
from .prani import load_wishlist, parse_product
from .site import build_site

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / "data" / "history.json"
WISH = ROOT / "data" / "prani.json"
BAZAR = ROOT / "data" / "bazar.json"
USER_AGENT = "HlidacSlev/1.0 (osobni hlidac cen; 1-2 dotazy za den)"
DELAY_S = 3.0  # pauza mezi dotazy na stejný obchod


def load_config() -> dict:
    return yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))


def load_history(path: Path = HISTORY) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def save_history(hist: dict, path: Path = HISTORY) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(hist, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")


class Fetcher:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "cs-CZ,cs;q=0.9"})
        self.robots: dict[str, robotparser.RobotFileParser] = {}
        self.last: dict[str, float] = {}

    def allowed(self, url: str) -> bool:
        host = urlparse(url).scheme + "://" + urlparse(url).netloc
        if host not in self.robots:
            rp = robotparser.RobotFileParser()
            try:
                r = self.s.get(host + "/robots.txt", timeout=20)
                rp.parse(r.text.splitlines() if r.ok else [])
            except requests.RequestException:
                rp.parse([])
            self.robots[host] = rp
        return self.robots[host].can_fetch(USER_AGENT, url)

    def get(self, url: str) -> str | None:
        if not self.allowed(url):
            print(f"  robots.txt zakazuje: {url}", file=sys.stderr)
            return None
        host = urlparse(url).netloc
        rp = self.robots.get(urlparse(url).scheme + "://" + host)
        delay = max(DELAY_S, float((rp and rp.crawl_delay(USER_AGENT)) or 0))
        wait = delay - (time.time() - self.last.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        self.last[host] = time.time()
        try:
            r = self.s.get(url, timeout=30)
            r.raise_for_status()
            return r.text
        except requests.RequestException as e:
            print(f"  chyba {url}: {e}", file=sys.stderr)
            return None


def scrape(cfg: dict) -> tuple[list[dict], dict]:
    f = Fetcher()
    found: dict[str, dict] = {}
    status = {}
    for shop_id, shop in cfg["obchody"].items():
        parse = PARSERS[shop["parser"]]
        n_before = len(found)
        errors = 0
        for start in shop["stranky"]:
            url, page = start, 1
            while url and page <= shop.get("max_stran", 5):
                print(f"[{shop_id}] {url}")
                html = f.get(url)
                if html is None:
                    errors += 1
                    break
                items, url = parse(html, url, page)
                for it in items:
                    if it["cena"]:
                        it["obchod"] = shop_id
                        it["obchod_nazev"] = shop["nazev"]
                        it["vypis"] = start
                        prev = found.setdefault(it["url"], it)
                        # výpis kategorie má přednost před výpisem akcí (říká, co je to za zboží)
                        if prev is not it and kategorie_vypisu(start) and not kategorie_vypisu(prev.get("vypis")):
                            prev["vypis"] = start
                page += 1
        status[shop_id] = {"nazev": shop["nazev"], "produktu": len(found) - n_before, "chyb": errors}
    return list(found.values()), status


def update_history(hist: dict, items: list[dict], today: str) -> None:
    for it in items:
        h = hist.setdefault(it["url"], {"ceny": []})
        for k in ("nazev", "obchod", "obchod_nazev", "obrazek", "dostupnost", "puvodni_cena"):
            h[k] = it.get(k)
        if it.get("vypis") and (kategorie_vypisu(it["vypis"]) or not kategorie_vypisu(h.get("vypis"))):
            h["vypis"] = it["vypis"]
        h["naposledy"] = today
        if h["ceny"] and h["ceny"][-1][0] == today:
            h["ceny"][-1][1] = min(h["ceny"][-1][1], it["cena"])
        else:
            h["ceny"].append([today, it["cena"]])
        h["ceny"] = h["ceny"][-400:]


def evaluate(hist: dict, cfg: dict, today: str) -> list[dict]:
    rules = cfg["pravidla"]
    exclude = [w.lower() for w in cfg.get("vyloucit_slova") or []]
    targets = {t["url"]: t for t in (cfg.get("sledovane") or [])}
    d_today = date.fromisoformat(today)
    deals = []
    for url, h in hist.items():
        if h.get("naposledy") != today or not h["ceny"]:
            continue  # produkt už není v akci / ve výpisu
        name = h.get("nazev") or ""
        if url not in targets and (any(w in name.lower() for w in exclude) or neni_vybaveni(name)):
            continue
        kat = kategorie(name)
        if kat == "Ostatní":
            # přísný filtr: bez rozpoznané kategorie jen zboží z výpisu kategorie posilovacího vybavení
            kat = kategorie_vypisu(h.get("vypis"))
            if not kat and url not in targets:
                continue
        price = h["ceny"][-1][1]
        past = [(date.fromisoformat(d), p) for d, p in h["ceny"][:-1]]
        last30 = [p for d, p in past if d >= d_today - timedelta(days=30)]
        lastN = [p for d, p in past if d >= d_today - timedelta(days=rules["historicke_minimum_dni"])]
        median30 = statistics.median(last30) if last30 else None
        old = h.get("puvodni_cena")
        shop_pct = round((1 - price / old) * 100) if old and old > price else 0
        hist_pct = round((1 - price / median30) * 100) if median30 and median30 > price else 0
        reasons = []
        if shop_pct >= rules["min_sleva_obchodu_pct"]:
            reasons.append(f"sleva obchodu {shop_pct} %")
        if hist_pct >= rules["min_pokles_vs_historie_pct"]:
            reasons.append(f"o {hist_pct} % levnější než obvykle")
        span = (d_today - date.fromisoformat(h["ceny"][0][0])).days  # jak dlouho produkt sledujeme
        min_dni = min(span, rules["historicke_minimum_dni"])
        min90 = min(lastN + [price])
        if lastN and price < min(lastN) and span >= 7:
            reasons.append(f"nejnižší cena za {min_dni} dní")
        t = targets.get(url)
        if t and price <= t["cilova_cena"]:
            reasons.append(f"pod cílovou cenou {t['cilova_cena']:.0f} Kč")
        # Podezřelá sleva: obchod hlásí slevu, ale my jsme ho už viděli prodávat levněji.
        suspicious = bool(shop_pct and past and min(p for _, p in past) <= price and len(past) >= 7)
        first_seen = h["ceny"][0][0]
        deals.append({
            "url": url, "nazev": name, "obchod": h.get("obchod_nazev"), "obrazek": h.get("obrazek"),
            "dostupnost": h.get("dostupnost"), "cena": price, "puvodni_cena": old,
            "sleva_obchodu": shop_pct, "pokles_vs_historie": hist_pct, "median30": median30,
            "duvody": reasons, "vyhodna": bool(reasons) and skladem(h.get("dostupnost")), "podezrela_sleva": suspicious,
            "sledovany": bool(t), "poprve_videno": first_seen, "nove": first_seen == today,
            "historie": h["ceny"][-90:], "skore": max(shop_pct, hist_pct) + (10 if t and reasons else 0),
            "kategorie": kat or "Ostatní vybavení", "druha_jakost": druha_jakost(name, url),
            "skladem": skladem(h.get("dostupnost")),
            "min90": min90, "min_dni": min_dni,
            "fotky": fotky.filtr(h.get("fotky")) or ([h["obrazek"]] if h.get("obrazek") else []),
        })
    deals.sort(key=lambda d: (not d["vyhodna"], -d["skore"], d["cena"]))
    return deals


def scrape_wishlist(cfg: dict, wish: list[dict], f: "Fetcher | None" = None) -> list[dict]:
    f = f or Fetcher()
    found = []
    for w in wish:
        print(f"[přání] {w['url']}")
        html = f.get(w["url"])
        it = html and parse_product(html, w["url"])
        if it:
            host = urlparse(w["url"]).netloc.replace("www.", "")
            it["obchod"], it["obchod_nazev"] = host, host
            found.append(it)
    return found


def evaluate_wishlist(whist: dict, wish: list[dict], today: str) -> list[dict]:
    out = []
    for w in wish:
        h = whist.get(w["url"])
        if not h or not h["ceny"]:
            out.append({"url": w["url"], "nazev": w.get("poznamka") or w["url"], "cena": None, "duvody": [],
                        "chyba": "Produkt se zatím nepodařilo načíst.", "historie": [], "obchod": urlparse(w["url"]).netloc})
            continue
        price = h["ceny"][-1][1]
        old = h.get("puvodni_cena")
        reasons = []
        if old and old > price:
            reasons.append(f"ve slevě {round((1 - price / old) * 100)} %")
        if len(h["ceny"]) > 1 and price < h["ceny"][-2][1]:
            reasons.append(f"zlevněno z {h['ceny'][-2][1]:.0f} Kč")
        if w.get("cilova_cena") and price <= w["cilova_cena"]:
            reasons.append(f"pod cílovou cenou {w['cilova_cena']:.0f} Kč")
        past = [p for _, p in h["ceny"][:-1]]
        out.append({"url": w["url"], "nazev": h.get("nazev"), "obchod": h.get("obchod_nazev"), "obrazek": h.get("obrazek"),
                    "dostupnost": h.get("dostupnost"), "cena": price, "puvodni_cena": old, "cilova_cena": w.get("cilova_cena"),
                    "poznamka": w.get("poznamka"), "duvody": reasons, "nejnizsi": min(past + [price]),
                    "historie": h["ceny"][-180:], "aktualni": h.get("naposledy") == today,
                    "chyba": None if h.get("naposledy") == today else f"Naposledy načteno {h.get('naposledy')}."})
    out.sort(key=lambda d: (not d["duvody"], d["nazev"] or ""))
    return out


def scrape_bazar(cfg: dict, f: "Fetcher | None" = None) -> list[dict]:
    b = cfg.get("bazar") or {}
    f = f or Fetcher()
    ads, url, page = [], b.get("url", "https://sport.bazos.cz/fitness/"), 1
    while url and page <= b.get("max_stran", 8):
        print(f"[bazar] {url}")
        html = f.get(url)
        if html is None:
            break
        items, url = bz.parse_bazos(html, url)
        ads += [a for a in items if bz.matches(a["nazev"], b.get("slova") or [])]
        page += 1
    return ads


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="nestahovat, jen přepočítat web")
    args = ap.parse_args(argv)
    cfg = load_config()
    hist = load_history()
    today = date.today().isoformat()
    whist = load_history(WISH)
    bstore = load_history(BAZAR)
    wish = load_wishlist(ROOT, cfg)
    status = {}
    if not args.offline:
        items, status = scrape(cfg)
        (ROOT / "data" / "stav.json").write_text(json.dumps(status, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Nalezeno {len(items)} produktů")
        update_history(hist, items, today)
        save_history(hist)
        update_history(whist, scrape_wishlist(cfg, wish), today)
        save_history(whist, WISH)
        if (cfg.get("bazar") or {}).get("zapnuto", True):
            bz.update_bazar(bstore, scrape_bazar(cfg), today)
            save_history(bstore, BAZAR)
    else:
        f = ROOT / "data" / "stav.json"
        status = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        today = max((h.get("naposledy") or "") for h in hist.values()) if hist else today
    deals = evaluate(hist, cfg, today)
    if not args.offline:
        n = fotky.doplnit(hist, deals, Fetcher(), cfg, today)
        if n:
            save_history(hist)
            deals = evaluate(hist, cfg, today)
            print(f"Fotky: staženo {n} stránek produktů")
    prani = evaluate_wishlist(whist, wish, today)
    bazar = bz.bazar_list(bstore, max((v.get("naposledy") or "") for v in bstore.values()) if bstore else today,
                          (cfg.get("bazar") or {}).get("upozornit_na") or [])
    build_site(ROOT / "site", deals, status, datetime.now(timezone.utc).isoformat(timespec="minutes"), prani, bazar)
    print(f"Výhodných nabídek: {sum(d['vyhodna'] for d in deals)} z {len(deals)}, přání {len(prani)}, bazar {len(bazar)}")
    if not args.offline:
        upozorneni.run(ROOT, deals, prani, bazar, cfg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
