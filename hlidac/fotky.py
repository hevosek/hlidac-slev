"""Galerie fotek: u výhodných nabídek jednou stáhne stránku produktu a vytáhne z ní fotky.

Stránka každého produktu se stahuje jen jednou (pak znovu nejdřív po 60 dnech) a za jeden běh
nejvýš `fotky.max_stranek_za_beh` stránek, aby to obchody nezatěžovalo.
"""
from __future__ import annotations

import json
import re
from datetime import date, timedelta
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

MAX_FOTEK = 8
_IMG_EXT = re.compile(r"\.(jpe?g|png|webp|avif)(\?|$)", re.I)
_GAL = re.compile(r"galer|gallery|thumb|photo|foto|image|img|slider|swiper|carousel|lightbox|fotorama|zoom|media|preview", re.I)
_SKIP = re.compile(r"categor|kategor|/related/|logo|icon|ikon|placeholder|banner|sprite|flag|vlajk|rating|hvezd|star|avatar|payment|platb|mastercard|maestro|visa\b|visa\.|credit|splatk|paypal|gopay|essox|cofidis|apple.?pay|google.?pay|twisto|skip.?pay|doprav|certif|heureka|loader|blank|/svg|\.svg|\.gif", re.I)
_SIZE_IN_URL = re.compile(r"(?<=/)(?:\d{2,4}x\d{2,4}|small|thumb\w*|mini|preview|list|detail_small)(?=/)", re.I)


def _ld_images(soup):
    out = []

    def walk(o):
        if isinstance(o, list):
            for x in o:
                walk(x)
        elif isinstance(o, dict):
            t = o.get("@type")
            if t == "Product" or (isinstance(t, list) and "Product" in t):
                img = o.get("image")
                for i in (img if isinstance(img, list) else [img]):
                    if isinstance(i, dict):
                        i = i.get("url") or i.get("contentUrl")
                    if isinstance(i, str):
                        out.append(i)
            for v in o.values():
                if isinstance(v, (list, dict)):
                    walk(v)

    for s in soup.select('script[type="application/ld+json"]'):
        try:
            walk(json.loads(s.string or s.get_text()))
        except ValueError:
            continue
    return out


def _in_gallery(el) -> bool:
    for p in [el, *list(el.parents)[:6]]:
        if getattr(p, "attrs", None) and _GAL.search(" ".join(p.get("class", [])) + " " + (p.get("id") or "")):
            return True
    return False


def _best_srcset(v: str) -> str | None:
    best, bw = None, -1
    for part in (v or "").split(","):
        bits = part.strip().split()
        if not bits:
            continue
        w = int(re.sub(r"\D", "", bits[1]) or 0) if len(bits) > 1 else 0
        if w >= bw:
            best, bw = bits[0], w
    return best


def _clean(urls, url, need_ext):
    host = urlparse(url).netloc.replace("www.", "")
    out, seen = [], set()
    for c in urls:
        if not c or not isinstance(c, str) or c.startswith("data:"):
            continue
        u = urljoin(url, c.strip())
        if need_ext and not _IMG_EXT.search(u):
            continue
        if _SKIP.search(u):
            continue
        # fotky jen z obchodu samotného nebo jeho CDN (žádné reklamy a cizí weby)
        uh = urlparse(u).netloc
        if not (host in uh or any(x in uh for x in ("cdn", "img", "media", "static", "data", "foto", "photo"))):
            continue
        key = _SIZE_IN_URL.sub("", urlparse(u).path).lower()
        key = re.sub(r"[-_]?\d{2,4}x\d{2,4}(?=\.\w+$)", "", key)
        if key in seen:
            continue
        seen.add(key)
        out.append(u)
    return out


def extract_photos(html: str, url: str, main_img: str | None = None) -> list[str]:
    """Fotky produktu: přednostně z JSON-LD (obchod je tam uvádí kompletně a bez duplicit),
    jinak z galerie na stránce. Vrací nejvýš MAX_FOTEK adres."""
    soup = BeautifulSoup(html, "html.parser")
    ld = _clean(_ld_images(soup), url, need_ext=False)
    if len(ld) >= 2:
        return ld[:MAX_FOTEK]
    cand = []  # v pořadí na stránce: hlavní galerie bývá první
    for el in soup.select("a[href], img"):
        if el.name == "a":
            h = el["href"]
            if _IMG_EXT.search(h) and (_in_gallery(el) or el.find("img")):
                cand.append(h)
            continue
        if not _in_gallery(el):
            continue
        for attr in ("data-zoom-image", "data-zoom", "data-large", "data-big", "data-full", "data-original", "data-src"):
            if el.get(attr):
                cand.append(el[attr])
                break
        else:
            v = _best_srcset(el.get("data-srcset") or el.get("srcset") or "") or el.get("src")
            if v:
                cand.append(v)
    first = ld or _clean([m.get("content") for m in soup.select('meta[property="og:image"]')], url, False) \
        or ([main_img] if main_img else [])
    gal = _clean(cand, url, need_ext=True)
    def _dir(u):
        d = urlparse(u).path.rsplit("/", 1)[0] + "/"
        # složky rozdělené podle hashe (/_cache/1/e/) o produktu nic neříkají
        return None if len(d.rstrip("/").rsplit("/", 1)[-1]) <= 2 else d
    # jen fotky ze stejné složky (jinak se přimíchají fotky jiných produktů a kategorií)
    rest = [u for u in gal if u not in first and first and _dir(first[0]) and _dir(u) == _dir(first[0])]
    if not rest and gal:
        # záložní cesta: jen fotky, jejichž název souvisí s adresou produktu
        tokens = {t for t in re.findall(r"[a-z0-9]{4,}", urlparse(url).path.lower()) if not t.isdigit() or len(t) >= 5}
        own = [u for u in gal if any(t in urlparse(u).path.rsplit("/", 1)[-1].lower() for t in tokens)]
        if own and _dir(own[0]):
            rest = [u for u in own if _dir(u) == _dir(own[0])]
            if len(rest) >= 2:
                first = []
    return (first[:1] + rest)[:MAX_FOTEK]


def filtr(fotky: list[str] | None) -> list[str]:
    """Pojistka i pro starší uložená data: vyhodí loga, platební karty apod."""
    return list(dict.fromkeys(u for u in (fotky or []) if not _SKIP.search(u)))


def doplnit(hist: dict, deals: list[dict], fetcher, cfg: dict, today: str) -> int:
    """Stáhne fotky k výhodným nabídkám, které je ještě nemají. Vrací počet stažených stránek."""
    limit = int((cfg.get("fotky") or {}).get("max_stranek_za_beh", 120))
    if limit <= 0:
        return 0
    stare = (date.fromisoformat(today) - timedelta(days=60)).isoformat()
    todo = [d for d in deals if d["vyhodna"] and (hist[d["url"]].get("fotky_datum") or "") < stare]
    # střídat obchody, aby se pauzy mezi dotazy na stejný obchod překrývaly
    by_shop: dict[str, list] = {}
    for d in todo:
        by_shop.setdefault(d["obchod"], []).append(d)
    order = []
    while any(by_shop.values()) and len(order) < limit:
        for k in list(by_shop):
            if by_shop[k]:
                order.append(by_shop[k].pop(0))
    n = 0
    for d in order[:limit]:
        html = fetcher.get(d["url"])
        n += 1
        h = hist[d["url"]]
        h["fotky_datum"] = today
        if html:
            h["fotky"] = extract_photos(html, d["url"], h.get("obrazek"))
    return n
