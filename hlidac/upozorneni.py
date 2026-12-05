"""Upozornění na nové výhodné nabídky přes Telegram a/nebo e-mail.

Zapnou se samy, když jsou nastavené proměnné prostředí (v GitHubu: Settings → Secrets → Actions):
  Telegram: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
  E-mail:   SMTP_USER, SMTP_PASSWORD (heslo aplikace z Gmailu), MAIL_TO, volitelně SMTP_HOST (smtp.gmail.com)
Aby nechodilo pořád totéž, pamatuje si data/upozorneno.json, co a za kolik už ohlásilo.
"""
from __future__ import annotations

import json
import os
import smtplib
import sys
from email.mime.text import MIMEText
from pathlib import Path

import requests


def _fmt(p):
    return f"{p:,.0f} Kč".replace(",", " ")


def vyber(deals, prani, bazar, cfg, state):
    """Vrátí seznam (klic, cena, text) toho, co je nového k ohlášení."""
    u = cfg.get("upozorneni") or {}
    min_pct = u.get("min_sleva_pct", 30)
    out = []

    def nove(key, cena):
        prev = state.get(key)
        return prev is None or cena < prev

    for d in prani:
        if d["duvody"] and nove(d["url"], d["cena"]):
            out.append((d["url"], d["cena"], f"⭐ {d['nazev']} – {_fmt(d['cena'])} ({', '.join(d['duvody'])})\n{d['url']}"))
    eshop = [d for d in deals if d["vyhodna"] and d["skore"] >= min_pct and not d["podezrela_sleva"] and nove(d["url"], d["cena"])]
    for d in eshop[: u.get("max_polozek", 15)]:
        old = f" místo {_fmt(d['puvodni_cena'])}" if d.get("puvodni_cena") else ""
        out.append((d["url"], d["cena"], f"🏷 {d['nazev']} ({d['obchod']}) – {_fmt(d['cena'])}{old}, {', '.join(d['duvody'])}\n{d['url']}"))
    for a in bazar:
        if a["hledane"] and a["cena"] and nove("bazar:" + a["id"], a["cena"]):
            out.append(("bazar:" + a["id"], a["cena"], f"🔁 Bazar: {a['nazev']} – {_fmt(a['cena'])} ({a['lokalita']})\n{a['url']}"))
    return out


def odeslat(zpravy, site_url=""):
    if not zpravy:
        return []
    texty = [z[2] for z in zpravy]
    hlavicka = f"Hlídač slev: {len(texty)} nových nabídek" + (f"\n{site_url}" if site_url else "")
    sent = []
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if tok and chat:
        chunk = hlavicka
        for t in texty:
            if len(chunk) + len(t) > 3800:
                _tg(tok, chat, chunk)
                chunk = ""
            chunk += "\n\n" + t
        _tg(tok, chat, chunk)
        sent.append("telegram")
    user, pwd, to = os.environ.get("SMTP_USER"), os.environ.get("SMTP_PASSWORD"), os.environ.get("MAIL_TO")
    if user and pwd and to:
        msg = MIMEText(hlavicka + "\n\n" + "\n\n".join(texty), "plain", "utf-8")
        msg["Subject"] = f"Hlídač slev: {len(texty)} nových nabídek"
        msg["From"], msg["To"] = user, to
        with smtplib.SMTP_SSL(os.environ.get("SMTP_HOST", "smtp.gmail.com"), 465, timeout=30) as s:
            s.login(user, pwd)
            s.sendmail(user, [x.strip() for x in to.split(",")], msg.as_string())
        sent.append("e-mail")
    return sent


def _tg(tok, chat, text):
    r = requests.post(f"https://api.telegram.org/bot{tok}/sendMessage",
                      data={"chat_id": chat, "text": text, "disable_web_page_preview": "true"}, timeout=30)
    if not r.ok:
        try:
            popis = r.json().get("description", "")
        except ValueError:
            popis = ""
        print(f"Telegram chyba: {r.status_code} {popis}", file=sys.stderr)
    return r.ok


def run(root: Path, deals, prani, bazar, cfg):
    f = root / "data" / "upozorneno.json"
    state = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    zpravy = vyber(deals, prani, bazar, cfg, state)
    sent = odeslat(zpravy, (cfg.get("upozorneni") or {}).get("odkaz_na_stranku", ""))
    if sent:
        for key, cena, _ in zpravy:
            state[key] = cena
        f.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Upozornění: {len(zpravy)} položek" + (f", odesláno přes {', '.join(sent)}" if sent else " (kanál není nastavený)"))


def test() -> int:
    """Pošle zkušební zprávu (GitHub → Actions → Hlídač slev → Run workflow → zaškrtnout test)."""
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not (tok and chat):
        print("Chybí secret TELEGRAM_BOT_TOKEN nebo TELEGRAM_CHAT_ID.", file=sys.stderr)
        return 1
    ok = _tg(tok, chat, "Hlídač slev: zkušební zpráva. Upozornění na slevy budou chodit sem.")
    print("Zkušební zpráva odeslána." if ok else "Zkušební zprávu se nepodařilo odeslat.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(test() if "--test" in sys.argv else 0)
