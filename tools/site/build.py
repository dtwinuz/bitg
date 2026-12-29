#!/usr/bin/env python3

# SPDX-FileCopyrightText: 2026 dtwinuz and bitg contributors
#
# SPDX-License-Identifier: MIT OR Apache-2.0

"""bitg.uz statik sayt yig'uvchisi.

web/            qo'lda yozilgan bosh sahifa va umumiy fayllar (styles.css, app.js, ...)
web/pages/      ichki sahifalar: boshida JSON meta (---json ... ---), keyin HTML tana
natija          --out papkasi: har sahifa <slug>/index.html, sitemap.xml, 404.html

Ishlatish:
  python tools/site/build.py --out target/site-preview [--v <sha8>] [--msi dist/bitg-0.1.0-x64.msi]
Bog'liqlik yo'q (faqat standart kutubxona).
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "web"
PAGES = WEB / "pages"

SITE = "https://bitg.uz"
# Qonun: https://lex.uz/uz/docs/8548754 (4-modda: rasmiy e'lon qilingandan 6 oy o'tib kuchga kiradi)
CONFIG = {
    "lawNo": "O‘RQ-1184",
    "lawNoRu": "ЗРУ-1184",
    "signedDate": "2026-10-21",
    "lawDate": "2027-04-22",
}
# Paket menejerlari (yuklab olish sahifasi). live=False — katalogda hali yo'q: buyruq ko'rinadi, lekin nusxalash
# tugmasi o'rniga holat yoziladi (ishlamaydigan buyruqni foydalanuvchiga bermaymiz). Qabul qilingach True qiling.
CHANNELS = [
    {"os": "Windows", "tool": "winget", "cmd": "winget install bitg", "live": False,
     "soon": "0.7 tekshiruvda", "url": "https://github.com/microsoft/winget-pkgs/pull/520696"},
    {"os": "Windows", "tool": "Chocolatey", "cmd": "choco install bitg", "live": False,
     "soon": "tez orada", "url": "https://github.com/dtwinuz/bitg/tree/main/packaging/chocolatey"},
    {"os": "Windows", "tool": "Scoop", "cmd": "scoop install dtwinuz/bitg", "live": True,
     "note": "bucket’ni bir marta qo‘shing", "url": "#scoop"},
    {"os": "macOS", "tool": "Terminal", "cmd": "curl -fsSL https://bitg.uz/mac.sh | sh", "live": True,
     "url": "#mac"},
    {"os": "macOS", "tool": "Homebrew", "cmd": "brew install --cask dtwinuz/tap/bitg", "live": True,
     "url": "#brew"},
    {"os": "Ubuntu, Debian", "tool": "apt", "cmd": "sudo apt install bitg", "live": True,
     "note": "omborni bir marta ulang", "url": "#apt"},
    # live — deploy.sh --arch-repo 1 (bitg.uz/arch yig'ilgan bo'lsa); channels_html() da almashtiriladi
    {"os": "Arch Linux", "tool": "pacman", "cmd": "sudo pacman -S bitg", "live": False, "arch_repo": True,
     "note": "omborni bir marta ulang", "soon": "keyingi relizda", "url": "#pacman"},
    {"os": "Arch Linux", "tool": "AUR", "cmd": "yay -S bitg", "live": False,
     "soon": "tez orada", "url": "https://github.com/dtwinuz/bitg/tree/main/packaging/aur"},
]
COPY_EXT = {".html", ".css", ".js", ".svg", ".png", ".ico", ".txt", ".xml", ".woff2", ".webmanifest"}
SKIP_TOP = {"pages", "download"}
LANG_HTML = {"uz": "uz", "ru": "ru", "en": "en"}
HOME = {"uz": "/", "ru": "/ru/", "en": "/en/"}
OG_LOCALE = {"uz": "uz_UZ", "ru": "ru_RU", "en": "en_US"}

UZ_MONTHS = ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust",
             "sentabr", "oktabr", "noyabr", "dekabr"]
RU_MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа",
             "сентября", "октября", "ноября", "декабря"]
EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
             "September", "October", "November", "December"]


def fail(msg):
    print(f"build: {msg}", file=sys.stderr)
    sys.exit(1)


def human_date(iso, lang):
    d = dt.date.fromisoformat(iso)
    if lang == "ru":
        return f"{d.day} {RU_MONTHS[d.month - 1]} {d.year} г."
    if lang == "en":
        return f"{EN_MONTHS[d.month - 1]} {d.day}, {d.year}"
    return f"{d.year}-yil {d.day}-{UZ_MONTHS[d.month - 1]}"


UI = {
    "uz": {
        "skip": "Asosiy matnga o‘tish", "home": "bosh sahifa", "nav": "Bo‘limlar",
        "abc": "Sahifa alifbosi", "new": "Yangi", "old": "Eski", "theme": "Mavzuni almashtirish",
        "gh": "GitHub'dagi manba kodi", "dl": "Yuklab olish", "crumbs": "Yo‘l",
        "updated": "Yangilangan", "sources": "Manbalar", "related": "Bog‘liq sahifalar", "langs": "Til",
        "nav_items": [("/konvertor/", "Konvertor"), ("/yangi-alifbo/", "Yangi alifbo"),
                      ("/klaviatura/", "Klaviatura"), ("/savollar/", "Savollar")],
        "foot_cols": [
            ("Dastur", [("/yuklab-olish/", "Yuklab olish"), ("/klaviatura/windows/", "Windows klaviaturasi"),
                        ("/qiyoslash/", "Vositalarni taqqoslash"), ("https://github.com/dtwinuz/bitg", "Manba kodi")]),
            ("Alifbo", [("/yangi-alifbo/", "Yangi o‘zbek alifbosi"), ("/yangi-alifbo-qonuni/", "Alifbo qonuni"),
                        ("/yangi-harflarni-yozish/", "Ş, Ç, Ğ, Ö yozish"), ("/konvertor/", "Onlayn konvertor")]),
            ("Loyiha", [("/haqida/", "bitg haqida"), ("/qilingan-ishlar/", "Qilingan ishlar"),("/maxfiylik/", "Maxfiylik"), ("/xavfsizmi/", "Xavfsizmi?"), ("/savollar/", "Savol-javob"),
                        ("/homiylar/", "Qo‘llab-quvvatlash"), ("https://t.me/bitguz", "Telegram kanal")]),
            ("Til", [("/ru/", "Русский"), ("/en/", "English")]),
        ],
        "foot_lic": "MIT yoki Apache-2.0 · ochiq kod",
        "foot_sup": "Qo‘llab-quvvatlovchi",
    },
    "ru": {
        "skip": "Перейти к основному тексту", "home": "главная", "nav": "Разделы",
        "theme": "Сменить тему", "gh": "Исходный код на GitHub", "dl": "Скачать", "crumbs": "Навигация",
        "updated": "Обновлено", "sources": "Источники", "related": "Связанные страницы", "langs": "Язык",
        "nav_items": [("/ru/novyy-uzbekskiy-alfavit/", "Новый алфавит"), ("/ru/konverter/", "Конвертер"),
                      ("/ru/raskladka/", "Раскладка"), ("/ru/zakon/", "Закон")],
        "foot_cols": [
            ("bitg", [("/ru/", "О программе"), ("/yuklab-olish/", "Скачать для Windows"), ("/ru/raskladka/", "Раскладка"),
                      ("https://github.com/dtwinuz/bitg", "Исходный код")]),
            ("Алфавит", [("/ru/novyy-uzbekskiy-alfavit/", "Новый узбекский алфавит"),
                         ("/ru/zakon/", "Закон об алфавите"), ("/ru/konverter/", "Онлайн-конвертер")]),
            ("Язык", [("/", "Oʻzbekcha"), ("/en/", "English"), ("https://t.me/bitguz", "Telegram")]),
        ],
        "foot_lic": "MIT или Apache-2.0 · открытый код",
        "foot_sup": "При поддержке",
    },
    "en": {
        "skip": "Skip to main content", "home": "home", "nav": "Sections",
        "theme": "Toggle theme", "gh": "Source code on GitHub", "dl": "Download", "crumbs": "Breadcrumb",
        "updated": "Updated", "sources": "Sources", "related": "Related pages", "langs": "Language",
        "nav_items": [("/en/converter/", "Converter"), ("/en/download/", "Download"), ("/en/ai/", "AI tools")],
        "foot_cols": [
            ("bitg", [("/en/", "About bitg"), ("/en/download/", "Download"), ("/en/converter/", "Converter"),
                      ("https://github.com/dtwinuz/bitg", "Source code")]),
            ("Language", [("/", "Oʻzbekcha"), ("/ru/", "Русский"), ("https://t.me/bitguz", "Telegram")]),
        ],
        "foot_lic": "MIT or Apache-2.0 · open source",
        "foot_sup": "Supported by",
    },
}

BRAND_SVG = ('<svg class="bg-brand__mark" viewBox="0 0 24 24" aria-hidden="true"><path class="bg-m1" '
             'd="M6.95 4.5L6.95 19.5" pathLength="1"/><path class="bg-m2" d="M7.65 14.8a4.7 4.7 0 1 1 9.4 0a4.7 '
             '4.7 0 1 1 -9.4 0z" pathLength="1"/><circle class="bg-m3" cx="11.15" cy="5.8" r="1.6"/><circle '
             'class="bg-m4" cx="15.15" cy="5.8" r="1.6"/></svg>')
ICON_THEME = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 '
              '19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg>')
ICON_GH = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 19c-4 1.2-4-2-5.6-2.4M14.5 21v-3.4c0-1 '
           '.1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.7 4.7 0 0 0-1.3-3.2 4.3 4.3 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12 12 0 0 '
           '0-6.2 0C6 2.9 5 3.2 5 3.2a4.3 4.3 0 0 0-.1 3.2A4.7 4.7 0 0 0 3.5 9.6c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 '
           '2V21"/></svg>')
ICON_MENU = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'


# ---------- ikonkalar (24x24, chiziqli) va yopiladigan bo'limlar ----------
ICONS = {
    "win": '<rect x="3" y="4.5" width="18" height="12" rx="1.6"/><path d="M8.5 20h7M12 16.5V20"/>',
    "linux": '<path d="M12 3.5c-2.4 0-3.6 2-3.6 4.6 0 1.6-.4 2.8-1.6 4.4C5.4 14.4 4.5 16 5 18c.4 1.7 2.4 2.5 7 2.5s6.6-.8 7-2.5c.5-2-.4-3.6-1.8-5.5-1.2-1.6-1.6-2.8-1.6-4.4 0-2.6-1.2-4.6-3.6-4.6z"/><circle cx="10.4" cy="8.4" r=".7"/><circle cx="13.6" cy="8.4" r=".7"/>',
    "mac": '<rect x="4" y="4.5" width="16" height="11" rx="1.6"/><path d="M2 19h20"/>',
    "phone": '<rect x="6.5" y="2.5" width="11" height="19" rx="2.6"/><path d="M10.5 18.5h3"/>',
    "terminal": '<rect x="3" y="4.5" width="18" height="15" rx="1.6"/><path d="M7 10l3 2.5L7 15M12.5 15H17"/>',
    "shield": '<path d="M12 3l7.5 3v5.5c0 4.6-3.2 8.3-7.5 9.5-4.3-1.2-7.5-4.9-7.5-9.5V6z"/><path d="M9 12l2.2 2.2L15.2 10"/>',
    "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>',
    "help": '<circle cx="12" cy="12" r="8.5"/><path d="M9.7 9.6a2.4 2.4 0 1 1 3.4 2.2c-.8.4-1.1.8-1.1 1.7M12 16.6v.1"/>',
    "globe": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.6 2.6 2.6 14.4 0 17M12 3.5c-2.6 2.6-2.6 14.4 0 17"/>',
    "key": '<rect x="2.5" y="6" width="19" height="12" rx="2"/><path d="M6 10h.1M10 10h.1M14 10h.1M18 10h.1M8 14h8"/>',
    "swap": '<path d="M4 8h14M14 4l4 4-4 4M20 16H6M10 12l-4 4 4 4"/>',
    "date": '<rect x="4" y="5.5" width="16" height="14.5" rx="2"/><path d="M4 10h16M8.5 3.5v4M15.5 3.5v4"/>',
    "law": '<path d="M12 4v16M7 20h10M5 7h14M5 7l-2.5 6h5zM19 7l-2.5 6h5z"/>',
    "id": '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="8.5" cy="11" r="2"/><path d="M5.5 16c.6-1.5 5.4-1.5 6 0M14.5 10H18M14.5 14H18"/>',
    "school": '<path d="M12 5l9.5 4.5L12 14 2.5 9.5zM6.5 11.5V16c1.6 2 9.4 2 11 0v-4.5"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
    "code": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/>',
    "chart": '<path d="M4 20h16M7 16v-5M12 16V6M17 16v-8"/>',
    "table": '<rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/><path d="M3.5 9.5h17M3.5 14.5h17M9.5 4.5v15"/>',
    "doc": '<path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"/>',
    "people": '<circle cx="9" cy="8.5" r="3"/><path d="M3.5 19c.6-5 10.4-5 11 0M15.5 5.8a3 3 0 0 1 0 5.4M17.5 14.4c1.8.7 2.8 2.2 3 4.6"/>',
    "heart": '<path d="M12 20S4 15 4 9.300A4.2 4.2 0 0 1 12 7.500a4.2 4.2 0 0 1 8 1.800C20 15 12 20 12 20z"/>',
    "check": '<path d="M4 12.5l5 5L20 6.5"/>',
    "warn": '<path d="M12 4l9 15.500H3zM12 10v4.500M12 17v.1"/>',
    "undo": '<path d="M9 7L4 12l5 5M4.5 12H15a5 5 0 0 1 0 10"/>',
    "letters": '<path d="M3 18L7.5 6 12 18M4.6 14h5.8"/><circle cx="17" cy="15" r="3"/><path d="M15.7 9h.1M18.3 9h.1"/>',
    "spark": '<path d="M12 3.500l1.9 5.6 5.6 1.9-5.6 1.900L12 18.500l-1.9-5.600L4.5 11l5.6-1.900z"/>',
    "box": '<path d="M12 3.500l8 4.200v8.600l-8 4.2-8-4.200V7.700zM4 7.700l8 4.3 8-4.300M12 12v8.5"/>',
    "trash": '<path d="M4.5 7h15M9.5 7V4.500h5V7M6.5 7l1 13h9l1-13"/>',
    "down": '<path d="M12 4v11M7 10.500l5 5 5-5M5 20h14"/>',
    "info": '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8v.1"/>',
}
# sarlavha -> ikonka: birinchi mos kelgani (uz, ru, en); topilmasa — "info"
ICON_RULES = [(re.compile(p, re.I), i) for p, i in [
    (r"^(tezlik|natija|speed)", "chart"),
    (r"imzo|himoya qildi|soxta|xavfsiz|haqiqiy|verify|signing|protected|security|ruxsatlar|shield", "shield"),
    (r"maxfiy|saqla|yubor|ketadi|privacy|stored|uploaded|anywhere|сохраня|parol|litsenz|licen[sc]e", "lock"),
    (r"o‘chirish|uninstall", "trash"),
    (r"buyruq|compose|terminal|arch|command", "terminal"),
    (r"pasport|hujjat|pul|паспорт|деньг|passport", "id"),
    (r"maktab|o‘qitil|школ|school", "school"),
    (r"telefon|iphone|android|samsung|gboard|bosib turish|tilmoch|phone", "phone"),
    (r"brauzer|kengaytma|browser|extension|sayt|website|le chat|gemini|google", "globe"),
    (r"telegram|chatgpt|claude|mcp|bog‘lan|savol bo‘lsa|muammo|contact|xabar|xato topdingiz|feedback", "chat"),
    (r"windows", "win"), (r"linux|ubuntu|fcitx|ibus", "linux"), (r"mac", "mac"),
    (r"qachon|sana|2031|1995|birinchi o‘zgarish|kuchga|дат|когда|when|hozirdan", "date"),
    (r"qonun|modda|hukumat|закон|кабинет|terms|shart|kafolat|warranty|acceptable|foydalanish", "law"),
    (r"klaviatura|tartib|tugma|raskladk|расклад|раскладк|keyman|layout|печатать|yozish|yozaman|yoziladi", "key"),
    (r"o‘gir|konvert|kirill|qaytar|конверт|перев|convert|apostrofsiz|apostrophe|апостроф|nima qiladi|what it", "swap"),
    (r"harf|ng |alifbo|unicode|sh har|apostrof va|tutuq|алфавит|букв|тутук|alphabet", "letters"),
    (r"jadval|taqqos|qiyos|farq|saralash|tur —|table|compare", "table"),
    (r"natija|o‘lchov|aniqlik|tezlik|to‘plam|usul|accuracy|sifat", "chart"),
    (r"dastur|developer|разработ|ochiq kod|kod|code|vosita|platforms", "code"),
    (r"kim |jamoa|homiy|tashkilot|kompaniya|organi[sz]ation", "people"),
    (r"yordam|qo‘llab|moliya", "heart"),
    (r"o‘rnat|yukla|install|download|установ|открыть|открыт|open", "down"),
    (r"word|excel|misol|example|log fayl|manba|matn", "doc"),
    (r"qisqa javob|short|qaysi|что выбрать|quick|tanlash", "spark"),
    (r"\?|savol", "help"),
]]
PAGE_ICON = {"/ai/": "spark", "/en/ai/": "spark", "/haqida/": "heart", "/homiylar/": "heart", "/fikr/": "chat",
             "/sifat/": "chart", "/qiyoslash/": "table", "/standart/": "code", "/savollar/": "help",
             "/xavfsizmi/": "shield", "/kod-imzosi/": "shield", "/maxfiylik/": "lock", "/en/privacy/": "lock",
             "/shartlar/": "law", "/en/terms/": "law", "/konvertor/": "swap", "/en/converter/": "swap",
             "/ru/konverter/": "swap", "/yuklab-olish/": "down", "/en/download/": "down", "/klaviatura/": "key",
             "/ru/raskladka/": "key", "/klaviatura/windows/": "win", "/klaviatura/mac/": "mac",
             "/klaviatura/linux/": "linux", "/klaviatura/android/": "phone", "/klaviatura/iphone/": "phone",
             "/yangi-alifbo/": "letters", "/ru/novyy-uzbekskiy-alfavit/": "letters",
             "/eski-va-yangi-alifbo-farqi/": "table", "/kirilldan-yangi-alifboga/": "swap",
             "/yangi-alifbo-qachon/": "date", "/yangi-alifbo-qonuni/": "law", "/ru/zakon/": "law",
             "/yangi-alifbo-kompyuter/": "win", "/yangi-harflarni-yozish/": "key", "/": "letters", "/ru/": "letters",
             "/en/": "letters", "/qilingan-ishlar/": "check"}


def icon(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def icon_for(title):
    t = strip_tags(title)
    return next((i for rx, i in ICON_RULES if rx.search(t)), "info")


def fold_sections(body, mode):
    """Maqola bo'limlari -> <details>: sahifa ochilganda sarlavhalar ro'yxati, matn bosilganda. Matn HTML'da qoladi
    (qidiruv tizimi va Ctrl+F uchun). mode "h2" — <h2> bo'limlari (birinchisi ochiq), "h3" — savollar (<h3>)."""
    tag = mode
    parts = re.split(rf"(?m)^(?=      <(?:h2|{tag})\b|      <div class=\"dc-cta\")", body)
    res, first = [], True
    for p in parts:
        m = re.match(rf"      <{tag}([^>]*)>(.*?)</{tag}>\n?(.*)\Z", p, re.S)
        if not m:
            res.append(p)
            continue
        attrs, title, rest = m[1], m[2], m[3]
        sid = re.search(r'\sid="([^"]+)"', attrs)
        attrs = re.sub(r'\sid="[^"]+"', "", attrs)
        res.append(f'      <details class="dc-sec"{f" id={chr(34)}{sid[1]}{chr(34)}" if sid else ""}{" open" if first and tag == "h2" else ""}>'
                   f'<summary><{tag}{attrs}>{title}</{tag}></summary>\n      <div class="dc-sec__body">\n{rest.rstrip()}\n      </div></details>\n')
        first = False
    return "".join(res)


