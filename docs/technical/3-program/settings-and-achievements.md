# Settings and achievements

[Index](../README.md) › [Program](README.md)

The keys of `WayOfTheSamurai3.ini`, the settings menu, the languages and texts, and the 50 Steam achievements with their exact conditions.

## Contents

- [WayOfTheSamurai3.ini](#wayofthesamurai3ini)
- [Keys added by WotS3 Fixed](#keys-added-by-wots3-fixed)
- [Command line](#command-line)
- [Settings menu](#settings-menu)
- [Languages and texts](#languages-and-texts)
- [Font](#font)
- [Achievements](#achievements)
- [Known defects](#known-defects)
- [Open questions](#open-questions)
- [See also](#see-also)

## WayOfTheSamurai3.ini

The file is next to the program. The original game reads it with the Windows functions for `.ini` files. When a key is missing, the default is used. Level: **Read in code**.

### [System]

Read by `0x6486E0`, called when the settings object at `0x975C90` is built (`0x652A60`). Written by `0x6484D0`.

| Key | Default | Field | Effect |
|---|---|---|---|
| `EnableAudio` | 1 | `+0x14C` | 0 turns all sound off |
| `Language` | language of Steam | `+0x148` | 0 English, 1 French, 2 German, 3 Japanese; limited to 0–3 |
| `LastSaveSlot` | −1 | `+0x150` | slot shown first |
| `CacheSize` | `50%` | `+0x154` | text; size of the file cache |
| `AltMoviePlayer` | 0 | `+0x254` | another player for the videos |
| `LegacyInput` | 0 | `+0x255` | reads gamepads through DirectInput instead of XInput |
| `EnableDOF` | 1 | `+0x256` | 0 removes the depth of field and the whole last pass of the picture (tested at `0x5BA259`) |
| `ShadowDetail` | 1 | `+0x258` | side of the shadow map, see below |
| `FOV` | 80 | `+0x25C` | horizontal field of view in degrees (read at `0x4158DD`, `0x4159AE`, `0x4159C2`) |
| `Controller` | | | gamepad in use |

- `Language`: when the key is missing, the program asks for the system language at `0x652A20`. The folder of the language is chosen at `0x40D2DE` from the table at `0x9647F0`, which also names Italian, Spanish and Korean. No file exists for these three.
- `ShadowDetail`: side = `2^(n + 9)` pixels, so 1 gives 1,024, 2 gives 2,048 and 3 gives 4,096. The value 0 gives 8 pixels (`0x5FEEB8`, `0x5FF20B`). In my tests, larger maps make all shadows disappear unless four limits of the engine are raised too (`0x6AE9F0`, `0x6AEDA5`, `0x6AEDAE`, `0x6B04D5`).
- The effects of `CacheSize`, `AltMoviePlayer` and `EnableAudio` are deduced from their names and use: **Assumption**.

### [Graphics]

Read by `0x648550`, written by `0x648670`.

| Key | Default | Field | Effect |
|---|---|---|---|
| `AdapterNumber` | 0 | `+0x148` | graphics card or screen |
| `Width`, `Height` | 1280, 720 | `+0x14C`, `+0x150` | resolution |
| `BitsPerPixel` | 32 | `+0x154` | colour depth |
| `FullScreen` | 1 | `+0x158` | exclusive full screen |
| `BorderlessWindow` | 0 | `+0x159` | window without border |
| `LockWindowFrameRate` | 30.0 | `+0x15C` | decimal number; limit of the frame rate (read at `0x66AE10`, used by `0x403120`) |

The game logic counts frames in many places. Raising `LockWindowFrameRate` in the original program makes parts of the game run too fast. See [Game loop and timing](engine-loop-and-timing.md).

### [Controller …]

One section per gamepad, named after its identifier, plus one for the keyboard. Keys `Input00` to `Input23` hold the controls. WotS3 Fixed adds `Input24`, to recentre the camera. See [Input](input.md).

## Keys added by WotS3 Fixed

These keys are read by the patched program only. They are in a section named `[Plus]` and can all be changed in the menu.

| Key | Effect |
|---|---|
| `DepthBlur` | depth of field, without touching the rest of the last pass |
| `FXAA`, `SMAA` | anti-aliasing |
| `Anisotropy` | anisotropic filtering |
| `ImageSharpness` | sharpness, 0 to 3 |
| `RenderScale` | render scale, in per cent |
| `HudScale` | size of the HUD, in per cent |
| `Widescreen`, `WidescreenHud` | screens wider than 16:9 (experimental) |
| `MouseSensitivity` | speed of the mouse, in per cent |
| `CameraShake` | camera shake in fights: 0 none, 1 reduced, 2 normal (default). Since 1.03 |
| `SkipIntro` | skips the logos and videos |
| `RunInBackground` | keeps running when another window is in front |

`LockWindowFrameRate` then accepts 30 to 240 in steps of 30, and 60 when the key is missing.

## Command line

I found no option. The program does not import `GetCommandLine`, and its main function (`0x66AC30`) does not read the arguments it receives. A second copy of the game refuses to start (`0x652B1D`). Level: **Read in code**.

The game does not start without Steam.

## Settings menu

Level: **Read in code**.

| Class | Virtual table | Content | Main functions |
|---|---|---|---|
| `CUISettings` | `0x865CC8` | the whole menu | |
| `CUISettingsScene` | `0x8649B8` | the tabs | build `0x50D04C`, open `0x50D010`, update `0x50D5A0`, draw `0x50D360` |
| `CUISettingsBase` | `0x864754` | first page, camera | build `0x506400`, update `0x5076B0` |
| `CUISettingsOptions` | `0x8648D4` | parent class of the pages | update `0x50CF00` |
| `CUISettingsSound` | `0x864A5C` | volumes and controls | build `0x50D780`, update `0x50ED50` |
| `CUISettingsDisplay` | `0x864844` | display | build `0x509750`, update `0x509C10`, draw `0x507F10` |
| `CUISettingsSpecial` | `0x864CF8` | extra options won as rewards | build `0x510FA0`, update `0x511070` |

- The menu works on a copy of the 128 bytes of `System.dat` (`+0x30` of the tab object) and copies it back when it closes. The meaning of the bytes is in [Saves](../6-gameplay/saves.md#systemdat).
- The control page refuses the mouse buttons 0 and 1 (`0x50F7C7`).
- "Quit" in the Start menu does not close the program in an orderly way: it raises an error on purpose (`0x6515D0`) that the main function catches.

Useful pieces for anybody who builds a menu:

| Address | Role |
|---|---|
| `0x454450` | gives a dialogue box from the pool |
| `0x45B540` | yes/no question |
| `0x4CADA0` | builds a text object (`0x234` bytes) |
| `0x6281E0` | shows a banner: text, kind, sound; visible 3.17 s |
| `0x4EA87E` | lines of the Start menu |
| `0x5321D5` | lines of the new-game menu |
| `0x51C840`, `0x5203D0` | records and titles screens |

## Languages and texts

| Archive | Languages |
|---|---|
| `EU.bra` | French, German |
| `US.bra` | English |
| `JP.bra` | Japanese |

They are mounted after the common archives, from `0x66AC95`. See [Archives and file formats](../2-files/archives-and-formats.md).

| File | Layout | Level |
|---|---|---|
| `GameText.l` | u32 number of texts (5,074), u32 offset of the table (8), one u32 offset per text, then UTF-16 texts | Code |
| `NPCNameData.l` | u16 number, then u16 id, u16, u16, u16 length and the UTF-16 name | Code |
| `Bladename.l` | u16 number, then UTF-16 names | Code |
| `*.sx` | dialogues are inside the scripts of each language | Code |

`0x5EE130` returns the text manager and `0x5EE180` a text by its number. Texts 2153 to 2206 exist on PC but are empty: they are the numbers used by 侍道３plus for its new rewards.

## Font

One font of 6,909 letters serves the four languages (`FontDatabase.l`, `FontTexture.nif`, layout in [Archives and file formats](../2-files/archives-and-formats.md#font)). It is the font of the Japanese version; the western PS3 versions had their own font of 465 letters, in larger cells.

- Accented letters were added at the end, in another drawing: smaller, thinner and one or two pixels too high.
- Transparent parts of the texture are black. When the text is enlarged, this makes thin vertical lines beside some letters. White transparent pixels remove them.
- Missing signs: the French quotation marks « » and the check mark.

## Achievements

The 50 achievements are the trophies of the American PS3 version, in the same order, without the platinum one. Their names on Steam are `ACHIEVEMENT_01` to `ACHIEVEMENT_50`. Numbers 1, 5 and 9 are hidden.

| Address | Role | Level |
|---|---|---|
| `0x6481B0` | gives an achievement: receives its index (0 to 49) and adds 1; 40 calls in the program | Code |
| `0x6687E0` | calls Steam | Code |
| `0x6481D0`, `0x668850` | ask whether it is already owned; 5 calls | Code |
| `0x669600` to `0x669B50` | leaderboards | Code |

All the conditions below were **read in code**.

| No. | Condition | Address |
|---|---|---|
| 1 | true ending | `0x543B67` |
| 2 | any ending | `0x543B51` |
| 3 | five different endings | `0x543BB6` |
| 4 | 21 different endings; ending `0x15` does not count | `0x543BC8` |
| 5 | final evaluation of 120 % | `0x54774C` |
| 6 to 9 | finish the game in easy, normal, hard, one-hit kill | `0x543B48` |
| 10 | make a weapon | `0x4A3F68` |
| 11 to 21 | learn all techniques of a stance: high, middle, low, one-handed, side, spear, bare hands, quick draw, ninja, two swords, two ninja swords | `0x5E504A` |
| 22 | break the weapon of an opponent | `0x44C7C3`, `0x44CD55`, `0x44D1A7` |
| 23 | knock an enemy out with the back of the blade | `0x447AF4` |
| 24 | play ten hours | `0x541099` |
| 25 | have a weapon improved by a blacksmith | `0x499B38` |
| 26 | kill for the first time | `0x447B36`, `0x5F36B5` |
| 27 | learn all techniques of one weapon | `0x5E510F` |
| 28 | the same for 30 weapons | `0x5E512C` |
| 29, 30 | 10 and 100 kills in a row by Instant Kill | `0x5F1A07` |
| 31 | open all heads | `0x53AD0F` |
| 32 | open all outfits | `0x53ACE3` |
| 33, 34, 35 | learn 1, 10, 100 techniques | `0x5E50D7`, `0x5E50BB`, `0x5E509F` |
| 36, 37 | obtain 10 and 50 different weapons | `0x5B051E`, `0x5B0531` |
| 38 | finish one job | `0x4B8F06`, `0x4BAF13` |
| 39 | finish 50 jobs | `0x4B8F1D`, `0x4BAF2A` |
| 40 | have a companion | `0x611F25` |
| 41 | enlarge the weapon chest | `0x493E93`, `0x53A68D` |
| 42, 43 | defeat Shuzen; defeat Sensei | `0x447AD5` |
| 44, 45 | earn 5 and 20 titles | `0x547F43`, `0x547F55` |
| 46 | kill with a broken weapon | `0x447B59` |
| 47 | knock out with a broken weapon | `0x447B59` |
| 48, 49, 50 | 200, 2,000 and 10,000 samurai points in all | `0x5411AF`, `0x541197`, `0x541182` |

- The heads and outfits of 31 and 32 come with the samurai points, see [rewards](../6-gameplay/items-shops-rewards.md#samurai-points-and-rewards).
- 26: the French and German texts speak of an innocent. The program accepts any enemy whose death is not a fault.
- 41 is given either by buying a larger chest or by a reward.

侍道３plus has 61 trophies. Ten are new, see [What 侍道３plus adds](../8-going-further/plus-content.md#trophies). WotS3+ Fixed shows an in-game list of the 50 achievements of Steam and of 10 for the added content. It only reads from Steam for this list; the ten others stay in the game.

## Known defects

| Symptom | Cause | Address | Principle of the fix | Level | WotS3 Fixed |
|---|---|---|---|---|---|
| Crash when entering a name for a new game | the 95 character pages have a table of `0x18` bytes each, and only the first field is cleared; drawing then reads what was in memory | `0x4761D3`, read at `0x470AE0` | clear the tables completely | Code | fixed |
| Japanese version: two texts overlap on the results screen | position and alignment made for the western text | `0x541974`, `0x54351B` | move the text in Japanese | Game | fixed |
| Accented letters are smaller and too high | font | data | redraw them from the main letters | Game | fixed |
| "Horizontal camera: Normal" turns the wrong way | sign | see [Input](input.md) | change the sign | Game | fixed |
| Raising the frame rate changes the speed of the game | logic counted in frames | see [Game loop and timing](engine-loop-and-timing.md) | separate logic and picture | Game | fixed |

Two of the changes against the name entry crash come from [wardite](https://github.com/nathan-baggs/wardite), by Nathan Baggs.

## Open questions

- Exact effect of `CacheSize` and `AltMoviePlayer`.
- Meaning of the bytes `0x0C` to `0x0E`, `0x17` to `0x19` and `0x1C` of `System.dat`.

## See also

- [Saves](../6-gameplay/saves.md)
- [Input](input.md)
- [Rendering](../4-picture/rendering.md)
- [Known defects of the PC version](../1-start-here/known-defects.md)

---

Previous: [Sound](audio.md) · [Index](../README.md) · Next: [Rendering](../4-picture/rendering.md)
