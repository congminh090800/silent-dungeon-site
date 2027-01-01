#!/usr/bin/env python3
"""Writes the pages from text/<language>/<page>.md: one look, three languages. Run: python3 -I tools/build.py
The page of the odds is written by tools/odds.py first; here it is only compared with the game."""
import html
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {"en": ("", "English"), "ja": ("ja/", "日本語"), "ko": ("ko/", "한국어")}
HOME = "https://congminh090800.github.io/silent-dungeon-site/"
GAME = "Silent Dungeon: Infinity Magic"
# The addresses of the store pages once the game is out: they bring the buttons, the date in the answers and the facts for search engines.
STORES = {"apple": "https://apps.apple.com/app/id6852447751", "google": None}
PAGES = {
    "index": {"en": "The game", "ja": "ゲーム紹介", "ko": "게임 소개"},
    "fusion": {"en": "Spell fusion", "ja": "魔法の融合", "ko": "주문 융합"},
    "heroes": {"en": "Heroes", "ja": "ヒーロー", "ko": "영웅"},
    "odds": {"en": "Odds", "ja": "確率一覧", "ko": "확률형 아이템 확률"},
    "support": {"en": "Support", "ja": "サポート", "ko": "지원"},
    "privacy": {"en": "Privacy policy", "ja": "プライバシーポリシー", "ko": "개인정보 처리방침"},
    "terms": {"en": "Terms of use", "ja": "利用規約", "ko": "이용약관"},
    "delete-account": {"en": "Delete your account", "ja": "アカウント削除", "ko": "계정 삭제"},
}
TITLES = {
    "index": {"en": f"{GAME} – action roguelike RPG where you fuse spells", "ja": f"{GAME}｜魔法を融合するアクションローグライクRPG", "ko": f"{GAME} – 주문을 융합하는 액션 로그라이크 RPG"},
    "fusion": {"en": f"How spell fusion works · {GAME}", "ja": f"魔法の融合のしくみ · {GAME}", "ko": f"주문 융합의 원리 · {GAME}"},
    "heroes": {"en": f"All nine heroes, elements and weapons · {GAME}", "ja": f"九人のヒーローの属性と武器 · {GAME}", "ko": f"영웅 9명의 속성과 무기 · {GAME}"},
    "odds": {"en": f"Odds of chests, draws and fusion · {GAME}", "ja": f"宝箱・ガチャ・融合の確率 · {GAME}", "ko": f"확률형 아이템 확률 정보 · {GAME}"},
}
SAYS = {
    "soon": {"en": "In final testing. It comes to the App Store and Google Play.", "ja": "現在、最終テスト中です。App StoreとGoogle Playで配信予定です。", "ko": "현재 최종 테스트 중입니다. App Store와 Google Play에 출시될 예정입니다."},
    "out": {"en": "It is out now, on the App Store and Google Play.", "ja": "App StoreとGoogle Playで配信中です。", "ko": "지금 App Store와 Google Play에서 만나 보세요."},
    "ios": {"en": "It is out now on the App Store. On Android it is in a closed test you can join.", "ja": "App Storeで配信中です。Androidはクローズドテスト中で、どなたでも参加を申し込めます。", "ko": "지금 App Store에서 만나 보세요. Android는 비공개 테스트 중이며 참여를 신청할 수 있습니다."},
    "test": {"en": "Android: join the closed test", "ja": "Android：クローズドテストに参加", "ko": "Android: 비공개 테스트 참여"},
    "apple": {"en": "Get it on the App Store", "ja": "App Storeで入手", "ko": "App Store에서 받기"},
    "google": {"en": "Get it on Google Play", "ja": "Google Playで入手", "ko": "Google Play에서 받기"},
}
STYLE = """
:root { color-scheme: light dark; --ground: #f6f3ff; --ink: #221c33; --soft: #5c5475; --line: #d9d2ee; --link: #5a34c4; }
@media (prefers-color-scheme: dark) { :root { --ground: #17132a; --ink: #eeeaf9; --soft: #b3abcf; --line: #362f55; --link: #b79cff; } }
* { box-sizing: border-box; }
body { margin: 0; background: var(--ground); color: var(--ink); font: 17px/1.65 system-ui, "Hiragino Sans", "Apple SD Gothic Neo", sans-serif; }
main, header, footer { max-width: 760px; margin: 0 auto; padding: 0 20px; }
header { padding-top: 28px; display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: center; }
header img { width: 44px; height: 44px; border-radius: 10px; }
header b { margin-right: auto; }
h1 { font-size: 1.9rem; line-height: 1.25; margin: 28px 0 8px; }
h2 { font-size: 1.25rem; margin: 36px 0 6px; }
a { color: var(--link); }
footer { margin-top: 48px; padding-block: 20px 40px; border-top: 1px solid var(--line); color: var(--soft); display: flex; flex-wrap: wrap; gap: 6px 18px; }
figure { margin: 24px 0; }
figure img { display: block; width: 100%; height: auto; border-radius: 14px; }
h3 { font-size: 1.05rem; margin: 22px 0 2px; }
h3 + p { margin-top: 0; }
.stores { display: flex; flex-wrap: wrap; gap: 10px; }
.stores a { background: var(--link); color: var(--ground); padding: 10px 18px; border-radius: 12px; text-decoration: none; font-weight: 700; }
.table { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-size: .94rem; }
th, td { text-align: left; vertical-align: top; padding: 8px 10px 8px 0; border-bottom: 1px solid var(--line); }
"""


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', text)


