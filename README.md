# Witch King Unbound

![Malekith and his black dragon above the towers of Naggarond](docs/art/cover.jpg)

### [Subscribe on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3863803038) · [See it before and after](https://vishwajeetv.github.io/witch-king-unbound/)

> **Unofficial.** This is a submod of SFO: Grimhammer III for Total War: Warhammer III, but not an official one. The SFO
> team didn't make, endorse or review it, so please report problems
> [here](https://github.com/vishwajeetv/witch-king-unbound/issues), not to them.

Your Malekith gets stronger with every level. His spells evolve, and his regiments, heroes and technologies rise with him.
I made it for fun. It's a power fantasy, not a balance patch.

## Before and after

Malekith on Seraphon, without skills or items:

| Stat | SFO | Level 50 | Level 75 |
|---|---|---|---|
| Hit points | 11,500 | 27,025 | 40,250 |
| Armour | 90 | 198 | 290 |
| Weapon damage | 600 | 762 | 900 |
| Melee attack | 65 | 87 | 105 |
| Leadership | 85 | 117 | 145 |
| Ward save | 0% | 27% | 50% |
| Spell intensity | +0% | +312% | +773% |

- **Six spells** evolve twice each. Doombolt ends as the Comet of Casandora, Word of Pain as Final Transmutation.
- **All 11 Dark Elf Regiments of Renown** grow with him and with their own rank, at half the upkeep.
- **Heroes in his army** are wounded instead of killed, and grow as he does.
- **All 119 technologies** help his armies: 69 are multiplied, 50 add a small bonus to every army.
- **11 new skills** replace the campaign and Winds of Magic skills. His chariot is gone.
- **Naggarond and Har Kaldra** get new bonuses in Immortal Empires.

Only a human-played Malekith gets the bonuses, in campaign. An AI Malekith gets none, though he shares the changed skill tree.

**Status:** pre-release. The numbers were checked against the mod's and SFO's files, but a full campaign hasn't been confirmed yet.

## Install

1. Subscribe to [SFO: Grimhammer III](https://steamcommunity.com/sharedfiles/filedetails/?id=2792731173). It's required.
2. **[Subscribe to Witch King Unbound](https://steamcommunity.com/sharedfiles/filedetails/?id=3863803038)** and tick it in the launcher.
3. For levels 51 to 75, also [subscribe to the level 75 cap](https://steamcommunity.com/sharedfiles/filedetails/?id=3863803044). It raises the cap for every lord.

The mod writes `witch_king_unbound_log.txt` to the game folder. Please attach it when you report a problem.

## Build it yourself

`src/build_wku.py` reads the vanilla game and SFO, then writes both packs to `src/wku_out`. It needs Python 3.14, the game,
SFO, and `schema_wh3.ron` from [rpfm-schemas](https://github.com/Frodo45127/rpfm-schemas) in `src/dl_schema`. The paths are at
the top of the script. The campaign logic is in `src/wku_script.lua`.

- `docs/data.js` holds the page's numbers. They mirror the script, so change them together.
- `tools/art.py` paints the pictures with Nano Banana Pro (needs a `GEMINI_API_KEY`).
- `tools/steam_cards.py` and `tools/steam_publish.py` make and upload the Workshop gallery.
- The page follows its own [design system](https://vishwajeetv.github.io/witch-king-unbound/docs/design-system.html).

## Credits

Made for fun by [vishwajeetv](https://github.com/vishwajeetv): the design choices are mine, and Claude Code built the mod and the
page from them. SFO is the work of the SFO team. Total War: WARHAMMER III is by Creative Assembly and SEGA, and Warhammer
belongs to Games Workshop. Fan-made and free, not affiliated with any of them.
