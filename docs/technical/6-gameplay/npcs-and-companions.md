# NPCs and companions

[Index](../README.md) › [Gameplay](README.md)

Who stands on a map depends on two tables: one describes each character, the other says where and when each one may appear. The behaviour then comes from a script. This page explains both tables, the rules that bring people in, what happens to the dead and the knocked out, and how companions and the home are stored.

## Contents

- [From the tables to the street](#from-the-tables-to-the-street)
- [NpcDefinition](#npcdefinition)
- [NpcLocation](#npclocation)
- [Arrival on a map](#arrival-on-a-map)
- [Thieves, suspicious people and killers](#thieves-suspicious-people-and-killers)
- [Dialogue](#dialogue)
- [Dogeza and mercy](#dogeza-and-mercy)
- [Dead or knocked out](#dead-or-knocked-out)
- [Corpses placed on the maps](#corpses-placed-on-the-maps)
- [Companions](#companions)
- [Recruiting, affection, marriage](#recruiting-affection-marriage)
- [The home](#the-home)
- [The dojo](#the-dojo)
- [Defects of the original program](#defects-of-the-original-program)
- [Open questions](#open-questions)
- [See also](#see-also)

Addresses are those of the original Steam program. `g` is the main save block, pointer at `[0x969A78]`. "f0" to "f15" are fields of the [table of characters](../7-scripts/events-and-parameters.md#table-of-characters), `P[n]` is a [parameter](../7-scripts/events-and-parameters.md#parameters-0-to-319).

## From the tables to the street

Level: **Read in code**.

| File in `Common/Transition/` | Content | PC game |
|---|---|---|
| `NpcDefinition.l` | One record per character that can be placed: model, name, weapon, health, script | 887 records, ids 0x78A to 0xB27 |
| `NpcLocation.l` | One record per possible presence ("slot"): place, hours, phase, conditions | 1,082 records for 633 characters |
| `LabelDefinition.l` | Names used by the NPC scripts | see [NPC behaviour scripts](../7-scripts/scripts-npc.md#labels) |

`Character/PartnerData.l` (in `Character.bra`) describes the companions. Names are in `<LANG>/NPCName/NPCNameData.l`. The loader is a small state machine at `0x618FC0`. It keeps the files in memory and indexes the records by id (`0x61A190`).

## NpcDefinition

A 16-byte header (u16 number of records, then the offset of the text pool at +0x0C), records of 48 bytes, then the texts. Parser: `0x61A290`. Level: **Read in code**.

| Offset | Type | Content |
|---|---|---|
| +0x00 | u16 | Id |
| +0x02 | u16 | Row in the table of characters. Several records can share a row: the same person in different phases or clothes |
| +0x04 | u16 | Name, in `NPCNameData` |
| +0x08 | u8 | Model set |
| +0x0A | u16 | Weapon. 0 none; 1 to 9,999 a random draw in `NPCWeaponDataList` for the current difficulty; 10,000 and more, the fixed weapon `n − 10,000`. The draw is made at each appearance (`0x62E700`) |
| +0x10 | u32 | Internal name, in the text pool |
| +0x14 | u32 | Name of the behaviour script |
| +0x18, +0x1C | u32, u8 | List of additional numbers and its length |
| +0x1D | u8 | Rank or group |
| +0x20 | u16 | Maximum health (**Assumption**: the values fit, the reading code was not followed) |
| +0x24 | 4 × u8 | One value per difficulty |
| +0x28 to +0x2D | u8 | Attributes. Bit 0x40 of +0x2C: placed as a corpse |
| +0x2E | u16 | Record number; never read |

In 侍道３plus the record has 52 bytes, because it has more difficulties: the list at +0x24 has eight values.

## NpcLocation

The same header, then records of 84 bytes. Parser: `0x61AD00`. All conditions of a record must be true. They are tested by `0x630150`. Level: **Read in code**.

| Offset | Content | Test |
|---|---|---|
| +0x00 | u16 id of the character | |
| +0x02 | u16 place id. Above 0xFF, two places: the high byte and the low byte, usually night and day | `0x62C050` |
| +0x06 | u16 job type; 0 for any | `0x62F1C0` |
| +0x08 | State of the job | |
| +0x09 | Not 0: slot switched off (8 records) | |
| +0x0A, +0x0B | First and last hour; 0 and 0 for all day. May pass midnight | `0x62FAD0` |
| +0x0C to +0x12 | Two phases, two operators, and how to join them: first only, both, one of the two | `0x62F140` |
| +0x14 | u16 number of the slot | |
| +0x16 | Chance in percent; 0 for always | `0x62F500` |
| +0x18 | 2 × (row, field and bit, expected value): bits of fields f10 and after | `0x62F430` |
| +0x20 | 8 × (parameter, operator, value) | `0x62F270` |
| +0x38 | 4 × (row, field and operator, value): fields f0, f1, f2, f3 or f6 | `0x62F2D0` |
| +0x48 | 2 × (global variable, operator, value) | `0x62F060` |

- Operators are those of the NPC scripts: 1 equal, 2 different, 3 less, 4 greater, 5 less or equal, 6 greater or equal (`0x62EFE0`).
- A character whose f2 is not 0 is dead and is refused (`0x62F4D0`), whatever the other conditions.
- In the PC data, 432 slots depend on the phase, 455 on parameters, 361 on the state of other characters, 39 on the hour and 112 on chance.
- A character with several slots is the normal case: one for each stage of his story. A second slot does not always mean a second place where the player meets him: some look like left-overs from development (**Assumption**).
- 侍道３plus uses records of 96 bytes: u16 parameter ids and a fifth condition on characters.

## Arrival on a map

| Step | Address | Level |
|---|---|---|
| Each slot of the place is examined once | `0x630150` | Code |
| The first 22 accepted characters are created. The others wait in a reserve | | Code |
| While fewer than 26 are present, one of the reserve may enter: one chance in 1,000 per **frame** | `0x62E690` | Code |
| During the visit, a character whose hours are over leaves | `0x6152B0` | Code |

The reserve depends on the frame rate. The mean wait is 33 seconds at 30 frames per second, as on PS3, but 17 seconds at 60 and 8 seconds at 120: the streets fill too fast. WotS3 Fixed counts the real time.

The random numbers start from the clock once, when the program starts (`0x40D39C`).

## Thieves, suspicious people and killers

Some slots have a chance instead of a condition. They are drawn at each arrival. The figures for "at least one" come from running the original code outside the game, 100,000 arrivals per case. Level: **Read in code** and measured this way.

| Kind | Records | Chance per slot | When | At least one |
|---|---|---|---|---|
| Suspicious people | `npLunatic_01` to `06` (0xB1F–0xB24) | 3 % | 18:00 to 6:00 | 16.7 % |
| Passers-by who may be thieves | `npWalker_01` to `06` (0xB19–0xB1E) | 10 %, or 5 % on the battlefield at night | Day and night. Not in Takatane village, nor on the battlefield by day | 46.9 % |
| Killers of samurai | `npHunter_01` to `03` (0xB25–0xB27) | 3 % | 0:00 to 6:00, five places | 8.7 % |

A walker is not always a thief. His script draws again, and the chance grows with the **money of the player**:

| Money | Chance to be a thief |
|---|---|
| below 10 | none |
| 10 to 999 | 1 in 10 |
| 1,000 | 1 in 9 |
| 2,500 | 1 in 8 |
| 5,000 | 1 in 7 |
| 7,500 | 1 in 6 |
| 10,000 | 1 in 5 |
| 15,000 | 1 in 4 |
| 20,000 | 1 in 3 |
| 25,000 | 1 in 2 |
| 30,000 and above | always |

So a rich player meets many more thieves. This is the design of the game, the same on PS3 and PC, and not a defect.

## Dialogue

- A conversation belongs to table 0 of the [behaviour script](../7-scripts/scripts-npc.md). Opcode 2927 tells the dialogue manager (`[0x96C8E4]`) that the character accepts to talk, and from which record. **Read in code.**
- Lines are opcode 3021, choices 3022, end of the talk 3042. Each line goes with a voice, opcode 3032. **Read in code.**
- A list of choices also has a way out when the time is over, when the player walks away and when something else happens. **Read in code.**
- Other tables have priority: a drawn sword, a blow or a death nearby cuts the conversation. **Read in code.**
- What the character remembers between two visits is in his row of the table of characters. The local variables of his script start again at each appearance. **Read in code.**
- A story scene can be started by a line of dialogue: opcode 3041, see [Events and parameters](../7-scripts/events-and-parameters.md#setphaseevent). **Read in code.**

## Dogeza and mercy

| Fact | Level |
|---|---|
| A dogeza in front of a character starts his table 3. Each script answers in its own way: pity, contempt, affection for a partner | Game |
| In a fight, three interrupts follow it: the dogeza is seen, understood, stopped (opcodes 2937 to 2939) | Code |
| The time to "understand" is 90 to 450 frames. It depends on the health of the player | Code |
| A scene can end a fight with a dogeza: `Battle.SetLimitDogeza` | Code |
| At some moments a scene waits for the player's answer: draw the sword or do a dogeza. The script reads 1 or 2 with `Scene.GetResultSata` | Code |

## Dead or knocked out

The state word at +0x90 of a character object separates the two. Level: **Read in code**.

| Bit | Meaning | Table | What it leaves |
|---|---|---|---|
| 0x100000, 0x200000 | Dying, dead | 12 | f2 = 1 and f8 + 1 (`0x61B6E1`). The person never comes back in this game |
| 0x400000 | Knocked out | 11 | 1 point of health; nothing in f2 |

- A blow given with the back of the blade does not kill (`0x448090`; the mode is the byte at +0x132 of the character). A lethal blow on a person already knocked out removes the bit 0x400000 (`0x42C1C0`) and kills.
- **Do the dead talk?** People lying on the ground who groan or speak again and again are knocked out, not dead. 516 of the 532 tables 11 repeat a line; no table 12 does. In my tests on the original program, 54 characters were killed: none went on talking, and none was there on the next visit. Some of the knocked-out ones had stood up. Level: **Confirmed in game**.
- One path in the program can bring a dead person back to life for a scene. See `Character.Load` in [Scene scripts](../7-scripts/scripts-sx.md#notes-on-some-functions). I have not seen it happen.

## Corpses placed on the maps

25 records, `npDead_01` to `npDead_25`, are corpses on the battlefield. Their attribute 0x40 is set. Level: **Read in code**.

| Records | Present |
|---|---|
| 01 to 07 | before phase 500 |
| 08 to 20 | before phase 500, or from phase 620 |
| 21 to 25 | from phase 620 |

In the original game these corpses **stand up for a moment and fall when the player arrives**. The placement (opcode 2967, `0x624740`) creates a standing character with 1 point of health. `0x61B470` then kills him, asks for the lying pose and starts the physics of the body in the same call, so the body falls from the standing pose. Level: **Confirmed in game**. To correct it, ask for the lying pose when the character is placed, and delay the death until this pose has started.

## Companions

The companion object is at `[0x96C8E0]`. There are two places, and each holds one person at most. Level: **Read in code**.

| Place | Offset in the object | In the save | Meaning |
|---|---|---|---|
| A | +0x0C to +0x24 | `g+0x514`, 0xF8 bytes | The companion who follows the player |
| B | +0x28 to +0x40 | `g+0x60C`, 0xF8 bytes | The partner who lives at home |

The same person can be in both. Each saved block holds the id, the health, two weapons of 0x74 bytes and flags. Accessories worn by a companion are not saved.

| Function | Address |
|---|---|
| Recruit (place A) | `0x611DC0` |
| Send away | `0x611F50` |
| Make the partner at home (place B) | `0x6120E0` |
| End that link | `0x612210` |
| Is this character in place A, in place B? | `0x611660`, `0x6116C0` |
| Data of a companion | `0x610140`, map at `[0x96C8DC]` |
| Rank of a companion, 1 to 14 | `0x577070`; ids at `0x867DE4`, rows at `0x867E1C` |

The PC game has 14 possible companions, 侍道３plus has 18. The table of 14 is fixed in the program: an unknown id is taken for the first one. Four partners were added by 侍道３plus; see [侍道３plus content](../8-going-further/plus-content.md).

## Recruiting, affection, marriage

All of this is in the behaviour scripts of the companions (`AsOtomo_01` and following). Level: **Read in code**.

| Subject | Rule |
|---|---|
| Recruiting | Opcode 2995, if place A is free. The affection f6 starts at 50 |
| Refusal for all | When 20 companions have died. Some companions refuse from the sixth death; the count is f6 of row 455 |
| Stage f0 | Computed again from f6: 29 and below, 20 (angry); 30 to 89, 10; 90 and above, 30 |
| While following | One chance in five of 2 more points, every 180 to 500 ticks |
| Losses | Striking the companion, killing people in front of some of them |
| Normal goodbye | f6 is brought back to 30 at least |
| Marriage | Stage 30 and the player **at home**: the line appears in the conversation. Opcode 3000 tests the home, 2998 fills place B |
| Death | f2 = 1, f8 + 1, the links of f7 are cut |

- The test of opcode 3000 means "the player is at home", not "the partner is at home". **Confirmed in game.**
- `P[1031]` counts how far some of the personal stories went.

## The home

Entering the home runs `partner/StartPartner.sx`. `P[1029]` tells it which scene to play: 0 coming back, 1 sleeping, 2 getting up, 3 the chest, 4 the mirror, 6 the shop, 7 the start of life together. `P[1030]` is the rank of the partner. Level: **Read in code**.

| Subject | Rule |
|---|---|
| Welcome | Depends on the time away: 24, 48 or 72 hours |
| Special lines | Health of the player below 30; affection above 94 |
| Quarrel | When a companion and a partner meet at home. The choice is written in `P[88]` |

| `P[88]` | Result |
|---|---|
| 1 | Both leave |
| 2, 5 | The partner leaves |
| 3 | The companion leaves |
| 4 | The partner attacks |

`0x62C880` applies the result: f0 = 40 and f6 = 0 for the person concerned. `P[88]` is cleared at the next event start.

## The dojo

- The masters are `AsDojo_01`, `AsDojo_02` and `AsSensei_01`. **Read in code.**
- One exercise with the partner is to catch a blade between the hands. The program looks at the two sticks (`0x63A68F`, `0x63AAE5`). On PC the right stick has the wrong sign, so pushing both sticks inwards fails and both must be pushed to the right. **Confirmed in game.** WotS3 Fixed corrects it.

## Defects of the original program

| Symptom | Cause | Address | Principle of the correction | Level | In WotS3 Fixed |
|---|---|---|---|---|---|
| Streets fill faster at a high frame rate | Chance per frame | `0x62E690` | Scale the chance by the real time | Code | yes |
| Catching the blade needs both sticks to the right | Sign of the right stick | `0x63A68F`, `0x63AAE5` | Reverse the test | Game | yes |
| Corpses fall on arrival | Death before the lying pose | `0x624740`, `0x61B470` | Pose first, death after | Game | no |
| Sound of a blow when a crow pecks a corpse | The animation of the crow is coded as an attack without weapon | `0x44C06E`, `0x43D2EB` | Skip the hit sound for this animation | Code | no |
| A dead story character can be revived for a scene | The search by model does not test death | `0x57C0E0`, `0x57D26D` | Test the death bits | Code | no |

## Open questions

- The exact meaning of several bytes of `NpcDefinition` (+0x1D, +0x1E, +0x28 to +0x2B).
- The role of the bytes +0x04 and +0x13 of `NpcLocation`.
- Which losses of affection apply to each companion: the scripts differ and I compared only some of them.

## See also

- [NPC behaviour scripts](../7-scripts/scripts-npc.md)
- [Events and parameters](../7-scripts/events-and-parameters.md)
- [Characters and combat](characters-and-combat.md)
- [Items, shops and rewards](items-shops-rewards.md)
- [Saves](saves.md)
- [What Way of the Samurai 3 Plus adds](../8-going-further/plus-content.md)

---

Previous: [Day, night and sky](../5-world/day-night-and-sky.md) · [Index](../README.md) · Next: [Characters and combat](characters-and-combat.md)