def decorate(body):
    """<details class="dc-sec"> sarlavhasiga ikonka va strelka; data-ico="nom" — aniq ikonka; [[i:nom]] — ikonka."""
    def rep(m):
        head, title = m[1], m[2]
        d = re.search(r'\sdata-ico="([a-z]+)"', head)
        name = d[1] if d else icon_for(title)
        head = re.sub(r'\sdata-ico="[a-z]+"', "", head)
        return (f'{head}<summary><span class="dc-ico">{icon(name)}</span>{title}'
                '<svg class="dc-sec__chev" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9.5l6 6 6-6"/></svg></summary>')
    body = re.sub(r'(<details class="dc-sec"[^>]*>)<summary>(.*?)</summary>', rep, body, flags=re.S)
    return re.sub(r"\[\[i:([a-z]+)\]\]", lambda m: icon(m[1]), body)


def read_page(path):
    raw = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"---json\n(.*?)\n---\n(.*)\Z", raw, re.S)
    if not m:
        fail(f"{path}: boshida ---json ... --- meta yo'q")
    try:
        meta = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        fail(f"{path}: meta JSON xato: {e}")
    meta["body"] = m.group(2)
    meta["src"] = path.relative_to(ROOT).as_posix()
    for k in ("slug", "lang", "title", "description", "h1", "updated"):
        if not meta.get(k):
            fail(f"{path}: meta.{k} yo'q")
    if meta["lang"] not in UI:
        fail(f"{path}: lang {meta['lang']}")
    if not meta["slug"].startswith("/") or not meta["slug"].endswith("/"):
        fail(f"{path}: slug /.../ ko'rinishida bo'lsin: {meta['slug']}")
    return meta


