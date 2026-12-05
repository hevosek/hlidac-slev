"""Zařazení produktu do kategorie podle názvu a značka "2. jakost / vrácené"."""
import re

KATEGORIE = [
    ("Racky a klece", r"\brack|klec|power cage|stojan na dřepy|dřepovací stojan|squat|half rack|stojanová konstrukce|posilovací stojan"),
    ("Kardio", r"běžeck|rotoped|eliptic|eliptik|veslovac|stepper|recumbent|spinning|cyklotrenaž|climber"),
    ("Věže a stroje", r"věž|stroj|multipress|smith|kladk|posilovací stanice|home gym|lat pull|functional trainer"),
    ("Lavice", r"lavic|lavič|bench"),
    ("Osy a tyče", r"\bosa\b|\bosy\b|hřídel|tyč|\bbar\b|trap bar|cambered"),
    ("Kotouče", r"kotouč|bumper|závaží"),
    ("Jednoručky a kettlebelly", r"jednoruč|kettlebell|čink|hex"),
    ("Hrazdy a bradla", r"hrazd|bradl|žebřin|ribstol|dip"),
    ("Podlahy a doplňky", r"podlož|podlah|uzávěr|adaptér|držák|rukojeť|stojan|úchop|opasek|lano|vesta|guma|expandér|plyobox|medicinbal|slamball|sandbag|trx"),
]
_RE = [(n, re.compile(p, re.I)) for n, p in KATEGORIE]
_JAKOST = re.compile(r"2\.\s*jakost|vrácen|rozbalen|zánovní|bazar|poškozen|vystaven|outlet|doprodej", re.I)


def kategorie(nazev: str) -> str:
    for n, r in _RE:
        if r.search(nazev or ""):
            return n
    return "Ostatní"


def druha_jakost(nazev: str, url: str = "") -> bool:
    return bool(_JAKOST.search(nazev or "") or _JAKOST.search(url or ""))
