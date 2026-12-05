"""Jednorázově naplní data/history.json daty staženými ručně 5. 12. 2026 (náhled před prvním během)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hlidac.main import load_history, save_history, update_history

T = Path(__file__).parent
DAY = "2026-12-05"
items = []
for u, n, c, o, img, av in json.loads((T / "seed_gs.json").read_text()):
    items.append({"url": "https://www.gorillasports.cz/" + u, "nazev": n, "cena": c, "puvodni_cena": o,
                  "obrazek": ("https://img.gorillasports.cz/p/" + img) if img else None, "dostupnost": av,
                  "obchod": "gorillasports", "obchod_nazev": "Gorilla Sports"})
for u, n, c, o, av in json.loads((T / "seed_is.json").read_text()):
    items.append({"url": "https://www.insportline.cz/" + u, "nazev": n, "cena": c, "puvodni_cena": o,
                  "obrazek": None, "dostupnost": av, "obchod": "insportline", "obchod_nazev": "inSPORTline"})
for f in sorted(T.glob("seed_*.json")):
    d = json.loads(f.read_text())
    if not isinstance(d, dict):
        continue
    for u, n, c, o in d["rows"]:
        items.append({"url": d["origin"] + u, "nazev": n, "cena": c, "puvodni_cena": o, "obrazek": None,
                      "dostupnost": "", "obchod": d["obchod"], "obchod_nazev": d["nazev"]})
h = load_history()
update_history(h, items, DAY)
save_history(h)
print(len(items))