def subst(text, ctx):
    def rep(m):
        k = m.group(1)
        if k not in ctx:
            fail(f"noma'lum o'zgaruvchi {{{{{k}}}}}")
        return str(ctx[k])
    return re.sub(r"\{\{(\w+)\}\}", rep, text)


def esc(s):
    return html.escape(s, quote=True)


# sarlavhadagi "Yuklab olish" tugmasi qaysi sahifaga olib boradi
DL_PAGE = {"uz": "/yuklab-olish/", "ru": "/yuklab-olish/", "en": "/en/download/"}

def strip_tags(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def faq_items(body):
    """<h2 data-faq>Savol</h2> dan keyingi birinchi <p> — javob."""
    return [(strip_tags(m.group(1)), strip_tags(m.group(2)))
            for m in re.finditer(r"<h[23][^>]*\bdata-faq\b[^>]*>(.*?)</h[23]>\s*"
                                 r"(?:</summary>\s*<div class=\"dc-sec__body\">\s*)?<p[^>]*>(.*?)</p>", body, re.S)]


def og_path(slug):
    name = "index" if slug == "/" else slug.strip("/").replace("/", "-")
    # yangi sahifa qo'shilib og.cjs yurgizilmasa ijtimoiy tarmoq/Telegram ko'rinishi 404 rasm berardi
    if not (WEB / "og" / f"{name}.png").is_file():
        sys.exit(f"build: web/og/{name}.png yo'q — tools/site/og.cjs ni yurgizing ({slug})")
    return f"/og/{name}.png"


def software_app(ctx):
    return {
        "@type": "SoftwareApplication", "@id": SITE + "/#app", "name": "bitg",
        "description": "Oʻzbek matnini yozish paytida 2026-yilgi yangi lotin alifbosiga (Ö, Ğ, Ş, Ç) avtomatik "
                       "oʻgiradi. Inglizcha soʻz, havola va kodga tegmaydi, Backspace bilan qaytariladi, internetsiz ishlaydi.",
        "applicationCategory": "UtilitiesApplication", "operatingSystem": "Windows 10, Windows 11, Ubuntu 22.04+, Debian 12+, macOS 11+",
        "softwareVersion": ctx["version"], "fileSize": ctx["msiSizeMb"] + " MB",
        "downloadUrl": SITE + ctx["msiUrl"], "installUrl": SITE + "/yuklab-olish/",
        "isAccessibleForFree": True, "license": "https://github.com/dtwinuz/bitg#litsenziya",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "UZS"},
        "publisher": {"@id": SITE + "/#org"},
    }


def sitewide():
    return [
        {"@type": "Organization", "@id": SITE + "/#org", "name": "bitg", "url": SITE + "/",
         "logo": SITE + "/logo-512.png",
         "description": "bitg — yozayotganingizda oʻzbek matnini 2026-yilgi yangi alifboga (ö ğ ş ç) avtomatik "
                        "oʻgiradigan bepul, ochiq kodli dastur.",
         "sameAs": ["https://github.com/dtwinuz/bitg", "https://t.me/bitguz", "https://t.me/bitguzbot", "https://t.me/bitgtech"]},
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "bitg",
         "alternateName": ["bitg.uz", "bitg — yangi alifbo"],
         "inLanguage": ["uz", "ru", "en"], "publisher": {"@id": SITE + "/#org"}},
    ]


def breadcrumb(meta, by_slug, ctx):
    lang = meta["lang"]
    home = HOME[lang]
    out = [(home, "bitg")]
    if meta["slug"] == home:
        return out
    parts = meta["slug"].strip("/").split("/")
    if lang in ("ru", "en"):
        parts = parts[1:]
    acc = home
    for p in parts:
        acc = acc + p + "/"
        page = by_slug.get(acc)
        if page:
            out.append((acc, subst(page.get("crumb") or strip_tags(page["h1"]), ctx)))
    return out


def jsonld(meta, by_slug, ctx):
    slug, lang = meta["slug"], meta["lang"]
    graph = sitewide()
    schema = meta.get("schema", [])
    if "SoftwareApplication" in schema:
        graph.append(software_app(ctx))
    if "Article" in schema:
        graph.append({
            "@type": "Article", "headline": strip_tags(subst(meta["h1"], ctx)),
            "description": subst(meta["description"], ctx), "inLanguage": lang,
            "datePublished": meta.get("published", meta["updated"]), "dateModified": meta["updated"],
            "author": {"@id": SITE + "/#org"}, "publisher": {"@id": SITE + "/#org"},
            "mainEntityOfPage": SITE + slug, "image": SITE + og_path(slug)})
    if "FAQPage" in schema:
        qa = faq_items(subst(meta["body"], ctx))
        if not qa:
            fail(f"{meta['src']}: FAQPage, lekin data-faq sarlavha yo'q")
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]})
    crumbs = breadcrumb(meta, by_slug, ctx)
    if len(crumbs) > 1:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + s} for i, (s, n) in enumerate(crumbs)]})
    text = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    return text.replace("</", "<\\/")


