from hlidac import bazar as bz
from hlidac import upozorneni
from hlidac.kategorie import druha_jakost, kategorie
from hlidac.main import evaluate_wishlist, update_history
from hlidac.prani import parse_product

BAZOS = '''<div class="inzeraty inzeratyflex"><div class="inzeratynadpis"><a href="/inzerat/227202624/multifunkcni-posilovaci-stroj.php"><img src="https://www.bazos.cz/img/1t/624/227202624.jpg" class="obrazek" alt="x"></a>
<h2 class="nadpis"><a href="/inzerat/227202624/multifunkcni-posilovaci-stroj.php">Multifunkční posilovací stroj</a></h2><span class="velikost10"> - [5.12. 2026]</span><br>
<div class="popis">Prodám multifunkční posilovací stroj.</div></div><div class="inzeratycena"><b><span> 19 900 Kč</span></b></div><div class="inzeratylok">Beroun<br>267 27</div></div>
<div class="inzeraty inzeratyflex"><div class="inzeratynadpis"><h2 class="nadpis"><a href="/inzerat/1/bezecke-boty.php">Běžecké boty</a></h2></div><div class="inzeratycena"><b>Dohodou</b></div></div>
<a href="/fitness/2/">další</a>'''


def test_kategorie():
    assert kategorie("Posilovací klec BH FITNESS PL400 Full Rack") == "Racky a klece"
    assert kategorie("Olympijská osa TRINFIT 1200 mm EZ") == "Osy a tyče"
    assert kategorie("JORDAN Bumper kotouč 15 kg") == "Kotouče"
    assert kategorie("Posilovací lavice TRINFIT Vario LX4") == "Lavice"
    assert kategorie("Elektrický běžecký pás HS-1900LB") == "Kardio"
    assert kategorie("Kettlebell litinový 12 kg") == "Jednoručky a kettlebelly"
    assert druha_jakost("Bumper Kotouče - 2. JAKOST") and druha_jakost("TPU činky - vrácené zboží")
    assert not druha_jakost("Olympijská osa Strong 2.0")


def test_bazos_parse_and_filter():
    ads, nxt = bz.parse_bazos(BAZOS, "https://sport.bazos.cz/fitness/")
    assert ads[0]["cena"] == 19900 and ads[0]["vlozeno"] == "2026-12-05" and ads[0]["lokalita"].startswith("Beroun")
    assert ads[1]["cena"] is None
    assert nxt == "https://sport.bazos.cz/fitness/2/"
    gym = [a for a in ads if bz.matches(a["nazev"], ["posil", "čink"])]
    assert len(gym) == 1
    store = {}
    bz.update_bazar(store, gym, "2026-12-05")
    gym[0]["cena"] = 17900
    bz.update_bazar(store, gym, "2026-12-06")
    lst = bz.bazar_list(store, "2026-12-06", ["stroj"])
    assert lst[0]["zlevneno"] and lst[0]["puvodni_cena"] == 19900 and lst[0]["hledane"] and not lst[0]["nove"]


def test_parse_product_and_wishlist():
    html = ('<html><head><meta property="og:image" content="/img/rack.jpg"></head><body><h1>Rack HX5</h1>'
            '<script type="application/ld+json">{"@type":"Product","name":"Rack HX5","url":"https://shop.cz/rack-hx5",'
            '"offers":{"price":"3350","availability":"https://schema.org/InStock"}}</script>'
            '<span class="price-old">5 290 Kč</span><span class="price">3 350 Kč</span>'
            '<div class="related"><del>99 000 Kč</del></div></body></html>')
    it = parse_product(html, "https://shop.cz/rack-hx5")
    assert (it["nazev"], it["cena"], it["puvodni_cena"]) == ("Rack HX5", 3350, 5290)
    assert it["obrazek"] == "https://shop.cz/img/rack.jpg"
    whist = {}
    it.update(obchod="shop.cz", obchod_nazev="shop.cz")
    update_history(whist, [dict(it, cena=3600, puvodni_cena=None)], "2026-12-04")
    update_history(whist, [it], "2026-12-05")
    w = evaluate_wishlist(whist, [{"url": it["url"], "cilova_cena": 3400}], "2026-12-05")[0]
    assert any("ve slevě" in r for r in w["duvody"]) and any("zlevněno" in r for r in w["duvody"])
    assert any("cílovou" in r for r in w["duvody"]) and w["nejnizsi"] == 3350


