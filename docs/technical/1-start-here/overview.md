# Overview

[Index](../README.md) › [Start here](README.md)

This page identifies the game versions, the exact program that every address in this documentation refers to, its sections and libraries, and the files next to it. Read it first: an address is only valid for the program identified here.

## Contents

- [The program](#the-program)
- [Sections](#sections)
- [Middleware](#middleware)
- [Libraries](#libraries)
- [Game files](#game-files)
- [Versions of the game](#versions-of-the-game)
- [Main global pointers](#main-global-pointers)
- [How to use the addresses](#how-to-use-the-addresses)
- [Open questions](#open-questions)
- [See also](#see-also)

## The program

All of this section was **read in code**, in the file as Steam delivers it.

| Property | Value |
|---|---|
| File | `WayOfTheSamurai3.exe` |
| Size | 5,806,592 bytes |
| SHA-256 | `f16d96e61e53bad5df5ec38e18ae415c80a0b054a0041c8b17a8c1fdfb23b28e` |
| Type | PE32, 32-bit x86, Visual C++ 2008 runtime |
| Image base | `0x400000` |
| Entry point | `0x814E89` |
| PE timestamp | `0x683D4397` (2 June 2025) |
| DLL characteristics | `0x8000`: no ASLR and no NX flag, so the program always loads at its image base |
| Characteristics | `0x0103`: the "large address aware" flag (`0x20`) is not set, so the game is limited to 2 GB of address space |
| Protection | none seen: no packer, no Steam DRM stub, no signature |

C++ run-time type information (RTTI) is present. Class names such as `CMilesStreamAccess` or `NiD3D…` can be read directly, which makes the program much easier to explore.

## Sections

Level: **Read in code**.

| Section | Address | Virtual size | File offset | Size in file |
|---|---|---|---|---|
| `.text` | `0x401000` | `0x458484` | `0x400` | `0x458600` |
| `.rdata` | `0x85A000` | `0xCF3C8` | `0x458A00` | `0xCF400` |
| `.data` | `0x92A000` | `0x8E6C4` | `0x527E00` | `0x3FA00` |
| `.rsrc` | `0x9B9000` | `0x22034` | `0x567800` | `0x22200` |

To convert an address into a file offset: `offset = address - section address + section file offset`. For code this is `address - 0x400C00`. The part of `.data` above `0x969A00` is not stored in the file. It is zero at start-up and most global pointers live there.

## Middleware

| Role | PC | PS3 | Level |
|---|---|---|---|
| Engine | Gamebryo; the program contains the version string `2.3.0.4`, and the files are NIF version 20.3.0.9 | same file version | Code |
| Trees | SpeedTree RT 4.1 | same `.spt` files | Code |
| Physics | PhysX 2.8 | PhysX | Code |
| Sound | XAudio2 2.7 and X3DAudio 1.7 behind a small library named `ProphetLite`, Ogg Vorbis files | Miles Sound System 7.2a, MP3 files | Code |
| Rendering | Direct3D 9, D3DX 43 | RSX | Code |
| Archives | `.bra` | CRIWARE CPK | Code |

The game-side code is the same C++ on both platforms. On PC the sound classes still carry their console names (`CMilesSource`, `CMilesStreamAccess`), although Miles is not there any more. See [Sound](../3-program/audio.md).

## Libraries

Libraries imported by the program (**Read in code**): `PhysXLoader`, `NxCharacter`, `d3dx9_43`, `X3DAudio1_7`, `XINPUT9_1_0`, `DINPUT8`, `WINMM`, `steam_api`, `MSVCP90`, `MSVCR90`, `KERNEL32`, `USER32`, `GDI32`, `ADVAPI32`, `SHELL32`, `ole32`, `OLEAUT32`, `SHLWAPI`. XAudio2 is created through COM, so it does not appear in the import table.

## Game files

Sizes and fingerprints of the original Steam files. Level: **Read in code** (computed from the files).

| File | Size | Files inside | Content |
|---|---|---|---|
| `Character.bra` | 477,862,601 | 5,951 | characters, animations, action tables |
| `Common.bra` | 322,802,734 | 888 | maps, weapons, items, trees, tables, `Start.sx` |
| `Sound.bra` | 108,747,964 | 88 | streamed music and voices shared by all languages, `soundDb.l` |
| `GL.bra` | 1,222,331 | 21 | logos, title sprites and the HLSL shader sources |
| `US.bra` | 340,847,115 | 5,474 | English texts and scripts, English voices |
| `JP.bra` | 339,768,351 | 5,464 | Japanese texts and scripts, Japanese voices |
| `EU.bra` | 39,594,410 | 2,444 | French and German texts and scripts |

| File | SHA-256 |
|---|---|
| `Character.bra` | `ded969407e3fdf017f3b4d4e8b96420bc7ff99ebe8af5f9d694c3f9e68931452` |
| `Common.bra` | `6873973a7ae1b3f7599a10527cfcb703b6b5e3c71c46e7c6a7441967e79ac0ff` |
| `Sound.bra` | `a4048f431605591d05aea84deb327e1023172c0339d70daf0839c6a9b0f71b78` |
| `GL.bra` | `5750421b692162016282d0eae652af5059c370a6086c56a67ff7652a7c9a36b9` |
| `US.bra` | `834dfccf819dbf5cba771987c391e80fdbb1cd4911f72531fcdca32163d5f300` |
| `JP.bra` | `87154cf91645900282dafc16b2b8a8858dae7823d8981fb1ef443015d9d43517` |
| `EU.bra` | `dd0749ae6761d726ea3d378d505484d16446f6f02a7ad26b0150edf1edfebf22` |

Other files: `Movies/*.wmv` (logos and opening films), `WayOfTheSamurai3.ini` (settings, written by the game), and `Common/Shaders/` (written by the game at each launch, see [Shaders](../4-picture/shaders.md)). Saves are in the Documents folder, see [Saves](../6-gameplay/saves.md).

## Versions of the game

| Title | Platform | Code | What it is | Level |
|---|---|---|---|---|
| 侍道３ | PS3, Japan | BLJS10039 | the original release | Code |
| Way of the Samurai 3 | PS3, North America | BLUS30398 | the western release; adds content such as extra outfits and body parts | Code |
| Way of the Samurai 3 | PS3, Europe | BLES00712 | the western release, not studied | Assumption |
| 侍道３plus | PS3, Japan | BLJS50009 | the later expanded edition: wives, outfits, weapons, a fifth difficulty | Code |
| Way of the Samurai 3 | PC, Steam | Steam application 427510 | port of the western PS3 release | Code |

The PC version follows the **American PS3 version**: the data tables of `Common.bra` and `Character.bra` have the same size and the same order as those of BLUS30398, with the byte order swapped. The PC version never received the content of 侍道３plus. See [Content of 侍道３plus](../8-going-further/plus-content.md).

In the PS3 program, an address is the file offset plus `0x10000`. PS3 addresses are always marked "PS3" in this documentation.

## Main global pointers

The addresses below are the best entry points to explore the running game. Each one is described on its own page.

| Address | Points to | Page | Level |
|---|---|---|---|
| `0x969A78` | game state; the save file is a copy of a part of it | [Saves](../6-gameplay/saves.md) | Code |
| `0x969A00` | game clock and frame limiter | [Game loop](../3-program/engine-loop-and-timing.md) | Code |
| `0x969A5C` | camera manager | [World and distances](../5-world/world-and-distances.md#camera) | Code |
| `0x96C844` | sound manager | [Sound](../3-program/audio.md) | Code |
| `0x96C850` | sound database | [Sound](../3-program/audio.md) | Code |
| `0x96C854` | shadow data manager | [Shadows and lights](../4-picture/shadows-and-lights.md) | Code |
| `0x96ACA4` | event manager | [Scripts: .sx](../7-scripts/scripts-sx.md) | Code |

## How to use the addresses

1. Check the SHA-256 of your program first. A modified program, WotS3 Fixed included, keeps most addresses but some functions start with a jump to new code.
2. Addresses are virtual addresses. Paste them as they are in x32dbg, IDA or Ghidra: the program has no ASLR.
3. If you make your own patch, compare the original bytes before you write, and refuse to continue when they differ.

## Open questions

- The PC version was built from a branch of the source code later than BLUS30398. Which other fixes or changes it contains has only been studied topic by topic.
- BLES00712 was not compared with BLUS30398.

## See also

- [Archives and file formats](../2-files/archives-and-formats.md)
- [Tools and method](tools-and-method.md)
- [Known defects of the PC version](known-defects.md)

---

[Index](../README.md) · Next: [Known defects of the PC version](known-defects.md)