def render(meta, ctx, by_slug, alt_groups):
    lang, slug = meta["lang"], meta["slug"]
    ui = UI[lang]
    url = SITE + slug
    body = subst(meta["body"], ctx)
    title = subst(meta["title"], ctx)
    desc = subst(meta["description"], ctx)
    h1 = subst(meta["h1"], ctx)
    og_title = subst(meta.get("og_title", title), ctx)
    og_desc = subst(meta.get("og_description", desc), ctx)
    if len(strip_tags(title)) > 65:
        print(f"ogohlantirish: {slug} title {len(title)} belgi", file=sys.stderr)
    if not 110 <= len(desc) <= 170:
        print(f"ogohlantirish: {slug} description {len(desc)} belgi", file=sys.stderr)
    if body.count("<h1") or h1.count("<h1"):
        fail(f"{meta['src']}: tanada <h1> bo'lmasin (shablon qo'yadi)")

    grp = meta.get("alt")
    langs = alt_groups.get(grp, {}) if grp else {}
    hreflang = ""
    if len(langs) > 1:
        rows = [f'<link rel="alternate" hreflang="{l}" href="{SITE}{s}">' for l, s in sorted(langs.items())]
        rows.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}{langs.get("uz") or slug}">')
        hreflang = "\n".join(rows)

    crumbs = breadcrumb(meta, by_slug, ctx)
    crumbs_html = ""
    if len(crumbs) > 1:
        items = [f'<li aria-current="page">{esc(n)}</li>' if i == len(crumbs) - 1 else f'<li><a href="{s}">{esc(n)}</a></li>'
                 for i, (s, n) in enumerate(crumbs)]
        crumbs_html = f'<nav class="dc-crumbs" aria-label="{ui["crumbs"]}"><ol>{"".join(items)}</ol></nav>'

    if meta.get("fold", "h2") and not meta.get("full"):
        body = fold_sections(body, meta.get("fold", "h2"))
    body = decorate(body)
    ico_html = (f'<span class="dc-ico dc-ico--page">{icon(PAGE_ICON[slug])}</span>' if slug in PAGE_ICON else "")

    lead_html = f'<p class="dc-lead">{subst(meta["lead"], ctx)}</p>' if meta.get("lead") else ""

    src_html = ""
    if meta.get("sources"):
        li = "".join(f'<li><a href="{esc(s["url"])}" rel="noopener" data-no-conv>{esc(s["title"])}</a>'
                     + (f' — {esc(s["note"])}' if s.get("note") else "") + "</li>" for s in meta["sources"])
        src_html = (f'<section class="dc-sources" aria-labelledby="dc-src-h"><h2 id="dc-src-h">{ui["sources"]}</h2>'
                    f'<ol>{li}</ol></section>')

    rel = [s for s in meta.get("links", []) if s in by_slug and s != slug and not by_slug[s].get("manual")]
    missing = [s for s in meta.get("links", []) if s not in by_slug]
    if missing:
        print(f"eslatma: {slug} bog'liq havolalar hali yo'q: {', '.join(missing)}", file=sys.stderr)
    rel_html = ""
    if rel:
        cards = "".join(
            f'<a class="dc-rel__card" href="{s}"><span class="dc-ico">{icon(PAGE_ICON.get(s, "doc"))}</span>'
            f'<b>{esc(strip_tags(subst(by_slug[s].get("crumb") or by_slug[s]["h1"], ctx)))}</b></a>' for s in rel)
        rel_html = (f'<section class="dc-rel" aria-labelledby="dc-rel-h"><h2 id="dc-rel-h">{ui["related"]}</h2>'
                    f'<div class="dc-rel__grid">{cards}</div></section>')

    upd = (f'<p class="dc-updated">{ui["updated"]}: <time datetime="{meta["updated"]}">'
           f'{human_date(meta["updated"], lang)}</time></p>') if not meta.get("no_updated") else ""

    abc_html = ""
    if lang == "uz":
        abc_html = (f'<div class="bg-seg" role="group" aria-label="{ui["abc"]}" data-no-conv>'
                    f'<button type="button" class="bg-seg__b" data-abc="new" aria-pressed="false">{ui["new"]}</button>'
                    f'<button type="button" class="bg-seg__b" data-abc="old" aria-pressed="true">{ui["old"]}</button></div>')

    lang_html = ""
    if len(langs) > 1:
        names = {"uz": "UZ", "ru": "RU", "en": "EN"}
        order = sorted(langs.items(), key=lambda kv: ["uz", "ru", "en"].index(kv[0]))
        lang_html = (f'<div class="dc-langs" role="group" aria-label="{ui["langs"]}" data-no-conv>' + "".join(
            f'<a href="{s}" hreflang="{l}" lang="{l}"' + (' aria-current="true"' if s == slug else "") + f'>{names[l]}</a>'
            for l, s in order) + "</div>")

    nav = "\n      ".join(
        f'<a href="{h}"' + (' aria-current="page"' if h == slug else "") + f'>{esc(n)}</a>' for h, n in ui["nav_items"])

    foot_cols = "".join(
        f'<div class="dc-foot__col"><h2>{esc(t)}</h2><ul>' + "".join(
            f'<li><a href="{h}"' + (' rel="noopener"' if h.startswith("http") else "") + f'>{esc(n)}</a></li>'
            for h, n in items) + "</ul></div>" for t, items in ui["foot_cols"])

    wasm_attr = ' data-wasm="1"' if meta.get("wasm") else ""
    # dl.js: tizimni aniqlash va rahmat sahifasi (yuklab olish sahifalari)
    dl_js = '<script src="/dl.js" defer></script>\n' if meta.get("dl") else ""
    robots = '<meta name="robots" content="noindex">\n' if meta.get("noindex") else ""
    # pwa: konvertorni ilova qilib o'rnatish (PWA / Microsoft Store MSIX) — web/pwa.js + web/sw.js
    if meta.get("pwa"):
        robots += '<link rel="manifest" href="/konvertor.webmanifest">\n'
        dl_js += '<script src="/pwa.js" defer></script>\n'
    # assets: sahifaga xos web/<nom>.css va web/<nom>.js (masalan /qilingan-ishlar/ -> "ishlar")
    page_css = ""
    if meta.get("assets"):
        name = meta["assets"]
        if not re.fullmatch(r"[a-z0-9-]+", name) or not (WEB / f"{name}.css").exists() or not (WEB / f"{name}.js").exists():
            fail(f"{meta['src']}: assets '{name}' uchun web/{name}.css va web/{name}.js kerak")
        page_css = f'<link rel="stylesheet" href="/{name}.css">\n'
        dl_js += f'<script src="/{name}.js" defer></script>\n'
    article_cls = "dc-article" + (" dc-article--full" if meta.get("full") else
                                  " dc-article--wide" if meta.get("wide") else "")
    dl_btn = "" if slug == DL_PAGE[lang] else \
        f'<a class="bg-btn bg-btn--pri bg-btn--sm bg-hide-sm" href="{DL_PAGE[lang]}">{ui["dl"]}</a>'
    home = HOME[lang]
    og_type = "website" if slug in HOME.values() else "article"
    # 404 har qanday yo'q manzilda beriladi: /404/ ning o'zi 404, shuning uchun canonical yo'q, rasm umumiy
    canonical = "" if slug == "/404/" else f'<link rel="canonical" href="{url}">\n'
    og_image = "/og.png" if slug == "/404/" else og_path(slug)

    return f"""<!doctype html>
<html lang="{LANG_HTML[lang]}" data-v=""{wasm_attr}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}<meta name="theme-color" content="#f6f6f3" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1117" media="(prefers-color-scheme: dark)">
{canonical}{hreflang}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="bitg">
<meta property="og:title" content="{esc(og_title)}">
<meta property="og:description" content="{esc(og_desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{OG_LOCALE[lang]}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/doc.css">
{page_css}<script src="/theme.js"></script>
<script type="application/ld+json">
{jsonld(meta, by_slug, ctx)}
</script>
</head>
<body class="dc">
<a class="bg-skip" href="#dc-main">{ui["skip"]}</a>

<header class="bg-head" id="bg-head">
  <div class="bg-wrap bg-head__in">
    <a class="bg-brand" href="{home}" aria-label="bitg — {ui["home"]}">
      {BRAND_SVG}
      <span>bitg</span>
    </a>
    <nav class="bg-nav dc-nav" id="dc-nav" aria-label="{ui["nav"]}">
      {nav}
    </nav>
    <div class="bg-head__end">
      {lang_html}
      {abc_html}
      <button type="button" class="bg-icon" id="bg-theme" aria-label="{ui["theme"]}">{ICON_THEME}</button>
      <a class="bg-icon bg-hide-sm" href="https://github.com/dtwinuz/bitg" aria-label="{ui["gh"]}" rel="noopener">{ICON_GH}</a>
      {dl_btn}
      <button type="button" class="bg-icon dc-menu" id="dc-menu" aria-controls="dc-nav" aria-expanded="false" aria-label="{ui["nav"]}">{ICON_MENU}</button>
    </div>
  </div>
</header>

<main id="dc-main">
  <div class="bg-wrap">
    <article class="{article_cls}">
      {crumbs_html}
      <div class="dc-title">{ico_html}<h1>{h1}</h1></div>
      {lead_html}
{body}
      {upd}
      {src_html}
    </article>
    {rel_html}
  </div>
</main>

<footer class="bg-foot dc-foot">
  <div class="bg-wrap">
    <div class="dc-foot__cols">{foot_cols}</div>
    <div class="bg-foot__in">
      <a class="bg-brand" href="{home}" aria-label="bitg">{BRAND_SVG}<span>bitg</span></a>
      <span class="bg-foot__txt">{ui["foot_lic"]} · <a href="https://github.com/dtwinuz/bitg" data-no-conv>github.com/dtwinuz/bitg</a></span>
      <span class="bg-foot__txt">Telegram: <a href="https://t.me/bitguz" rel="noopener" data-no-conv>@bitguz</a> · bot: <a href="https://t.me/bitguzbot" rel="noopener" data-no-conv>@bitguzbot</a></span>
      <span class="bg-foot__txt">{ui["foot_sup"]}: <a href="https://wonmor.io" rel="noopener" data-no-conv>wonmortech</a></span>
    </div>
  </div>
</footer>
<script src="/page.js" defer></script>
<script src="/metrika.js" async></script>
{dl_js}</body>
</html>
"""