def test_notifications_only_new_or_cheaper():
    deals = [{"url": "a", "nazev": "Lavice", "obchod": "X", "cena": 1000, "puvodni_cena": 2000, "duvody": ["sleva obchodu 50 %"],
              "vyhodna": True, "skore": 50, "podezrela_sleva": False},
             {"url": "b", "nazev": "Guma", "obchod": "X", "cena": 90, "puvodni_cena": 100, "duvody": [], "vyhodna": False,
              "skore": 10, "podezrela_sleva": False}]
    cfg = {"upozorneni": {"min_sleva_pct": 30}}
    z = upozorneni.vyber(deals, [], [], cfg, {})
    assert [k for k, _, _ in z] == ["a"]
    assert upozorneni.vyber(deals, [], [], cfg, {"a": 1000}) == []
    deals[0]["cena"] = 900
    assert len(upozorneni.vyber(deals, [], [], cfg, {"a": 1000})) == 1
    assert upozorneni.odeslat([("a", 1, "x")]) == []  # bez nastaveného kanálu nic neposílá


def test_fotky_a_prisny_filtr():
    from hlidac import fotky
    from hlidac.kategorie import kategorie_vypisu, neni_vybaveni
    html = """<html><head><meta property="og:image" content="https://img.shop.cz/p/1/123/a-big.jpg">
    <script type="application/ld+json">{"@type":"BreadcrumbList"}</script></head><body>
    <div class="product-gallery"><a href="https://img.shop.cz/p/1/123/a-big.jpg"><img src="x"></a>
    <a href="https://img.shop.cz/p/1/123/b-big.jpg"><img src="y"></a>
    <a href="https://img.shop.cz/p/1/123/logo.png"><img src="z"></a></div>
    <div class="related-slider"><img src="https://img.shop.cz/p/1/999/c-big.jpg"></div>
    <div class="category-image"><img src="https://img.shop.cz/c/kat.jpg"></div></body></html>"""
    f = fotky.extract_photos(html, "https://www.shop.cz/produkt")
    assert f == ["https://img.shop.cz/p/1/123/a-big.jpg", "https://img.shop.cz/p/1/123/b-big.jpg"]
    ld = '<script type="application/ld+json">{"@type":"Product","image":["/i/1.jpg","/i/2.jpg"]}</script>'
    assert fotky.extract_photos(ld, "https://www.shop.cz/p") == ["https://www.shop.cz/i/1.jpg", "https://www.shop.cz/i/2.jpg"]
    assert neni_vybaveni("Pánské tričko Gorilla Sports") and neni_vybaveni("Kniha Bez frází 5")
    assert not neni_vybaveni("Olympijská osa SZ tricepsová") and not neni_vybaveni("Činky 2x15 kg + rukavice")
    assert not neni_vybaveni("Elektrický běžecký pás HS-1000LB")
    assert kategorie_vypisu("https://www.alfit.cz/posilovaci-lavice/36/") == "Lavice"
    assert kategorie_vypisu("https://www.fubo.cz/vyprodej-skladu/") is None


def test_fotky_bez_cizich_obrazku():
    from hlidac import fotky
    html = """<div class="category-thumb"><img src="https://cdn.x.cz/user/categories/thumb/1.png"><img src="https://cdn.x.cz/user/categories/thumb/2.jpg"></div>
    <div class="swiper-slide"><img data-src="https://cdn.x.cz/product/640x640/ceo200_big.jpg"></div>
    <div class="swiper-slide"><img data-src="https://cdn.x.cz/product/640x640/ceo200space_big.jpg"></div>
    <div class="swiper-slide"><img data-src="https://cdn.x.cz/product/640x640/whey_protein.jpg"></div>"""
    f = fotky.extract_photos(html, "https://www.x.cz/2166/posilovac-trupu-ceo200/cerna")
    assert f == ["https://cdn.x.cz/product/640x640/ceo200_big.jpg", "https://cdn.x.cz/product/640x640/ceo200space_big.jpg"]
    assert fotky.filtr(["https://cdn.x.cz/user/categories/thumb/1.png"]) == []
