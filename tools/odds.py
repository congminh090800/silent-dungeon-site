#!/usr/bin/env python3
"""Writes text/<language>/odds.md, the chances of all random items, from the rules of the game and never by hand.

The words are in tools/odds/<language>.md, the numbers come from the game's repository beside this one: json where it is json, else
out of the C# source. The server rolls, so its numbers must be the same, or nothing is written.
Run: python3 -I tools/odds.py, then tools/build.py. With --check it writes nothing and fails when a page is out of date."""
import hashlib
import json
import re
import sys
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT.parent / "silent-dungeon"
SERVER = ROOT.parent / "silent-dungeon-server"
CORE = GAME / "Assets/SilentDungeon/Core"
RULES = SERVER / "src/rules"
LANGUAGES = ("en", "ja", "ko")
TIERS = "EDCBAS"
CHESTS = ("Common", "Blue", "Purple")
POOLS = ("weapons", "clothes", "pets", "spells")  # their order says nothing
SHOWN = 4  # digits that count

# What the code does, as far as the words of the page rest on it. Whoever changes one of these lines reads the page again, then this list.
CSHARP = {
    "Weapons/WeaponBook.cs": ["kind.Base <= tier && kind.Event == ofEvent && (rare || !kind.IsRare)", "kinds[random.Index(kinds.Length)], tier)"],
    "Weapons/WeaponKind.cs": ["IsRare => Base >= Tier.A;"],
    "Gear/GearBook.cs": [".Where(kind => kind.Event == ofEvent)", "kinds[random.Index(kinds.Length)], tier)"],
    "Gear/Wardrobe.cs": ["(kept.Tier < Tier.S || kept == given) && kept.Slot == given.Slot && kept.Tier == given.Tier", "new Gear(kept.Kind, kept.Tier + 1)"],
    "Shop/Gacha.cs": ["dress != null && UntilA > 1 && UntilS > 1 && random.Roll(ClothesShare)", "(SinceA, SinceS) = (SinceA + 1, SinceS + 1);",
                      "if (UntilS <= 1) tier = Tier.S; else if (UntilA <= 1 && tier < Tier.A) tier = Tier.A;", "SinceA = tier >= Tier.A ? 0 : SinceA + 1;"],
    "Rewards/PurpleChests.cs": ["var tier = UntilS <= 1 ? Tier.S : rolled; SinceS = tier == Tier.S ? 0 : SinceS + 1;"],
    "Rewards/EventChest.cs": ["book.Pick(hero, tier, true, random, random.Roll(Own / TierOdds.Whole) ? Id : null)", "gear.Pick(kind == EventPrizeKind.Pet, (Tier)Roll(Gear, random), random, Id)",
                              "Where(other => other.Sure != null && other.Chests <= bundle.Chests)", "if (!found[i].IsWeaponFrom(Tier.A)) return i;"],
    "Progress/Wishes.cs": ["Open(ChestKind.Purple, random)", "(string)chest) : null), random, true)", "Open(chests, random)", "Open(progress.Daily.TakeAdChest(day), random)", "Open(progress.Daily.TakeAdBlue(day), random)"],
    "Progress/Progress.cs": ["Library.Where(spell => spell.Tier == tier).ToArray(); return fitting[random.Index(fitting.Length)];", "Satchel.Use(Goods.LuckCharm, charms.Luck)"],
    "Dungeon/StageThings.cs": ["won.IsLastOfChapter ? ChestKind.Purple : ChestKind.Blue, won.Chapter >= ChestsDoubleFrom ? 2 : 1"],
    "Collection/SpellBag.cs": ["second.Tier > first.Tier ? first : second"],
    "Fusion/FusionRules.cs": ["if (from == Tier.S && !isUnique) return new FusionOdds(from, Tier.S, 1, 0, 1, false);", "MakesUnique(Spell first, Spell second) => first.Tier == Tier.S && first.IsSameAs(second);",
                              "if (first.IsSameAs(second) && (!isUnique || progress.HasRisen(first))) return new FusionOdds(from, to, 1, 0, 1, false);", "outcome == FusionOutcome.Success ? 0 : price;",
                              "(step.Start + step.PerFailure * failures + LuckBonus[(int)from] * charms.Luck) * GapChance[gap]", "charms.Protects ? 0 : step.LoseBoth + GapLoseBoth[gap]",
                              "var failures = gap == 0 ? progress.Failures(from) : 0;", "gap == 0 ? Math.Max(1, step.CertainAt - failures) : 0"],
    "Fusion/FusionChoices.cs": ["UnrelatedWeight + Likeness(spell, first) + Likeness(spell, second)", "odds.Releases[random.Index(odds.Releases.Count)]",
                                "if (aids >= MostAids && candidates.Exists(spell => spell.DoesHarm))"],
    "Fusion/NewSpells.cs": ["Math.Min(Chance, (double)AMonth / TiersReached / fusions)", "Math.Max(0, NewSpells.Chance - unseen)"],
}
TYPESCRIPT = {
    "rewards.ts": ['openChest(save, "Purple", random))', "openChest(save, kind, random, true)", 'openChest(save, "Blue", random))', 'openChest(save, "Common", random)', 'chest === "Purple" ? keepSure(save, rolled) : rolled'],
    "fusion.ts": ['if (outcome !== "Success") save.gold += price;', "rank(second.tier) > rank(first.tier) ? first : second", 'if (from === "S" && !isTwin) return { from, to: "S", success: 1, loseBoth: 0, savesFailures: false };',
                  'if (isTwin && from !== "S") return { from, to, success: 1, loseBoth: 0, savesFailures: false };', "else removeSpell(save, parent);"],
    "weapons.ts": ['kind.event === ofEvent && (withRare || rank(kind.base) < rank("A"))'],
    "../store/news.ts": ["const MOST_A_MONTH = 2 * A_MONTH;", "A_MONTH / TIERS_REACHED.length / expected", ">= MOST_A_MONTH) return {};"],
}

