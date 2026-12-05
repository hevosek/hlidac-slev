"""Parsery výpisů produktů pro jednotlivé obchody.

Každý parser dostane HTML jedné stránky výpisu a vrátí seznam slovníků:
  {"url", "nazev", "cena", "puvodni_cena", "obrazek", "dostupnost"}
a volitelně URL další stránky (nebo None).
"""
from __future__ import annotations

import re
from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse

from bs4 import BeautifulSoup

_PRICE_RE = re.compile(r"(\d[\d\s ]*)(?:,(\d{1,2}))?\s*Kč")


def parse_price(text: str | None) -> float | None:
    if not text:
        return None
    m = _PRICE_RE.search(text)
    if not m:
        return None
    whole = re.sub(r"[\s ]", "", m.group(1))
    return float(whole + ("." + m.group(2) if m.group(2) else ""))


def _text(el) -> str:
    return el.get_text(" ", strip=True) if el else ""


def _with_page(url: str, page: int) -> str:
    p = urlparse(url)
    q = parse_qs(p.query)
    q["page"] = [str(page)]
    return urlunparse(p._replace(query=urlencode(q, doseq=True)))


def gorillasports(html: str, base_url: str, page: int):
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for card in soup.select(".product-thumbnail--product-grid-item"):
        a = card.select_one("a.product-thumbnail__title") or card.select_one("a[href]")
        if not a:
            continue
        img = card.select_one("img")
        items.append({
            "url": urljoin(base_url, a["href"]),
            "nazev": _text(a),
            "cena": parse_price(_text(card.select_one(".product-price-box__price"))),
            "puvodni_cena": parse_price(_text(card.select_one(".product-price-box__previous-price"))),
            "obrazek": img and (img.get("data-src") or img.get("src")),
            "dostupnost": _text(card.select_one(".product-thumbnail__availability")),
        })
    has_next = soup.select_one(f'a[href*="page={page + 1}"]') is not None
    return items, (_with_page(base_url, page + 1) if has_next and items else None)


def insportline(html: str, base_url: str, page: int):
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for card in soup.select(".product-grid-item"):
        a = card.select_one("h2 a[href]")
        if not a:
            continue
        name = _text(a)
        name = re.sub(r"\s*(AKCE|OUTLET|NOVINKA)\s*$", "", name).strip()
        price_el = card.select_one("p strong") or card.select_one("strong.h3")
        old_el = card.select_one(".product-grid-item__oldprice") or card.select_one("s")
        img = card.select_one("img")
        avail = card.select_one("small.text-success, small.text-danger, small.text-warning")
        items.append({
            "url": urljoin(base_url, a["href"]),
            "nazev": name,
            "cena": parse_price(_text(price_el)),
            "puvodni_cena": parse_price(_text(old_el)),
            "obrazek": img and (img.get("data-src") or img.get("src")),
            "dostupnost": _text(avail),
        })
    # inSPORTline nemá v HTML odkazy na stránky, ale ?page=N funguje.
    # Další stránku zkusíme, jen když je ta současná plná (20 produktů).
    nxt = _with_page(base_url, page + 1) if len(items) >= 20 else None
    return items, nxt


def trinfit(html: str, base_url: str, page: int):
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for card in soup.select(".bh-product-item"):
        a = card.select_one(".name a[href]")
        if not a:
            continue
        prices = [p for p in (parse_price(_text(e)) for e in card.select(".item-info span, .item-info del, .item-info s")) if p]
        price = min(prices) if prices else parse_price(_text(card.select_one(".item-info")))
        old = max(prices) if len(prices) > 1 and max(prices) > price else None
        img = card.select_one(".item-photo img")
        items.append({
            "url": urljoin(base_url, a["href"]),
            "nazev": _text(a),
            "cena": price,
            "puvodni_cena": old,
            "obrazek": img and img.get("src"),
            "dostupnost": _text(card.select_one(".item-availability")),
        })
    return items, None


PARSERS = {
    "gorillasports": gorillasports,
    "insportline": insportline,
    "trinfit": trinfit,
}


# ---------------------------------------------------------------------------
# Obecný parser pro obchody bez vlastního parseru.
# 1) vezme produkty ze strukturovaných dat (JSON-LD Product/ItemList),
# 2) najde v HTML opakující se "karty" produktů a vytáhne z nich název, cenu a přeškrtnutou cenu.
# Stejnou logiku zrcadlí tools/probe.js, kterým se nový obchod ověřuje v prohlížeči.
# ---------------------------------------------------------------------------
import json as _json

_CARD_CLS = re.compile(r"product|item|card|tile", re.I)
_OLD_CLS = re.compile(r"old|standard|before|cross|original|common|puvod|strike|regular|was|retail|line-through|omnibus|30d|lowest", re.I)
_OLD_TXT = re.compile(r"nejnižší cena|původní|běžná cena|doporučená", re.I)
_EXVAT = re.compile(r"bez\s*DPH|without|excl|vat-?ex|nodph|no-?vat|mesic|měsíč|splát", re.I)
_PAGE_RE = re.compile(r"(?:[?&](?:page|strana|p|pg)=|/strana-|/page/|/pg?-?)(\d+)", re.I)


def _walk_ld(obj, out):
    if isinstance(obj, list):
        for o in obj:
            _walk_ld(o, out)
    elif isinstance(obj, dict):
        t = obj.get("@type")
        if t == "Product" or (isinstance(t, list) and "Product" in t):
            out.append(obj)
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                _walk_ld(v, out)


