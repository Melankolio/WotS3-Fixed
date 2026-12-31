# What Way of the Samurai 3 Plus adds

[Index](../README.md) › [Going further](README.md)

侍道３plus is an extended version of the game, sold on PS3 in Japan only, from 29 October 2009 (BLJS50009). This page lists what it adds in data and in code, what it does not contain, and what this means for the PC version.

## Contents

- [Before you start](#before-you-start)
- [Inventory](#inventory)
- [What does not exist](#what-does-not-exist)
- [Weapons and parts](#weapons-and-parts)
- [Accessories and items](#accessories-and-items)
- [Fifth difficulty](#fifth-difficulty)
- [Infinite durability](#infinite-durability)
- [The four wives](#the-four-wives)
- [Heroes and hidden outfits](#heroes-and-hidden-outfits)
- [Rewards](#rewards)
- [Trophies](#trophies)
- [Scripts](#scripts)
- [Table formats](#table-formats)
- [Version 1.00 and version 1.01](#version-100-and-version-101)
- [Bringing it to PC](#bringing-it-to-pc)
- [Open questions](#open-questions)
- [See also](#see-also)

## Before you start

WotS3+ Fixed is the PC version of this content. The player needs an image of their own PS3 disc, and the installer takes the content from it. This documentation gives no way to copy or decrypt a disc.

Unless a line says otherwise, this page was **read in code** or in the data files. Where it says "**Confirmed in game**", I saw it on PC with the ported content.

## Inventory

| Subject | Added | Where it lives |
|---|---|---|
| Weapon parts | 40, with 41 models | `BladePartsList`, `Weapon\Model\` |
| Accessories | 16 | `AccessoryData`, `Item\mdl\` |
| Items | 3 | `ItemData` |
| Lines in shops | about 125 | `ShopData` |
| Difficulty | 1, "very hard" | program and 5 tables |
| Durability of weapons | 1 value above the maximum | program, `SmithData` |
| Companions who can be married | 4 | `PartnerData`, `NpcDefinition`, scripts |
| Hidden outfits | 5 for women, 2 for the hero | `ModelList`, `ModelSet` |
| Voice of the heroine | 31 clips | sound bank |
| Rewards | 31, from 49 to 80 | `OmakePoint`, program |
| Trophies | 10, from 50 to 60 without the platinum one | program |
| Script instructions | 2 | program |
| Scripts changed | 96 `.sx`, and the NPC scripts | `Script\` |
| Corrections | positions of the hero, walking graph of the town | `PositionData`, `S3_machi_01_Path` |

## What does not exist

Comparing the two discs file by file shows that 侍道３plus has:

- no new place;
- no new fighting move or animation of the body (three facial sequences are added);
- no new music or ambience;
- no new `.sx` command and no new kind of data table.

It also lacks things that the western and PC versions have: western languages, one hero outfit (`sjk22`), one accessory (`ac_s22goggle`), and the paid accessory set as a separate purchase.

The shaders were compiled again; I found no feature that depends on this.

## Weapons and parts

- Parts 273 to 312. Twelve of them are sold in shops. The others are found on enemies or given.
- Their descriptions use texts 2113 and above. On PC the same numbers are partly taken by other texts, so the descriptions must get new numbers.
- The table "part already bought" of the save has 300 bytes on PC. The added parts go beyond it, see [Limits in the program](../6-gameplay/items-shops-rewards.md#limits-in-the-program).

## Accessories and items

- Accessories 117 to 132.
- Items 60, 61 and 62:

| Item | Effect | On an unmodified PC program |
|---|---|---|
| 60, elixir of youth | brings the maximum HP back to 1,000 | adds 0: no effect |
| 61, 62, oil and whetstone | change the weight of the weapon, 0 to 3 | the values go to attack and defence |

Both rules are missing from the PC program and must be added. **Confirmed in game.**

## Fifth difficulty

| Subject | Value |
|---|---|
| Number | 4 |
| Damage received by the hero | × 5 |
| Damage dealt by the hero | × 0.3, at least 1 |
| Display of the targeted enemy | hidden |
| How to open it | 4,500 samurai points |
| Loot | a level of its own in `Drop` |
| Weapons of NPCs | a level of its own in `NPCWeaponDataList` |

The damage and the way to open it were **confirmed in game** on PC. The hidden display is only read in the PS3 program. The spread of new weapons gets a fifth row, and the other rows are balanced again. The two tables of the PC program have no room for it and must be moved (see [Difficulty](../6-gameplay/characters-and-combat.md#difficulty)).

## Infinite durability

- In the original game, a weapon of level 50 never wears. In 侍道３plus it does.
- A weapon of level 50 can receive a sixth value of durability from a blacksmith, for 1,500. Only this value stops wear. The menu shows it as "∞". The sign exists in the font of the PC version.
- When a level is gained, the durability is still set to 5 at level 50.
- NPCs can never have the value 6.

**Confirmed in game.**

## The four wives

Osei, Itsuse, Princess Araragi and Sensei can become companions and be married. They use NPC numbers `0x993` to `0x996` and entries 13 to 16 of `PartnerData`.

- The program has a fixed list of 14 companion numbers (`0x867DE4`). It must hold 18.
- Princess Araragi can be asked to attract or to keep away bad luck. This changes the chance of meetings through a script variable.
- One more small story, about Wakahiko, is in the scripts.

### Keeping a wife in New Game+

The scripts of Osei, Itsuse and Princess Araragi read parameters 254, 255 and 256: the meeting arranged by the matchmaker. A new game after an ending (`0x41CA80`) clears the parameters and then keeps the partner who lives at home. With her parameter at 0, the script plays lines of amnesia and never offers to follow.

The PS3 program puts these three values back (function `0x742a0`). WotS3+ Fixed does the same since 1.02: at the end of `0x41CA80`, and at the end of the loading of a save (`0x41C51B`), which repairs a save already affected. **Confirmed in game** with the Princess; for Osei and Itsuse, only the value was checked.

How companions work is described in [NPCs and companions](../6-gameplay/npcs-and-companions.md).

## Heroes and hidden outfits

- Two hero outfits: `sjk29`, and `os_sjk1`, a heroine with her own voice group (`0x20`). The group comes from the head record of `ModelList`; no script names it. They come with 1,700 and 3,500 points.
- Five hidden outfits for women. Each is opened by reaching an ending while the woman follows the hero, and is then chosen in a menu of secret settings when a game starts.
- The hidden outfit is not another character. When the character is created, the program swaps the number of the model set for another one: `0x13` becomes `0xBB` (Osei), `0x14` `0xBE` (Shizuru), `0x0E` `0xBA` (Itsuse), `0x11` `0xB9` (Araragi), `0x18` `0xBC` (Sensei). The hero is left out: a costume picked for the hero is shown as it is.
- These outfits can also be unlocked for the hero, like the other costumes: defeat the woman with the blunt edge while she wears it. The program records the costume with `0x435C70`. WotS3+ Fixed gives the outfit really worn since 1.03; before, it always recorded the usual one. **Confirmed in game** for Osei; the other four use the same table.
- In one execution scene the outfit of Osei is part of a separate object. 侍道３plus has a second object for it, but the name test there is incomplete. The PC program loads this object at `0x586102` and compares names at `0x583ACA`.

## Rewards

80 lines instead of 49. The file is sorted by points and the ranks are all shifted: a line of one version must never be read with the program of the other. Main additions:

| Points | Reward |
|---|---|
| 1,500 to 9,300 | accessories |
| 1,700 | hero outfit |
| 3,500 | heroine |
| 4,500 | very hard |

12 of the accessories given here are part of the paid set on PC. WotS3+ Fixed does not give them.

## Trophies

61, with the platinum one. The new ones:

| No. in Plus | Condition |
|---|---|
| 10 | finish the game in very hard |
| 42 to 45 | take Osei, Itsuse, Araragi, Sensei as a companion |
| 49 | defeat the demon Amanojaku |
| 54 to 57 | open four hidden outfits |

Steam only knows the 50 of the base game. WotS3+ Fixed keeps the ten others in `System.dat` and shows them in a list in the game.

## Scripts

Two instructions exist only in 侍道３plus, both in NPC scripts:

| Instruction | Effect |
|---|---|
| 3048 | puts an accessory on an NPC |
| 3050 | tests whether an ending has been seen |

Everything else uses existing instructions. See [NPC behaviour scripts](../7-scripts/scripts-npc.md).

## Table formats

Seven tables have longer or shorter records, without any mark in the file: `SkillData`, `Drop`, `NPCWeaponDataList`, `NpcDefinition`, `NpcLocation`, `Evaluation` and `SmithData`. Fifteen others only have more lines. Sizes: [Data tables](../2-files/data-tables.md#ps3-and-pc).

The saves of the two PS3 versions have different layouts and cannot be exchanged.

## Version 1.00 and version 1.01

The update 1.01 changes little:

| Subject | 1.00 | 1.01 |
|---|---|---|
| Elixir of youth at 9,999 | refused | accepted |
| 15 accessories (paid content on PC) | not in shops | in shops |
| Accessory 108 | old name | new name |
| Trophies for the outfits of Osei and Araragi | exchanged | correct |
| Contact counters of three women in hidden outfits | wrong | correct |
| Naming a weapon | old letters can remain | correct |

- The PC version never had the naming fault of the last line.
- The rest of the update concerns the PS3 system.
- WotS3+ Fixed is built from version 1.00 and carries over the useful corrections in its own way.

Four known faults belong to the base PS3 version (侍道３): money of Dojima, the technique list that can never be full, defence below −101, and the name of one technique. None of them exists on PC.

## Bringing it to PC

What I learned, in short:

| Subject | Lesson | Level |
|---|---|---|
| Tables | convert the byte order, then widen the readers of the program | Game |
| Models | the PC program reads big-endian NIF files; only the pixel blocks need a conversion | Game |
| Textures inside models | a block of the PS3 renderer must be rebuilt and its flag "persistent data" cleared, or the game crashes at `0x805096` | Game |
| Texts | numbers 2153 to 2206 exist and are empty on PC, ready for the rewards | Code |
| Rewards | the program chooses by rank: move the file and the switch together | Game |
| Shops | sort the lines so that each block stays in one piece | Game |
| Saves | nothing in the base save has room for the new flags, except a few unused bytes | Code |

A save that contains added objects can crash the original game or WotS3 Fixed: these programs look for data that they do not have. Keep separate copies of the saves.

A mod made for the original program cannot be combined with WotS3+ Fixed.

## Open questions

- Use of the extra u16 of `SkillData`.
- Reason for the new compilation of all shaders.

## See also

- [Data tables](../2-files/data-tables.md)
- [Items, shops and rewards](../6-gameplay/items-shops-rewards.md)
- [Characters and combat](../6-gameplay/characters-and-combat.md)
- [NPCs and companions](../6-gameplay/npcs-and-companions.md)
- [Overview](../1-start-here/overview.md)

---

Previous: [NPC behaviour scripts](../7-scripts/scripts-npc.md) · [Index](../README.md) · Next: [Dead ends and open questions](dead-ends-and-open-questions.md)
