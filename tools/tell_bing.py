"""Tells Bing and the others of IndexNow which pages there are. The key is public: it only proves that whoever sends it can write to this site."""
import json
import re
import urllib.request
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
SITE = "https://congminh090800.github.io/silent-dungeon-site/"

key = next(path.stem for path in HOME.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", path.stem))
pages = re.findall(r"<loc>(.+?)</loc>", (HOME / "sitemap.xml").read_text())
word = {"host": "congminh090800.github.io", "key": key, "keyLocation": f"{SITE}{key}.txt", "urlList": pages}
asked = urllib.request.Request("https://api.indexnow.org/indexnow", json.dumps(word).encode(), {"Content-Type": "application/json; charset=utf-8"})
with urllib.request.urlopen(asked, timeout=30) as answer:
    print(answer.status, len(pages), "pages")