def how_far():
    return "out" if STORES["google"] else "ios" if STORES["apple"] else "soon"


def stores(language):
    """Until Google Play has the game for everybody, its place is taken by the page of the closed test."""
    there = {store: address for store, address in STORES.items() if address}
    buttons = there if STORES["google"] else there | {"test": f"{HOME}android-test.html"}
    said = "" if there else f"<p><strong>{SAYS['soon'][language]}</strong></p>\n"
    return said + '<p class="stores">' + " ".join(f'<a href="{address}">{SAYS[store][language]}</a>' for store, address in buttons.items()) + "</p>"


def picture(line, language, up):
    alt, name = re.match(r"!\[(.+?)\]\((.+?)\)", line).groups()
    return f'<figure><img src="{up}assets/shots/{language}-{name}.webp" width="1280" height="589" alt="{html.escape(alt)}"></figure>'


def body(text, language, up):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.splitlines()
        if lines[0].startswith("## "):
            out.append(f"<h2>{inline(lines[0][3:])}</h2>")
            lines = lines[1:]
            if not lines:
                continue
        if lines[0].startswith("### "):
            out.append(f"<h3>{inline(lines[0][4:])}</h3>")
        elif lines[0] == "{stores}":
            out.append(stores(language))
        elif lines[0].startswith("!["):
            out.append(picture(lines[0], language, up))
        elif lines[0].startswith("# "):
            out.append(f"<h1>{inline(lines[0][2:])}</h1>")
        elif lines[0].startswith("- "):
            out.append("<ul>" + "".join(f"<li>{inline(line[2:])}</li>" for line in lines) + "</ul>")
        elif lines[0].startswith("|"):
            rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in lines if not re.match(r"^\|[-| ]+\|$", line)]
            head, *rest = rows
            cells = lambda row, tag: "<tr>" + "".join(f"<{tag}>{inline(cell)}</{tag}>" for cell in row) + "</tr>"
            out.append('<div class="table"><table>' + cells(head, "th") + "".join(cells(row, "td") for row in rest) + "</table></div>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def plain(text):
    return re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text).replace("**", "")


def summary(text):
    """The first paragraph says what the page is about: search engines and agents quote it."""
    first = plain(re.split(r"\n\s*\n", text.strip())[1].replace("\n", " "))
    bold = re.match(r"\*\*(.+?)\*\*", re.split(r"\n\s*\n", text.strip())[1])
    return bold.group(1) if bold else first


