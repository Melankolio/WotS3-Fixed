# Data tables

[Index](../README.md) › [Files](README.md)

Field layouts of the tables that hold weapons, items, characters, shops and texts. PC files end in `.l` (little-endian), PS3 files in `.b` (big-endian).

## Contents

- [Common rules](#common-rules)
- [Overview](#overview)
- [Weapons and techniques](#weapons-and-techniques)
- [Items, accessories and shops](#items-accessories-and-shops)
- [Characters and models](#characters-and-models)
- [Difficulty, loot and rewards](#difficulty-loot-and-rewards)
- [Places and texts](#places-and-texts)
- [PS3 and PC](#ps3-and-pc)
- [Open questions](#open-questions)
- [See also](#see-also)

## Common rules

Everything in this page was **read in code** or in the data files, unless a line says otherwise.

- There is no signature, no version and often no record size in the file. The size is written in the program.
- "u16 n" is the number of records. −1 (`0xFFFF`) usually means "none".
- A name in square brackets is an address of the program that reads the table.
- Two kinds of text: `s8`, a length byte followed by ASCII text that ends with a zero, and UTF-16.

I checked the layouts by converting the American PS3 tables: 22 of them give exactly the PC file, byte for byte.

**Sizes.** The column "Plus" gives the count or record size in 侍道３plus when it differs.

## Overview

| Table | Records | Record size | Plus | Content |
|---|---|---|---|---|
| `SkillData` | 951 | 118 | 120 bytes | techniques |
| `BladeList` | 107 | 38 | | weapons |
| `Bladename` | 387 | text | 427 | names of weapons and parts |
| `BladePartsList` | 273 | 30 | 313 | weapon parts |
| `BladePartsObjectList` | 263 | variable | 303 | models of the parts |
| `ItemData` | 60 | 28 | 63 | items |
| `ItemList` | 537 | 10 | 591 | everything that can be sold |
| `ItemModelData` | 188 | variable | 208 | models of items and accessories |
| `AccessoryData` | 130 | 20 | 146 | accessories |
| `ShopData` | 1,713 | 6 | 1,838 | what each shop sells |
| `SmithData` | | variable | one more price | blacksmith |
| `ModelList` | 4 lists | 24 and 16 | more records | body and head models |
| `ModelSet` | | 16 | more records | body, head and options of a character |
| `NpcDefinition` | 887 | 48 | 52 bytes | NPCs |
| `NpcLocation` | 1,082 | 84 | 96 bytes | where and when an NPC appears |
| `NPCWeaponDataList` | 88 | 162 | 202 bytes | weapons of NPCs |
| `PartnerData` | 14 | variable | 18 | companions |
| `Drop` | 72 | 184 | 73 of 245 bytes | loot |
| `Evaluation` | 52 | 67 | 55 bytes | titles and points at the end of a game |
| `OmakePoint` | 49 | 8 | 80 | rewards |
| `JointExtra`, `DrivenDat` | | variable | more records | swinging and driven joints |
| `LabelDefinition` | | variable | | camera and place labels |
| `PositionData` | | 392 bytes in all | values corrected | arrival points of the hero |
| `GameText` | 5,074 | text | | interface texts |
| `NPCNameData` | | text | | names of NPCs |
| `soundDb`, `charPk` | | | | see [Sound](../3-program/audio.md) |

## Weapons and techniques

### SkillData

In `Common\Skill\`. u16 n, then the records. Loaded at `0x5E1310`, parsed by `0x5E1220` into 120 bytes in memory, read by `0x5E16C0`.

| Offset in the file | Type | Meaning |
|---|---|---|
| 0 | u16 | number |
| 2 | u16 | number of the name |
| 4, 6 | u16 | numbers |
| 8 | u8 | kind |
| 9, 11 | u16 | |
| 13 | u8 × 3 | flags; the low bits of the first one say whether the technique can be evaded |
| 16 | u16 | |
| 18 | u8 × 6 | flags. Flag 4 of byte 21: [the camera shakes](../6-gameplay/characters-and-combat.md#camera-shake) when the blow lands |
| 24 | u16 × 15 | pairs of limits |
| 54 | u16 × 32 | |

The extra u16 of 侍道３plus is at the end and nearly always zero.

### BladeList

One u8 (always 1), u16 n, then 19 i16 per weapon. The numbers of the weapons go up to 113, with holes.

| Field | Meaning |
|---|---|
| 0 | number |
| 1 | name, in `Bladename` |
| 2 to 7 | attack, defence, durability, two unknown values, weight |
| 8 | category |
| 9 | unknown |
| 10 | text of the description, in `GameText` |
| 15 to 18 | models of the blade, guard, grip and pommel, in `BladePartsObjectList`; −1 for a weapon in one piece |

### BladePartsList

One u8 (always 1), u16 n, then 30 bytes per part: 14 u16 and 2 u8.

| Field | Meaning |
|---|---|
| 0 | number |
| 1 | name, in `Bladename` |
| 2 | 0 blade, 1 guard, 2 grip, 3 pommel |
| 9 | number + 1 |
| 10 | number of the model |
| 11 | text of the description, in `GameText` |

`BladePartsObjectList`: u16 n, then u16 number, u16 kind and the path of the model, ended by a zero. Kinds 0 to 3 are blade, guard, grip and pommel; 4 to 7 are the same four for a second set of weapons.

### Technique lists

`KATATE.l`, `CHU.l` and the others set the order and the links of the technique list in the menu, one file per stance.

## Items, accessories and shops

| Table | Layout |
|---|---|
| `ItemData` | u16 n, then 14 u16: number, category, …, icon (field 5), …, effects |
| `ItemList` | u16 n, then 5 u16: number, kind (2 part, 3 accessory, 4 item), number of the object, price, value when sold |
| `ItemModelData` | u16 n, folder (s8), extension (s8), then per model: u16 number, name (s8), 2 × u8 |
| `AccessoryData` | u16 n, u16 number of bones (13); per bone: u16 index and its name; then 20 bytes per accessory |
| `ShopData` | 10 u16, then category, shop and article (3 u16); the tenth u16 is the number of lines + 1; see [Shops](../6-gameplay/items-shops-rewards.md#shops) |
| `SmithData` | 50 u16 (prices), then two lists: u16 count and 18-byte records of 9 u16. Parsed by `0x4B5D60` |

The icon of an item is looked up in a fixed table of 47 numbers in the program (`0x86A2A8`, read at `0x5ECA6B`). A new icon needs a change there.

The file name `AccessroyText` is spelled this way in the game.

## Characters and models

### NpcDefinition and NpcLocation

Both start with 16 bytes: u16 n, 10 zero bytes and a u32 (offset of the texts for the first, size of the file for the second). They are prepared by `0x61A290` and `0x61AD00`. The fields are described in [NPCs and companions](../6-gameplay/npcs-and-companions.md#npcdefinition).

What 侍道３plus changes:

| Table | Record | Change |
|---|---|---|
| `NpcDefinition` | 48 → 52 bytes | the list of values per difficulty at `+0x24` goes from 4 to 8 bytes |
| `NpcLocation` | 84 → 96 bytes | the numbers of Parameters become u16, because number 256 is used; the conditions on characters go from 4 to 5 |

### NPCWeaponDataList

u16 n, then u16 number and, for each of the 4 difficulties, 10 pairs of u16: weapon and chance in per cent. Parsed by `0x5B7390`, used by `0x5B0B90`.

### Model tables

| Table | Layout |
|---|---|
| `ModelList` | 4 u16 (counts), extension and folder (s8), then bodies of 24 bytes (numbers, flags, f32 scale), a u16, heads of 16 bytes, six pairs of u16, and named entries. The last u16 of a head is its number in the list of heads that can be opened. Readers: `0x420EE0`, `0x420F50`, `0x421430` |
| `ModelSet` | u16 n, then 8 u16 |
| `JointExtra` | u8, u8 number of blocks; per block: number, count, flag, and per joint its name, a u8 and 5 f32 for the spring |
| `DrivenDat` | bones moved by other bones: names of 32 bytes and keys of 112 bytes |
| `PartnerData` | in `Character.bra`; see [NPCs and companions](../6-gameplay/npcs-and-companions.md) |

## Difficulty, loot and rewards

### Drop

u8 n, then for each kind of enemy: u8 number and **3** levels. One level is a u8 (chance in per cent that something falls) and 10 lines of 3 u16: article of `ItemList`, chance, quantity. The article 348 is money.

There are four difficulties but three levels: one-hit kill uses the second level, like normal. Loaded at `0x5EB270`, used by `0x5EAF70` and `0x5EB100`. 侍道３plus has a fourth level for its new difficulty.

### Evaluation

In `UI\Evaluation\`. One line for each title that a game can earn. u16 n (52), u16 k (3), then per line:

| Offset | Type | Meaning |
|---|---|---|
| 0 | u16 | number |
| 2, 6 | u32 | two texts of `GameText` |
| 10 | 9 × u32 | points, read at `row × 4 + difficulty` (`0x41B343`); the row is `g+0xA0`, 0 or 1 |
| 46 | k × (u16, u8, u32) | conditions: kind, comparison, value |

Parsed by `0x41C0D0`. `0x41B160` chooses the line.

侍道３plus has 8 u32 per line instead of 11, and reads the points at `row × 5 + difficulty`.

### OmakePoint

u16 n (49), then u32 points and u32 number of the message in `GameText`. Loaded at `0x53A960`. The rank of the line decides the reward, see [Samurai points and rewards](../6-gameplay/items-shops-rewards.md#samurai-points-and-rewards).

## Places and texts

| Table | Layout |
|---|---|
| `Map\PositionData` | u16, three counts (u8), 3 bytes, then points: x, y, z and angle (f32), groups of points, and circles: x, radius, z. Reader `0x54C500` |
| `S3_machi_01_Path` | walking graph of the town: points (3 f32), then links with their length |
| `LabelDefinition` | u8 n, header, records of 8 bytes, then vectors (f32) |
| `MapList.l`, `InfoData` | maps; the second one describes the 8 maps of the information screen |
| `GameText`, `NPCNameData`, `Bladename` | see [Languages and texts](../3-program/settings-and-achievements.md#languages-and-texts) |
| `UIChipUVMT.l` | 839 rectangles of the interface pictures. The program adds 13 more itself (`0x40BD77` to `0x40C0DC`) with fixed numbers from 839 to 851, so a longer file must keep these numbers free |

## PS3 and PC

- The PC tables are those of the American PS3 version (BLUS30398), value for value.
- To convert a table, swap the u16, u32 and f32. Bytes, texts and a few u32 that are already little-endian on PS3 stay as they are. The list of u32 in `PartnerData` is such a case.
- The number of records does not tell whether a table has the format of 侍道３plus. Compare the size of the file with the count.

| Table | American PS3 and PC | 侍道３plus | Can it be brought back to the PC format? |
|---|---|---|---|
| `SkillData` | 118 bytes | 120 | yes, nothing useful is lost |
| `Drop` | 3 levels | 4 | loses the loot of the fifth difficulty |
| `NPCWeaponDataList` | 4 levels | 5 | the same |
| `NpcDefinition` | 48 bytes | 52 | the same |
| `NpcLocation` | 84 bytes | 96 | no: Parameter 256 and the fifth condition are used |
| `Evaluation` | 11 u32 | 8 | the PC table can simply be kept |
| `SmithData` | 50 prices | 51 | loses the price of infinite durability |

The places to change in the program are in [Reading longer records](../6-gameplay/items-shops-rewards.md#reading-longer-records).

## Open questions

- Most fields of `SkillData`, `ItemData` and `NpcDefinition`.
- The two lists of `SmithData`.
- Fields that are always 0 or −1: their size cannot be proved by comparing files.

## See also

- [Archives and file formats](archives-and-formats.md)
- [Items, shops and rewards](../6-gameplay/items-shops-rewards.md)
- [Characters and combat](../6-gameplay/characters-and-combat.md)
- [What Way of the Samurai 3 Plus adds](../8-going-further/plus-content.md)

---

Previous: [Archives and file formats](archives-and-formats.md) · [Index](../README.md) · Next: [Models and textures](models-and-textures.md)
