# Saves

[Index](../README.md) › [Gameplay](README.md)

The save files, their layout and checksum, what a new game keeps, and the map of the global game state they are copied from.

## Contents

- [Files](#files)
- [Reading and writing](#reading-and-writing)
- [What is not saved](#what-is-not-saved)
- [New game and next cycle](#new-game-and-next-cycle)
- [System.dat](#systemdat)
- [Map of the game state](#map-of-the-game-state)
- [Table of characters](#table-of-characters)
- [PS3 saves](#ps3-saves)
- [Advice for editing](#advice-for-editing)
- [Open questions](#open-questions)
- [See also](#see-also)

## Files

Folder: `My Games\Ghostlight Ltd\Way of the Samurai 3\` in the Documents folder of the player. Steam Cloud copies these files.

| File | Size | Content |
|---|---|---|
| `Samurai3_NN.SAV` | 366,284 bytes (`0x596CC`) | one save slot |
| `System.dat` | 132 bytes (`0x84`) | settings and what is shared by all slots |

Layout of a slot. Level: **Read in code**, checked on real files.

| Offset in the file | Size | Content |
|---|---|---|
| `0x0` | `0x20` | copy of `g+0x80` to `g+0x9F`; always zero, never read |
| `0x20` | `0x596A8` | copy of `g+0xA0` to `g+0x59747` |
| `0x596C8` | 4 | checksum |

`g` is the global game state, whose address is stored at `0x969A78`. A save is a plain copy of it, so **offset in the file = offset in g − `0x80`**. There is no compression, no encryption and no version number.

The checksum is the 32-bit sum of all the little-endian u32 before it.

## Reading and writing

Level: **Read in code**.

| Address | Role |
|---|---|
| `0x41C490` | copies the state into the buffer |
| `0x41C4F0` | copies the buffer into the state |
| `0x60EB60` | writes a file, then its sum (loop at `0x60EBB0`); used for the slots and for `System.dat` |
| `0x60EA10` | reads a file, checks its size and its sum |
| `0x60F6A0` | menu of the slots |
| `0x41C5B0` | text of a slot: the text number is at `g+0xB4` |
| `0x64CFE0` | builds the file name |
| `0x60F400` | saves `System.dat` |
| `0x60F2D0` | loads `System.dat`, then applies the volumes |

The buffers are at the addresses stored in `0x96C8D0` (slot) and `0x96C8D4` (system).

- Wrong sum in a slot: the game says that the save is damaged.
- Wrong sum in `System.dat`: all settings go back to their defaults.
- Before writing, the HP of the hero is copied from the character to `g+0xEC` and `g+0xEE` (`0x60E87B`). After loading it is put back (`0x5C36C0`). If the state flags `g+0xB6 & 7` are not zero, it is limited to 300.

## What is not saved

- The position of the hero. The save only holds a map and an entry point.
- Everything after `g+0x59747`. This includes Parameters 1013, 1014, 1022 to 1027, 1029 and 1042 to 1045 (see [Events and parameters](../7-scripts/events-and-parameters.md)).
- The local variables of NPC scripts.
- Accessories put on an NPC.
- The companion as an object. What is known about a companion is kept in the table of characters and in two blocks.

## New game and next cycle

Level: **Read in code**.

| Address | Role |
|---|---|
| `0x41D100` | new game: full reset, then partial reset |
| `0x41C820` | full reset: clears the whole saved area, sets the difficulty to normal, opens heads and outfits 0 to 2, copies the options of `System.dat` |
| `0x41CA80` | partial reset, also used alone when a game follows an ending (`0x5C3284`) |
| `0x41C640` | clears the companion who follows and the table of characters; called by the partial reset. A partner who lives at home (bit 4 at `+0xF4` of the block) is kept, with one record of the table |
| `0x551B30` | keeps a copy of the state in memory and puts it back |

What a game that follows an ending keeps:

| Kept | Cleared |
|---|---|
| money, items, parts, weapons, accessories | Parameters, phase, day (1) and time (8:00) |
| samurai points and rewards already given | statistics of the run, faults |
| heads, outfits, endings seen, techniques | table of characters, except the partner who lives at home |
| weapons obtained at least once | articles bought in each shop, money spent |

- The game counts as "following an ending" when `g+0xB6 & 7` is not zero.
- The number of the ending (`g+0x250`) is only written by a scene whose name begins with `p999/` (`0x5519D8`). Leaving Amana by its exit rolls the credits without setting it (`0x5C0E02`).
- An ending is marked as seen at `0x551A2B`, when its credits scene starts.

## System.dat

`System.dat` is a copy of `g+0x00` to `g+0x7F`, followed by the 32-bit sum. Defaults are set at `0x41D0A0`. Level: **Read in code**.

| Offset | Default | Meaning |
|---|---|---|
| `0x00`, `0x01` | 1 | camera page, first settings |
| `0x02`, `0x03` | 2 | camera page, speeds |
| `0x04`, `0x05` | 1 | camera page, last settings |
| `0x06`, `0x07`, `0x08` | 8 | three volumes |
| `0x09` | 1 | subtitles |
| `0x0A` | 1 | blood |
| `0x0B` | 0 | colour of blood, 0 to 11 |
| `0x0F` to `0x13` | 0 | options won as rewards; `0x0F` opens the colour of blood |
| `0x14` | 1 | setting of the sound page |
| `0x15` | 1 | target in battle |
| `0x16` | 1 | interface |
| `0x1A` | 1 | setting tied to Instant Kill |
| `0x1B` | 1 | automatic evade of known techniques (read at `0x44C1F7`) |
| `0x1D` | 1 | Parameter 1077 |
| `0x1E` to `0x7F` | not set | unused by the program |

The meanings of `0x00` to `0x05`, `0x14` and `0x1A` are an **Assumption**: I deduced them from the pages that write them.

The bytes from `0x1E` are saved and loaded but never used. I ran the real functions on them: a reset of the options, a new game and a load all leave them unchanged. WotS3+ Fixed keeps its own list of achievements there.

## Map of the game state

Level: **Read in code**, unless the line says "assumed". Offsets are those of `g`; subtract `0x80` for the file.

### Current game

| Offset | Type | Meaning |
|---|---|---|
| `0xA0` | u8 | row of the points in the table of titles |
| `0xA1` | u8 | difficulty, 0 to 3 |
| `0xA2`, `0xA3` | u8 | "hard" and "one-hit kill" are open |
| `0xA4` | u32 | money, up to 99,999 (Parameter 1034) |
| `0xA8` | u32 | chest of the household, up to 999,999 (Parameter 1035) |
| `0xAC`, `0xAD` | u8 | hour, minute |
| `0xB0` | i16 | phase of the story |
| `0xB2`, `0xB3` | u8 | scene flags (assumed) |
| `0xB4` | i16 | number of the text shown for the slot |
| `0xB6`, `0xB7` | u8 | state flags |
| `0xBC`, `0xBD` | u8 | head and outfit of the hero (assumed) |
| `0xBE` | UTF-16 | name of the hero, up to `0xDF` |
| `0xE0` | i32 | first map to load, −1 for none (written at `0x52DF83`) |
| `0xE4`, `0xE8` | i32 | otherwise: map and entry point |
| `0xEC`, `0xEE` | i16 | HP, maximum HP |
| `0xF0` | i8 × 320 | Parameters 0 to 319; numbers 5 to 17 are stored at 75 to 87 |
| `0x250` | i32 | current ending, −1 for none |
| `0x2A8` | u32 | money spent |
| `0x2D4` | i32 | faults, 50 points lost for each |
| `0x2E8` | i32 | damage received, up to 999,999 |
| `0x704` | i32 | hours elapsed |
| `0x787` | u8 | day, 1 to 100 (Parameter 1002) |
| `0x7A0` | i16 × 32 | unknown, −1 at first |
| `0xDF90` | | current job |

### Kept from game to game

| Offset | Type | Meaning |
|---|---|---|
| `0x230` | i32 | samurai points, 0 to 100,000 (Parameter 1068) |
| `0x3B8` | u8 × 8 | heads opened |
| `0x3C0` | u8 × 18 | outfits opened |
| `0x754` | u8 × 49 | rewards already given, by rank |
| `0x779` | u8 | two-sword stances; this is the flag of reward 37 |
| `0x788` | u8 × 23 | endings seen, in the order of the table at `0x93D348` |
| `0x7E0` | 3 × `0xCC` | carried weapons |
| `0xA4C` | 200 × `0xCC` | weapon chest |
| `0xA9AC` | i16 | weapons in the chest |
| `0xA9AE` | u8 | capacity of the chest, in tens |
| `0xA9B0` | u8 each | weapon obtained at least once, by number of `BladeList` |
| `0xAA70`, `0xAB38`, `0xAC00` | 50 × 4 | three bags of items; the second is the carried one |
| `0xACC8` | u8 × 200 | accessories owned |
| `0xAD90` | 200 × `0x40` | state of the accessories |
| `0x50020` | u8 × 1,024 | techniques learned |
| `0x50420` | u8 × 1,024 | techniques the hero evades alone |
| `0x50820`, `0x50822` | u16 | number of techniques learned; weapons fully mastered |
| `0x50824` | 300 × 20 | weapon parts in the bag |
| `0x51F94` | 1,000 × 20 | weapon parts at home |

### Characters and shops

| Offset | Type | Meaning |
|---|---|---|
| `0x514`, `0x60C` | 2 × `0xF8` | the companion who follows and the partner at home: number of the NPC first, state bits at `+0xF4` (2 follows, 4 lives at home) |
| `0x56DB4` | 512 × 16 | table of characters |
| `0x593B8` | u8 × 200 | weapon already bought |
| `0x59480` | u8 × 300 | part already bought |
| `0x595B0` | 28 bytes | unused |
| `0x596D4` | i16 × 3 | quick slots |
| `0x59728` | u32 × 8 | money spent in each shop |

### After the saved area

| Offset | Type | Meaning |
|---|---|---|
| `0x5974B` | u8 | set while the title screen runs |
| `0x59771` | u8 | the paid accessory set is owned |

## Table of characters

One record of 16 bytes for each NPC number, from 0 to 511, at `g+0x56DB4`. NPC scripts read and write it by field number. **Read in code.**

| Field | Meaning | Level |
|---|---|---|
| 0 | stage of the relation | Code |
| 2 | dead | Code |
| 6 | affection, 0 to 100 | Code |
| 7 | link: 1 follows the hero, 2 lives at home, 3 both | Code |
| 14, 15 | start and end of a personal timer, in steps of 6 minutes; `0xFF` when empty, `0xFA` in the first when it is over | Code |

The full list is in [Events and parameters](../7-scripts/events-and-parameters.md#table-of-characters).

## PS3 saves

| Version | Size of the saved area | Difference | Level |
|---|---|---|---|
| PS3 (BLUS30398) | `0x596C8` | same layout as PC, big-endian | Code |
| PS3 Plus (BLJS50009) | `0x56EE0` | different layout after `g+0x80`: for example, money is at `+0xB0` | Code |

A save of 侍道３plus can therefore not be converted by swapping bytes.

## Advice for editing

- Always write the sum again.
- Changing the hour alone can make a companion leave at once: the time of the promise is kept separately, in fields 14 and 15 of the table of characters.
- Do not give a number that the program does not know (weapon, part, item, accessory). Saves made with content of 侍道３plus can crash the original game.

## Open questions

- Use of `g+0x7A0`, of the row `g+0xA0`, and of the counters between `g+0x240` and `g+0x3B7`.
- Exact maximum length of the name of the hero.
- Purpose of the first 32 bytes of a slot.

## See also

- [Events and parameters](../7-scripts/events-and-parameters.md)
- [Items, shops and rewards](items-shops-rewards.md)
- [Settings and achievements](../3-program/settings-and-achievements.md)
- [What Way of the Samurai 3 Plus adds](../8-going-further/plus-content.md)

---

Previous: [Items, shops and rewards](items-shops-rewards.md) · [Index](../README.md) · Next: [Events and parameters](../7-scripts/events-and-parameters.md)
