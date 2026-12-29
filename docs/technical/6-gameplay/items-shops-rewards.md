# Items, shops and rewards

[Index](../README.md) › [Gameplay](README.md)

Weapons and their parts, items, accessories, the blacksmith, shops, and the rewards given at the end of a game. It ends with the limits written in the program, which matter to anybody who wants to add content.

## Contents

- [Weapons and parts](#weapons-and-parts)
- [Items](#items)
- [Accessories](#accessories)
- [Blacksmith](#blacksmith)
- [Shops](#shops)
- [Samurai points and rewards](#samurai-points-and-rewards)
- [Hero appearance](#hero-appearance)
- [Limits in the program](#limits-in-the-program)
- [Reading longer records](#reading-longer-records)
- [Known defects](#known-defects)
- [Open questions](#open-questions)
- [See also](#see-also)

`g` is the global game state, see [Saves](saves.md). Unless a line says otherwise, everything here was **read in code**.

## Weapons and parts

A weapon record has 116 bytes (`0x74`). In play it is copied at `+0x20` of a larger object, described in [Characters and combat](characters-and-combat.md#weapon-in-play). Level: **Read in code**.

| Offset | Type | Meaning |
|---|---|---|
| `+0x00` | u16 | number in `BladeList` |
| `+0x02` | u16 | number of the name in `Bladename` |
| `+0x04` | UTF-16, 64 bytes | name |
| `+0x44` | i16 | attack |
| `+0x46` | i16 | defence |
| `+0x48` | i16 | durability |
| `+0x4A`, `+0x4C` | i16 | two other values of `BladeList` |
| `+0x4E` | i16 | weight, 0 to 3 |
| `+0x50` | u16 | category |
| `+0x54` to `+0x5A` | u16 × 4 | models of the four parts: blade, guard, grip, pommel |
| `+0x68` | i16 | level |
| `+0x6C` | u32 | field 10 of `BladeList`: text of the description |

Where weapons and parts are kept:

| Place | Address | Size | Level |
|---|---|---|---|
| Carried weapons | `g+0x7E0` | 3 records of 204 bytes | Code |
| Weapon chest | `g+0xA4C` | 200 records of 204 bytes; number at `g+0xA9AC` | Code |
| Capacity of the chest | `g+0xA9AE` | counted in tens; starts at 2, up to 20 | Code |
| Parts in the bag | `g+0x50824` | 300 records of 20 bytes | Code |
| Parts at home | `g+0x51F94` | 1,000 records of 20 bytes | Code |
| Weapons obtained at least once | `g+0xA9B0` | one byte per number of `BladeList` | Code |

A part record holds its number (u32), two values drawn when it is bought or found, a u32 equal to 1, and a durability (130). `0x5E77D0` adds a part.

The weapons of an NPC are drawn again each time the NPC appears (`0x62E700`). The record of the NPC gives a key: 0 for none, 1 to 9,999 for a draw in `NPCWeaponDataList`, 10,000 and more for a fixed weapon, number − 10,000. **Read in code.**

## Items

Items are kept in three bags of 50 places at `g+0xAA70`, `g+0xAB38` and `g+0xAC00`. The second is the bag carried by the hero. The third receives the items of category 14 (test at `0x5E8056`). One place is 4 bytes: i16 number, u8 quantity, u8. An empty place has the number −1.

| Address | Role | Level |
|---|---|---|
| `0x5E8240` | finds an item in the carried bag | Code |
| `0x5E8030` | adds an item | Code |
| `0x5E7890` | inside the function that removes an item | Code |
| `0x5E85C0` | reads the three quick slots, i16 at `g+0x596D4` | Code |
| `0x5EC1E0` | effect "raise maximum HP", limited to 9,999 | Code |
| `0x5EC570` | effect that changes attack, defence and the value `+0x6A` of the weapon | Code |

`ItemData.l` holds 60 items of 14 u16. Each item can have several effects: a kind and up to three values.

The effect "raise maximum HP" simply adds its value. 侍道３plus has an extra rule for a value of zero: it brings the maximum back to 1,000. The PC program does not know this rule, so the matching item of 侍道３plus does nothing there. WotS3+ Fixed adds the rule. **Confirmed in game.**

## Accessories

| Data | Address | Level |
|---|---|---|
| Owned | `g+0xACC8`, 200 bytes | Code |
| State | `g+0xAD90`, 200 × 64 bytes: two f32 at `+0x34` and `+0x38` (1.0 at first), order of acquisition (`+0x3E`, `0xFF` = never) | Code |
| Data | `Common\...\AccessoryData.l`, names in `AccessoryNameList` and `AccessroyText` (spelled so) | Code |

`0x5E7970` gives an accessory. It refuses numbers of 200 and more, and the ones already owned.

27 accessories (84, 85 and 92 to 116) belong to the paid content "Accessory Set" (Steam application 428312). The program asks Steam at `0x40DA3C` and keeps the answer at `g+0x59771`; the menus hide these accessories when it is 0. **Read in code.** In 侍道３plus some of them are ordinary rewards.

## Blacksmith

`SmithData.l` holds prices (50 u16) and two lists of 18-byte records. The manager is at `0x969BB0`. Level: **Read in code**.

| Address | Role |
|---|---|
| `0x4992A0` | input of the improvement menu |
| `0x497CA0` | price of a line |
| `0x4982E6`, `0x498440` | arrow and "+" shown on the durability line |
| `0x4988E0` | confirms; the values are added at `0x498822` |
| `0x48CF20` | list that slides under the highlight |
| `0x4A3F68` | achievement for making a weapon |

- Durability is improved one bar at a time. Price: entry `18 + durability` of the table. The limit of 5 is tested in several places (`0x497CD1`, `0x497CE3`, `0x498301`); all of them must agree if the limit is moved.
- The highlight and the text of a line do not move at exactly the same speed. Any change of the frame rate makes this visible. See [HUD and resolution](../4-picture/hud-and-resolution.md).
- Having a weapon appraised costs 500.
- `0x552B20` plays the lines of the merchants and smiths. It builds 20 names on the stack and refuses numbers above 19 (`0x552C77`).

## Shops

`Common\UI\Shop\ShopData.l` starts with ten u16, followed by 6-byte records: category (0 to 7), shop (0 to 9), number in `ItemList`. The reader is `0x492610`. Level: **Read in code**.

- The shop number is limited to 9 (`0x492CD1`).
- The reader stops at the end of the first matching block. All lines of one category and shop must stay together.
- The list in memory grows as needed, so the number of lines is free.
- `ItemList.l` gives for each article its kind (2 part, 3 accessory, 4 item), the number of the object, the price, and the value when sold.

What the shops remember:

| Address | Content | Cleared by a new cycle | Level |
|---|---|---|---|
| `g+0x593B8` | weapon bought, one byte per weapon (written at `0x493981`) | yes | Code |
| `g+0x59480` | part bought, 300 bytes, no limit check (`0x493D95`, `0x494A3F`) | yes | Code |
| `g+0x59728` | money spent in each shop, 8 × u32 (`0x492DAE`); dropped by the merchant when killed (`0x623D90`) | yes | Code |
| `g+0x2A8` | money spent in all, up to 99,999 (`0x492D6E`) | yes | Code |

## Samurai points and rewards

At the end of a game, `0x541040` computes the points:

`points = value of the title + 100 × companions − 50 × faults`

- The value comes from the title earned (`Evaluation.l`, chosen by `0x41B160`), the row `g+0xA0` and the difficulty (`0x41B330`).
- Companions are the ones who follow the hero at that moment.
- Faults are counted in `g+0x2D4`: killing characters who should not be killed.
- The total at `g+0x230` is kept from game to game, between 0 and 100,000.

`0x53AAE0` then gives each reward whose number of points is reached and whose flag (`g+0x754` + rank) is still 0. The reward depends on the **rank in the file `OmakePoint.l`**, not on a reward number: `0x53A2B0` is a switch with 49 cases. Level: **Read in code**.

| Rank | Points | Reward |
|---|---|---|
| 0, 1, 2 | 100, 200, 1,000 | heads and outfits 3, 4, 5 |
| 3 | 2,000 | head 6 |
| 4 to 13 | 1,600 to 6,200 | outfits 6 to 15 |
| 14 | 6,400 | outfits 16 and 17 |
| 15 to 36 | various | accessories |
| 37 | 800 | two-sword stances |
| 38 | 1,200 | difficulty "hard" |
| 39 | 4,000 | difficulty "one-hit kill" |
| 40 to 44 | 7,000, 4,200, 8,600 × 3 | extra options, kept in `System.dat` for every save |
| 45, 46, 47 | 600, 3,200, 6,800 | 20 more places in the weapon chest |
| 48 | 10,000 | message of the developers |

Two traps when changing this table:

- The file is used in its own order, without sorting. Inserting a line shifts every reward after it.
- There are 49 flags in the save, followed by other data. A longer table overwrites them. The 80-line table of 侍道３plus on an unmodified program gives wrong rewards and damages the save.

## Hero appearance

| Data | Address | Limit | Level |
|---|---|---|---|
| Unlocked heads | `g+0x3B8`, 8 bytes | 0 to 7 (`0x41C550`, `0x41C590`) | Code |
| Unlocked outfits | `g+0x3C0`, 18 bytes | 0 to 17 (`0x41C530`, `0x41C570`) | Code |
| Current choice | `g+0xBC`, `g+0xBD` | | Assumption |

Entries 0 to 2 are open from the start. The menus (`0x52CDD0`, `0x52EB70`) test the position of the cursor instead of the number of the entry. This is harmless as long as the list has no hole. The pictures of the menu are set at `0x52C490` and `0x52E5D0`.

## Limits in the program

Level: **Read in code**.

| Subject | Limit | What happens beyond |
|---|---|---|
| Part bought | 300 bytes at `g+0x59480` | overwrites the next data |
| Accessories | 200 | refused |
| Items per bag | 50 | refused |
| Parts in the bag, at home | 300, 1,000 | |
| Weapon chest | 200 | |
| Shops | 0 to 9 | |
| Hero heads, outfits | 8, 18 | refused |
| Rewards | 49 | no reward; flags overflow |
| Companion kinds | 14 (`0x867DE4`) | unknown companion |
| Icon of an item | 47 (table `0x86A2A8`) | |
| Lines of merchants | 20 | refused |

The save has 28 bytes that nothing uses, at `g+0x595B0`, just after the flags of the parts. They can hold flags for a few more parts.

## Reading longer records

Seven tables of 侍道３plus have longer records than on PC, with no version number to tell them apart. The program can be made to read them by changing constants of the same length: sizes and offsets inside existing instructions. I did this with neutral data first, then with the real tables. **Confirmed in game.**

| Table | Places to change |
|---|---|
| `SkillData` | `0x5E12EF` |
| `Drop` | `0x5EB290`, `0x5EB2A5` |
| `NPCWeaponDataList` | `0x5B73E6` |
| `NpcDefinition` | `0x61A2CC`, `0x61A3D6`, `0x61A3E2`, `0x61A40A`, `0x61A9C3`, `0x61AA83`, `0x61AAE3`, `0x61AB43`, `0x61ABA3`, `0x61AC03` |
| `NpcLocation` | `0x61AD3C`, `0x62F068`, `0x62F27B`, `0x62F28B`, `0x62F2AA`, `0x62F2DD`, `0x62F3F8` |

`Evaluation` and `SmithData` are easier to keep in the PC format. The record sizes are in [Data tables](../2-files/data-tables.md).

## Known defects

| Symptom | Cause | Address | Principle of the fix | Level | WotS3 Fixed |
|---|---|---|---|---|---|
| Faces of merchants, smiths and companions are blurred in their menus | the near blur of the depth of field stays on | see [Rendering](../4-picture/rendering.md) | no near blur in these menus | Game | fixed |
| French version: 39 lines of three merchants and smiths are in English | not translated in `Shop04.sx`, `Shop05.sx`, `Shop06.sx` | data | translate | Game | fixed |

## Open questions

- Meaning of the first ten u16 of `ShopData` and of the two lists of `SmithData`.
- Meaning of the row `g+0xA0` of the points table. A menu writes it at `0x532857`.
- Use of the first item bag, probably the one kept at home, and of category 14.

## See also

- [Characters and combat](characters-and-combat.md)
- [Data tables](../2-files/data-tables.md)
- [Saves](saves.md)
- [What Way of the Samurai 3 Plus adds](../8-going-further/plus-content.md)
- [NPCs and companions](npcs-and-companions.md)

---

Previous: [Characters and combat](characters-and-combat.md) · [Index](../README.md) · Next: [Saves](saves.md)