def facts(text, language, address):
    game = {
        "@context": "https://schema.org", "@type": ["VideoGame", "MobileApplication"], "@id": f"{HOME}#game", "name": GAME, "url": address,
        "description": summary(text), "image": f"{HOME}assets/shots/{language}-cover.jpg", "applicationCategory": "GameApplication",
        "operatingSystem": "iOS 15, iPadOS 15, Android 7.1", "gamePlatform": ["iPhone", "iPad", "Android"], "playMode": "SinglePlayer",
        "genre": ["Action RPG", "Roguelike", "Dungeon crawler"], "inLanguage": list(LANGUAGES), "contentRating": "18+",
        "author": {"@type": "Person", "name": "Minh Le", "url": "https://congminh090800.github.io/"},
    }
    there = [address for address in STORES.values() if address]
    if there:
        game |= {"sameAs": there, "installUrl": there[0], "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
    asked = re.findall(r"^### (.+)\n\n(.+)$", text, re.M)
    questions = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": plain(answer)}} for question, answer in asked]}
    return "\n".join(f'<script type="application/ld+json">{json.dumps(one, ensure_ascii=False)}</script>' for one in (game, questions))


def address_of(folder, page):
    return HOME + folder + ("" if page == "index" else f"{page}.html")


def read(language, page):
    text = (ROOT / "text" / language / f"{page}.md").read_text(encoding="utf-8")
    return text.replace("{release}", SAYS[how_far()].get(language, ""))


def write(language, folder, page, names):
    up = "../" if folder else ""
    text = read(language, page)
    address = address_of(folder, page)
    spoken = {code: other for code, (other, _) in LANGUAGES.items() if code in names}
    others = " ".join(f'<a href="{up}{spoken[code]}{page}.html" lang="{code}">{LANGUAGES[code][1]}</a>' for code in spoken if code != language)
    links = " ".join(f'<a href="{one}.html">{titles[language]}</a>' for one, titles in PAGES.items() if language in titles)
    same = "\n".join(f'<link rel="alternate" hreflang="{code}" href="{address_of(other, page)}">' for code, other in spoken.items())
    title = TITLES.get(page, {}).get(language, f"{names[language]} · {GAME}")
    about = html.escape(summary(text) if page in TITLES else f"{names[language]} · {GAME}")
    (ROOT / folder / f"{page}.html").write_text(f"""<!doctype html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{about}">
<link rel="canonical" href="{address}">
{same}
<link rel="alternate" hreflang="x-default" href="{address_of("", page)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{GAME}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{about}">
<meta property="og:url" content="{address}">
<meta property="og:image" content="{HOME}assets/shots/{language}-cover.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}assets/icon.png">
{facts(text, language, address) if page == "index" else ""}
<style>{STYLE}</style>
</head>
<body>
<header><img src="{up}assets/icon.png" alt=""><b>{GAME}</b> {others}</header>
<main>
{body(text, language, up)}
</main>
<footer>{links}</footer>
</body>
</html>
""", encoding="utf-8")


def sitemap():
    found = [address_of(folder, page) for page, names in PAGES.items() for language, (folder, _) in LANGUAGES.items() if language in names]
    found += [] if STORES["google"] else [f"{HOME}android-test.html"]
    urls = "\n".join(f"<url><loc>{one}</loc><lastmod>{date.today()}</lastmod></url>" for one in found)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n', encoding="utf-8")


def llms():
    """For agents: what the game is, then the same words as on the pages, without the markup."""
    pages = "\n".join(f"- [{names['en']}]({address_of('', page)}): {summary(read('en', page)) if page in TITLES else f"{names['en']} of the game"}" for page, names in PAGES.items())
    text = re.sub(r"\n!\[.+?\]\(.+?\)\n", "", read("en", "index").replace("{stores}", SAYS[how_far()]["en"]))
    text = re.sub(r"\]\((\w+)\.html\)", rf"]({HOME}\1.html)", text).replace("\n### ", "\n#### ").replace("\n## ", "\n### ")
    head, rest = text.split("\n", 1)
    (ROOT / "llms.txt").write_text(f"{head}\n\n> {summary(read('en', 'index'))}\n\n## Pages\n\n{pages}\n\n## About the game\n\n{rest.split(chr(10) * 2, 2)[2]}", encoding="utf-8")


if subprocess.run([sys.executable, "-I", str(ROOT / "tools/odds.py"), "--check"]).returncode:
    sys.exit("Nothing was written")
for language, (folder, _) in LANGUAGES.items():
    for page, names in PAGES.items():
        if language in names:
            write(language, folder, page, names)
sitemap()
llms()
print("Written")
