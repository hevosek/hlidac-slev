"""Bazar: nové inzeráty s vybavením do posilovny z Bazoše (rubrika Fitness).

Vyhledávání (?hledat=) Bazoš v robots.txt zakazuje, proto se prochází jen výpis rubriky
a filtruje se podle slov v názvu. Sbazar zakazuje roboty úplně, proto tu není.
"""
from __future__ import annotations

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .parsers import parse_price

_DATE = re.compile(r"\[(\d{1,2})\.(\d{1,2})\.\s*(\d{4})\]")


def parse_bazos(html: str, base_url: str):
    soup = BeautifulSoup(html, "html.parser")
    ads = []
    for el in soup.select("div.inzeraty"):
        a = el.select_one("h2.nadpis a[href]")
        if not a:
            continue
        url = urljoin(base_url, a["href"])
        m = re.search(r"/inzerat/(\d+)/", url)
        price_txt = el.select_one(".inzeratycena")
        img = el.select_one("img")
        dm = _DATE.search(el.get_text(" "))
        lok = el.select_one(".inzeratylok")
        popis = el.select_one(".popis")
        ads.append({
            "id": m.group(1) if m else url, "url": url, "nazev": a.get_text(" ", strip=True),
            "cena": parse_price(price_txt.get_text(" ", strip=True) if price_txt else ""),
            "obrazek": img and img.get("src"),
            "lokalita": lok.get_text(" ", strip=True) if lok else "",
            "popis": (popis.get_text(" ", strip=True) if popis else "")[:220],
            "vlozeno": f"{int(dm.group(3)):04d}-{int(dm.group(2)):02d}-{int(dm.group(1)):02d}" if dm else None,
        })
    nxt = None
    cur = re.search(r"/(\d+)/?$", base_url)
    offset = int(cur.group(1)) if cur else 0
    for link in soup.find_all("a", href=True):
        mm = re.search(r"/(\d+)/$", link["href"])
        if mm and int(mm.group(1)) == offset + len(ads) and ads:
            nxt = urljoin(base_url, link["href"])
            break
    return ads, nxt


def matches(nazev: str, slova: list[str]) -> bool:
    n = (nazev or "").lower()
    return any(w.lower() in n for w in slova)


def update_bazar(store: dict, ads: list[dict], today: str, keep_days: int = 30) -> None:
    from datetime import date, timedelta
    for ad in ads:
        s = store.setdefault(ad["id"], {"ceny": [], "poprve": today})
        s.update({k: ad[k] for k in ("url", "nazev", "obrazek", "lokalita", "popis", "vlozeno")})
        s["naposledy"] = today
        if ad["cena"] is not None and (not s["ceny"] or s["ceny"][-1][1] != ad["cena"]):
            s["ceny"].append([today, ad["cena"]])
    limit = (date.fromisoformat(today) - timedelta(days=keep_days)).isoformat()
    for k in [k for k, v in store.items() if v.get("naposledy", "") < limit]:
        del store[k]


def bazar_list(store: dict, today: str, hledat: list[str]) -> list[dict]:
    out = []
    for k, s in store.items():
        if s.get("naposledy") != today:
            continue
        ceny = s["ceny"]
        cena = ceny[-1][1] if ceny else None
        zlevneno = len(ceny) > 1 and ceny[-1][1] < ceny[-2][1]
        out.append({**{x: s.get(x) for x in ("url", "nazev", "obrazek", "lokalita", "popis", "vlozeno", "poprve")},
                    "id": k, "cena": cena, "puvodni_cena": ceny[-2][1] if zlevneno else None,
                    "nove": s.get("poprve") == today, "zlevneno": zlevneno,
                    "hledane": matches(s.get("nazev"), hledat)})
    out.sort(key=lambda a: (a.get("vlozeno") or a.get("poprve") or ""), reverse=True)
    return out