NUMBER = r"-?\d[\d_]*(?:\.\d+)?"
squeeze = lambda text: re.sub(r"\s+", " ", text)


class Changed(Exception):
    pass


def must(is_so, what):
    if not is_so:
        raise Changed(what)


def source(folder, name, found={}):
    path = folder / name
    if path not in found:
        found[path] = squeeze(re.sub(r"^\s*//.*$", "", path.read_text(encoding="utf-8"), flags=re.M))
    return found[path]


def numbers(folder, name, pattern):
    """All numbers in what the group of the pattern holds. The pattern must fit exactly once."""
    fits = re.findall(pattern, source(folder, name))
    must(len(fits) == 1, f"{name}: {len(fits)} places fit {pattern}")
    return [Fraction(one.replace("_", "")) for one in re.findall(NUMBER, fits[0])]


def cs(name, pattern):
    return numbers(CORE, name, pattern)


def ts(name, pattern):
    return numbers(RULES, name, pattern)


def listed(name, field):
    return cs(name, rf"\b{field} = (?:new(?: double| int)?\[\] )?\{{([^{{}}]*)\}};")


def constant(name, field):
    return cs(name, rf"\b{field} = ({NUMBER})[,;]")[0]


def by_four(values):
    return [values[at:at + 4] for at in range(0, len(values), 4)]