def _ld_products(soup, base_url):
    found = []
    for s in soup.select('script[type="application/ld+json"]'):
        try:
            _walk_ld(_json.loads(s.string or s.get_text()), found)
        except ValueError:
            continue
    res = {}
    for p in found:
        offers = p.get("offers") or {}
        if isinstance(offers, list):
            offers = offers[0] if offers else {}
        price = offers.get("price") or offers.get("lowPrice")
        url = p.get("url") or offers.get("url")
        if not (price and url and p.get("name")):
            continue
        img = p.get("image")
        if isinstance(img, list):
            img = img[0] if img else None
        if isinstance(img, dict):
            img = img.get("url")
        try:
            price = float(str(price).replace(",", ".").replace(" ", ""))
        except ValueError:
            continue
        avail = str(offers.get("availability", "")).rsplit("/", 1)[-1]
        res[urljoin(base_url, url)] = {
            "url": urljoin(base_url, url), "nazev": p["name"].strip(), "cena": price, "puvodni_cena": None,
            "obrazek": img, "dostupnost": {"InStock": "skladem", "OutOfStock": "vyprodáno"}.get(avail, avail),
        }
    return res


def _el_classes(el):
    return " ".join(el.get("class") or [])


def _find_cards(soup):
    groups: dict[str, list] = {}
    for el in soup.find_all(class_=_CARD_CLS):
        tok = next((c for c in el.get("class") or [] if _CARD_CLS.search(c)), None)
        if not tok or not el.find("a", href=True) or not el.find("img"):
            continue
        txt = el.get_text(" ", strip=True)
        if "Kč" not in txt or len(txt) > 1500:
            continue
        groups.setdefault(tok, []).append(el)
    best = [g for g in groups.values() if len(g) >= 4]
    if not best:
        return []
    # nejčastější skupina; při shodě ta s delším textem (vnější karta)
    return max(best, key=lambda g: (len(g), len(g[0].get_text())))


def _card_prices(card):
    cur, old = [], []
    for el in card.find_all(True):
        t = el.get_text(" ", strip=True)
        if "Kč" not in t or len(t) > 40 or len(el.find_all(True)) > 3:
            continue
        ctx = " ".join([t, _el_classes(el), _el_classes(el.parent) if el.parent else ""])
        if _EXVAT.search(ctx):
            continue
        p = parse_price(t)
        if not p:
            continue
        is_old = el.name in ("del", "s", "strike") or el.find_parent(["del", "s", "strike"]) is not None \
            or bool(_OLD_CLS.search(_el_classes(el))) or bool(el.parent is not None and el.parent is not card and _OLD_CLS.search(_el_classes(el.parent))) \
            or bool(_OLD_TXT.search(t))
        (old if is_old else cur).append(p)
    price = min(cur) if cur else None
    old_p = max(old) if old else None
    if price and old_p and old_p <= price:
        old_p = None
    return price, old_p


def _card_item(card, base_url):
    links = [a for a in card.find_all("a", href=True) if not a["href"].startswith(("#", "javascript"))]
    if not links:
        return None
    head = next((h for h in card.find_all(["h2", "h3", "h4"]) if "Kč" not in h.get_text()), None)
    named = [a for a in links if re.search(r"name|title|nazev", _el_classes(a), re.I)]
    clean = [a for a in links if "Kč" not in a.get_text()] or links
    name_a = (head.find("a", href=True) if head else None) or (named[0] if named else None) \
        or max(clean, key=lambda a: len(a.get_text(strip=True)))
    name = _text(head) if head else _text(name_a)
    img = card.find("img")
    if (not name or "Kč" in name) and img and img.get("alt"):
        name = img["alt"].strip()
    price, old = _card_prices(card)
    src = img and (img.get("data-src") or img.get("data-lazy-src") or img.get("data-original")
                   or img.get("data-micro-image") or img.get("src"))
    if src and src.startswith("data:"):
        src = None
    avail = card.find(class_=re.compile(r"avail|stock|sklad|dostup", re.I))
    return {"url": urljoin(base_url, name_a["href"]), "nazev": name, "cena": price, "puvodni_cena": old,
            "obrazek": src and urljoin(base_url, src), "dostupnost": _text(avail)[:60]}


def _next_page(soup, base_url, page):
    nxt = soup.select_one('a[rel~="next"], link[rel~="next"]')
    if nxt and nxt.get("href"):
        return urljoin(base_url, nxt["href"])
    for a in soup.find_all("a", href=True):
        m = _PAGE_RE.search(a["href"])
        if m and int(m.group(1)) == page + 1:
            return urljoin(base_url, a["href"])
    return None


def auto(html: str, base_url: str, page: int):
    soup = BeautifulSoup(html, "html.parser")
    ld = _ld_products(soup, base_url)
    html_items = {}
    for card in _find_cards(soup):
        it = _card_item(card, base_url)
        if it and it["nazev"]:
            html_items.setdefault(it["url"], it)
    items = []
    for url in list(ld) + [u for u in html_items if u not in ld]:
        it = dict(ld.get(url) or html_items[url])
        h = html_items.get(url)
        if h:
            it["puvodni_cena"] = h["puvodni_cena"]
            it["obrazek"] = it.get("obrazek") or h["obrazek"]
            it["dostupnost"] = h["dostupnost"] or it.get("dostupnost")
            if not it.get("cena"):
                it["cena"] = h["cena"]
        if it.get("puvodni_cena") and it.get("cena") and it["puvodni_cena"] <= it["cena"]:
            it["puvodni_cena"] = None
        items.append(it)
    return items, (_next_page(soup, base_url, page) if items else None)


PARSERS["auto"] = auto
