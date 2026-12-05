import copy
from pathlib import Path

from hlidac import parsers
from hlidac.main import evaluate, update_history

FX = Path(__file__).parent / "fixtures"
CFG = {"pravidla": {"min_sleva_obchodu_pct": 20, "min_pokles_vs_historie_pct": 15, "historicke_minimum_dni": 90},
       "vyloucit_slova": ["protein"], "sledovane": []}


def test_price():
    assert parsers.parse_price("1 119 Kč") == 1119
    assert parsers.parse_price("12 490,50 Kč") == 12490.5
    assert parsers.parse_price("bez ceny") is None


def test_gorilla():
    items, nxt = parsers.gorillasports((FX / "gorillasports.html").read_text(), "https://www.gorillasports.cz/vyprodej-C24392/", 1)
    assert items[0]["cena"] == 1119 and items[0]["puvodni_cena"] == 1811
    assert "20 kg" in items[0]["nazev"] and items[0]["obrazek"].endswith(".png")
    assert nxt == "https://www.gorillasports.cz/vyprodej-C24392/?page=2"


def test_insportline():
    items, nxt = parsers.insportline((FX / "insportline.html").read_text(), "https://www.insportline.cz/fitness/akce", 1)
    assert items[0]["nazev"] == "Rovná lavice Body-Solid GFB350"
    assert (items[0]["cena"], items[0]["puvodni_cena"]) == (1790, 2190)
    assert "skladem" in items[0]["dostupnost"] and nxt is None


def test_trinfit():
    items, _ = parsers.trinfit((FX / "trinfit.html").read_text(), "https://www.trinfit.cz/posilovaci-lavice", 1)
    assert items[0]["nazev"] == "TRINFIT Vario LX3" and items[0]["cena"] == 4090 and items[0]["puvodni_cena"] is None


def _item(price, old=None, name="Lavice"):
    return {"url": "u", "nazev": name, "cena": price, "puvodni_cena": old, "obchod": "x", "obchod_nazev": "X"}


def test_history_drop_and_fake_discount():
    hist = {}
    for day in range(1, 21):
        update_history(hist, [_item(5000)], f"2026-11-{day:02d}")
    update_history(hist, [_item(4000)], "2026-11-21")
    d = evaluate(hist, CFG, "2026-11-21")[0]
    assert d["vyhodna"] and d["pokles_vs_historie"] == 20 and any("nejnižší" in r for r in d["duvody"])

    # obchod hlásí 30% slevu, ale cena je stejná jako dřív -> podezřelá
    fake = copy.deepcopy(hist)
    update_history(fake, [_item(5000, old=7200)], "2026-11-22")
    d = evaluate(fake, CFG, "2026-11-22")[0]
    assert d["sleva_obchodu"] == 31 and d["podezrela_sleva"]


def test_exclude_and_stale():
    hist = {}
    update_history(hist, [_item(500, 1000, name="Protein 1kg")], "2026-11-01")
    assert evaluate(hist, CFG, "2026-11-01") == []
    hist2 = {}
    update_history(hist2, [_item(500, 1000)], "2026-11-01")
    assert evaluate(hist2, CFG, "2026-11-02") == []


def _page(card, n=5):
    return "<html><body>" + card * n + "</body></html>"


def test_auto_hopsport_like():
    card = ('<div class="standard-product-card"><a href="/p/x"><img src="/i.jpg"></a><h3><a href="/p/x">Nakládací set</a></h3>'
            '<p><span class="price-buy-box-secondary line-through">1 140,00 Kč</span></p><p class="price-buy-box-current">619,00 Kč</p>'
            '<div class="price-omnibus"><span>Nejnižší cena: 1 140,00 Kč</span></div></div>')
    items, _ = parsers.auto(_page(card), "https://hop-sport.cz/akce", 1)
    assert (items[0]["nazev"], items[0]["cena"], items[0]["puvodni_cena"]) == ("Nakládací set", 619, 1140)


def test_auto_shoptet_like_name_from_link_class():
    card = ('<div class="product"><a class="image" href="/bezecky-pas/"><img src="data:x" data-micro-image="https://cdn/x.jpg" alt="Běžecký pás">'
            '<span>9 790 Kč –12 %</span></a><a class="name" href="/bezecky-pas/">Běžecký pás DUVLAN Cairo</a>'
            '<div class="prices"><span class="price-standard">9 790 Kč</span><strong class="price-final">8 590 Kč</strong>'
            '<span class="price-additional">7 099 Kč bez DPH</span></div></div>')
    items, nxt = parsers.auto(_page(card) + '<a href="/black-week/strana-2/">2</a>', "https://www.duvlan.cz/black-week/", 1)
    it = items[0]
    assert it["nazev"] == "Běžecký pás DUVLAN Cairo" and it["cena"] == 8590 and it["puvodni_cena"] == 9790
    assert it["obrazek"] == "https://cdn/x.jpg"


def test_auto_jsonld_itemlist():
    ld = ('<script type="application/ld+json">{"@type":"ItemList","itemListElement":[{"@type":"ListItem","item":{"@type":"Product",'
          '"name":"Lavice SMB50","url":"https://www.fitham.cz/lavice/","offers":{"@type":"Offer","price":3750,'
          '"availability":"https://schema.org/InStock"}}}]}</script>')
    items, _ = parsers.auto("<html><body>" + ld + "</body></html>", "https://www.fitham.cz/posilovaci-lavice/", 1)
    assert items[0]["cena"] == 3750 and items[0]["dostupnost"] == "skladem"


def test_next_page_upgates_pg():
    from bs4 import BeautifulSoup
    soup = BeautifulSoup('<a href="https://www.truesteel.cz/akce/pg-2">2</a>', "html.parser")
    assert parsers._next_page(soup, "https://www.truesteel.cz/akce", 1) == "https://www.truesteel.cz/akce/pg-2"
