"""Seznam přání: konkrétní produkty (URL z libovolného obchodu), u kterých hlídač ohlásí slevu."""
from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlparse

import yaml
from bs4 import BeautifulSoup

from .parsers import _ld_products, _OLD_CLS, _OLD_TXT, _EXVAT, parse_price, _el_classes


def load_wishlist(root: Path, cfg: dict) -> list[dict]:
    items = []
    f = root / "seznam_prani.yaml"
    if f.exists():
        items += (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("produkty") or []
    items += cfg.get("sledovane") or []  # starší místo v config.yaml
    seen, out = set(), []
    for it in items:
        if it and it.get("url") and it["url"] not in seen:
            seen.add(it["url"])
            out.append(it)
    return out


def parse_product(html: str, url: str) -> dict | None:
    """Z detailu produktu vytáhne název, cenu, přeškrtnutou cenu a obrázek."""
    soup = BeautifulSoup(html, "html.parser")
    ld = list(_ld_products(soup, url).values())
    # vezmi produkt, jehož URL odpovídá stránce, jinak první
    path = urlparse(url).path.rstrip("/")
    main = next((p for p in ld if urlparse(p["url"]).path.rstrip("/") == path), ld[0] if ld else None)
    name = main["nazev"] if main else None
    price = main["cena"] if main else None
    img = main.get("obrazek") if main else None
    avail = main.get("dostupnost") if main else ""
    if not name:
        h1 = soup.find("h1")
        og = soup.find("meta", property="og:title")
        name = (h1.get_text(" ", strip=True) if h1 else None) or (og and og.get("content"))
    if not price:
        m = soup.find("meta", attrs={"itemprop": "price"}) or soup.find("meta", property="product:price:amount")
        if m and m.get("content"):
            try:
                price = float(m["content"].replace(",", "."))
            except ValueError:
                pass
    if not img:
        og = soup.find("meta", property="og:image")
        img = og and og.get("content")
    if not (name and price):
        return None
    # přeškrtnutá cena: první prvek s "Kč" označený jako původní/škrtnutý, který je dražší než aktuální cena
    old = None
    for el in soup.find_all(True):
        t = el.get_text(" ", strip=True)
        if "Kč" not in t or len(t) > 40 or len(el.find_all(True)) > 3:
            continue
        if _EXVAT.search(t + " " + _el_classes(el)):
            continue
        is_old = el.name in ("del", "s", "strike") or bool(_OLD_CLS.search(_el_classes(el))) or bool(_OLD_TXT.search(t))
        p = parse_price(t)
        if is_old and p and price < p <= price * 3:
            old = p
            break
    return {"url": url, "nazev": name.strip(), "cena": price, "puvodni_cena": old,
            "obrazek": img and urljoin(url, img), "dostupnost": avail or ""}
