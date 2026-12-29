# Events and parameters

[Index](../README.md) › [Story and scripts](README.md)

The story advances through a number, the phase. For each phase a script registers events, tied to a map, a place or a trigger. What has happened is kept in 320 one-byte parameters, in a table of 512 characters and in a few fields of the save. This page describes these stores, the functions that read them, and how an event starts.

## Contents

- [From the phase to the event](#from-the-phase-to-the-event)
- [SetPhaseEvent](#setphaseevent)
- [Maps and places](#maps-and-places)
- [How the phase moves](#how-the-phase-moves)
- [The event map in numbers](#the-event-map-in-numbers)
- [Parameters 0 to 319](#parameters-0-to-319)
- [Special parameters, 1000 and above](#special-parameters-1000-and-above)
- [Table of characters](#table-of-characters)
- [Global variables of the NPC scripts](#global-variables-of-the-npc-scripts)
- [Fields of the save block used by scripts](#fields-of-the-save-block-used-by-scripts)
- [Endings](#endings)
- [Limits and traps](#limits-and-traps)
- [Open questions](#open-questions)
- [See also](#see-also)

Addresses are those of the original Steam program. `g` is the main save block, pointer at `[0x969A78]`. `P[n]` is parameter `n`.

## From the phase to the event

```mermaid
flowchart LR
  A[Arrival on a map or change of phase] --> B["Start.sx: EventStart_PhaseNNN"]
  B --> C[SetPhaseEvent, with conditions]
  C --> D[Table of 16 events]
  D --> E{Type}
  E -->|0| F[Starts on arrival]
  E -->|2| G[Starts near a point]
  E -->|6| H[Started by an NPC script]
  F --> I[Scene script]
  G --> I
  H --> I
  I --> J[Parameters, phase, time]
  J --> A
```

| Step | Address | Detail | Level |
|---|---|---|---|
| Rebuild the events of the phase | `0x5529A0` | Calls the block `EventStart_Phase%03d` of `Start.sx` for the phase in `g+0xB0` | Code |
| Register one event | `0x581B20` | Reads the arguments; does nothing if the event's flag is already set | Code |
| Add to the table | `0x5507A0` | 16 records of 0x60 bytes at `[0x96ACA4]+0xA8` | Code |
| Add a trigger zone | `0x5507E0` | 16 records of 0x1C bytes at +0x6A8 | Code |
| Look for an event of a type | `0x553B80` → `0x552F40` | Called with type 0 on arrival (`0x5BDE1D`) | Code |
| Start the scene | `0x551F80` | See [Scene scripts](scripts-sx.md#loading-and-running) | Code |

An event of type 0 is looked for only when the player **walks** onto the map. Loading a save goes another way (`0x5BE840`), which does not make this search. A story event of this type therefore does not start if the player saves inside the place and loads. **Read in code.**

## SetPhaseEvent

`SetPhaseEvent(script, id, map, type, n, flag[, x, y, z])`. The arguments are read at `0x581B85`–`0x581BFA`. Level: **Read in code**.

| Argument | Meaning |
|---|---|
| `script` | Path of the scene, without `scenario/` and without `.sx` |
| `id` | Number of the scene |
| `map` | Place id where it can start (see below) |
| `type` | 0 on arrival, 2 near a point, 6 on trigger `n`. Type 1 is accepted too, for the return from a scene; `Start.sx` does not use it |
| `n` | Type 6: number of the trigger. Type 2: number of the zone |
| `flag` | Parameter that remembers that the scene was seen. If it is not 0 and `P[flag]` is not 0, the event is not registered (test at `0x581C09`) |
| `x, y, z` | Point, for type 2. The radius is given by `AddColEventInfo`, for example 5.5 units |

**Type 6 events are started by NPCs.** Opcode 3041 of the [NPC behaviour scripts](scripts-npc.md) calls the same search as an arrival (`0x553B80`) with type 6 and a number. The numbers run from 1 to 42. Each belongs to one map, and 61 behaviour scripts use them, 91 times in all. The instruction can be anywhere: after a line of dialogue, when the player comes near, when the character is knocked out or dies. More than half of the story events start this way. To find what starts an event, look for its number in the scripts of the characters. Level: **Read in code**, address and data.

## Maps and places

There are eight maps. Each has a zone number, stored at `g+0xB7`, and several place ids: one for the day, one for the night and sometimes one for a battle or a special version. Level: **Read in code** (data files).

| Zone | Map | Files | Day | Night | Other |
|---|---|---|---|---|---|
| 0 | Kuchihagahara | `S3_battlefield` | 0x04 | 0x19 | 0x11, battle |
| 1 | Takatane Village | `S3_hinson` | 0x05 | 0x15 | |
| 2 | Omiki Town | `S3_machi` | 0x06 | 0x13 | |
| 3 | Castle Amana | `S3_castle` | 0x07 | 0x14 | 0x12, battle |
| 4 | Road | `S3_kaido` | 0x08 | 0x18 | |
| 5 | Guard Gate | `S3_sekisyo` | 0x09 | 0x17 | |
| 6 | Castle Minori, in ruins | `S3_yamasiro` | 0x0A | 0x16 | |
| 7 | Posting Station | `S3_syukuba` | 0x1C | 0x1D | |

`P[1015]` gives the current place id. The distances and the loading of maps are on [World and distances](../5-world/world-and-distances.md).

## How the phase moves

| Fact | Level |
|---|---|
| The phase is a 16-bit number at `g+0xB0`. The folders `p100`, `p110`… bear the same numbers | Code |
| Scenes write it with `SetParam(1001, …)`, through `0x41C5E0` | Code |
| Time also moves it: passing days advance the phase, but no further than 500 (`0x633AEA`) | Code |
| From phase 610 the exits of the maps lead only toward the castle (`0x633530`) | Code |
| At phase 620 the world map is refused (`0x633620`) | Code |
| Phase 999 is not a phase but the folder of the endings | Code |

## The event map in numbers

Level: **Read in code**, counted in the PC file `Start.sx`.

- 281 calls of `SetPhaseEvent`, for 78 different scenes and 22 phases: 61 of type 0, 69 of type 2, 151 of type 6.

| Phase | Events listed | Phase | Events listed | Phase | Events listed |
|---|---|---|---|---|---|
| 0 | 1 | 300 | 18 | 500 | 8 |
| 100 | 2 | 310 | 21 | 510 | 17 |
| 110 | 10 | 320 | 21 | 520 | 24 |
| 120 | 12 | 330 | 19 | 530 | 12 |
| 130 | 12 | 400 | 19 | 600 | 9 |
| 200 | 14 | 410 | 21 | 610 | 3 |
| 210 | 14 | 420 | 5 | 620 | 4 |
| 220 | 15 | | | | |

- The conditions around these calls read, most often, the night test (`P[1016]`), then the state of the main characters (`P[19]`, `P[20]`, `P[22]`, `P[23]`, `P[24]`, `P[29]`, `P[31]`), the four gauges and the death of some characters (`P[1051]`).
- 侍道３plus has the same events and adds conditions on `P[254]`, `P[255]` and `P[256]` to 79 of them.

**How to make a full map yourself.** Parse `Start.sx` into tokens. For each phase block, walk through the `__if` closures and note each `SetPhaseEvent` with the conditions around it. For each scene, follow the `Require` and `SetNextScript` calls, and note every `SetParam` and `AddParam` with the player's choice or the scene result it depends on. Remember that the name of a block comes after its body. The result is a tree: phase, event, conditions, choices, consequences.

## Parameters 0 to 319

One signed byte each, at `g+0xF0+n`, saved. Level of the first table: **Read in code**.

| Subject | Rule |
|---|---|
| Write | `0x5814B0` (scripts), `0x62CCF0` (NPC scripts) |
| Read | `0x580FE0`. The value −1 is returned as 255 |
| Ids 0–4 | Written twice: at their own place and at 70–74 |
| Ids 5–17 | Stored at 75–87, for writing and for reading |
| Limits | 0 to 99 for ids 0–15 (and 70–85); 0 to 100 for 16 and 17 (and 86, 87); no limit for the others |
| Ids 320–999 | Writing does nothing, reading gives 0 |
| New game | 40 for ids 0–17 and 70–87, except 4, 16, 74 and 86, which are 0. All others are 0 |

**Known meanings.** The name in the second column is the one the scripts give to their local variable, or comes from the scenes that write it. A value of 1 for a character usually means "met", 3 means "dead". The level says how sure the *meaning* is.

| Id | Meaning | Level |
|---|---|---|
| 0 | Gauge: opinion of the villagers (`village_feeling`) | Assumption |
| 1 | Gauge: opinion of the Fujimori clan (`fujimori_feeling`) | Code |
| 2 | Gauge: opinion of the bandits, the Ouka clan (`nobushi_feeling`) | Code |
| 3 | Gauge: opinion of the townspeople | Assumption |
| 5, 6, 13, 17 | Relation with Shinnosuke, Yuma, Araragi (`araragi_feeling`), Itsuse | Code |
| 7–12, 14–16 | Relations with other characters | Assumption |
| 19, 20 | Progress with the clan's retainers, with the bandits | Code |
| 22, 23, 24 | State of Shinnosuke, Osei, Yuma | Code |
| 25, 27, 28 | State of Munechika, Kirie, Araragi | Code |
| 29, 30, 31 | State of Matsuzaki, Setsuen, Itsuse | Code |
| 35, 38 | The dagger was looked at; was shown | Code |
| 39 | What Shinnosuke does after a choice | Code |
| 40, 49, 54 | Steps of the Sakurai thread | Code |
| 41, 42, 62 | Friendship with Matsuzaki, Yuma, Shinnosuke | Code |
| 46 | Relation with the bandit chief | Code |
| 50, 51, 52, 53 | Attack on the bandits, assassin, route taken, village | Code |
| 55 | Condition of the last great scene | Code |
| 58, 59 | State of a job; the value 4 of each is counted by `P[1031]` | Code |
| 88 | Result of the quarrel at home, 1 to 5; see [NPCs and companions](../6-gameplay/npcs-and-companions.md#the-home) | Code |
| 98, 99 | Results of a fight with Itsuse | Code |
| 101–236 | "Scene already seen" flags, one per scene | Code |
| 249, 253 | Counters of the scenes at home | Code |
| 254, 255, 256 | 侍道３plus only: arranged meeting with Osei, Itsuse, Araragi | Code |

The scripts compare the gauges with a few steps: below 30, 49 or 50, 70 and above. **Read in code.** Relations and flags in other uses are listed on [Saves](../6-gameplay/saves.md) when they come from the save format.

## Special parameters, 1000 and above

These ids read or write a field of the game instead of a byte of the table. Reading jumps through the table at `0x58136C` (ids 1000 to 1078), writing through `0x5818E8` and `0x581860` (ids 1000 to 1075). Level: **Read in code**, except where noted. "R" can be read, "W" can be written.

| Id | R/W | Content |
|---|---|---|
| 1000 | RW | Time as HHMM (`g+0xAC`, `g+0xAD`). Writing refreshes the sky and the objects tied to the hour. In game, writing 2000 gives night at once (**Confirmed in game**) |
| 1001 | RW | Phase, `g+0xB0` |
| 1002 | RW | Day, `g+0x787`, 1 to 100 |
| 1003 | R | A count kept by the dialogue manager (`0x5809F0`). The script that reads it calls it "wiped out" count |
| 1004 | R | People killed, `g+0x260` |
| 1005, 1009, 1010, 1011 | R | Counters `g+0x240`, `g+0x248`, `g+0x2E0`, `g+0x2DC` |
| 1013, 1014 | R | Shop and shopkeeper being visited, `g+0x59759` and `g+0x5975A` |
| 1015 | R | Current place id |
| 1016 | R | 1 at night, `0x580940` |
| 1017 | R | 1 if `g+0xB3` is 2 or more |
| 1018 | R | Type of the weapon in hand, or of the second weapon with argument 1 |
| 1019, 1020 | RW | State of the scene engine, `[0x96C4EC]`, `[0x93E2EC]` |
| 1021 | W | Switch `[0x96C4BF]` |
| 1022–1027 | RW | Six bits of `g+0x5976C`, set around fights and scenes (`0x633B60`); not saved |
| 1028 | W | `[0x96C60B]` |
| 1029 | R | Which scene of the home must play; see [the home](../6-gameplay/npcs-and-companions.md#the-home) |
| 1030 | RW | Type of the partner, 1 to 14 |
| 1031 | R | Field f6 of character 107, plus 1 if `P[58]` is 4, plus 1 if `P[59]` is 4 |
| 1032 | R | Hour |
| 1033 | R | `[0x96C4F4]`, time spent away from home |
| 1034 | RW | Money, `g+0xA4`, 0 to 99,999 |
| 1035 | RW | Household chest, `g+0xA8`, 0 to 999,999 |
| 1036, 1037 | R | Weapons in store; total number of items in the bag |
| 1038 | RW | Health of a character present on the map; −1 if absent |
| 1039, 1040 | R | Counters `g+0x254` (jobs done), `g+0x258` |
| 1041 | R | `g+0x708` |
| 1042, 1045 | R | `g+0x5975C` minus the money in hand; `g+0x5975C`. Used by the scene of the household chest |
| 1043 | R | Last article bought, `g+0x59760` |
| 1044 | R | The player wears accessory `n` |
| 1046 | R | Fighting stance of the player, read at +0xCC of the state object (`0x57E970`); with argument 0, the stance kept at `[0x96B3FC]` |
| 1047, 1054, 1060, 1065 | W | Switches of the scene engine |
| 1048 | R | Affection of the partner at home |
| 1049 | R | 1 if a body with the model `n` is present |
| 1050 | R | Affection (f6) of character `n` |
| 1051 | RW | Death (f2) of character `n`. **Writing always sets 1**, whatever the value |
| 1052, 1053 | RW | Two decimal numbers, `g+0x238` and `g+0x23C`. The evaluation at the end of a game (`0x41AA60`) uses the first divided by the second, so a scene that raises only the second lowers the result |
| 1055 | RW | Shop `n` already visited, bits of `g+0x595AE` |
| 1056 | R | Place left before the scene |
| 1057 | W | One byte of a table of 64 sound or object entries at `0x96B4B8` (**Assumption** for the purpose) |
| 1058 | R | Variant of the ending in progress |
| 1059, 1061, 1062 | R, W, W | Switches of the scene engine |
| 1063 | R | Model of character `n` |
| 1064 | R | `g+0x2AC` or `g+0x2B0` |
| 1066, 1067 | RW | Loses random items (`0x580BF0`), damages random weapons (`0x580DE0`). Reading only announces the result |
| 1068 | RW | Reward points, `g+0x230`, up to 100,000 (`0x540D20`) |
| 1069, 1070, 1071, 1074, 1075 | W | Short orders to the scene engine or to a character |
| 1072 | R | Count of inhuman deeds, `g+0x2D4`; it lowers the reward points |
| 1073 | R | Maximum health of a character present |
| 1076 | R | Slot of the player's weapon |
| 1077 | R | Voice language, 0 for Japanese |
| 1078 | R | Always 2 |

- An id without a reader returns 0 or a meaningless value; an id without a writer is ignored.
- The switches of the scene engine return to their default values at each event start (`0x580A60` and after).

## Table of characters

512 entries of 16 bytes at `g+0x56DB4`, saved. The PC data uses indices up to 511. Values are kept between 0 and 100 by the NPC scripts (`0x6230E0`). Level: **Read in code**.

| Field | Meaning |
|---|---|
| f0 | Stage of the relation: 0 never recruited, 10 normal, 20 angry, 30 ready to marry, 40 after a quarrel at home |
| f1 | Already met |
| f2 | Dead. The character no longer appears |
| f3 | Outcome of the character's own story |
| f4, f5 | Free use by each script |
| f6 | Affection, 0 to 100 |
| f7 | Link: 0 none, 1 follows the player, 2 lives at home, 3 both |
| f8 | Number of deaths |
| f9 | Two bits read by opcode 2978 of the NPC scripts |
| f10–f13 | Bits tested by the placement table (see [NpcLocation](../6-gameplay/npcs-and-companions.md#npclocation)) |
| f14, f15 | Start and end of a personal timer, as times of day in steps of 6 minutes (`0x623F30`). f14 is 0xFF when there is no timer, 0xFA when it is over |

Some entries are not characters. Entry 455 keeps the accounts of the partners: f1 a partner exists, f2 every companion refuses, f6 number of companions who died. Entry 470 and the last ones (504 to 511) serve jobs and called companions.

## Global variables of the NPC scripts

NPC scripts name some fields by a label. Read by `0x62C650`, changed by `0x623450`. Level: **Read in code**.

| Label | Field |
|---|---|
| 1910 | Money |
| 1911 | Phase |
| 1912 | Type of the current job, `g+0xDF90` |
| 1913 | `g+0xDF99` |
| 1914 | Time of the job, `g+0xDF9C`, in minutes |
| 1915 | `g+0x254` |
| 1916 | People killed, `g+0x260` |
| 1917 | Day |
| 1919, 1920 | The two numbers of `P[1052]` and `P[1053]` |

## Fields of the save block used by scripts

The block takes 0x5977C bytes (created at `0x41D34A`). The part from `g+0x80` to `g+0x59747` is written to the save. The rest is lost on exit. The file format is on [Saves](../6-gameplay/saves.md). Level: **Read in code**.

| Offset | Content |
|---|---|
| +0xA1 | Difficulty, 0 to 3 |
| +0xA4, +0xA8 | Money, household chest |
| +0xAC, +0xAD | Hour, minute |
| +0xB0 | Phase |
| +0xB4 | Label of the last ending |
| +0xB6 | State bits: 1, 2 and 4 end of the game; 0x10 and 0x20 side of arrival |
| +0xB7 | Zone |
| +0xE0, +0xE4, +0xE8 | Where the game resumes |
| +0xEC, +0xEE | Health of the player |
| +0xF0 | Parameters, 320 bytes |
| +0x230 | Reward points |
| +0x238, +0x23C | The two numbers of `P[1052]` and `P[1053]` |
| +0x250 | Ending just reached, −1 if none |
| +0x3D4 | Companions known, 40 records of 8 bytes |
| +0x514, +0x60C | Companion who follows, partner at home |
| +0x787 | Day |
| +0x788 | Endings seen, 23 bytes |
| +0xDF90, +0xDF98 | Current job: type, state |
| +0x56DB4 | Table of characters |
| +0x595AE | Shops visited |

There is no exact position of the player in the save: the game keeps the zone and the place of return.

| Reset | Address | What it keeps |
|---|---|---|
| New game from the title | `0x41C820` | Nothing |
| New game after an ending | `0x41CA80` | Money, items, reward points and what was unlocked, endings seen |
| Relations and companions | `0x41C640` | Clears the 512 characters, then puts back the row of a partner who lives at home |

## Endings

The endings are the scenes of `scenario/p999/`. All go through `0x551930`, which looks for the path in a table of 23 names (`0x93D348`). The rank goes to `g+0x250` (`0x5519D8`), and the byte `g+0x788+rank` receives the variant plus one (`0x551A2B`). An ending counts as seen as soon as this byte is not zero. Death and leaving the country without an ending scene do not pass here and leave −1 in `g+0x250`. Level: **Read in code**.

## Limits and traps

| Subject | Detail | Level |
|---|---|---|
| 16 events and 16 zones per phase | Further ones are dropped without a message (`0x5507A0`, `0x5507E0`) | Code |
| Parameters 0–4 and 5–17 | Editing a save by hand must follow the double storage (70–87) | Code |
| `P[1051]` | Cannot bring a character back: writing 0 also gives 1 | Code |
| Table of events and of parameters | No name table exists in the program: the meanings above come from the scripts | Code |
| Argument order | `SetParam(id, value, n)`: the index comes last | Code |

## Open questions

- The exact role of `P[1005]`, `P[1009]` to `P[1011]`, `P[1041]` and `P[1064]`.
- Why some scenes write −1 in their flag. Any value other than 0 stops the event from being registered again.
- The names of gauges 0 and 3 are inferred from the scenes that change them.

## See also

- [Scene scripts](scripts-sx.md)
- [NPC behaviour scripts](scripts-npc.md)
- [NPCs and companions](../6-gameplay/npcs-and-companions.md)
- [Saves](../6-gameplay/saves.md)
- [Day, night and sky](../5-world/day-night-and-sky.md)

---

Previous: [Saves](../6-gameplay/saves.md) · [Index](../README.md) · Next: [Scene scripts](scripts-sx.md)
