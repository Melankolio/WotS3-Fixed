# Way of the Samurai 3: technical documentation

*By Melankolio.*

This is what I learned about the PC version of Way of the Samurai 3 while making WotS3 Fixed and WotS3+ Fixed: how the program is built, what its files contain, how the engine draws, plays sound and runs the world, and what went wrong in the move from PS3 to PC. It is meant for people who want to repair, study or modify the game.

It contains my own notes only: addresses, field layouts and explanations. It contains no file, picture, sound or text of the game.

## Before you start

**Which program.** All addresses are virtual addresses in the **original Steam program**, with an image base of `0x400000`. Nothing here applies to a program that was already modified.

| `WayOfTheSamurai3.exe` | |
|---|---|
| Size | 5,806,592 bytes |
| SHA-256 | `f16d96e61e53bad5df5ec38e18ae415c80a0b054a0041c8b17a8c1fdfb23b28e` |

**How sure it is.** Each statement has a level:

| In tables | Meaning |
|---|---|
| `Game` | **Confirmed in game**: seen or heard while playing, or recorded in the running game |
| `Code` | **Read in code**: read in the program or in the data files, not checked by playing |
| `Assumption` | **Assumption**: a reasoned guess, to be checked |

**Units.** 10 units of the game world are one metre. Vertical is Y. Numbers in tables are little-endian on PC and big-endian on PS3.

## Where to look

| If you want to | Read |
|---|---|
| repair a crash or a visible defect | [Known defects of the PC version](1-start-here/known-defects.md), [Threads, memory and device](3-program/threads-memory-device.md) |
| raise the frame rate | [Game loop and timing](3-program/engine-loop-and-timing.md), [Rendering](4-picture/rendering.md) |
| replace a texture or a model | [Archives and file formats](2-files/archives-and-formats.md), [Models and textures](2-files/models-and-textures.md) |
| change weapons, items or shops | [Data tables](2-files/data-tables.md), [Items, shops and rewards](6-gameplay/items-shops-rewards.md) |
| follow or change the story | [Events and parameters](7-scripts/events-and-parameters.md), [Scene scripts](7-scripts/scripts-sx.md), [NPC behaviour scripts](7-scripts/scripts-npc.md) |
| work on sound or music | [Sound](3-program/audio.md), [Archives and file formats](2-files/archives-and-formats.md) |
| see farther, or change the light | [World and distances](5-world/world-and-distances.md), [Day, night and sky](5-world/day-night-and-sky.md), [Shadows and lights](4-picture/shadows-and-lights.md) |
| start your own research | [Overview](1-start-here/overview.md), [Tools and method](1-start-here/tools-and-method.md), [Dead ends and open questions](8-going-further/dead-ends-and-open-questions.md) |

## Contents

The pages can be read in this order, or opened one by one. Each page links to the previous and the next one.

### 1. [Start here](1-start-here/README.md)

What the program is, what is wrong with it, and how I worked.

| Page | Content |
|---|---|
| [Overview](1-start-here/overview.md) | the program, its sections, its libraries, the archives and their fingerprints, the versions of the game, the main global pointers |
| [Known defects of the PC version](1-start-here/known-defects.md) | every defect I know: symptom, cause, address, principle of the fix |
| [Tools and method](1-start-here/tools-and-method.md) | public tools, unpacking, how to find an address, traps, credits |

### 2. [Files](2-files/README.md)

What is inside the archives of the game, format by format.

| Page | Content |
|---|---|
| [Archives and file formats](2-files/archives-and-formats.md) | `.bra`, sound banks, `soundDb.l`, tables, models, fonts, trees, shader caches |
| [Data tables](2-files/data-tables.md) | field layouts of the `.l` tables |
| [Models and textures](2-files/models-and-textures.md) | `.nif`, `.kf`, textures, differences between PS3 and PC |

### 3. [Program](3-program/README.md)

How the program runs: time, memory, controls, sound and settings.

| Page | Content |
|---|---|
| [Game loop and timing](3-program/engine-loop-and-timing.md) | main loop, time step, what depends on the frame rate |
| [Threads, memory and device](3-program/threads-memory-device.md) | threads, loading, memory, loss of the Direct3D device |
| [Input](3-program/input.md) | keyboard, mouse, gamepads, camera control |
| [Sound](3-program/audio.md) | sound manager, 3D sound, music, fades |
| [Settings and achievements](3-program/settings-and-achievements.md) | `WayOfTheSamurai3.ini`, options, achievements |

### 4. [Picture](4-picture/README.md)

How a frame is drawn, from the scene to the interface.

| Page | Content |
|---|---|
| [Rendering](4-picture/rendering.md) | passes, scene graph, fog, depth of field |
| [Shaders](4-picture/shaders.md) | generated materials, effect files, shader cache |
| [Shadows and lights](4-picture/shadows-and-lights.md) | shadow maps, sun, lamps, water, paper |
| [HUD and resolution](4-picture/hud-and-resolution.md) | interface, 16:9, resolutions, field of view |

### 5. [World](5-world/README.md)

The places of the game, what you see of them, and the passing of the day.

| Page | Content |
|---|---|
| [World and distances](5-world/world-and-distances.md) | maps, view distances, level of detail, trees |
| [Day, night and sky](5-world/day-night-and-sky.md) | clock, periods, sky, weather |

### 6. [Gameplay](6-gameplay/README.md)

Characters, fighting, objects, and what a save keeps.

| Page | Content |
|---|---|
| [NPCs and companions](6-gameplay/npcs-and-companions.md) | who appears, when, and why |
| [Characters and combat](6-gameplay/characters-and-combat.md) | character object, states, fighting |
| [Items, shops and rewards](6-gameplay/items-shops-rewards.md) | weapons, blacksmith, shops, rewards |
| [Saves](6-gameplay/saves.md) | layout of a save |

### 7. [Story and scripts](7-scripts/README.md)

How the story moves, and the two script languages behind it.

| Page | Content |
|---|---|
| [Events and parameters](7-scripts/events-and-parameters.md) | game variables, events, endings |
| [Scene scripts](7-scripts/scripts-sx.md) | `.sx` story scripts: container, instructions, native commands |
| [NPC behaviour scripts](7-scripts/scripts-npc.md) | second script language, for characters |

### 8. [Going further](8-going-further/README.md)

The extended PS3 version, what failed, and what is still unknown.

| Page | Content |
|---|---|
| [What Way of the Samurai 3 Plus adds](8-going-further/plus-content.md) | what the Japanese PS3 version adds, and what the PC program lacks to read it |
| [Dead ends and open questions](8-going-further/dead-ends-and-open-questions.md) | what does not work, and what I still do not know |

## Rules for reuse

- You may reuse, change and share these notes, as long as you credit Melankolio: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [rights and licences](../../LICENSES.md).
- Do not publish files of the game. Publish differences.

Way of the Samurai 3 belongs to its rights holders: ©Spike Chunsoft Co., Ltd. Developed by ACQUIRE Corp. All Rights Reserved. PC version by Ghostlight Ltd. This documentation is unofficial.

Found a mistake? Please open an issue, with the address and how you checked.
