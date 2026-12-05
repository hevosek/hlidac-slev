# Garáž Gym – hlídač slev

Dvakrát denně projde akce, výprodeje a kategorie českých e-shopů specializovaných na fitness vybavení,
uloží si ceny do historie (`data/history.json`) a vytvoří přehledovou stránku (`site/index.html`)
se třemi záložkami: **Slevy v e-shopech**, **Seznam přání** a **Bazar**.

**Obchody (12):** Gorilla Sports, inSPORTline, Trinfit, Hop-Sport, Duvlan, FITHAM, FitSport,
Domácí Fitness, Truesteel, 360globalfitness, FUBO, Alfit (seznam a adresy v `config.yaml`).

## Co je „výhodná nabídka“
Stačí jedno z pravidel v `config.yaml`:
- obchod uvádí slevu aspoň 20 %,
- cena je aspoň o 15 % pod mediánem posledních 30 dní,
- cena je nejnižší za posledních 90 dní.

Zboží, které obchod hlásí jako nedostupné (není skladem, vyprodáno, dostupné od…), se nezobrazuje.

Když obchod hlásí slevu, ale v historii už byl stejně levný nebo levnější, karta dostane štítek **„dřív bylo levněji“**.

## Filtry a graf
Na stránce filtruješ podle kategorie (racky a klece, lavice, osy, kotouče, jednoručky, věže a stroje, kardio…),
obchodu, ceny a jakosti (**jen nové / jen 2. jakost, vrácené, rozbalené, vystavené**).
Kliknutím na malý graf u produktu se otevře velký graf vývoje ceny.

## Seznam přání
Na stránce v záložce **Seznam přání** vložíš adresu produktu (a případně cílovou cenu).
Seznam se ukládá jen v prohlížeči na tvém počítači (localStorage), do repozitáře se nic nezapisuje.
Stránka produkt najde v datech z hlídaných obchodů a ukáže cenu, graf a jestli je ve slevě.
Omezení: na položky ze seznamu přání nechodí upozornění do Telegramu a produkt musí být v některém
z procházených výpisů (akce a kategorie v `config.yaml`). Přenos na jiné zařízení: Export / Import.

## Bazar
Samostatná záložka s inzeráty z Bazoše (sport.bazos.cz → Fitness), vyfiltrovanými na posilovací vybavení
(slova v `config.yaml` → `bazar.slova`). Nové a zlevněné inzeráty jsou označené.
Pokud chceš upozornění i na konkrétní věci z bazaru, dej hledaná slova do `bazar.upozornit_na`.
Sbazar není zapojený, jeho robots.txt automatické procházení zakazuje.

## Upozornění
Po každém běhu pošle zprávu jen s novinkami (každou položku jen jednou, znovu až když dál zlevní):
slevy od 30 % (`upozorneni.min_sleva_pct`) a hledané věci z bazaru.
Údaje patří **jen do GitHub Secrets** (Settings → Secrets and variables → Actions), nikdy do souborů:

**Telegram**
1. V Telegramu napiš @BotFather → `/newbot` → dostaneš token.
2. Napiš svému botovi cokoli, pak otevři `https://api.telegram.org/bot<TOKEN>/getUpdates` a opiš `chat.id`.
3. Secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.

**E-mail (Gmail)**
1. Zapni dvoufázové ověření a vytvoř „heslo aplikace“ (myaccount.google.com → Zabezpečení → Hesla aplikací).
2. Secrets: `SMTP_USER` (tvůj Gmail), `SMTP_PASSWORD` (heslo aplikace), `MAIL_TO` (kam posílat).
   Jiný poskytovatel: navíc `SMTP_HOST`.

Když žádné Secrets nejsou nastavené, upozornění se jen přeskočí.

## Spuštění
```
pip install -r requirements.txt
python -m hlidac.main            # stáhne ceny a vytvoří web
python -m hlidac.main --offline  # jen přegeneruje web z historie
python -m pytest -q              # testy
```

## GitHub
Workflow `.github/workflows/hlidac.yml` běží 2× denně, uloží data do repozitáře
a publikuje stránku na GitHub Pages (Settings → Pages → Source: GitHub Actions).

## Slušnost vůči obchodům
Skript respektuje `robots.txt` včetně Crawl-delay, mezi dotazy na stejný web čeká aspoň 3 s,
stahuje jen výpisy akcí/kategorií (desítky stránek denně) a podepisuje se vlastním User-Agentem.

## Přidání obchodu
Většině obchodů stačí parser `auto` (JSON-LD + rozpoznání karet produktů) – stačí obchod přidat do `config.yaml`.
Na ověření v prohlížeči slouží `tools/probe.js`. Speciální obchod: funkce v `hlidac/parsers.py` + záznam v `PARSERS`.
