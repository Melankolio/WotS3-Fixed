# NPC behaviour scripts

[Index](../README.md) › [Story and scripts](README.md)

Every character of the maps runs a small program: what he does all day, what he says, how he reacts to a drawn sword or to a dogeza. These programs are in one file, `AsPackFile.l`. This page describes the file, the machine that runs it, and all its instructions.

## Contents

- [The file](#the-file)
- [Records and jumps](#records-and-jumps)
- [Labels](#labels)
- [The thirteen tables](#the-thirteen-tables)
- [Execution](#execution)
- [Interrupts](#interrupts)
- [Instructions](#instructions)
- [What 侍道３plus adds](#what-侍道３plus-adds)
- [Changing a behaviour script](#changing-a-behaviour-script)
- [Limits and traps](#limits-and-traps)
- [Open questions](#open-questions)
- [See also](#see-also)

Addresses are those of the original Steam program. `g` is the main save block, pointer at `[0x969A78]`.

## The file

`<LANG>/Transition/AsPackFile.l` holds one entry per kind of character, for example `AsOtomo_01` or `AsWalker_01`. The PC game has 615 entries, 600 of them not empty. All four languages have the same entries. Level of this section: **Read in code** (data files).

| Part | Layout |
|---|---|
| File header | u32 number of entries, u32 0x10, 8 bytes; then one pair (u32 name offset, u32 data offset) per entry; then the names, then the data |
| Entry header | u16 number of tables (13), u16, u32, u32 `a` start of the operands, u32 `c` start of the texts |
| Table list | 13 × (u32 offset, u16 number of records, u16, 8 bytes) |
| Records | 12 bytes each, see below |
| Operands | u16 words from `a` to `c` |
| Texts | u16 N, u16 language (0 Japanese, 1 US, 4 French, 5 German), (N + 3) × u32 offsets, then UTF-16 texts ending with 0 |

Totals for the Japanese file: about 402,000 records and 61,700 texts. The PC file is the PS3 file with its byte order reversed; all 1,845 entries I compared (three languages) gave the same content.

## Records and jumps

| Offset | Type | Content |
|---|---|---|
| +0 | u8 | High 4 bits: table number. Low 4 bits: number of operand words |
| +1 | u8 | Bit `k` set: operand `k` is a **label**, not a value |
| +2 | u16 | Rank of the record in its table |
| +4 | u16 | Opcode; 0 stops the table |
| +6 | u16 | Number of the text (opcodes 3021 to 3023) |
| +8 | u32 | Offset of the operands |

- A jump gives a **rank in the same table**. 0xFFFF means "next record".
- The record is fetched by `0x619210`. Operands are read by `0x61B070`, which resolves labels through `0x619310`.

Level: **Read in code**.

## Labels

Most operands are names, not numbers. `Common/Transition/LabelDefinition.l` gives their value. Opcodes, weapons, items, places, animations and fields of the save all have labels.

| Part | Layout |
|---|---|
| Header | u8 number of groups; u32 at +0x0C, start of the vectors |
| Groups | from +0x10, 8 bytes each: number of labels, first id, capacity |
| Labels | 8 bytes each: 2 bytes of flags, u16 id, u32 value or offset of a vector |

The PC file has 3,135 labels in 19 groups, with ids up to 3,296. The program keeps them in an array of **3,300 places**; the loader `0x6196E0` does not test this limit, so a higher id overwrites the two pointers that follow the array (+0x3390 and +0x3394). A mod that adds labels must stay under it or enlarge the object, which is created at `0x618E0E`. `0x62C0F0` gives the value of one label to the rest of the program. Level: **Read in code**.

## The thirteen tables

The scheduler (`0x61D830`) chooses which table runs. Each table has a condition and a priority (list at `0x9417B4`). A table replaces the running one only if its priority allows it. Local variable 58 can lock the choice.

| Table | Role | Priority | Condition | Level of the role |
|---|---|---|---|---|
| 0 | Daily routine and conversation | 0 | | Code |
| 1 | The player comes near | 1 | | Assumption |
| 2 | Bumped or touched | 2 | | Assumption |
| 3 | The player does a dogeza | 4 | `0x61D150` | Game |
| 4 | Threatening stance, no weapon | 5 | `0x61D1D0` | Assumption |
| 5 | Weapon drawn at this character | 3 | `0x61D240` | Assumption |
| 6 | Violent act seen | 6 | `0x61D2D0` | Assumption |
| 7 | Fight nearby | 7 | `0x61D2F0` | Code |
| 8 | Death of someone else seen | 8 | `0x61D310` | Code |
| 9 | Struck | 9 | `0x61D370` | Code |
| 10 | Fighting | 10 | `0x61D3C0` | Code |
| 11 | Knocked out | 11 | `0x61B3A0` | Code |
| 12 | Dead | 12 | `0x61B3E0` | Code |

Conditions 3 to 8 read a queue of events of the character (`0x61D020`). Priorities and conditions are **Read in code**. The first dogeza seen by each character also adds 1 to the number of `P[1053]` (`0x61D150`).

## Execution

Two objects per character. Level: **Read in code**.

| Object | Field | Content |
|---|---|---|
| Instance | +0x00, +0x08 | Script; interpreter |
| | +0x14 | The other character concerned (who bumped, who struck…) |
| | +0x18 | Current table |
| | +0x1C + i | Local variables, one byte each |
| | +0x78 | Number of the character |
| | +0x158 | Queue of events |
| | +0x15C | Six task slots of 8 bytes (walk, look, gesture…) |
| Interpreter | +0x24 | Instance |
| | +0xAC | Frames left to wait |
| | +0xAE | Rank of the current record |
| | +0xB2, +0xB3 | Instruction already called; jump done |

1. Each frame, `0x625430` runs instructions until one asks to wait. `0x6251F0` does one step and `0x6205B0` does a jump.
2. The handler of an instruction returns 0 to go on at once, `N` to wait `N` frames, −1 to wait for an external event.
3. A few instructions always end the work of the frame: 2892, 2968, 2975 to 2978, 2980, 2981 and 3041.
4. An opcode without a handler is skipped without a message (`0x62527E`).

- Waits are counted in frames. On a program that runs at 60 frames per second instead of 30, they would last half as long. WotS3 Fixed corrects these waits by the real time. See [Game loop and timing](../3-program/engine-loop-and-timing.md).
- Local variables are created again each time the character appears. They are **not** saved. What must last goes into the [parameters](events-and-parameters.md#parameters-0-to-319) or into the [table of characters](events-and-parameters.md#table-of-characters).
- The definition block of the character gives the first value of some local variables (`0x61EDD0`).

## Interrupts

An instruction such as 2930 does not wait. It arms an interrupt: "if someone comes within this distance, jump to this rank". The script then goes on with its work. All interrupts are cleared by `0x628770`, and opcode 2925 does the same from a script. Level: **Read in code**.

| Interrupt | Armed by | Fires when |
|---|---|---|
| Invasion (2 slots) | 2930, 2931 | a character enters a circle or a cone around this one |
| Destination (2 slots) | 2928, 2929 | the player reaches a point |
| Life (3 slots) | 2932, 3003 | the health of a character falls to a threshold (3003: counted from the present health) |
| Time | 2933 | the clock reaches an hour |
| Timer | 2934 (2926 stops it) | a random delay ends |
| DeadNpc | 2935 | a character is dead |
| Mapout | 2936 | the character leaves the map |
| BreakWeapon | 2942 | the weapon of a character breaks |
| Skill | 3006 | the talent of a companion is ready or over (**Assumption** for the exact moment) |
| FindDogeza, CognizeDogeza, StopDogeza | 2937, 2938, 2939 | a dogeza begins, is understood, ends |
| BtChange, BtNoutou | 2940, 2941 | in a fight: change of stance; sword put away |
| HomeSpace | 3001 | the player is at home |
| ToseiState | 2975 (2976 and 2977 stop it) | the state of the current job changes |
| PartnerTime | 2994 | never used: no script has this instruction |
| PlayerAttack | not found | |

"Understanding" a dogeza takes time: 90 to 450 frames, more or less according to the health of the player.

## Instructions

The program registers 157 opcodes, 2890 to 3047 without 2992, from `0x625800` to `0x626D7E`. I checked every address of this list against that code. Unless a cell says otherwise, the level is **Read in code** for the address; the effect is **Read in code** where it is precise and **Assumption** where it ends with "(?)". "Uses" is the number of records in the Japanese PC file.

`char` is a selector: 1 this character, 2 the player, 3 the other one concerned, 4 a second memory of the instance, 6 the target of the player (`0x61B770`). `rank` is where to jump.

### Flow, variables, conditions

| Opcode | Handler | Uses | Operands and effect |
|---|---|---|---|
| 2890 | `0x6208A0` | 15,941 | frames. Wait; 0 or less waits without end |
| 2891 | `0x621E80` | 8,185 | min, max. Wait a random time |
| 2892 | `0x620F80` | 27,067 | End of the event: back to table 0, rank 0 |
| 2893, 2894, 2943, 2944, 2945, 3040 | `0x620F70` | 1,681 | Nothing: the handler returns 0 at once. In the game's data they mark sections |
| 2895 | `0x624150` | 4,131 | i, v. Local variable i += v (limits 0 and 255) |
| 2896 | `0x624550` | 27,001 | i, v. Local variable i = v |
| 2897 | `0x6247C0` | 24 | i, v. Local variable i −= v |
| 2898 | `0x6246C0` | 10,608 | i, min, max. Local variable i = random |
| 2899, 2900, 2901 | `0x624880`, `0x624BF0`, `0x624D80` | 148 | stat, v, char. Add, set, subtract a statistic (health…) |
| 2902 | `0x624CA0` | 1 | Statistic = random (?) |
| 2903, 2904, 2905 | `0x6241C0`, `0x624650`, `0x624820` | 549 | n, v. Parameter: add, set, subtract |
| 2906, 2907, 2908 | `0x624200`, `0x6246A0`, `0x624860` | 164 | label, v. Global variable: add, set, subtract. Used above all to pay and to be paid |
| 2909 | `0x624730` | 0 | label, min, max. Global variable = random |
| 2910, 2911, 2912 | `0x624210`, `0x6246B0`, `0x624870` | 2,940 | n, v, field. Table of characters: add, set, subtract (0 to 100) |
| 2915 | `0x624970` | 57,860 | category, index, operator, value, rank, field. **The general test**: jumps if true |
| 2916 | `0x622030` | 959 | v, rank. Jumps if the state of the instance is v |
| 2917 | `0x620A20` | 971 | rank, else rank. Is the other character the player? |
| 2918 | `0x6220B0` | 2 | char, group, rank. Does the character belong to this group? |
| 2924 | `0x620B00` | 48,055 | rank. Jump |

Categories of 2915: 1 statistic of a character, 2 parameter, 3 global variable, 4 local variable, 5 table of characters. Operators (`0x6203C0`): 1 equal, 2 different, 3 less, 4 greater, 5 less or equal, 6 greater or equal. In category 2, the value −1 is read as 2.

### Things, places, time

| Opcode | Handler | Uses | Operands and effect |
|---|---|---|---|
| 2913 | `0x623770` | 110 | n, field, bit, 0 or 1. Table of characters: clears or sets one bit in fields f10 and after |
| 2914 | `0x623800` | 54 | n, field, bit, value, rank. Tests such a bit |
| 2919 | `0x624220` | 38 | item, number, rank. Does the player have it? |
| 2920 | `0x624280` | 30 | item, rank if yes, rank if no |
| 2921 | `0x621F70` | 3 | weapon, rank. Does the player carry this weapon in one of the three places? |
| 2922 | `0x6208C0` | 368 | place, rank. Is this the current place? |
| 2923 | `0x623BD0` | 1,572 | point, radius, rank. Is the character near this point? |
| 2925 | `0x620B50` | 2,271 | Clears all interrupts |
| 2926 | `0x620B80` | 389 | Stops the interrupt Timer |
| 2927 | `0x620D10` | 1,252 | rank. The player may talk to this character; the conversation starts at this rank |
| 2928, 2929 | `0x6224E0`, `0x622590` | 1,558 | point, radius, rank. Interrupt Destination |
| 2930, 2931 | `0x620C40`, `0x620BA0` | 3,746 | char, distance, angle, rank. Interrupt Invasion |
| 2932 | `0x6223A0` | 1,123 | char, rank, threshold. Interrupt Life |
| 2933 | `0x620D40` | 28 | hour, minute, rank. Interrupt Time |
| 2934 | `0x622470` | 609 | min, max, rank. Interrupt Timer, with a random delay |
| 2935, 2936 | `0x620E00`, `0x620F40` | 127 | char, rank; rank. Interrupts DeadNpc and Mapout |
| 2937, 2938, 2939 | `0x620E70`, `0x620EB0`, `0x620F00` | 823 | rank. The three interrupts of the dogeza |
| 2940, 2941 | `0x620D90`, `0x620DC0` | 411 | rank; char, rank. BtChange, BtNoutou |
| 3034 | `0x622D80` | 26 | item, number. Takes it from the player |
| 3035 | `0x621D20` | 89 | item, number. Puts it on the ground |
| 3036 | `0x621E20` | 39 | item, number, point… Used by the master of the dojo only; places the object of a lesson (?) |
| 3037 | `0x623920` | 53 | Throws an object at a character |

### Movement, gestures, senses

| Opcode | Handler | Uses | Operands and effect |
|---|---|---|---|
| 2942 | `0x621570` | 2 | char, rank. Interrupt BreakWeapon |
| 2946 to 2952 | `0x622B20`, `0x622B40`, `0x622B50`, `0x622B30`, `0x622B10`, `0x622B00`, `0x622B60` | 4,258 | up to four groups. For each perception zone, the groups of characters it reacts to. Written at the start of table 0 |
| 2953 to 2959 | `0x620FD0`, `0x621000`, `0x621030`, `0x6210F0`, `0x621060`, `0x621090`, `0x6210C0` | 3,900 | distance, angle. Seven perception zones, written through `0x61B210`. 2955 is a full circle |
| 2960 | `0x622B70` | 6,993 | mode, char, char. Gives the character to the fighting or following intelligence |
| 2961, 2962 | `0x622DB0`, `0x622E40` | 2,594 | Turns to a direction, to a point |
| 2963 | `0x6212D0` | 7,519 | from, to, …, mode. Walks, runs or follows |
| 2964 | `0x621440` | 2,457 | Cancels the walk |
| 2965 | `0x622ED0` | 1,524 | point. Base position of the character (?) |
| 2966, 2967 | `0x6247B0`, `0x624740` | 1,668 | point. Puts the character on this point. Only 2967 is used |
| 2969, 2970, 2968 | `0x622F00`, `0x622F40`, `0x625690` | 24 | Two points, then the walk between them |
| 2971, 2972 | `0x624E70`, `0x624FD0` | 16 | Remembers a position, A or B |
| 2973 | `0x622860` | 34,984 | animation, duration, char. Plays a gesture |
| 2974 | `0x623AE0` | 371 | char, point. Moves someone at once |
| 3038 | `0x6214A0` | 12 | id, char. A task in slot 5 |

### Jobs

Jobs are the small tasks the player accepts for money. The current one is kept at `g+0xDF90`.

| Opcode | Handler | Uses | Operands and effect |
|---|---|---|---|
| 2975, 2976, 2977 | `0x622F80`, `0x621120`, `0x621150` | 213 | type, rank, …; none; none. Offers a job; ends the offer, in two ways |
| 2978 | `0x622120` | 52 | id, six ranks. Jumps according to the state of the current job |
| 2979 | `0x6222B0` | 91 | type, up to four ranks. Compares with the type of the current job, then its state |
| 2980, 2981 | `0x622730`, `0x6226A0` | 9 | A character joins the player for the length of a job (?) |
| 2982, 2983 | `0x621180`, `0x6211D0` | 25 | Eight values of the job in preparation, such as its places (?) |
| 2984 to 2987 | `0x621220`, `0x621240`, `0x621260`, `0x621270` | 20 | Single values and switches of the job in preparation |
| 2988, 2989 | `0x622FE0`, `0x623060` | 271 | Marks the job as done; the second one with the other result (?) |
| 2990, 2991 | `0x6230A0`, `0x6230B0` | 25 | Sets `g+0xDFD4`; adds 1 to `g+0xDF99` |

### Companions and home

| Opcode | Handler | Uses | Operands and effect |
|---|---|---|---|
| 2993 | `0x621ED0` | 84 | char, rank. Is this the companion who follows? |
| 2994 | `0x620E40` | 0 | rank. Interrupt PartnerTime |
| 2995 | `0x624300` | 14 | char, rank if a companion already follows, rank if 20 companions have died. Recruits |
| 2996 | `0x624450` | 84 | Sends the companion away |
| 2997 | `0x621F20` | 224 | char, rank. Is this the partner at home? |
| 2998 | `0x6243B0` | 22 | char, rank if there is one. Makes this character the partner at home |
| 2999 | `0x6244D0` | 70 | Ends that link |
| 3000 | `0x620AA0` | 194 | rank. Is the player **at home**? (**Confirmed in game**) |
| 3001 | `0x621470` | 28 | rank. Interrupt HomeSpace |

### Speech and screen

| Opcode | Handler | Uses | Operands and effect |
|---|---|---|---|
| 3021 | `0x621AB0` | 51,481 | style, time, speaker, listener, rank, wait. Shows a line in a bubble |
| 3022 | `0x6206D0` | 1,278 | four ranks for the choices, then the ranks for: not possible, time over, too far, interrupted. Shows a list of choices |
| 3023 | `0x625480` | 830 | Message of the system, with up to two values |
| 3024 | `0x621A40` | 36 | side. Opens the save screen; used by the *biwa* players |
| 3025 | `0x621A70` | 18 | shop. Opens a shop with this character as its keeper |
| 3032 | `0x622A50` | 51,743 | voice, …, char. Plays a voice from the mouth of the character (through `0x5FA0E0`); goes with almost every line |
| 3031 | `0x6229F0` | 56 | sound. Plays a sound effect (through `0x5FA050`) |
| 3033 | `0x622D50` | 3 | (?) |
| 3039 | `0x625570` | 185 | amount. Gives money to the player, with the message |
| 3041 | `0x622660` | 91 | n. **Starts the story event of type 6 registered with number n**. See [Events and parameters](events-and-parameters.md#setphaseevent) |
| 3042 | `0x621870` | 652 | Closes the request to talk |

### Rare or developers' opcodes

3002 to 3020 and 3026 to 3030 are used at most a few times, mostly by companions. 3005 to 3020 serve their talents. 3026 to 3030 write a number at `g+0x59757`, a request to the game for a service. 3007 shows a message with the name of the player's weapon. 3044 notes the day at `g+0x785` and 3045 tests that note.

Handlers in order: 3002 `0x620940`, 3003 `0x622610`, 3004 `0x6238E0`, 3005 `0x6215C0`, 3006 `0x621640`, 3007 `0x625130`, 3008 `0x621690`, 3009 `0x6216B0`, 3010 `0x6216D0`, 3011 `0x6216F0`, 3012 `0x621710`, 3013 `0x621730`, 3014 `0x621750`, 3015 `0x621770`, 3016 `0x621790`, 3017 `0x6217D0`, 3018 `0x621810`, 3019 `0x621830`, 3020 `0x621850`; 3026 `0x623A90`, 3027 `0x623AA0`, 3028 `0x623AD0`, 3029 `0x623AB0`, 3030 `0x623AC0`. The last ones are 3043 `0x623CE0`, 3044 `0x623D00`, 3045 `0x623D20`, 3046 `0x623D80` and 3047 `0x623D90`; 3047 drops the money that the player spent in a shop when its merchant dies.

## What 侍道３plus adds

The PS3 version 侍道３plus has three opcodes that the PC program does not know. The PC program skips them without a message. Everything else in its behaviour scripts runs on the original PC program. Level: **Confirmed in game**, after I wrote the missing opcodes for the PC version.

| Opcode | Effect | Uses |
|---|---|---|
| 3048 | accessory. Creates an accessory and puts it on this character | 32, all in `AsOtomo_14` |
| 3049 | Does nothing | - |
| 3050 | ending, rank. Jumps if this ending has been seen. The PC program has the same information at `g+0x788` | 15, all in `AsChoninM_03` |

- For 3048, the PC program has every function needed: accessory manager at `[0x96C6E0]`, creation `0x5A9FA0`, access `0x5A9C20`, attachment to a character `0x43B520`. Attachment answers 1 if it worked, −1 if the character already wears this accessory, −3 above 32 accessories. Level: **Read in code**.
- The scripts of 侍道３plus use 3,162 labels in 20 groups, with ids up to 3,322: above the PC limit of 3,300.
- Four entries are new (`AsOtomo_14` to `AsOtomo_17`). About 150 others differ. The content itself is on [侍道３plus content](../8-going-further/plus-content.md).

## Changing a behaviour script

1. Rebuild the entry from its records, and check first that an unchanged entry gives the same bytes.
2. Adding or removing a record moves the ranks. Every operand that is a rank must follow, in the same table.
3. Texts and records are separate. The number of the text is in the record (+6); keep the three extra offsets of the text list.
4. Choices are texts too: opcode 3022 shows only the lines that exist, so a rank without a line can never be reached. The PC game has 11 such lists.
5. If you add labels, count them (see [Labels](#labels)).
6. Do not rely on local variables after the player leaves the map.

## Limits and traps

| Subject | Detail | Level |
|---|---|---|
| Unknown opcode | Skipped in silence: a script with a typing error seems to run | Code |
| Labels | 3,300 ids at most, not tested by the loader | Code |
| Lists of choices | 4 lines at most | Code |
| Labels 1735 to 1743 | They name categories of messages for opcode 3023, not texts | Code |
| Text language | The language number of a text block has no visible effect when blocks are mixed | Game |

## Open questions

- The effect of the instructions marked (?).
- The exact trigger of tables 1, 2, 4, 5 and 6.
- The meaning of each perception zone (2953 to 2959).
- The use of the state tested by 2916.

## See also

- [NPCs and companions](../6-gameplay/npcs-and-companions.md)
- [Events and parameters](events-and-parameters.md)
- [Scene scripts](scripts-sx.md)
- [What Way of the Samurai 3 Plus adds](../8-going-further/plus-content.md)
- [Characters and combat](../6-gameplay/characters-and-combat.md)

---

Previous: [Scene scripts](scripts-sx.md) · [Index](../README.md) · Next: [What Way of the Samurai 3 Plus adds](../8-going-further/plus-content.md)