REDESIGN_SHOTS = {f"{n}.jpg": ROOT / "docs" / "screenshots" / f"{n}.jpg" for n in
                  ("home", "try", "text", "rules", "keyboard", "apps", "dictionary", "news", "feedback")}
REDESIGN_SHOTS["ext-popup.png"] = ROOT / "extension" / "store-assets" / "shot-1-popup.png"
REDESIGN_SHOTS["ext-selection.png"] = ROOT / "extension" / "store-assets" / "shot-2-selection.png"


def redesign(out, v):
    """redesign.bitg.uz (web/redesign/, deploy/Caddyfile host qoidasi): __V__ -> kesh versiyasi, haqiqiy
    skrinshotlar docs/ va extension/ dan nusxalanadi (repoda ikki marta saqlanmaydi)."""
    page = out / "redesign" / "index.html"
    if not page.exists():
        return
    page.write_text(page.read_text(encoding="utf-8").replace("__V__", v or "dev"), encoding="utf-8", newline="\n")
    shots = out / "redesign" / "shots"
    shots.mkdir(exist_ok=True)
    for name, src in REDESIGN_SHOTS.items():
        if not src.exists():
            raise SystemExit(f"build: redesign skrinshoti yo'q: {src.relative_to(ROOT)}")
        shutil.copyfile(src, shots / name)


def _demo_plain(s):
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s).replace("**", "").replace("`", "").strip()


def _demo_news(md):
    """demo/build.mjs news() bilan bir xil: NEWS.md -> updates.rs news_json tuzilmasi."""
    versions = []
    for line in md.splitlines():
        if line.startswith("## "):
            v, _, d = line[3:].partition("—")
            versions.append({"version": v.strip(), "date": d.strip(), "groups": []})
        elif line.startswith("### ") and versions:
            title = line[4:].strip()
            kind = {"yangi": "new", "yaxshilandi": "better", "tuzatildi": "fixed"}.get(title.lower(), "other")
            versions[-1]["groups"].append({"kind": kind, "title": title, "items": []})
        elif line.startswith("- ") and versions and versions[-1]["groups"]:
            m = re.match(r"^\*\*(.+?)\*\*(.*)$", line[2:])
            item = {"lead": _demo_plain(m[1]), "text": _demo_plain(m[2])} if m else {"lead": "", "text": _demo_plain(line[2:])}
            versions[-1]["groups"][-1]["items"].append(item)
    return versions


def redesign_demo(out, v):
    """redesign.bitg.uz/demo/: demo/build.mjs dagi brauzer demosi (haqiqiy sozlamalar oynasi + mock IPC + haqiqiy
    yadro), lekin sayt CSP'siga mos: inline <style>/<script>/style="" alohida fayllarga chiqariladi.
    Oyna manbasi (crates/bitg-settings/src/ui.html) o'zgarmaydi."""
    dest = out / "redesign" / "demo"
    if not (out / "redesign").exists():
        return
    ui = (ROOT / "crates" / "bitg-settings" / "src" / "ui.html").read_text(encoding="utf-8")
    if ui.count("<style>") != 1 or ui.count("<script>") != 1:
        raise SystemExit("build: ui.html da bitta <style> va bitta <script> kutilgan")
    head, rest = ui.split("<style>")
    css, rest = rest.split("</style>")
    body, rest = rest.split("<script>")
    js, tail = rest.split("</script>")

    # style="..." -> .dm-sN klassi (CSP style-src 'self' inline atributni bloklaydi)
    rules = {}

    def unstyle(m):
        tag, attrs = m[1], m[2]
        sm = re.search(r'\sstyle="([^"]*)"', attrs)
        decl = sm[1].strip().rstrip(";")
        cls = rules.setdefault(decl, f"dm-s{len(rules) + 1}")
        attrs = attrs[:sm.start()] + attrs[sm.end():]
        if re.search(r'\sclass="', attrs):
            attrs = re.sub(r'\sclass="([^"]*)"', lambda c: f' class="{c[1]} {cls}"', attrs, count=1)
        else:
            attrs += f' class="{cls}"'
        return f"<{tag}{attrs}>"

    body = re.sub(r"<([a-zA-Z][a-zA-Z0-9]*)(\s[^>]*?\sstyle=\"[^\"]*\"[^>]*)>", unstyle, body)
    body = re.sub(r"<([a-zA-Z][a-zA-Z0-9]*)(\sstyle=\"[^\"]*\"[^>]*)>", unstyle, body)
    if re.search(r"\sstyle=\"|\son[a-z]+=", body):
        raise SystemExit("build: ui.html da CSP'ga mos kelmaydigan inline atribut qoldi")
    css += "\n/* redesign demo: ui.html dagi style=\"\" atributlari */\n"
    css += "".join(f".{c}{{{d}}}\n" for d, c in rules.items())

    cargo = (ROOT / "Cargo.toml").read_text(encoding="utf-8")
    fixture = json.loads((ROOT / "demo" / "fixtures" / "layouts.json").read_text(encoding="utf-8"))
    data = {
        "version": re.search(r'^version = "(.+)"', cargo, re.M)[1],
        "layouts": fixture["layouts"],
        "default_apps": fixture["default_apps"],
        "news": _demo_news((ROOT / "NEWS.md").read_text(encoding="utf-8")),
    }
    ipc = (ROOT / "demo" / "mock-ipc.js").read_text(encoding="utf-8")
    if ipc.count('fetch("bitg_core.wasm")') != 2:
        raise SystemExit("build: demo/mock-ipc.js da wasm yo'li o'zgargan")
    ipc = ipc.replace('fetch("bitg_core.wasm")', 'fetch("/bitg_core.wasm")')

    q = f"?v={v or 'dev'}"
    head = head.replace("<title>bitg</title>", f"""<title>bitg demo · sozlamalar oynasi</title>
<meta name="description" content="bitg sozlamalar oynasi brauzerda: haqiqiy yadro, namuna ma'lumotlar.">
<meta name="robots" content="noindex, nofollow">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/redesign/demo/ui.css{q}">
<link rel="stylesheet" href="/redesign/demo/demo.css{q}">""")
    pill = """<div class="demo-pill" role="note">Demo · namuna ma'lumotlar, qayta yuklanganda tiklanadi
  <a href="/">Bosh sahifa</a><a href="https://bitg.uz/yuklab-olish/">Yuklab olish</a></div>
<div class="demo-toast" id="demoToast" role="status" aria-live="polite"></div>
"""
    scripts = (f'<script src="/redesign/demo/data.js{q}"></script>\n'
               f'<script src="/redesign/demo/mock-ipc.js{q}"></script>\n'
               f'<script src="/redesign/demo/ui.js{q}"></script>\n')
    dest.mkdir(parents=True, exist_ok=True)
    w = lambda name, text: (dest / name).write_text(text, encoding="utf-8", newline="\n")
    w("index.html", head + body + scripts + pill + tail.lstrip("\n"))
    w("ui.css", css.strip("\n") + "\n")
    w("ui.js", js.strip("\n") + "\n")
    w("data.js", "window.__BITG_DEMO__ = " + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + ";\n")
    w("mock-ipc.js", ipc)
    shutil.copyfile(ROOT / "demo" / "demo.css", dest / "demo.css")


