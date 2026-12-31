# Threads, memory and device

[Index](../README.md) › [Program](README.md)

This page describes what surrounds the game itself: the threads of the program, its memory, the Direct3D 9 device, window changes, what happens when the program fails, and how it ends. Several crashes of the PC version come from these parts.

## Contents

- [Threads](#threads)
- [Loading](#loading)
- [Waits without a limit](#waits-without-a-limit)
- [Memory](#memory)
- [Direct3D 9 start-up](#direct3d-9-start-up)
- [Losing the device](#losing-the-device)
- [Changing the resolution](#changing-the-resolution)
- [When the window is not active](#when-the-window-is-not-active)
- [Crash dumps](#crash-dumps)
- [Crashes explained](#crashes-explained)
- [Ending the game and going back to the title](#ending-the-game-and-going-back-to-the-title)
- [Libraries used](#libraries-used)
- [Vulkan through DXVK](#vulkan-through-dxvk)
- [Defects and their fix](#defects-and-their-fix)
- [Open questions](#open-questions)
- [See also](#see-also)

Unless a line says otherwise, everything here was **read in code**.

## Threads

Game logic and drawing run in the main thread. The other threads help a little: in my measurements the job threads were busy 1 to 5 % of the time (**Confirmed in game**). So the speed of the game depends on the speed of one processor core.

| Thread | Created by | Processor chosen | Level |
|---|---|---|---|
| Character jobs (`CCharUpdatePosProc`) | `0x41D720` | mask 2 (`0x41D7A8`) | Code |
| Map and effect jobs (`CMapUpdateProc`, `CEffectUpdateProc`) | `0x54A450` | mask 2 (`0x54A578`) | Code |
| Culling jobs (`CSceneCullProc`) | `0x5FFE30` | mask 2 (`0x5FFFF7`) | Code |
| Sound jobs | `0x5F7360` | mask 4 (`0x5F7479`) | Code |
| Trees | `0x7BBBB0` | set at `0x7BBC8E` | Code |
| Loading | class `prThread` | none | Code |
| Decoding of a sound stream | `0x665CCB`, runs `0x665E30` | none | Code |
| Steam | `CSteamThread` (table `0x870B40`) | none; wakes every 10 ms | Code |
| Films | DirectShow | none | Code |

The fixed processor masks look like a remainder of the console version. I found no measurable gain in removing them.

**`prThread`** (table `0x8700B8`):

| Address or offset | Role | Level |
|---|---|---|
| `0x653140` | body of the thread | Code |
| `0x653180` | start (`CreateThread` at `0x6531CA`) | Code |
| `0x653260` | stop: asks, waits ten times 4 ms, then kills the thread (`TerminateThread`, `0x6532BA`) | Code |
| `+0x04` | byte, running | Code |
| `+0x05` | byte, finished | Code |
| `+0x06` | byte, stop requested | Code |
| `+0x08` | thread handle | Code |

A thread killed in this way can leave a critical section locked. I never saw a freeze that I could link to it (**Assumption**).

**Job threads** (table `0x871148`): built by `0x66C580`, started by `0x66C820`, body `0x66CA10`, processor mask set by `0x66C890`.

There are only four `CreateThread` calls in the program: `0x6531CA`, `0x66C843`, `0x7DD908` and `0x7DDC21`. Critical sections are used directly (141 calls to `EnterCriticalSection`).

An exception in one of these threads is not caught by the message box of the main thread. This is why a sound failure inside the stream thread ended the game without a word. See [Sound](audio.md#device-and-threads).

## Loading

- Files are read with plain blocking reads (`0x60EA10`).
- While an area loads, another thread builds the scene and creates Direct3D resources: about 360 textures and 85 buffers for one area. **Confirmed in game.** The device must therefore keep its multithreaded flag (`0x40DDA0`). Without it the game crashes before the title screen.
- Once the shaders are known, loading an area takes about 1.2 s. The long pauses of the original come from [shader compilation](../4-picture/shaders.md#the-compilation-stutter).

## Waits without a limit

The sound manager waits for its worker in 14 loops, between `0x5F7CC0` and `0x5FA012`: call `0x5F76E0`, sleep, test again. Only the last loop has a way out (`0x5F6FF0`, then `0x5FA026`).

- The wait flag is byte `+0x14` of the sound: set at `0x5F78E5` and `0x5F7915`, cleared by the worker at `0x5F7081` and `0x5F70D8`.
- `0x5F76E0` returns at once while the worker is marked busy (`+0x6C`).

If the worker never clears its flag, the main thread waits for ever and the picture freezes. This could explain the rare freezes that players report in scenes with many voices. I could not reproduce one (**Assumption**).

## Memory

The program is 32-bit and does not declare that it can use more than 2 GB (Large Address Aware flag missing, characteristics `0x103`). It has no ASLR.

Measured with the original game (**Confirmed in game**): 1.06 to 1.13 GB used, with a largest free block of 386 to 434 MB. The Steam overlay adds about 150 MB. This leaves room for the original content, but larger textures fill the 2 GB. With the flag set, a 64-bit Windows gives the program 4 GB and nothing else has to change. WotS3 Fixed sets it.

| Address | Role | Level |
|---|---|---|
| `0x66B860` | allocate | Code |
| `0x66B780` | free | Code |
| `0x651460` | resize | Code |
| `0x814598` | C++ `new` | Code |
| `0x814592` | fill memory | Code |

Textures are created in the managed pool (`0x80420E`, `0x804491`): Direct3D keeps a copy in system memory and restores it after a reset. The game frees its own copy after the creation (`0x805384`).

Leaks:

- Each change of resolution leaves one display material behind (`0x60AB72`).
- Each scan for new gamepads leaves one object of `0x83C` bytes per connected pad (see [Input](input.md#gamepads)).
- With my modified version, 20 returns to the title followed by "Continue" stayed between 1246 and 1276 MB, and ten device resets added nothing. A new game added 5 to 10 MB each time. I did not compare with the original. **Confirmed in game.**

## Direct3D 9 start-up

| Address | Role | Level |
|---|---|---|
| `0x7E5EF6` | loads `D3D9.DLL` without a path, so a `d3d9.dll` placed beside the program is used first. ReShade and DXVK rely on this | Code |
| `0x7E5F1C` | `Direct3DCreate9` | Code |
| `0x40DDA0` | device flags, with multithreading | Code |
| `0x7EFB00` | creates the renderer | Code |
| `0x7EE1D0` | recreates it with other settings | Code |
| `[0x9A10F0]` | the renderer (`NiDX9Renderer`) | Code |

Useful fields of the renderer:

| Offset | Content | Level |
|---|---|---|
| `+0xA4` | `IDirect3DDevice9` | Code |
| `+0x4F4` | number of resets | Code |
| `+0x4F8` | byte, 1 while the device is lost | Code |
| `+0x680` | default render target | Code |

Settings of the window and of the device are in the section `[Graphics]` of `WayOfTheSamurai3.ini`: see [Settings and achievements](settings-and-achievements.md). For V-Sync, see [Game loop and timing](engine-loop-and-timing.md#presentation-and-v-sync).

## Losing the device

In exclusive full screen, Windows takes the device away when another window comes to the front, when the screen turns off, or when a monitor changes. The game must then reset it.

| Address | Role | Level |
|---|---|---|
| `0x7EFC20` | start of a picture, first test | Code |
| `0x7EE9F0` | asks the device for its state. Lost: sets `+0x4F8` and skips the drawing. Ready to be reset: calls `0x7EDA10` | Code |
| `0x7EDA10` | frees the resources, resets (`0x7EDE2A`), builds them again | Code |
| `0x805F50`, `0x8031C0` | throw away vertex and index buffers | Code |

**Defect of the original game.** The result of a failed reset is ignored.

1. The surfaces were freed before the reset, but the game draws with them: access violation at `0x7F6054`.
2. When a render target cannot be opened, `0x7E89C0` opens the default target instead (`0x7E8AD8`, `0x7E8B13`, `0x7E8B61`). If the default target is the one that fails, the function calls itself until the stack is full (`0x7F2F10`, `0x7E89DC`).

I reproduced both with the original program by making the reset fail (**Confirmed in game**). Principle of the fix:

- repeat the reset every 50 ms, for up to 10 s, and give up at once only if the call itself is wrong (`D3DERR_INVALIDCALL`);
- never replace the default target by itself.

A remaining weak point: cube maps used for shadows are emptied by a reset, and a failure while they are built again is not tested (`0x7EE07F`).

A return from Alt+Tab in exclusive full screen took about 7 s on my machine. Most of it is the change of display mode and the upload of the textures: the reset alone takes 0.06 to 0.13 s. A borderless window avoids all of it. **Confirmed in game.**

**Films.** The film thread copies each picture into one of two dynamic textures. The function that opens such a texture (`0x7ECE70`) returns 0 when Direct3D refuses, for example while the device is lost, and the game does not test it: it then writes to address 0.

| Address | Role | Level |
|---|---|---|
| `0x651D40` | new picture of the film: opens the texture (`0x651E37`), copies (`0x651E60`) | Code |
| `0x6522B0` | creates the textures and clears them (`0x652583`) | Code |

I saw this crash once, in the opening film, and then caused it on purpose by forcing refusals (**Confirmed in game**). Principle of the fix: when there is no texture or no address, drop that picture. The one before stays on screen and the film goes on. It is fixed in WotS3 Fixed 1.01.

## Changing the resolution

`0x60DDC0` applies a new mode through `0x60AAF0`, and goes back to the old one if it fails. Each change builds a new display material (`ColorDepthMaterial`, `0x3C4` bytes, `0x60AB72`), stores it in the renderer at `+0x18`, and forgets the old one. See [HUD, resolution and field of view](../4-picture/hud-and-resolution.md#resolution-and-render-scale).

## When the window is not active

The loop keeps running and drawing, but the update returns at once (see [Game loop and timing](engine-loop-and-timing.md#what-one-update-does)). The sound is only muted: its volume goes to 0 (`0x667700`) while the voices continue.

**Defect of the original game.** If you leave during a story scene, the voices advance and the picture does not. When you come back, voice and picture no longer match. Principle of the fix: stop the XAudio2 engine (`[0x976108]`) while the window is inactive and start it again once the device is ready. **Confirmed in game**, fixed in WotS3 Fixed.

To let the game run in the background, the test to change is the one at `0x40CCD9`. Keep the test for a minimised window. This only makes sense in a window or without a border. WotS3 Fixed has it as an option.

## Crash dumps

The game writes a dump by itself. `WinMain` (`0x66AC30`) installs an exception filter at `0x66AC60`. The filter (`0x652680`) loads `dbghelp.dll`, writes a small dump beside the program, then shows a message.

- Name: the name of the program, then `_YYYYMMDD_HHMMSS.dmp`. **The time is UTC**, not local time.
- Type: the smallest one (`MiniDumpNormal`). It holds the registers and stacks of the threads and the list of modules, but no game memory.

To read one: open it in WinDbg or x32dbg, look at the exception address, then search the stack for return addresses between `0x401000` and `0x85A000`. The table below names the known ones. A dump can contain folder names of your computer, so do not post it in public.

A stack overflow and an exception thrown on purpose may leave no dump. The message "XA2FAIL" comes from the second kind: it is a sound failure.

## Crashes explained

| Address | What happens | Cause | Fixed in WotS3 Fixed | Level |
|---|---|---|---|---|
| `0x470BB0` (function `0x470AE0`) | crash when the name entry opens: name of the hero, or of a forged sword | the constructor of the window (`0x476160`) clears one field of its 95 tables of `0x18` bytes, not the whole tables (`0x4761D3`). The rest holds what was in memory before, so the crash depends on luck | yes | Game |
| `0x5AD796`, `0x5AD7A1` (function `0x5AD770`) | crash when leaving for the battlefield | names are copied by blocks of 64 bytes, even when the text is shorter and ends beside an unreadable page | yes | Code |
| `0x5F63CF` | rare crash on the title screen | a new sound is put in the shared list (`0x5F677E`, `0x5F6781`) before it is cleared (`0x5F6794`). The main thread reads the list (`0x5F63A0`) without a lock. The cause was deduced from the code | yes | Code |
| `0x5F63CF`, by another path | same crash, mostly around the title screen | the table of the sounds being played starts empty and doubles when it is full. At the 33rd sound the loading thread frees the old table before it writes the address of the new one (`0x5F6760`), and the main thread may read the freed one | yes, since 1.03 | Game: provoked on purpose |
| `0x64F992` | crash in a scene, among them the long final scene of one ending | the reader of sound tracks loses its place after a [stored block](../2-files/archives-and-formats.md#the-reader-of-sound-tracks-and-stored-blocks) | yes, since 1.03 | Game |
| `0x7F6054` | crash after Alt+Tab or a sleeping screen | [lost device](#losing-the-device) | yes | Game |
| `0x7F2F10`, `0x7E89DC` | stack overflow, same moment | [lost device](#losing-the-device) | yes | Game |
| memcpy in `msvcr90.dll`, called from `0x651D40` | rare crash during a film | [lost device](#losing-the-device), film texture | yes, since 1.01 | Game |
| message "XA2FAIL" | the game closes when a sound device is removed | [Sound](audio.md#device-and-threads) | yes | Game |

Two of the changes against the name entry crash come from [wardite](https://github.com/nathan-baggs/wardite), by Nathan Baggs.

## Ending the game and going back to the title

- `0x6515D0` is the function for fatal errors: it throws a C++ exception that `WinMain` catches (`0x66AE7B`). "Quit the game" in the menu uses the same path with an empty message (`0x4E9C8D`). `WinMain` then saves the settings (`0x652640`) and ends the program.
- The return to the title of the console version is still present: flag 8, tested at `0x5BD6EF` and handled at `0x40C7F3`. If "Quit" sets that flag instead of throwing the exception, the game goes back to the title. **Confirmed in game.**
- When you do this, start the game clock again (byte `+0x0C` of the object at `[0x969A00]`). Otherwise the next game has no physics and no blow touches.
- Only one copy can run. A mutex (`0x652B1D`) and a search for the window (`0x4013AB`) make a second copy end without a message. To restart the game from inside, start the new process and make it wait until the old one has ended.

WotS3 Fixed lets the player choose between the title screen and the desktop.

## Libraries used

| Library | Used for | Level |
|---|---|---|
| `d3d9.dll`, `d3dx9_43.dll` | picture, shader compiler | Code |
| `XAudio2`, `X3DAudio` | sound, see [Sound](audio.md) | Code |
| `dinput8.dll` | keyboard, mouse, old gamepads | Code |
| `xinput9_1_0.dll` | gamepads. Only `XInputGetState` is imported | Code |
| DirectShow | films (`0x651690`) | Code |
| `PhysXLoader.dll` | PhysX. The program asks for version 2.8.0 (`0x74DC65`), and needs the PhysX runtime on any graphics card | Code |
| `steam_api.dll` | Steam | Code |

## Vulkan through DXVK

DXVK replaces `d3d9.dll` by a version that uses Vulkan. The 32-bit file goes beside `WayOfTheSamurai3.exe`, and the program needs no change. Proton uses it already.

What I measured, on one machine, in one fixed view, with DXVK 3.2.1 (**Confirmed in game**):

| Case | Time per frame |
|---|---|
| Original game, 1080p | 23 % less (2.1 ms to 1.65 ms) |
| Heavily modified game, 1080p | 27 to 32 % less |
| Heavily modified game, 4K | 3 to 16 % less |

The gain comes from the processor: 35 to 40 % of the main thread is spent inside Direct3D and the driver. The picture was identical in the view I compared. Alt+Tab took 0.3 s.

Not tested: fights, rain, long games, variable refresh rate, the Steam overlay, capture tools, other graphics cards. I see it as an option for players who need speed, not as something to rely on.

The Steam overlay costs 250 to 580 extra draw calls per frame while it is visible. **Confirmed in game.**

## Defects and their fix

| Symptom | Address | Principle of the fix | In WotS3 Fixed | Level |
|---|---|---|---|---|
| Crash after losing the display | `0x7EDA10`, `0x7E89C0` | repeat the reset, no call to itself | fixed | Game |
| Rare crash during a film | `0x651E37`, `0x651E60`, `0x652583` | drop the picture when the texture cannot be opened | fixed in 1.01 | Game |
| Voice ahead of the picture after Alt+Tab in a scene | `0x667700` | stop the sound engine while away | fixed | Game |
| Memory limited to 2 GB | file header | Large Address Aware flag | fixed | Game |
| Crash of the name entry | `0x4761D3` | clear all the tables | fixed | Game |
| Crash when leaving for the battlefield | `0x5AD770` | copy up to the end of the text | fixed | Code |
| Rare crash on the title screen | `0x5F677E` | clear the sound first, insert it last | fixed | Code |
| Same crash, by another path | `0x5F6760` | make room for 1,024 sounds at once, so that the table never moves | fixed in 1.03 | Game |
| Crash or noise in some scenes | `0x64F002`, `0x64F018` | finish a stored block only when nothing is left of it | fixed in 1.03 | Game |
| Possible freeze in sound waits | `0x5F7CC0` to `0x5FA012` | give each wait a limit | not fixed | Assumption |
| Display material lost at each change of resolution | `0x60AB72` | keep the one already in place | fixed | Code |
| One processor core always at 100 % | `0x40D5B0` | sleep while more than 3 ms remain | fixed | Game |

## Open questions

- What the game does when PhysX cannot be created (`0x5C4C4A` tests it) was not followed to the end.
- Whether the exception filter is called for a stack overflow was not checked.
- The number of worker threads does not change with the processor. I do not know if a slow machine with two cores suffers from it.
- The real cause of the rare crash on the title screen is a deduction from the code. The crash is too rare to prove that it is gone.

## See also

- [Game loop and timing](engine-loop-and-timing.md)
- [Input](input.md)
- [Sound](audio.md)
- [Rendering](../4-picture/rendering.md)
- [Shaders](../4-picture/shaders.md)
- [Known defects of the PC version](../1-start-here/known-defects.md)

---

Previous: [Game loop and timing](engine-loop-and-timing.md) · [Index](../README.md) · Next: [Input](input.md)
