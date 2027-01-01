# Silent Dungeon: the game's site, support, privacy and terms

The public pages of the game, served by GitHub Pages. Words are in `text/<language>/`, pictures in `assets/shots/` (the approved ones of the stores); run `python3 -I tools/build.py` and commit what it writes, `sitemap.xml` and `llms.txt` (for agents) too.

- `index.html`, `fusion.html` and `heroes.html` are there to be found: the first paragraph of each, in bold, is what search engines and agents quote. They say only what is true of the game: change them when its rules change.
- `odds.html` lists the chances of all random items; Korean law wants them on the website as text. `python3 -I tools/odds.py` writes `text/<language>/odds.md` from the rules of the game and the server beside this repository: never edit those files, their words are in `tools/odds/`. When the odds change it stops until `tools/odds/changes.json` says what changed and from which day; publish that before the change goes live. `tools/build.py` refuses to build while the page and the game disagree.
- `android-test.html` is how one joins the closed test on Google Play (the group silentdungeon-android-testers@googlegroups.com, the opt-in, the store), in English and Vietnamese (`#vi`). It is written by hand; once Google Play has the game for everybody, make it send visitors to the store page.
- Once the game is out, put the addresses of the store pages into `STORES` in `tools/build.py`.
- `robots.txt` and `app-ads.txt` count only at the root of the address: [congminh090800.github.io](https://github.com/congminh090800/congminh090800.github.io), which names this `sitemap.xml`.
- The app opens `privacy.html`; both stores link to `privacy.html`, `support.html` and `delete-account.html`. Change them when the game or its server treats data differently.
- `googleb4a9cad1407bba2f.html` proves to Search Console (account congminh090800) that these pages are ours: keep it. Practice Note has its own property, under another account.
- `ee044dc8db53ea66b309aa3ecfe0a3c9.txt` is the public key of IndexNow, which tells Bing and others of changed pages without an account; after changing pages: `python3 -I tools/tell_bing.py`.