def version_assets(text, v):
    if not v:
        return text
    text = re.sub(r'(src|href)="(/?[a-z0-9.\-]+\.(?:js|css))"', lambda m: f'{m.group(1)}="{m.group(2)}?v={v}"', text)
    return text.replace('data-v=""', f'data-v="{v}"')


def pacman_section(fpr_spaced):
    """bitg.uz/arch ko'rsatmasi ({{pacmanSection}}); ombor yig'ilmagan bo'lsa bo'sh (ishlamaydigan buyruq berilmaydi)."""
    fpr = fpr_spaced.replace(" ", "")
    return f'''<details class="dc-sec" id="pacman" data-ico="terminal"><summary><h3>Arch Linux: pacman</h3></summary><div class="dc-sec__body">
      <p>Arch, Manjaro va EndeavourOS uchun. Bir marta ulang — keyingi versiyalar <code data-no-conv>sudo pacman -Syu</code> bilan keladi. Paket va ombor bazasi bizning kalitimiz bilan imzolangan; pacman imzosi mos kelmagan faylni o‘rnatmaydi.</p>
      <pre><code data-no-conv>curl -fsSL https://bitg.uz/arch/bitg.asc | sudo pacman-key --add -
sudo pacman-key --lsign-key {fpr}
printf '\\n[bitg]\\nServer = https://bitg.uz/arch/$arch\\n' | sudo tee -a /etc/pacman.conf
sudo pacman -Sy bitg
ibus restart</code></pre>
      <p>Fcitx5 uchun: <code data-no-conv>sudo pacman -S fcitx5-bitg</code>. Kalit apt ombori bilan bir xil, izi: <code data-no-conv>{fpr_spaced}</code>. Omborni olib tashlash: <code data-no-conv>/etc/pacman.conf</code> dan <code data-no-conv>[bitg]</code> bo‘limini o‘chiring va <code data-no-conv>sudo pacman-key --delete {fpr}</code>.</p></div></details>'''


def channels_html(oses, arch_repo=False):
    """CHANNELS -> yuklab olish sahifasida shu tizimning «bitta buyruq» ro'yxati ({{pkgWin}}, {{pkgMac}}, {{pkgLinux}})."""
    rows = []
    for c in CHANNELS:
        if c["os"] not in oses:
            continue
        if c.get("arch_repo"):
            # ombor hali yo'q: #pacman bo'limi ham chiqmaydi, holat havolasi relizlar sahifasiga
            c = dict(c, live=arch_repo, url=c["url"] if arch_repo else RELEASES)
        cmd, url = html.escape(c["cmd"]), html.escape(c["url"])
        ext = "" if url.startswith("#") else ' rel="noopener"'
        if c["live"]:
            note = f' <a class="dc-pm__note" href="{url}"{ext}>{html.escape(c["note"])}</a>' if c.get("note") else ""
            tail = (f'<button type="button" class="dc-copy" data-copy-text="{cmd}" aria-label="Nusxalash: {cmd}">'
                    f'Nusxalash</button>')
        else:
            note = ""
            tail = f'<a class="dc-pm__soon" href="{url}"{ext}>{html.escape(c["soon"])}</a>'
        rows.append(f'<li class="dc-pm__row{"" if c["live"] else " is-soon"}">'
                    f'<span class="dc-pm__os">{html.escape(c["os"])} <span>· {html.escape(c["tool"])}</span></span>'
                    f'<code data-no-conv>{cmd}</code>{note}{tail}</li>')
    return '<ul class="dc-pm">' + "".join(rows) + "</ul>"


def msi_info(msi):
    if not msi.exists():
        fail(f"MSI topilmadi: {msi} (--msi)")
    data = msi.read_bytes()
    mb = len(data) / (1024 * 1024)
    return {"msiName": msi.name, "msiUrl": f"/download/{msi.name}", "sha256": hashlib.sha256(data).hexdigest(),
            "msiSizeMb": f"{mb:.1f}", "msiSizeUz": f"{mb:.1f}".replace(".", ",")}


def pkg_info(path, key):
    """Linux/macOS paketi: {key}Name/Url/Sha/SizeUz (masalan debName, fcitxSha, macSizeUz)."""
    if not path.exists():
        fail(f"paket topilmadi: {path} (GitHub Release'dan dist/ ga yuklang)")
    data = path.read_bytes()
    kb = len(data) / 1024
    size = f"{kb / 1024:.1f} MB".replace(".", ",") if kb >= 1024 else f"{kb:.0f} KB"
    return {key + "Name": path.name, key + "Url": f"/download/{path.name}",
            key + "Sha": hashlib.sha256(data).hexdigest(), key + "SizeUz": size}


RELEASES = "https://github.com/dtwinuz/bitg/releases"
NOTES_MAX = 6


def plain(md):
    """Markdown qatori -> oddiy matn: havola -> matni, ** va ` olib tashlanadi."""
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)
    return re.sub(r"\s+", " ", s.replace("**", "").replace("`", "")).strip()


def news_entry(text, version):
    """NEWS.md dan versiya bo'limi: (sana yoki None, birinchi NOTES_MAX band). Bo'lim yo'q — (None, [])."""
    m = re.search(rf"^## {re.escape(version)}(?:\s+[—-]\s+(\d{{4}}-\d{{2}}-\d{{2}}))?[ \t]*$", text, re.M)
    if not m:
        return None, []
    nxt = re.search(r"^## ", text[m.end():], re.M)
    body = text[m.end():m.end() + nxt.start()] if nxt else text[m.end():]
    notes = [plain(l[2:]) for l in body.splitlines() if l.startswith("- ")]
    return m.group(1), [n for n in notes if n][:NOTES_MAX]