def read_rules():
    gacha, chests, fusion = "Shop/Gacha.cs", "Rewards/ChestRules.cs", "Fusion/FusionRules.cs"
    choices, news, daily, purple = "Fusion/FusionChoices.cs", "Fusion/NewSpells.cs", "Rewards/DailyRewards.cs", "Rewards/PurpleChests.cs"
    return {
        "chest": {kind: listed(chests, f"{kind}Odds") for kind in CHESTS},
        "beside": {kind: cs(chests, rf"ChestKind\.{kind} => \((\d+, \d+, \d+)\)") for kind in CHESTS},
        "purple_sold": cs(purple, r"Bundles = new\[\] \{ (.*?) \};"),
        "purple_sure": constant(purple, "SureS"),
        "ads": [constant(daily, "ChestAds"), constant(daily, "BlueAds")],
        "week": len(re.findall(r"new DailyGift\(gold:", source(CORE, "Rewards/DailyGift.cs"))),
        "draw": cs(gacha, r"Odds = new\[\] \{ (.*?) \};"),
        "draw_sold": cs(gacha, r"Bundles = new\[\] \{ (.*?) \};"),
        "clothes_share": constant(gacha, "ClothesShare"),
        "draw_sure": [constant(gacha, "SureA"), constant(gacha, "SureS")],
        "starter": cs("Shop/ShopRules.cs", r"StarterOdds = new double\[\] \{ (.*?) \};"),
        "steps": by_four(cs(fusion, r"Steps = \{ (.*?) \};")),
        "gap_chance": listed(fusion, "GapChance"),
        "gap_both": listed(fusion, "GapLoseBoth"),
        "luck": listed(fusion, "LuckBonus"),
        "most_luck": constant(fusion, "MostLuck"),
        "gold": listed(fusion, "Gold") + [constant(fusion, "UniqueGold")],
        "cards": [constant(choices, "Count"), constant(choices, "MostAids")],
        "weights": [constant(choices, f"{name}Weight") for name in ("Unrelated", "Element", "Form", "Effect")],
        "new": [constant(news, "Chance"), constant(news, "AMonth"), constant(news, "RecentDays")],
        "stage_chest": [constant("Dungeon/StageThings.cs", "StageOfBlueChest"), constant("Dungeon/StageThings.cs", "ChestsDoubleFrom")],
        "gear_from": cs("Progress/Features.cs", r"Feature = Feature\.Gear, Stage = (\d+)")[0],
    }


def read_server():
    """The same as the server has it, where it has it as a number."""
    chest = lambda kind, what: ts("rewards.ts", rf"\b{kind}: \{{ (odds: \[[^\]]*\]), gold" if what == "odds" else rf"\b{kind}: \{{ odds: \[[^\]]*\], (gold: \d+, gems: \d+, materials: \d+)")
    first = lambda name, field: ts(name, rf"\b{field} = ({NUMBER});")[0]
    ads = ts("rewards.ts", r"AD_MOST = \{ (.*?) \}")
    gaps = ts("fusion.ts", r"GAPS = \[ (.*?) \] as const;")
    return {
        "chest": {kind: chest(kind, "odds") for kind in CHESTS},
        "beside": {kind: chest(kind, "beside") for kind in CHESTS},
        "purple_sold": ts("rewards.ts", r"PURPLE_SOLD = \[ (.*?) \] as const;"),
        "purple_sure": first("rewards.ts", "PURPLE_SURE_S"),
        "ads": ads[1:3],
        "draw": ts("shop.ts", r"PULL_ODDS = \[(.*?)\]"),
        "draw_sold": ts("shop.ts", r"PULLS = \[ (.*?) \] as const;"),
        "clothes_share": first("shop.ts", "CLOTHES_SHARE"),
        "draw_sure": [first("shop.ts", "SURE_A"), first("shop.ts", "SURE_S")],
        "starter": ts("shop.ts", r"STARTER_ODDS = \[(.*?)\]"),
        "steps": by_four(ts("fusion.ts", r"STEPS: readonly Step\[\] = \[ (.*?) \];")),
        "gap_chance": gaps[::2],
        "gap_both": gaps[1::2],
        "luck": ts("fusion.ts", r"LUCK = \[(.*?)\] as const"),
        "most_luck": first("fusion.ts", "MOST_LUCK"),
        "gold": ts("fusion.ts", r"\bGOLD = \[(.*?)\] as const") + [first("fusion.ts", "UNIQUE_GOLD")],
        "cards": [first("fusion.ts", "CHOICES"), first("fusion.ts", "MOST_AIDS")],
        "weights": ts("fusion.ts", r"WEIGHT = \{ (.*?) \}"),
        "new": [first("fusion.ts", "NEW_CHANCE"), first("../store/news.ts", "A_MONTH"), first("../store/news.ts", "RECENT_DAYS")],
    }


