#!/usr/bin/env python3
"""Writes the pages from text/<language>/<page>.md: one look, three languages. Run: python3 -I tools/build.py"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {"en": ("", "English"), "ja": ("ja/", "日本語"), "ko": ("ko/", "한국어")}
PAGES = {
    "index": {"en": "Support", "ja": "サポート", "ko": "지원"},
    "privacy": {"en": "Privacy policy", "ja": "プライバシーポリシー", "ko": "개인정보 처리방침"},
    "terms": {"en": "Terms of use", "ja": "利用規約", "ko": "이용약관"},
    "delete-account": {"en": "Delete your account", "ja": "アカウント削除", "ko": "계정 삭제"},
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
.table { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-size: .94rem; }
th, td { text-align: left; vertical-align: top; padding: 8px 10px 8px 0; border-bottom: 1px solid var(--line); }
"""


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', text)


def body(text):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.splitlines()
        if lines[0].startswith("## "):
            out.append(f"<h2>{inline(lines[0][3:])}</h2>")
            lines = lines[1:]
            if not lines:
                continue
        if lines[0].startswith("# "):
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


for language, (folder, _) in LANGUAGES.items():
    up = "../" if folder else ""
    for page, names in PAGES.items():
        text = (ROOT / "text" / language / f"{page}.md").read_text(encoding="utf-8")
        others = " ".join(f'<a href="{up}{other}{page}.html" lang="{code}">{name}</a>' for code, (other, name) in LANGUAGES.items() if code != language)
        links = " ".join(f'<a href="{one}.html">{titles[language]}</a>' for one, titles in PAGES.items())
        (ROOT / folder / f"{page}.html").write_text(f"""<!doctype html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{names[language]} · Silent Dungeon: Infinity Magic</title>
<link rel="icon" href="{up}assets/icon.png">
<style>{STYLE}</style>
</head>
<body>
<header><img src="{up}assets/icon.png" alt=""><b>Silent Dungeon: Infinity Magic</b> {others}</header>
<main>
{body(text)}
</main>
<footer>{links}</footer>
</body>
</html>
""", encoding="utf-8")
print("Written")
