from __future__ import annotations
"""Zařazení produktu do kategorie podle názvu a značka "2. jakost / vrácené"."""
import re
import unicodedata

KATEGORIE = [
    ("Racky a klece", r"\brack|klec|power cage|stojan na dřepy|dřepovací stojan|squat|half rack|stojanová konstrukce|posilovací stojan"),
    ("Kardio", r"běžeck|bežeck|rotoped|eliptic|eliptik|veslovac|veslařsk|stepper|recumbent|spinning|cyklotrenaž|climber|walking ?pad|air ?bike|ski ?erg|trenažér"),
    ("Věže a stroje", r"věž|stroj|multipress|smith|kladk|posilovací stanice|posilovací konstrukce|home ?gym|multi ?gym|multi ?station|lat pull|functional trainer|legpress|leg press|hack|posilovač trupu|power tower|cable|pulley|wall ?bars|ribstol|tower"),
    ("Lavice", r"lavic|lavič|bench"),
    ("Osy a tyče", r"\bosa\b|\bosy\b|hřídel|tyč|\bbar\b|trap bar|cambered"),
    ("Kotouče", r"kotouč|bumper|závaží"),
    ("Jednoručky a kettlebelly", r"jednoruč|kettlebell|kettebell|čink|činek|hex|octablock|dumbbell|body ?pump"),
    ("Hrazdy a bradla", r"hrazd|bradl|žebřin|ribstol|dip"),
    ("Podlahy a doplňky", r"podlož|podlah|uzávěr|adaptér|redukce|držák|rukojeť|madl|stojan|úchop|úchyt|grip|opasek|opasky|lano|vesta|gum[ay]|expandér|plyobox|box jump|medicinb|wall ?ball|slamball|sandbag|trx|žíněnk|tatami|puzzle|magnézi|křída|bandáž|trhačk|háky na|zátěžové manžet|zátěže kotník|kroužky|gymnastické kruhy|ab roller|ab wheel|kolečko na"),
    ("Strongman a box", r"boxovac|boxovací pytel|lapa|strongman|\blog\b|yoke|farmář|sáně|sled|prowler|pneumatik|kladivo|battle rope"),
]
def bez_diakritiky(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", t or "") if not unicodedata.combining(c)).lower()


_RE = [(n, re.compile(bez_diakritiky(p), re.I)) for n, p in KATEGORIE]

# Co do domácí posilovny nepatří, i kdyby se název chytil některé kategorie.
_NE = re.compile(bez_diakritiky(
    r"\btričk|\btriko|sportovní top|crop top|podprsen|mikin|bund|legín|kraťas|šortk|ponož|podkolen|čepic|kšilt|\bboty\b|obuv|dres|oblečen|"
    r"kniha|\bknih|dvd|kalendář|dárkov|poukaz|hrnek|plakát|"
    r"stan\b|plážov|zahradní|pivní|houpač|trampolín|pingpong|stolní tenis|raket|míček|badminton|fotbal|basketbal|kolob|kolo\b|brusl|\blyže|lyžák|"
    r"odvlhčovač|ohřívač|topidl|ventilátor|osobní váha|analytická váha|hodinky|sluchát|reproduktor|tankvak|batoh|taška|"
    r"\bjóg|\bjog|yoga|pilates|hula|balanční|bosu|aerobic step|aerobní step|gymnastický míč|overball|masáž|masaz|trigger point|foam roll|válec|"
    r"autotrakční|inverzní|posilovač rukou|posilovač prstů|posilovač zápěstí|power ball|"
    r"protein|kreatin|tyčink|nápoj|lahev|láhev|lahv|šejkr|shaker|rukavic|reflexní|brýle|ortéz|bandáž kolen"))
_JAKOST = re.compile(r"2\.\s*jakost|vrácen|rozbalen|zánovní|bazar|poškozen|vystaven|outlet|doprodej", re.I)


def kategorie(nazev: str) -> str:
    t = bez_diakritiky(nazev)
    for n, r in _RE:
        if r.search(t):
            return n
    return "Ostatní"


_PRIBALENE = re.compile(r"(\+|\bs|\ba)\s+rukavic\w*|rukavicemi", re.I)


def neni_vybaveni(nazev: str) -> bool:
    """True u věcí, které do domácí posilovny nepatří (oblečení, knihy, zahrada, jóga…)."""
    t = _PRIBALENE.sub(" ", bez_diakritiky(nazev))  # "činky + rukavice" je pořád činka
    return bool(_NE.search(t))


_VYPRODEJ = re.compile(r"akce|vyprodej|outlet|black|bomba|top-nabidky|sleva|slevy|doprodej", re.I)


def kategorie_vypisu(url: str | None) -> str | None:
    """Kategorie podle adresy výpisu, ze kterého produkt pochází (jen u výpisů kategorií, ne akcí)."""
    if not url or _VYPRODEJ.search(url):
        return None
    k = kategorie(re.sub(r"[-_/]", " ", url.split("://", 1)[-1].split("/", 1)[-1]))
    return k if k != "Ostatní" else "Ostatní vybavení"


def druha_jakost(nazev: str, url: str = "") -> bool:
    return bool(_JAKOST.search(nazev or "") or _JAKOST.search(url or ""))


_NENI = re.compile(r"není skladem|vyprodán|nedostupn|neprodává|backorder|out\s*of\s*stock|soldout|"
                   r"dostupné od|dorazí|brzy skladem|na objednávku|nelze objednat|momentálně nemáme", re.I)


def skladem(dostupnost: str | None) -> bool:
    """False, když obchod píše, že zboží není skladem. Neznámá dostupnost (prázdná) = bereme jako skladem."""
    return not _NENI.search(dostupnost or "")