def day(number):
    return (date(1970, 1, 1) + timedelta(days=number)).isoformat()


def read_data():
    load = lambda path: json.loads(path.read_text(encoding="utf-8"), parse_float=Fraction)
    data = GAME / "data"
    events, weapons, gear, spells = (load(data / f"{name}.json") for name in ("events", "weapons", "gear", "base-spells"))
    server = load(SERVER / "data/game.json")
    facts = {
        "events": [{"id": one["id"], "from": one["from"], "until": one["until"], "prizes": one["prizes"], "weapons": one["weapons"], "gear": one["gear"], "own": one["own"], "check_in": one["check_in"],
                    "bundles": [[bundle["chests"], bundle["gems"], bundle.get("sure")] for bundle in one["bundles"]]} for one in events],
        "weapons": [[one["id"], one["hero"], one["base"], one.get("event")] for one in weapons],
        "clothes": [[one["id"], one.get("event")] for one in gear if one["slot"] != "pet"],
        "pets": [[one["id"], one.get("event")] for one in gear if one["slot"] == "pet"],
        "spells": [[one["id"], one["tier"]] for one in spells],
    }
    there = {
        "events": [{"id": one["id"], "from": day(one["from"]), "until": day(one["until"]), "prizes": one["prizes"], "weapons": one["weapons"], "gear": one["gear"], "own": one["own"], "check_in": one["checkIn"],
                    "bundles": [[bundle["chests"], bundle["gems"], bundle["sure"]] for bundle in one["bundles"]]} for one in server["events"]],
        "weapons": [[one["id"], one["hero"], one["base"], one.get("event")] for one in server["weapons"]],
        "clothes": [[one["id"], one.get("event")] for one in server["gear"] if one["slot"] != "Pet"],
        "pets": [[one["id"], one.get("event")] for one in server["gear"] if one["slot"] == "Pet"],
        "spells": [[one["id"], one["tier"]] for one in server["spells"]],
    }
    return facts, there


def read_facts():
    for folder, lines in ((CORE, CSHARP), (RULES, TYPESCRIPT)):
        for name, parts in lines.items():
            for part in parts:
                must(squeeze(part) in source(folder, name), f"{name} no longer says: {part}\nRead the page again, then change it and this list.")
    rules, server = read_rules(), read_server()
    data, there = read_data()
    for mine, other in ((rules, server), (data, there)):
        for name, value in other.items():
            here, there = (sorted(one, key=str) if name in POOLS else one for one in (mine[name], value))
            differ = [one for one in here if one not in there] + [one for one in there if one not in here] if name in POOLS else f"{here} and {there}"
            must(here == there, f"The game and the server do not agree about {name}: {differ}")
    for name, odds in [*rules["chest"].items(), ("draw", rules["draw"]), ("starter", rules["starter"])] + [(name, one[name]) for one in data["events"] for name in ("prizes", "weapons", "gear")]:
        must(sum(odds) == 100, f"The odds of {name} do not add up")
    must(len(rules["steps"]) == 6 and len(rules["gap_chance"]) == 4, "The table of fusion has another shape")
    must([one["id"] for one in data["events"]] == ["new_year"], "The page is written for one event: new_year")
    must([bundle[2] for bundle in data["events"][0]["bundles"]] == [None, "A", "S"], "The page is written for a promise of A and one of S")
    must(not rules.keys() & data.keys(), "Two facts have one name")
    return rules | data


def print_of(facts):
    facts = facts | {name: sorted(facts[name], key=str) for name in POOLS}
    return hashlib.sha256(json.dumps(facts, sort_keys=True, default=str).encode()).hexdigest()[:12]


def percent(value):
    """Four digits that count, no more."""
    value = Fraction(value)
    if value == 0:
        return "0%"
    places = SHOWN - 1
    while abs(value) * 10 ** places < 10 ** (SHOWN - 1):
        places += 1
    while places > 0 and abs(value) * 10 ** places >= 10 ** SHOWN:
        places -= 1
    text = f"{round(value * 10 ** places) / 10 ** places:.{places}f}"
    return (text.rstrip("0").rstrip(".") if "." in text else text) + "%"


