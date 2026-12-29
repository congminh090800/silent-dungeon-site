# Chances of chests, draws and fusion

**These are the chances of the random items in Silent Dungeon: Infinity Magic: chests, the lucky draw, the starter pack and spell fusion.** The game rolls by exactly these numbers. The same tiers and chances are shown in the game before you spend anything.

Last changed on {last_changed}.

## How to read this page

- Tiers from low to high: E, D, C, B, A, S and SS.
- Within a tier, every item of a kind is equally likely unless this page says otherwise. The chance of one item is the chance of its tier divided by the number of items in it.
- Small numbers are rounded to four digits.
- Chances do not depend on who you are, what you paid or what you got before, except for the guarantees named here.
- Days begin at midnight UTC.

## Chests

Each chest holds one weapon. Before it opens you choose which hero the weapon is for. All heroes have the same number of weapons in each tier. The names are at the end of this page.

### {wooden}

- From ads you choose to watch: {wooden_ads} a day.
- Always beside the weapon: {wooden_gold} gold and {wooden_materials} materials.

{table_wooden}

### {silver}

- From an ad you choose to watch ({silver_ads} a day) and every {week} days of checking in.
- By playing: the first win of stage {chest_stage} of a land (two chests from land {double_from} on), levels, achievements, and your first message to us.
- Always beside the weapon: {silver_gems} gems and {silver_materials} materials.

{table_silver}

### {purple}

- For gems: 1 for {purple_price}, {purple_ten} for {purple_ten_price}. Also every {fortnight} days of checking in.
- By playing: the first win of the last stage of a land (two chests from land {double_from} on) and achievements.
- Always beside the weapon: {purple_gems} gems and {purple_materials} materials.
- **Guarantee:** if {purple_sure} chests in a row would bring no S, the last of them does: at the latest the {purple_sure}th purple chest holds a weapon of tier S. Every purple chest counts, bought or not. The count begins anew after each S.

{table_purple}

Each hero has two rare weapons, one that exists from tier A and one that exists only in tier S. Chests that are bought, come from an ad or from the daily check-in never hold them. Chests earned by playing can.

## New Year chest

Sold from {event_from} to {event_until}. 1 chest costs {event_one} gems, {event_a} cost {event_a_price} and {event_s} cost {event_s_price}. One more comes for checking in on {event_days} days of the event, and one for inviting friends. All have the same chances.

Each chest holds one thing:

{table_event_prizes}

Then its tier is rolled. A weapon is the event's own in {event_own} of cases. In the other {event_rest} it is one of all other weapons of your chosen hero in that tier, the rare ones too. Clothes and pets are always the event's own. The columns after the second show the chance of one single item out of one chest:

{table_event_items}

- **Guarantee for {event_a} at once:** if none of them holds a weapon of tier A or S, the last chest is turned into a weapon of tier A.
- **Guarantee for {event_s} at once:** the same for every {event_a} chests, and at least one weapon of tier S. If there is none, the last chest without a weapon of tier A or S is turned into one.
- A guaranteed weapon is also the event's own in {event_own} of cases.
- Guarantees hold within one purchase. Chests bought one by one do not add up.

The event's own things:

- Weapons: {event_weapons}
- Clothes: {event_clothes}
- Pet: {event_pet}

## {draw}

1 draw costs {draw_price} gems, {draw_ten} cost {draw_ten_price}. A draw brings a spell. Once clothes are open (after stage 1-{gear_from}, or as soon as you own some), {spell_share} of draws bring a spell and {clothes_share} a piece of clothing, with the same chances for the tiers.

{table_draw}

- **Guarantee A:** at the latest the {sure_a}th draw since your last spell of tier A or better brings a spell of tier A or better.
- **Guarantee S:** at the latest the {sure_s}th draw since your last spell of tier S brings a spell of tier S.
- Draws that bring clothes count towards both, but clothes of tier A or S do not reset the count. The draw that keeps a guarantee is always a spell.

