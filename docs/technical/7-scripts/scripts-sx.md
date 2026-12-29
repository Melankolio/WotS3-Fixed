# Scene scripts

[Index](../README.md) › [Story and scripts](README.md)

Story scenes, shops, the home and the choice of the next event are driven by small compiled scripts, the `.sx` files. This page gives the container, the token grammar, the stack machine, the functions the scripts can call with their addresses, and a way to change a script without breaking it.

## Contents

- [Where the files are](#where-the-files-are)
- [Container](#container)
- [Tokens](#tokens)
- [How the tokens form statements](#how-the-tokens-form-statements)
- [Conditions and closures](#conditions-and-closures)
- [Name back-references](#name-back-references)
- [Loading and running](#loading-and-running)
- [Function tables](#function-tables)
- [Notes on some functions](#notes-on-some-functions)
- [What a script can and cannot change](#what-a-script-can-and-cannot-change)
- [Changing a script safely](#changing-a-script-safely)
- [Defects and limits](#defects-and-limits)
- [Open questions](#open-questions)
- [See also](#see-also)

Addresses are virtual addresses of the original Steam program (see [Overview](../1-start-here/overview.md)). `g` is the main save block, pointer at `[0x969A78]`.

## Where the files are

Level of this section: **Read in code** (data files).

| Path inside the archives | Content |
|---|---|
| `Common/Script/Start.sx` (in `Common.bra`) | One block per story phase. It registers the events of that phase. 70,260 bytes |
| `<LANG>/Script/scenario/pNNN/` (in `JP.bra`, `US.bra`, `EU.bra`) | Story scenes, one folder per phase; `p999` holds the endings |
| `<LANG>/Script/partner/` | The home and the partner living there. `StartPartner.sx` is the entry |
| `<LANG>/Script/shop/`, `other/` | Shops, smith, dojo and similar places |

- The Japanese set of the PC game has about 400 scripts. Among them are about 40 test scripts of the developers, which no scene calls.
- `MenuList.l` lists 293 script paths for a debug menu. The program does not read it.
- The text of a scene is stored inside its script, so each language has its own copy. The copies differ by more than their text: lines are split differently, some scenes branch on the voice language, and durations change. 258 of 403 French scripts do not have the same structure as the Japanese one.
- The files are identical in form on PC and PS3: little-endian on both.
- The folders and languages inside the archives are described in [Archives and file formats](../2-files/archives-and-formats.md).

## Container

Level: **Read in code**. I parsed and rebuilt 3,067 files (all PC languages, PS3 US and 侍道３plus) and got the same bytes back every time.

| Offset | Type | Content |
|---|---|---|
| 0x00 | 4 bytes | `TH00` |
| 0x04 | u32 | 0 |
| 0x08 | u32 | Length of the token stream |
| 0x0C | u32 | The same length rounded up to a multiple of 4 |
| 0x10 | u32 | 0 |
| 0x14 | | Token stream, then zero bytes up to the rounded length |

## Tokens

Each token is one opcode byte and its operand. Level: **Read in code**.

| Opcodes (hex) | Operand | Meaning |
|---|---|---|
| `21` | i32 | Whole number |
| `24` | f32 | Decimal number |
| `22` | u16 n, then n UTF-16LE characters | Text |
| `25` | u32 | Number of arguments of the call that follows |
| `23` | i32 | Start of a closure. The number is the distance to its end, counted from the next token. It is the only operand that depends on positions |
| `38` | name | Global object or keyword (`Character`, `Scene`, `__if`…) |
| `39` | name | Local variable or function name |
| `50` | name | Call of the method with this name |
| `33`, `53` | u16 | Small operands; role not needed to rebuild a file |
| `00 20 30 31 32 34 35 36 37 51 52 54` | none | Structure: see below |

A name is an i16 `n`. If `n` is positive, `n` ASCII characters follow. If `n` is zero or negative, it is a back-reference (see [below](#name-back-references)).

## How the tokens form statements

Level: **Read in code**.

- The machine works with a stack. `20` opens the arguments of a call, `25 k` gives their number and `50 name` runs the method. If the token before `20` is not `30`, the value just before it is the receiver of the call.
- `36` ends a statement and `37` discards what is left on the stack.
- Arithmetic and comparisons are methods too: `eq ne lt le gt ge And Or Not Add Sub Mul Div Mod Inv`. `Inv` changes the sign.
- `<value> 35 39 name` stores a value in a local variable.
- `30 20 25 0 50 Name` calls a closure of the same file.
- `Require("scenario/pNNN/…")` runs another script file and comes back. Long scenes are cut into several files this way.

## Conditions and closures

A closure is `30 23 <distance> <body> 00 39 Name`. **The name comes after the body.** Read as a header, the same token attaches every block to the wrong name: in `Start.sx`, each phase would seem to own the events of its neighbour. This reading is **Confirmed in game** on phase 220.

| Form | Layout | Level |
|---|---|---|
| `__if` | `38 __if 34`, then closures in the order condition 1, body 1, condition 2, body 2, …, and last the `else` body; then `25 (count + 1) 51` | Code |
| `__switch` | `30 38 __switch 34 30 <expression>`, then for each case `21 value 23 <body>`, and a last `23 <body>` for the default | Code |

## Name back-references

A name with `n ≤ 0` points back by `-n` bytes, from the start of its own token, to an earlier place where the same name is written in full. The compiler always points to the **last** full writing of that name, whatever its opcode. When the distance would exceed 0x7F00, it writes the name in full again. A rebuilder must do the same to get identical files. Level: **Read in code**.

## Loading and running

The event manager is the object at `[0x96ACA4]`.

| Offset | Content | Level |
|---|---|---|
| +0x00 | The script machine | Code |
| +0x20 | Non-zero while an event script runs | Code |
| +0x28 | Name of the next script, 64 bytes | Code |
| +0xA8 | Event table, 16 records of 0x60 bytes | Code |
| +0x6A8 | Trigger-zone table, 16 records of 0x1C bytes | Code |
| +0x868, +0x86C | Number of records in each table | Code |
| +0x878 | Phase read from the script path | Code |
| +0x88C | Variant of the ending in progress | Code |

| Function | Address | Role | Level |
|---|---|---|---|
| StartEvent(path, mode) | `0x551F80` | Looks for `scenario/p` in the path, reads the three digits of the phase, prepares the characters and starts the script. Phase 999 goes through `0x551930` (endings) | Code |
| Event start with prefix | `0x5524F0` | Adds `scenario/` in front of a name, unless it contains `other/` | Code |
| StartPartner | `0x5524D0` | Runs `partner/StartPartner` | Code |
| Load a script file | `0x5562F0` | Reads the `.sx` file | Code |
| Set script type | `0x553C50` | 2 scenario, 3 other, 4 partner | Code |
| Run a phase block | `0x5529A0` | Builds the name `EventStart_Phase%03d` with the phase in `g+0xB0` and calls it in `Start.sx` | Code |
| Set the next script | `0x550650` | Copies the name to +0x28 | Code |

- When a script ends, the manager starts the script whose name is at +0x28, if there is one. This is how `Parameter.SetNextScript` chains scenes. Chaining from a modified script works: **Confirmed in game**.
- While a script runs, the rest of the field update is skipped (`0x5BF66F`). **Read in code.**
- `Scene.TheWorld` gives the hand back to the player.

## Function tables

The tables list the functions the program registers for the scripts, with the address of the code that runs. Level of all tables: **Read in code** (addresses taken from the registration code itself; purpose from the handler and from the way scripts call it). A dash in the last column means that I know the name only.

Registration goes through `0x554A90` for normal functions and `0x554B20` for those that make the script wait. An integer argument is read by `0x5543F0`, a decimal one by `0x554440`; both take a default value, so arguments may be missing.

**Root functions** (no object; registered through `0x569060` and `0x568C50`)

| Function | Handler | Purpose |
|---|---|---|
| `StartScript` | `0x569380` | Starts a script |
| `Require` | `0x568D10` | Runs another file and returns |
| `Rand` | `0x5689F0` | Random number |
| `SetScriptType` | `0x568B10` | Same types as `0x553C50` |
| `GetViewerMode` | `0x5686C0` | Developers' scene viewer; always 0 in the game |
| `Wait`, `ScriptEnd` | (wait functions) | Wait a number of frames; end |

**Parameter** (registered at `0x582050`): the link with the save. See [Events and parameters](events-and-parameters.md).

| Function | Handler | Purpose |
|---|---|---|
| `GetParam(id[, n])` | `0x581A70` | Reads a value |
| `SetParam(id, value[, n])` | `0x581AE0` | Writes a value |
| `AddParam(id, value)` | `0x581940` | Adds to a value |
| `SetNextScript(name)` | `0x5819B0` | Next script |
| `SetPhaseEvent(…)` | `0x581B20` | Registers an event of the phase |
| `AddColEventInfo(…)` | `0x580B60` | Adds a trigger zone |
| `InfoPlate(…)` | `0x581DB0` | Shows an information plate |
| `GetGameText(id)` | `0x581EA0` | Text of the general text table |

**Scene** (registered at `0x587570`)

| Function | Handler | Purpose |
|---|---|---|
| `LoadBackMap` | `0x584140` | Loads a map |
| `LoadWaitMap` | `0x5856A0` | Waits for that map |
| `SetTimeTable` | `0x585310` | Adds a timed action to the scene (sound, look-at, mask…) |
| `ClearTimeTable` | `0x582430` | Empties that list |
| `SetSelif` | `0x586F40` | Dialogue line |
| `SetNameInfo` | `0x5851D0` | Name plate |
| `SetTelopTable`, `SetRollTelopInfo` | `0x586180`, `0x582400` | Titles and rolling text |
| `GetTextureID` | `0x5854A0` | - |
| `GetResultSata` | `0x5828D0` | Result of the scene that just played (see notes) |
| `SetEventPos` | `0x582980` | Origin of the scene |
| `SetPointLight`, `SetDirectionalLight`, `SetAmbientLight`, `SetLightColor` | `0x582A30`, `0x584740`, `0x582AA0`, `0x582AC0` | Lights of the scene |
| `SetMapDirLight`, `ClearLight` | `0x5847C0`, `0x582B90` | Light of the map; end of the scene lights |
| `AddObject`, `SetObjectPos`, `SetObjectDraw`, `InitObjectPos`, `PlayObject` | `0x582440`, `0x5844A0`, `0x584550`, `0x5845B0`, `0x5855A0` | Scene objects |
| `DynamicObjectData`, `SearchDynamicObject`, `SetDynamicObjectDraw`, `SetDynamicObjectPos` | `0x5860B0`, `0x582620`, `0x584690`, `0x5846C0` | Physical objects of the map |
| `SetStaticObjectPos` | `0x584160` | Fixed objects |
| `Rain` | `0x586060` | Rain on or off |
| `DeleteWeatherTheater` | `0x582B70` | Ends a weather scene |
| `SetWeaponDirection` | `0x586160` | - |
| `ItemReduce` | `0x5822D0` | Removes part of the items lying on the ground |
| `MapRangeFade` | `0x5840D0` | - |
| `DoorAction` | `0x584CD0` | Opens or closes a door |
| `TheWorld` | `0x584930` | Back to free play |

Waiting functions of the same object: `SetBackMap`, `LoadSceneData`, `PlayScene`, `PlaySceneEmpty`, `SetTalkSelect`, `ButtonWait`, `LoadWeatherTheater`, `PlayWeatherTheater`.

**Character** (registered at `0x57FC10`)

| Function | Handler | Purpose |
|---|---|---|
| `Load` | `0x57D0F0` | Creates or takes over a character |
| `LoadWait`, `Delete` | `0x5794C0`, - | Waits for the loading; removes |
| `GetPos`, `SetPos`, `GetDistance`, `LookAt` | `0x5760F0`, `0x57B850`, `0x578490`, `0x57BB20` | Position and direction |
| `SetModelType`, `DeleteModel`, `SetLOD` | `0x57A0F0`, `0x5785D0`, `0x57B0B0` | Model |
| `LoadSceneMotion`, `PlaySceneMotion`, `CancelSceneMotion`, `DeleteSceneMotion` | `0x57E620`, `0x57B8F0`, `0x576B00`, `0x576A80` | Animation of the scene |
| `ContinueMotion`, `SetAction` | `0x57BDF0`, `0x57FA40` | Chained animation; game action |
| `GetPartnerID` | `0x57AE40` | See notes |
| `SetFace` | `0x57AF80` | Expression |
| `SetWeapon`, `SetAccessory` | `0x578C00`, `0x578EC0` and `0x5790C0` | Equips a weapon or an accessory (waiting functions) |
| `DeleteAccessory`, `RemoveWeapon`, `GiveSmithWeapon` | `0x57C9B0`, `0x57E320`, `0x575DF0` | Removes; gives a weapon to the smith |
| `SetObject`, `DrawTool`, `SetShoesDraw`, `SetDraw` | `0x57B020`, `0x5777B0`, `0x5774F0`, `0x57D670` | What is drawn on the character |
| `StopJoint`, `AdjustDrivenKey` | `0x57B130`, `0x57B1F0` | Joints and driven bones |
| `ClearMapChara`, `HideOtherCharacter` | `0x5781E0`, `0x57E9D0` | Removes or hides the passers-by |
| `DropItem` | `0x577690` | Puts an item on the ground |

Other waiting functions: `SetRateWeapon`, `LoadSceneMotionWait`, `SetWeaponStyle`, `UpdatePhysX`, `LoadModel`.

**Battle** (registered at `0x574A70`)

| Function | Handler | Purpose |
|---|---|---|
| `SetLimitHP`, `SetLimitTime`, `SetLimitPos` | `0x5740E0`, `0x574360`, `0x574640` | End conditions: health, time, place |
| `SetLimitKill`, `SetLimitKillList`, `SetAllKill` | `0x574460`, `0x5748B0`, `0x574550` | End conditions: number killed, given characters, everyone |
| `SetLimitDogeza` | `0x574280` | End condition: dogeza |
| `SetTarget`, `SetChase`, `Start` | `0x5738F0`, `0x573880`, `0x573940` | Target, pursuit, start |
| `GetResultID` | `0x5739B0` | Which condition ended the fight |
| `SetWakiZako`, `AddWakiZakoPoint` | `0x573D20`, `0x573A80` | Reinforcements and where they arrive |
| `SetDamageStop`, `NoCritical` | `0x5739F0`, `0x573A30` | Rules of the fight |
| `SetCharaParam` | `0x573CA0` | Values of one fighter |
| `StopActionScript` | `0x573AE0` | Stops the behaviour script of a character |
| `InfoPlate` | `0x573EF0` | Information plate |
| `ShokeiStand` | `0x70F890` | Stub: returns 1 at once |

`SetGroup` is a waiting function.

**Camera** (registered at `0x575620`) and **Sound** (registered at `0x5887B0`)

| Function | Handler | Purpose |
|---|---|---|
| `Camera.SetPos`, `SetMove`, `SetCharacterShot`, `SetAnimRot` | `0x5751E0`, `0x575270`, `0x575330`, `0x5755A0` | Camera position, movement, framing of a character, rotation |
| `Camera.SetShopUI`, `SetSmithUI` | `0x575010`, `0x575080` | Opens the shop screen or the smith screen |
| `Camera.SetWipe` | `0x575550` | Transition |
| `Sound.Music`, `PlayBGM`, `PlaySE`, `Stop` | `0x588670`, `0x5882D0`, `0x588710`, `0x588390` | See [Sound](../3-program/audio.md) |

## Notes on some functions

| Subject | Fact | Level |
|---|---|---|
| `SetTimeTable(47, volume, time, track, position)` | Plays a long sound file. `position` is the start point in seconds: a scene cut into several files gives the same track with increasing positions | Game |
| `SetTimeTable(49, mask, …)` | Selects which groups of sounds may be heard; bit value 2 is effects, 8 is voices | Code |
| `GetResultSata()` | 4 when the scene was skipped with Select. In a scene with a timed choice: 1 the player drew the sword, 2 the player did a dogeza | Code |
| `GetPartnerID(0)` | Number of the companion who follows, or 9999 when there is none | Code |
| `GetPartnerID(1)` or more | Byte `[0x96C4F1]`: a partner is present at home. It is computed again at each event start (`0x57C890`) and is not saved | Code |
| `SetPos`, `SetAction` | Do nothing when the character is missing. A script need not test first | Code |
| `SetTalkSelect` | Returns the number of the line chosen. The game's scripts show 2 or 3 lines and always wait a moment before opening the list. In my test a list of 6 opened without that wait gave a black screen | Game |
| `Character.Load` without an NPC number | Takes over an existing character with the same model, for a fixed list of 15 story models (`0x867DA8`). The search (`0x57C0E0`) does not test whether that character is dead, and the code at `0x57D26D` then restores health and clears the dead flags. 3,311 of the 3,531 calls in the game's scripts have no NPC number | Code |

## What a script can and cannot change

Level: **Read in code**.

| Can change | Cannot reach |
|---|---|
| Time, day, phase, money, the household chest | A chosen item or weapon in the bag |
| The 320 saved parameters | The list of endings seen |
| Health of a character present, death of a story character | Difficulty, player name, costumes |
| Reward points | Reward flags |
| Next script, shop and smith screens, plates, rain, doors | Place where a saved game resumes |

## Changing a script safely

1. Parse the file to a list of tokens. Check first that writing the list back gives the original bytes.
2. Edit tokens, never bytes. A longer text moves everything after it.
3. Write the file again: compute positions, back-references and closure distances, and repeat until nothing moves. Then rewrite the two lengths of the header and the padding.
4. When you copy a condition from another version of the same script, keep the closure ends of the file you edit.
5. Languages do not share a structure. To move a change from one language to another, compare tokens in three ways (old version, new version, target) and not line by line.
6. A scene can hold several long tracks, one per branch or per voice language. Check every `SetTimeTable(47, …)` after an edit.
7. Put the file back in its archive with the same path. See [Archives and file formats](../2-files/archives-and-formats.md) for the ordering rule.

## Defects and limits

| Subject | Detail | Level |
|---|---|---|
| Sound of a scene that starts again after a skip | The start position of long tracks is never applied: the function that should move the stream (`0x722840`) is empty on PC. Skipping one part of a scene plays the common track from its beginning again. The PS3 version does set the position. Fixed in WotS3 Fixed. Details in [Sound](../3-program/audio.md) | Game |
| 16 events per phase | The event table takes 16 records and ignores the others without a message (`0x5507A0`). `Start.sx` lists up to 24 for one phase, and its conditions keep the number below the limit. The trigger-zone table has the same limit (`0x5507E0`) | Code |
| Name of the next script | Copied without a length test into 64 bytes (`0x550650`). Keep names short | Code |
| Untranslated lines | Some companion scripts of the western versions still hold Japanese lines. Nearly all are in scripts or branches that never run. The exception is a three-line scene of one companion (`partner_Katana_Lost_00`) | Code |

## Open questions

- The meaning of the operands of tokens `33` and `53`.
- Several `SetTimeTable` action numbers. Number 18 looks like "look at a character" (**Assumption**).
- The exact rule of `Character.Load` for a companion who is already in the scene.

## See also

- [Events and parameters](events-and-parameters.md)
- [NPC behaviour scripts](scripts-npc.md)
- [Sound](../3-program/audio.md)
- [Archives and file formats](../2-files/archives-and-formats.md)
- [What Way of the Samurai 3 Plus adds](../8-going-further/plus-content.md)

---

Previous: [Events and parameters](events-and-parameters.md) · [Index](../README.md) · Next: [NPC behaviour scripts](scripts-npc.md)