amount = lambda number: f"{int(number):,}"


def table(head, rows):
    return "\n".join("| " + " | ".join(str(cell) for cell in row) + " |" for row in [head, ["---"] * len(head), *rows])


class Page:
    def __init__(self, language, facts, words, changes):
        self.language, self.facts, self.words, self.changes = language, facts, words, changes
        self.at = LANGUAGES.index(language)
        self.names = {}
        for line in (GAME / "Assets/SilentDungeon/Resources/text.txt").read_text(encoding="utf-8").splitlines():
            parts = line.split("|")
            if len(parts) == 4 and not line.startswith("#"):
                self.names[parts[0]] = parts[1 + self.at]

    def name(self, key):
        must(key in self.names, f"text.txt has no {key}")
        return self.names[key]

    def say(self, english, japanese, korean):
        return (english, japanese, korean)[self.at]

    def date(self, iso):
        year, month, of_month = map(int, iso.split("-"))
        months = "January February March April May June July August September October November December".split()
        return self.say(f"{of_month} {months[month - 1]} {year}", f"{year}年{month}月{of_month}日", f"{year}년 {month}월 {of_month}일")

    def join(self, names):
        return self.say(", ", "、", ", ").join(names)

    @property
    def tier(self):
        return self.say("Tier", "ランク", "등급")

    @property
    def of_tier(self):
        return self.say("Chance of the tier", "ランクの確率", "등급 확률")

    def kinds(self, tier, rare, hero="nyx"):
        """How many kinds of weapon exist in a tier. It must not matter whose they are."""
        count = lambda who: sum(TIERS.index(base) <= TIERS.index(tier) and event is None and (rare or base not in "AS") for _, hero, base, event in self.facts["weapons"] if hero == who)
        counts = {count(who) for who in {one[1] for one in self.facts["weapons"]}}
        must(len(counts) == 1, "Heroes have different numbers of weapons: the page needs a table for each")
        return counts.pop()

    def chest(self, kind):
        odds = [(tier, chance) for tier, chance in zip(TIERS, self.facts["chest"][kind]) if chance]
        differs = any(self.kinds(tier, False) != self.kinds(tier, True) for tier, _ in odds)
        count, each = self.say("Kinds of weapon", "武器の種類", "무기 종류"), self.say("Chance of each weapon", "武器1種類ごとの確率", "무기별 확률")
        if not differs:
            return table([self.tier, self.of_tier, count, each], [[tier, percent(chance), self.kinds(tier, False), percent(chance / self.kinds(tier, False))] for tier, chance in odds])
        bought = self.say("bought, check-in", "購入・ログインボーナス", "구매·출석") if kind == "Purple" else self.say("ad, check-in", "広告・ログインボーナス", "광고·출석")
        earned = self.say("earned by playing", "プレイで獲得", "플레이로 획득")
        head = [self.tier, self.of_tier, f"{count} ({bought})", f"{each} ({bought})", f"{count} ({earned})", f"{each} ({earned})"]
        rows = [[tier, percent(chance), self.kinds(tier, False), percent(chance / self.kinds(tier, False)), self.kinds(tier, True), percent(chance / self.kinds(tier, True))] for tier, chance in odds]
        return table(head, rows)

    def spells_in(self, tier):
        return [one for one, of in self.facts["spells"] if of == tier]

    def draw(self):
        share, pieces = self.facts["clothes_share"], sum(event is None for _, event in self.facts["clothes"])
        head = [self.tier, self.of_tier, self.say("Each spell, before clothes open", "呪文1種類ごと（服の開放前）", "주문별 확률 (옷 개방 전)"), self.say("Each spell, after", "呪文1種類ごと（服の開放後）", "주문별 확률 (옷 개방 후)"),
                self.say("Each piece of clothing, after", "服1種類ごと（服の開放後）", "옷별 확률 (옷 개방 후)")]
        rows = []
        for tier, chance in zip(TIERS, self.facts["draw"]):
            spells = len(self.spells_in(tier))
            rows.append([tier, percent(chance), percent(chance / spells), percent(chance * (1 - share) / spells), percent(chance * share / pieces)])
        return table(head, rows)

    def event_prizes(self):
        event = self.facts["events"][0]
        kinds = [self.name("nav.weapons"), self.say("Clothes", "服", "옷"), self.say("Pet", "ペット", "펫")]
        return table([self.say("What", "種類", "종류"), self.say("Chance", "確率", "확률")], [[kind, percent(chance)] for kind, chance in zip(kinds, event["prizes"])])

    def event_items(self):
        event = self.facts["events"][0]
        weapon, clothes, pet = (Fraction(chance, 100) for chance in event["prizes"])
        own = Fraction(event["own"], 100)
        mine = {hero: base for _, hero, base, of in self.facts["weapons"] if of == event["id"]}
        must(len(mine) == len({one[1] for one in self.facts["weapons"]}) == sum(one[3] == event["id"] for one in self.facts["weapons"]) and set(mine.values()) <= set("EDCB"), "The event has not one weapon for each hero")
        pieces, pets = (sum(of == event["id"] for _, of in self.facts[kind]) for kind in ("clothes", "pets"))
        head = [self.tier, self.of_tier, self.say("The event's weapon", "イベント限定武器", "이벤트 한정 무기"), self.say("Each other weapon", "その他の武器1種類ごと", "그 외 무기별"),
                self.say("Each piece of clothing", "服1種類ごと", "옷별"), self.name(f"gear.{next(one for one, of in self.facts['pets'] if of == event['id'])}")]
        must(event["weapons"] == event["gear"] and pets == 1, "Weapons and clothes of the event have different odds: the table needs another column")
        return table(head, [[tier, percent(chance), percent(weapon * chance * own), percent(weapon * chance * (1 - own) / self.kinds(tier, True)), percent(clothes * chance / pieces), percent(pet * chance)]
                            for tier, chance in zip(TIERS, event["weapons"]) if chance])

    def starter(self):
        return table([self.tier, self.of_tier, self.say("Chance of each spell", "呪文1種類ごとの確率", "주문별 확률")],
                     [[tier, percent(chance), percent(chance / len(self.spells_in(tier)))] for tier, chance in zip(TIERS, self.facts["starter"]) if chance])

    def sure_pairs(self):
        head = [self.say("Put in", "素材", "재료"), self.say("Comes out", "結果", "결과"), self.say("Success", "成功", "성공"), self.name("shop.gold")]
        same = lambda tier: self.say(f"The same {tier} spell twice", f"同じ{tier}の呪文2つ", f"같은 {tier}등급 주문 2개")
        rows = [[same(tier), after, "100%", amount(gold)] for tier, after, gold in zip(TIERS, TIERS[1:], self.facts["gold"])]
        rows.append([self.say("Two different S spells", "違うSの呪文2つ", "서로 다른 S등급 주문 2개"), "S", "100%", amount(self.facts["gold"][5])])
        return table(head, rows)

    def pairs(self):
        head = [self.say("Spells", "呪文", "주문"), self.say("Comes out", "結果", "결과"), self.say("Success", "成功", "성공"), self.say("Failure, one spell lost", "失敗・1つ失う", "실패·1개 소실"),
                self.say("Failure, both lost", "失敗・両方失う", "실패·2개 모두 소실"), self.say("One lucky charm adds", "幸運のお守り1個の効果", "행운 부적 1개당"), self.name("shop.gold")]
        rows = []
        for at, (start, _, _, both) in enumerate(self.facts["steps"][:5]):
            for other in range(at, -1, -1):
                gap = min(at - other, len(self.facts["gap_chance"]) - 1)
                success = start * self.facts["gap_chance"][gap] * 100
                lose_both = (100 - success) * (both + self.facts["gap_both"][gap])
                luck = self.facts["luck"][at] * self.facts["gap_chance"][gap] * 100
                rows.append([f"{TIERS[at]} + {TIERS[other]}", TIERS[at + 1], percent(success), percent(100 - success - lose_both), percent(lose_both), f"+{percent(luck)}{self.say('', '', 'p')}" if success < 100 else "–", amount(self.facts["gold"][at])])
        return table(head, rows)

    def tries(self):
        head = [self.say("Spells", "呪文", "주문"), self.say("Certain at the latest", "必ず成功する回", "반드시 성공하는 회차"), self.say("Chance of the 1st, 2nd, 3rd... try", "1回目、2回目、3回目…の成功率", "1회, 2회, 3회… 성공 확률")]
        rows = []
        for tier, (start, more, certain, _) in zip(TIERS, self.facts["steps"]):
            if certain > 1:
                chances = [start + more * failures for failures in range(int(certain) - 1)]
                must(max(chances) < 1, f"{tier}: certain before the promise")
                rows.append([f"{tier} + {tier}" if tier != "S" else self.say("S + S, the same spell", "S + S（同じ呪文）", "S + S(같은 주문)"), self.say(f"try {certain}", f"{certain}回目", f"{certain}회"), self.join(percent(chance * 100) for chance in [*chances, 1])])
        return table(head, rows)

    def weapon_list(self):
        heroes = dict.fromkeys(one[1] for one in self.facts["weapons"])
        head = [self.say("Hero", "ヒーロー", "영웅"), self.say("From tier", "出現ランク", "최저 등급"), self.name("nav.weapons")]
        return table(head, [[self.name(f"hero.{hero}"), tier, self.join(self.name(f"weapon.{one}") for one, who, base, event in self.facts["weapons"] if (who, base, event) == (hero, tier, None))] for hero in heroes for tier in TIERS])

    def spell_list(self):
        return table([self.tier, self.name("nav.spells")], [[tier, self.join(self.name(f"spell.{one}") for one in self.spells_in(tier))] for tier in TIERS])

    def write(self):
        facts, event = self.facts, self.facts["events"][0]
        (one, one_gems, ten, ten_gems), (pull, pull_gems, pulls, pulls_gems) = facts["purple_sold"], facts["draw_sold"]
        spells = {len(self.spells_in(tier)) for tier in TIERS}
        must(len(spells) == 1, "The tiers hold different numbers of spells: the words say it is the same")
        must((one, pull) == (1, 1) and event["bundles"][0][0] == 1, "Nothing is sold one by one")
        per_tier = spells.pop()
        fields = {
            "last_changed": self.date(self.changes[0]["date"]),
            "changes": "\n".join(f"- **{self.date(change['date'])}:** {change[self.language]}" for change in self.changes),
            "wooden": self.name("chest.common"), "silver": self.name("chest.blue"), "purple": self.name("chest.purple"), "draw": self.name("shop.draw"), "starter": self.name("ui.starter_pack"),
            "guard": self.name("goods.protectioncharm"), "lucky": self.name("goods.luckcharm"),
            "table_wooden": self.chest("Common"), "table_silver": self.chest("Blue"), "table_purple": self.chest("Purple"), "table_draw": self.draw(), "table_starter": self.starter(),
            "table_event_prizes": self.event_prizes(), "table_event_items": self.event_items(), "table_sure": self.sure_pairs(), "table_pairs": self.pairs(), "table_tries": self.tries(),
            "table_weapons": self.weapon_list(), "table_spells": self.spell_list(),
            "wooden_gold": facts["beside"]["Common"][0], "wooden_materials": facts["beside"]["Common"][2], "silver_gems": facts["beside"]["Blue"][1], "silver_materials": facts["beside"]["Blue"][2],
            "purple_gems": facts["beside"]["Purple"][1], "purple_materials": facts["beside"]["Purple"][2],
            "wooden_ads": facts["ads"][0], "silver_ads": facts["ads"][1], "week": facts["week"], "fortnight": 2 * facts["week"], "chest_stage": facts["stage_chest"][0], "double_from": facts["stage_chest"][1],
            "purple_price": one_gems, "purple_ten": ten, "purple_ten_price": ten_gems, "purple_sure": facts["purple_sure"],
            "draw_price": pull_gems, "draw_ten": pulls, "draw_ten_price": pulls_gems, "sure_a": facts["draw_sure"][0], "sure_s": facts["draw_sure"][1],
            "spell_share": percent(100 - 100 * facts["clothes_share"]), "clothes_share": percent(100 * facts["clothes_share"]), "gear_from": facts["gear_from"],
            "clothes": self.join(self.name(f"gear.{one}") for one, of in facts["clothes"] if of is None), "clothes_count": sum(of is None for _, of in facts["clothes"]),
            "event_from": self.date(event["from"]), "event_until": self.date(event["until"]), "event_days": event["check_in"], "event_own": percent(event["own"]), "event_rest": percent(100 - event["own"]),
            "event_one": amount(event["bundles"][0][1]), "event_a": event["bundles"][1][0], "event_a_price": amount(event["bundles"][1][1]), "event_s": event["bundles"][2][0], "event_s_price": amount(event["bundles"][2][1]),
            "event_weapons": self.join(f"{self.name(f'weapon.{one}')} ({self.name(f'hero.{hero}')})" for one, hero, _, of in facts["weapons"] if of == event["id"]),
            "event_clothes": self.join(self.name(f"gear.{one}") for one, of in facts["clothes"] if of == event["id"]), "event_pet": self.join(self.name(f"gear.{one}") for one, of in facts["pets"] if of == event["id"]),
            "both_shown": percent(100 * facts["steps"][3][3]), "both_whole": percent(100 * (1 - facts["steps"][3][0]) * facts["steps"][3][3]), "most_luck": facts["most_luck"], "cards": facts["cards"][0], "aids": facts["cards"][1], "per_tier": per_tier, "s_left": per_tier - 2,
            "ss_start": percent(100 * facts["steps"][5][0]), "ss_more": percent(100 * facts["steps"][5][1]), "ss_sure": facts["steps"][5][2], "ss_gold": amount(facts["gold"][6]),
            "weight": facts["weights"][0], "weight_element": facts["weights"][1], "weight_form": facts["weights"][2], "weight_effect": facts["weights"][3],
            "new": percent(100 * facts["new"][0]), "new_month": facts["new"][1], "new_most": 2 * facts["new"][1], "new_days": facts["new"][2], "new_share": amount_of(facts["new"][1] / 5),
        }
        text = self.words
        used = set(re.findall(r"\{(\w+)\}", text))
        must(used == set(fields), f"{self.language}.md: not known {sorted(used - set(fields))}, not used {sorted(set(fields) - used)}")
        return re.sub(r"\{(\w+)\}", lambda found: str(fields[found.group(1)]), text)