Clothes in the draw ({clothes_count}): {clothes}

## {starter}

Beside its fixed contents it holds one random spell. It can be bought once.

{table_starter}

## Spell fusion

Two spells become one. The chance stands on the screen before you fuse.

### Pairs that never fail

Two of the same spell up to tier A always succeed. Two of the same S do not: see “Two of the same S” below.

{table_sure}

### Two different spells

The tables show the chances without charms, and for the first try. The three results of a row add up to 100%.

{table_pairs}

- **What a failure takes:** one spell or both, as in the table. If one is lost it is the one of the lower tier, and between equal tiers the one put in second. All of the gold comes back. Charms are used up.
- **On the fusion screen** the chance to lose both is a share of the failures. For B + B it says {both_shown}, which is {both_whole} of all tries, as in the table.
- **{lucky}:** adds what the table says, up to {most_luck} at once.
- **{guard}:** a failure takes no spell. The chance of success stays the same.

### Failures add up

When two different spells of the same tier fail, the next try in that tier has a better chance, until one is certain. The count goes back to zero when such a fusion succeeds. Pairs of uneven tiers do not add to it and gain nothing from it.

{table_tries}

### Two of the same S

Two of the same S spell, a rainbow prism and {ss_gold} gold can become a spell of tier SS, made by AI for you alone. The chance is {ss_start} at the first try. Each failure adds {ss_more} to the next, and try {ss_sure} is certain. The count goes back to zero after a success.

- **What a failure takes:** one of the two spells. The gold and the prism stay.
- **Charms** cannot be used.
- **Once it has succeeded** the spell only has to be made. If that cannot be done at once, you keep the spells, the gold and the prism, and the next try is certain.

### Which spell comes out

After a success you see {cards} spells of the tier reached and pick one. There are {per_tier} spells in each tier, listed below, and the two put in are never among the cards.

The cards are drawn one after the other. Each spell has a weight: {weight} to begin with, and for each of the two spells put in, {weight_element} more for the same element, {weight_form} more for the same form and {weight_effect} more if they share an effect. The chance of a spell is its weight divided by the weights of all that can still be drawn. No more than {aids} of the cards is a spell that does no damage, as long as others are left. Two different S spells bring one of the {s_left} other S spells by the same rule.

### New spells made by AI

A fusion that succeeds can lay a new spell on the table as one of the {cards} cards. The chance of that is at most {new} and has two parts. Both are shown in the game before you fuse.

- **Never seen before:** a spell that AI makes for you. The chance is set for each tier and each month: {new_share} divided by the number of fusions of all players that reached the tier in the month before, but never more than {new}. About {new_month} such spells are meant to appear in a month. Once {new_most} have appeared, the chance is 0% until the next month. It is also 0% while none can be made.
- **New release you lack:** a spell that another player found in the last {new_days} days. The chance is what is left of the {new}. Each such spell of that tier which you do not own is equally likely. If there is none, the chance is 0%.

What a never seen spell does cannot be listed beforehand, because it does not exist yet. Its tier is always the tier reached. If it cannot be made, you get a known spell to pick instead.

## Fusing weapons, clothes and pets

These never fail: 100%.

- **Weapons:** two of the same weapon in the same tier become the same weapon one tier higher, up to S.
- **Clothes:** two pieces for the same slot and of the same tier become one a tier higher, up to S. It is always the kind you put in first.
- **Pets:** two pets of the same tier become one a tier higher, of the kind you put in first. Two of the same pet of tier S and a rainbow prism become SS.

## Weapons in the chests

A weapon exists from the tier named here up to S. Those from A and S are the rare ones. The event's weapons are listed with its chest.

{table_weapons}

## Spells by tier

{table_spells}

## Not on this page

What foes and bosses leave in a stage is shown in the game, on the screen of that stage, before you enter. Every few levels you get a free random spell; all spells of its tier are equally likely.

## Changes

{changes}

[Terms of use](terms.html) · [Support](support.html)