def update_manifest(version, msi, news_text, today):
    """Ilovalar avto-yangilanishi uchun update/stable.json. URL — GitHub Release'dagi asl fayl (ilova faqat
    shu prefiksga ruxsat beradi), sha256 — shu MSI'dan. MSI nomi reliz nomiga mos kelmasa — None (yozilmaydi)."""
    name = f"bitg-{version}-x64.msi"
    if msi.name != name or not msi.exists():
        return None
    data = msi.read_bytes()
    date, notes = news_entry(news_text, version)
    return {
        "version": version,
        "date": date or today,
        "notes": notes,
        "page": f"{RELEASES}/tag/v{version}",
        "windows": {"url": f"{RELEASES}/download/v{version}/{name}",
                    "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)},
    }


def older_versions(paths, latest, news_text, today):
    """Oldingi relizlar (ilovada foydalanuvchi tanlashi uchun), yangisi birinchi. Nomi noto'g'ri fayl — xato."""
    out = []
    for p in paths:
        m = re.fullmatch(r"bitg-(\d+\.\d+\.\d+)-x64\.msi", p.name)
        if not m or not p.exists():
            raise SystemExit(f"build: oldingi MSI yaroqsiz: {p}")
        if m[1] != latest:
            out.append(update_manifest(m[1], p, news_text, today))
    return sorted(out, key=lambda e: tuple(map(int, e["version"].split("."))), reverse=True)


# ---------- /qilingan-ishlar/: tools/site/ishlar.json -> {{ishlar*}} bo'laklari ----------
ISHLAR = ROOT / "tools" / "site" / "ishlar.json"
ISH_STATUS = {"live": "Jonli", "review": "Ko‘rib chiqilmoqda", "waiting": "Kutilmoqda", "ready": "Tayyor"}
UZ_MONTHS = ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"]
UZ_WEEK = ["dushanba", "seshanba", "chorshanba", "payshanba", "juma", "shanba", "yakshanba"]


def num_uz(v, dec=0):
    s = f"{v:,.{dec}f}".replace(",", " ").replace(".", ",")
    return s


def ishlar_ctx(data):
    """ishlar.json -> HTML bo'laklari. Har raqam JSON'dagi manba bilan; inline style yo'q (CSP)."""
    e = html.escape
    out = {}

    # KPI qatori
    li = []
    for k in data["kpi"]:
        dec = k.get("dec", 0)
        lbl = e(k["label"])
        if k.get("href"):
            lbl = f'<a href="{e(k["href"])}" rel="noopener">{lbl}</a>'
        li.append(f'<li><span class="nt-kpi__v"><span data-count="{k["v"]}" data-dec="{dec}">{num_uz(k["v"], dec)}</span>'
                  f'<small>{e(k.get("unit", ""))}</small></span><span class="nt-kpi__l">{lbl}</span></li>')
    out["ishlarKpi"] = '<ul class="nt-kpi">' + "".join(li) + "</ul>"

    # aniqlik halqalari (pathLength=100: stroke-dashoffset = 100 - foiz)
    li = []
    for r in data["rings"]:
        off = f"{100 - r['v']:.2f}"
        li.append(f'<li><svg class="nt-ring" viewBox="0 0 92 92" aria-hidden="true"><circle class="nt-ring__bg" cx="46" cy="46" r="40"/>'
                  f'<circle class="nt-ring__fg" cx="46" cy="46" r="40" pathLength="100" stroke-dasharray="100" stroke-dashoffset="{off}" data-off="{off}"/></svg>'
                  f'<div><b><span data-count="{r["v"]}" data-dec="2">{num_uz(r["v"], 2)}</span> %</b><span>{e(r["label"])}</span></div></li>')
    out["ishlarRings"] = '<ul class="nt-rings" data-anim>' + "".join(li) + "</ul>"

    # resurs ustunlari (logarifmik emas: qiymat / maksimum)
    blocks = []
    for b in data["bars"]:
        mx = max(r["v"] for r in b["rows"])
        rows = []
        for r in b["rows"]:
            w = max(r["v"] / mx * 100, 0.6)
            cls = "nt-bars__row is-us" if r.get("us") else "nt-bars__row"
            rows.append(f'<div class="{cls}"><span class="nt-bars__name" data-no-conv>{e(r["name"])}<small>{e(r.get("note", ""))}</small></span>'
                        f'<svg viewBox="0 0 100 14" preserveAspectRatio="none" aria-hidden="true"><rect class="nt-grow nt-grow--x" x="0" y="2" height="10" rx="2" width="{w:.2f}"/></svg>'
                        f'<span class="nt-bars__val">{e(r["label"])}</span></div>')
        blocks.append(f'<div class="nt-bars" data-anim><h3>{e(b["title"])}</h3>' + "".join(rows) + "</div>")
    out["ishlarBars"] = "".join(blocks)

    # 7 kunlik jurnal: commit ustuni + PR ustuni + reliz belgilari
    days = data["days"]
    W, H, top, base = 1000, 300, 108, 250  # tepada 3 tagacha reliz belgisi uchun joy
    mx = max(max(d["commits"], d["prs"]) for d in days)
    col = W / len(days)
    bw = min(34, col * 0.28)
    parts = [f'<line class="nt-d__base" x1="0" y1="{base}" x2="{W}" y2="{base}"/>']
    for i, d in enumerate(days):
        cx = col * i + col / 2
        for j, (key, cls) in enumerate((("commits", "nt-d__bar"), ("prs", "nt-d__bar nt-d__bar--pr"))):
            h = d[key] / mx * (base - top)
            x = cx - bw - 3 if j == 0 else cx + 3
            if d[key]:
                parts.append(f'<rect class="{cls} nt-grow nt-grow--y" x="{x:.1f}" y="{base - h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="3"/>')
            parts.append(f'<text class="nt-d__num nt-fade" x="{x + bw / 2:.1f}" y="{base - h - 8:.1f}" text-anchor="middle">{d[key]}</text>')
        dd = dt.date.fromisoformat(d["date"])
        parts.append(f'<text class="nt-d__day" x="{cx:.1f}" y="{base + 24}" text-anchor="middle">{dd.day} {UZ_MONTHS[dd.month - 1][:3]}</text>')
        for k, tag in enumerate(d.get("releases", [])):
            y = 10 + k * 26
            parts.append(f'<g class="nt-d__pin nt-fade"><line x1="{cx:.1f}" y1="{y + 20}" x2="{cx:.1f}" y2="{base}"/>'
                         f'<rect x="{cx - 30:.1f}" y="{y}" width="60" height="20" rx="4"/>'
                         f'<text x="{cx:.1f}" y="{y + 14}" text-anchor="middle">{e(tag)}</text></g>')
    tc, tp = sum(d["commits"] for d in days), sum(d["prs"] for d in days)
    out["ishlarDays"] = (f'<figure class="nt-days" data-anim><svg viewBox="0 0 {W} {H}" role="img" aria-label="'
                         f'{len(days)} kunda {tc} commit va {tp} ta birlashtirilgan PR; kunma-kun ustunlar">' + "".join(parts) + "</svg></figure>")

    # qayerda bor
    li = []
    for c in data["channels"]:
        name = e(c["name"])
        name = f'<a href="{e(c["url"])}" rel="noopener">{name}</a>' if c.get("url") else f'<span class="nt-ch__n">{name}</span>'
        li.append(f'<li><span>{name}<small>{e(c.get("note", ""))}</small></span>'
                  f'<span class="nt-st nt-st--{c["status"]}">{ISH_STATUS[c["status"]]}</span></li>')
    out["ishlarChannels"] = '<ul class="nt-ch">' + "".join(li) + "</ul>"
    cnt = {s: sum(1 for c in data["channels"] if c["status"] == s) for s in ISH_STATUS}
    out["ishlarChLive"], out["ishlarChReview"], out["ishlarChWait"] = cnt["live"], cnt["review"], cnt["waiting"] + cnt["ready"]

    # to'liq ro'yxat: kun bo'yicha guruh, filtr tugmalari
    items = sorted(data["items"], key=lambda x: x["date"])
    cats = data["cats"]
    for it in items:
        if it["category"] not in cats or it["status"] not in ISH_STATUS:
            fail(f"ishlar.json: noma'lum category/status: {it}")
    by_day = {}
    for it in items:
        by_day.setdefault(it["date"], []).append(it)
    chips = [f'<button type="button" class="nt-chip" data-f="cat" data-v="all" aria-pressed="true">Hammasi <span>{len(items)}</span></button>']
    for k, name in cats.items():
        n = sum(1 for i in items if i["category"] == k)
        if n:
            chips.append(f'<button type="button" class="nt-chip" data-f="cat" data-v="{k}" aria-pressed="false">{e(name)} <span>{n}</span></button>')
    stc = [f'<button type="button" class="nt-chip" data-f="st" data-v="all" aria-pressed="true">Har qanday holat</button>']
    for k, name in ISH_STATUS.items():
        n = sum(1 for i in items if i["status"] == k)
        if n:
            stc.append(f'<button type="button" class="nt-chip" data-f="st" data-v="{k}" aria-pressed="false">{name} <span>{n}</span></button>')
    tools = (f'<div class="nt-tools" hidden><div class="nt-tools__row" role="group" aria-label="Yo‘nalish">{"".join(chips)}</div>'
             f'<div class="nt-tools__row"><input class="nt-search" type="search" placeholder="Qidirish: Keyman, Linux, reliz…" aria-label="Ro‘yxatdan qidirish">'
             f'<span role="group" aria-label="Holat">{"".join(stc)}</span>'
             f'<span class="nt-count" aria-live="polite" data-tpl="{{n}} ta ish">{len(items)} ta ish</span></div></div>')
    groups = []
    for day, its in sorted(by_day.items(), reverse=True):
        dd = dt.date.fromisoformat(day)
        lis = []
        for it in its:
            proof = (f'<a href="{e(it["proof_url"])}" rel="noopener" data-no-conv>{e(it.get("proof_label") or "Dalil")}</a>'
                     if it.get("proof_url") else "")
            lis.append(f'<li class="nt-it" data-cat="{it["category"]}" data-st="{it["status"]}"><h3>{e(it["title_uz"])}</h3>'
                       f'<span class="nt-st nt-st--{it["status"]}">{ISH_STATUS[it["status"]]}</span>'
                       f'<p>{e(it.get("detail_uz", ""))}</p>'
                       f'<span class="nt-it__meta"><span class="nt-cat">{e(cats[it["category"]])}</span>{proof}</span></li>')
        groups.append(f'<details class="nt-day"><summary>{icon("date")}'
                      f'<h3 class="nt-day__h">{dd.day}-{UZ_MONTHS[dd.month - 1]}<small>{UZ_WEEK[dd.weekday()]} · {len(its)} ta</small></h3></summary>'
                      f'<ul class="nt-items">{"".join(lis)}</ul></details>')
    out["ishlarLog"] = tools + '<div class="nt-log">' + "".join(groups) + '<p class="nt-empty" hidden>Bu filtr bo‘yicha ish topilmadi.</p></div>'
    out["ishlarTotal"] = len(items)
    out["ishlarLive"] = sum(1 for i in items if i["status"] == "live")
    return out


def selftest():
    news = ("# x\n\n## 0.4.0 — 2026-11-14\n\n### Yangi\n- **Lug'at.** `a=b` [sayt](https://bitg.uz) bor.\n"
            + "".join(f"- n{i}\n" for i in range(8)) + "\n## 0.3.1 — 2026-11-13\n- eski\n## 0.3.0\n- **Bir.** ikki\n")
    d, n = news_entry(news, "0.4.0")
    assert d == "2026-11-14" and len(n) == NOTES_MAX and n[0] == "Lug'at. a=b sayt bor.", (d, n)
    assert news_entry(news, "0.3.1") == ("2026-11-13", ["eski"])
    assert news_entry(news, "0.3.0") == (None, ["Bir. ikki"])
    assert news_entry(news, "0.9.0") == (None, [])
    assert news_entry(news, "0.4") == (None, [])
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        msi = Path(t) / "bitg-0.4.0-x64.msi"
        msi.write_bytes(b"abc")
        m = update_manifest("0.4.0", msi, news, "2026-01-01")
        assert m["windows"] == {"url": f"{RELEASES}/download/v0.4.0/bitg-0.4.0-x64.msi", "size": 3,
                                "sha256": hashlib.sha256(b"abc").hexdigest()}, m
        assert m["date"] == "2026-11-14" and m["page"].endswith("/tag/v0.4.0")
        assert update_manifest("0.9.0", Path(t) / "bitg-0.9.0-x64.msi", news, "2026-01-01") is None
        folded = fold_sections('      <p>a</p>\n      <h2 id="x">Linux</h2>\n      <p>b</p>\n      <h2>C</h2>\n      <p>d</p>\n'
                               '      <div class="dc-cta">\n          <h2>E</h2>\n      </div>\n', "h2")
        assert folded.count("<details") == 2 and folded.count(" open") == 1 and 'id="x" open' in folded, folded
        assert folded.index("</details>\n      <div class=\"dc-cta\"") and decorate(folded).count("dc-ico") == 2
        olds = [Path(t) / "older" / f"bitg-{n}-x64.msi" for n in ("0.9.0", "0.10.0", "0.4.0")]
        olds[0].parent.mkdir()
        for o in olds:
            o.write_bytes(b"old")
        got = [e["version"] for e in older_versions(olds, "0.4.0", news, "2026-01-01")]
        assert got == ["0.10.0", "0.9.0"], got
        other = Path(t) / "ci.msi"
        other.write_bytes(b"x")
        assert update_manifest("0.4.0", other, news, "2026-01-01") is None
        msi9 = Path(t) / "bitg-0.9.0-x64.msi"
        msi9.write_bytes(b"x")
        m = update_manifest("0.9.0", msi9, news, "2026-01-01")
        assert m["notes"] == [] and m["date"] == "2026-01-01"
    # ishlar.json: haqiqiy fayl xatosiz chiziladi, har band ro'yxatda, inline style yo'q (CSP)
    data = json.loads(ISHLAR.read_text(encoding="utf-8"))
    c = ishlar_ctx(data)
    assert c["ishlarLog"].count('class="nt-it"') == len(data["items"]) == c["ishlarTotal"], "ishlar: band soni"
    assert all((i.get("proof_url") or "https://").startswith("https://") for i in data["items"]), "ishlar: havola https emas"
    assert not any('style="' in v for v in c.values() if isinstance(v, str)), "ishlar: inline style (CSP)"
    assert num_uz(1234.5, 1) == "1 234,5" and num_uz(98.87, 2) == "98,87"
    print("build selftest: OK")


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--v", default="", help="kesh versiyasi (git sha qisqa)")
    ap.add_argument("--msi", type=Path, default=None)
    ap.add_argument("--mac-pkg", type=Path, default=None, help="Mac .pkg (standart: MSI yonidagi shu versiya)")
    ap.add_argument("--older-msi", action="append", default=[], type=Path,
                    help="oldingi reliz MSI'si (attestation tekshirilgan): stable.json `versions` ga")
    ap.add_argument("--today", default=None, help="kunlar hisobi uchun sana (standart: bugun)")
    ap.add_argument("--arch-repo", default="0", choices=("0", "1"), help="1 — bitg.uz/arch pacman ombori yig'ilgan")
    a = ap.parse_args()
    arch_repo = a.arch_repo == "1"

    version = re.search(r'^version = "(.+?)"', (ROOT / "Cargo.toml").read_text(encoding="utf-8"), re.M).group(1)
    msi = a.msi or ROOT / "dist" / f"bitg-{version}-x64.msi"
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    ctx = dict(CONFIG)
    ctx.update(msi_info(msi))
    ctx.update(pkg_info(msi.parent / f"bitg_{version}_amd64.deb", "deb"))
    ctx.update(pkg_info(msi.parent / f"fcitx5-bitg_{version}_amd64.deb", "fcitx"))
    ctx.update(pkg_info(a.mac_pkg or msi.parent / f"bitg-{version}-macos.pkg", "mac"))
    fpr = (ROOT / "deploy" / "apt" / "fingerprint.txt").read_text(encoding="utf-8").strip().upper()
    if not re.fullmatch(r"[0-9A-F]{40}", fpr):
        fail("deploy/apt/fingerprint.txt: 40 belgili barmoq izi emas")
    ctx.update({
        "aptFingerprint": " ".join(fpr[i:i + 4] for i in range(0, 40, 4)),
        "version": version,
        "daysLeft": max((dt.date.fromisoformat(CONFIG["lawDate"]) - today).days, 0),
        "buildDate": today.isoformat(),
        "pkgWin": channels_html(("Windows",)),
        "pkgMac": channels_html(("macOS",)),
        "pkgLinux": channels_html(("Ubuntu, Debian", "Arch Linux"), arch_repo),
    })
    ctx["pacmanSection"] = pacman_section(ctx["aptFingerprint"]) if arch_repo else ""
    ctx.update(ishlar_ctx(json.loads(ISHLAR.read_text(encoding="utf-8"))))
    for lg in ("Uz", "Ru", "En"):
        ctx["lawDate" + lg] = human_date(CONFIG["lawDate"], lg.lower())
        ctx["signedDate" + lg] = human_date(CONFIG["signedDate"], lg.lower())

    pages = [read_page(p) for p in sorted(PAGES.rglob("*.html"))]
    by_slug = {}
    for p in pages:
        if p["slug"] in by_slug:
            fail(f"slug takror: {p['slug']} ({p['src']}, {by_slug[p['slug']]['src']})")
        by_slug[p["slug"]] = p
    # bosh sahifa qo'lda yozilgan (web/index.html): breadcrumb, hreflang va sitemap uchun ro'yxatda
    by_slug.setdefault("/", {"slug": "/", "lang": "uz", "h1": "bitg", "alt": "home", "updated": ctx["buildDate"],
                             "description": "", "manual": True})
    alt_groups = {}
    for p in by_slug.values():
        if p.get("alt"):
            alt_groups.setdefault(p["alt"], {})[p["lang"]] = p["slug"]
    ctx["homeHreflang"] = "\n".join(
        [f'<link rel="alternate" hreflang="{l}" href="{SITE}{s}">' for l, s in sorted(alt_groups["home"].items())]
        + [f'<link rel="alternate" hreflang="x-default" href="{SITE}/">'])
    ctx["homeJsonLd"] = json.dumps({"@context": "https://schema.org", "@graph": sitewide() + [software_app(ctx)]},
                                   ensure_ascii=False, indent=1).replace("</", "<\\/")

    out = a.out
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for f in WEB.rglob("*"):
        rel = f.relative_to(WEB)
        if f.is_dir() or rel.parts[0] in SKIP_TOP or any(x.startswith(".") for x in rel.parts) \
                or f.suffix.lower() not in COPY_EXT:
            continue
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, dst)
    redesign(out, a.v)
    redesign_demo(out, a.v)

    for p in pages:
        text = version_assets(render(p, ctx, by_slug, alt_groups), a.v)
        if p["slug"] == "/404/":
            dst = out / "404.html"
        else:
            dst = out / p["slug"].strip("/") / "index.html"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8", newline="\n")

    idx = out / "index.html"
    idx.write_text(version_assets(subst(idx.read_text(encoding="utf-8"), ctx), a.v), encoding="utf-8", newline="\n")

    listed = sorted(s for s, p in by_slug.items() if s != "/404/" and not p.get("noindex"))
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"  <url><loc>{SITE}{s}</loc><lastmod>{by_slug[s]['updated']}</lastmod></url>" for s in listed)
        + "\n</urlset>\n", encoding="utf-8", newline="\n")
    (out / "urls.txt").write_text("\n".join(SITE + s for s in listed) + "\n", encoding="utf-8", newline="\n")
    news = ROOT / "NEWS.md"
    manifest = update_manifest(version, msi, news.read_text(encoding="utf-8") if news.exists() else "",
                               ctx["buildDate"])
    if manifest:
        manifest["versions"] = [dict(manifest)] + older_versions(
            a.older_msi, version, news.read_text(encoding="utf-8") if news.exists() else "", ctx["buildDate"])
        (out / "update").mkdir()
        (out / "update" / "stable.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n",
                                                    encoding="utf-8", newline="\n")
        print(f"build: update/stable.json {version} ({len(manifest['notes'])} qayd)")
    else:
        print(f"build: update/stable.json yozilmadi ({msi.name} reliz nomi bitg-{version}-x64.msi emas)")
    # Mac o'rnatish skripti (curl | sh): versiya va SHA-256 shu relizdan, skript faylni tekshirib o'rnatadi.
    mac_sh = (ROOT / "tools" / "site" / "mac.sh").read_text(encoding="utf-8")
    mac_sh = mac_sh.replace("{{macName}}", ctx["macName"]).replace("{{macSha}}", ctx["macSha"])
    (out / "mac.sh").write_text(mac_sh, encoding="utf-8", newline="\n")
    print(f"build: mac.sh {ctx['macName']}")
    print(f"build: {len(pages)} sahifa + bosh sahifa, sitemap {len(listed)} URL -> {out}")


if __name__ == "__main__":
    main()