def amount_of(value):
    return f"{float(value):g}"


def main():
    is_check = "--check" in sys.argv[1:]
    if not (GAME.is_dir() and SERVER.is_dir()):
        print("Odds: the game and its server are not beside this repository, so nothing was compared")
        return 0 if is_check else 1
    facts = read_facts()
    changes = json.loads((ROOT / "tools/odds/changes.json").read_text(encoding="utf-8"))
    must(changes == sorted(changes, key=lambda change: change["date"], reverse=True), "changes.json: the newest comes first")
    must(changes[0]["facts"] == print_of(facts), f"The odds are not those of the last change. Say in tools/odds/changes.json what changed, from which day, with \"facts\": \"{print_of(facts)}\"")
    for language in LANGUAGES:
        text = Page(language, facts, (ROOT / f"tools/odds/{language}.md").read_text(encoding="utf-8"), changes).write()
        path = ROOT / "text" / language / "odds.md"
        if not is_check:
            path.write_text(text, encoding="utf-8")
        else:
            must(path.exists() and path.read_text(encoding="utf-8") == text, f"{path.relative_to(ROOT)} is out of date: run python3 -I tools/odds.py")
    print("Odds: as in the game and on the server" if is_check else "Odds written")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Changed as change:
        sys.exit(f"Odds: {change}")
