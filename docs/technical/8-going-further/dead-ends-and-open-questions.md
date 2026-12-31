# Dead ends and open questions

[Index](../README.md) › [Going further](README.md)

What I tried without success, so that nobody has to try it again, and what I still do not know. The open questions of one topic are at the end of its own page; this page keeps the ones that touch several systems.

## Contents

- [Dead ends: sound](#dead-ends-sound)
- [Dead ends: frame rate](#dead-ends-frame-rate)
- [Dead ends: picture and distances](#dead-ends-picture-and-distances)
- [Dead ends: speed](#dead-ends-speed)
- [Dead ends: files](#dead-ends-files)
- [Not a defect](#not-a-defect)
- [Open questions](#open-questions)
- [See also](#see-also)

## Dead ends: sound

| Idea | Result | Level |
|---|---|---|
| Change the category, the loop count or other bytes of the music records in `soundDb.l` to make music loop | no effect on PC; the loop needs a comment in the Ogg file | Game |
| Set the type of a music record to 1 or 2 | the music becomes silent | Game |
| Swap or mix the two channels of the X3DAudio matrix to repair 3D sound | no effect on the main fault, which was a flag never cleared | Game |
| Lower the whole volume by 6 dB against the heavy saturation caused by a repaired fade | seemed to work, then came back: it was a target volume of 5000, not a level problem | Game |
| Look for the sound faults of the PC version in the PS3 file system library (CRIWARE) | that library only reads files; sound is Miles | Code |

## Dead ends: frame rate

| Idea | Result | Level |
|---|---|---|
| `LockWindowFrameRate=60` alone | the whole game runs too fast: many counters count frames | Game |
| Repair only the scenes and leave the rest | speeds of quick-time events, menus, speech bubbles and guard timing remain wrong | Game |
| Slow down **every** script counter | black screen while loading: some scripts poll several times in one frame, and the loop never ends | Game |
| Play scenes at 30 and the game at 60 | correct, but the change is unpleasant to see | Game |
| Let the counters of the menus move 30 times per second and stop there | the durations are right, but the same picture is shown four times at 120. See [Smooth at every frame](../3-program/engine-loop-and-timing.md#smooth-at-every-frame) | Game |

See [Game loop and timing](../3-program/engine-loop-and-timing.md) for what works.

## Dead ends: picture and distances

| Idea | Result | Level |
|---|---|---|
| Force Gamebryo to always choose the nearest level of detail (`0x6AD98C`) | no effect on map objects: while loading, `0x408F90` replaces their `NiLODNode` by a fading node that only knows one distance | Game |
| Raise the SpeedTree distances in the constructor (`0x78F8BE`) | no effect: they are written again every frame (`0x54EABB`, `0x54EAEF`) | Game |
| Look for the distance of movable objects in the character list | they are not in it; they have their own limit in the physics code (`0x5DD0E3`) | Game |
| Create the shadow map again while playing, to change its size at once | crash at `0x6D231F`: the old map is freed by `0x5FF1E0` while the renderer still uses it | Game |
| Ambient occlusion computed from the depth image of the game | that image is meant for depth of field and is too coarse: thin circles appear on the ground | Game |
| Use the debug cameras still present in the program (`CCameraDebug`, `CCameraDebugKeyboard`) | nothing ever creates them | Code |
| Read the keyboard with the Windows function `GetAsyncKeyState` in an added free camera | my two attempts had no effect; the game itself reads the keyboard through DirectInput | Game |
| Widen the field of view of the normal game | the PC already uses the same angle as the PS3. Nothing to repair | Code |
| Raise only some of the limits of the trees (`0x54EAEF`) | far trees stay frozen or flat: the limits and the test of the cells must change together | Game |
| Change a `.spt` file alone | no effect on the bark: `kiL.nif` must change with it | Game |
| Replace the flat far trees by crossed panels | a vertical line is visible in each tree | Game |
| Flatten the sun or the moon near the horizon with a scale | a `.nif` node has a single scale for the three axes | Code |
| Darken the night sky alone | a hard line appears at the horizon: ground and fog must follow | Game |
| Antialiasing by the card (MSAA) | the scene is drawn into two targets at once, which Direct3D 9 does not support with this setting. The driver reports no error and writes nothing | Game |
| Temporal antialiasing | it needs the motion of each pixel, which the engine does not keep | Code |
| Softer shadows over a wide area (Poisson or variance maps) | no better result on this content; one map for 45 m stays soft | Game |
| Hide the light that passes through walls with ambient occlusion | the two problems are not related, the light still passes | Game |
| A wide and soft depth of field, as in recent games | too strong for the style of this game | Game |

## Dead ends: speed

Measured on one machine (a recent mid-range card), with a fixed camera. A gain below 5% is within the noise.

| Idea | Result | Level |
|---|---|---|
| Remove Direct3D states sent twice | the engine already filters them | Game |
| Skip the old `SetTransform` and `SetMaterial` calls, which are useless with shaders | same picture, same time | Game |
| Remove the multithreaded flag of the Direct3D device (`0x40DDA0`) | crash before the title screen: another thread creates textures while loading | Game |
| Sort all opaque objects from near to far | the graphics card gains, the processor loses more. Drawing only the big, close shapes first does help indoors at 4K | Game |
| Buffer locks | 9 to 66 per frame, all without waiting | Game |
| Speed up culling | it takes about 3% of the main thread | Game |
| Free the worker threads that are each bound to one processor (`0x66C890`) | no difference at 60 images per second, and at most 6% without a limit, which is close to the noise. They only work 1 to 5% of the time. Not tried on a processor with few cores | Game |

What limits the game is the number of objects drawn, one call each. A translation layer such as DXVK lowers that cost: about 20% less time per frame at 1080p on the original game, with the same picture in the view I compared. I only did a short test of it.

## Dead ends: files

| Idea | Result | Level |
|---|---|---|
| Put a file back in a `.bra` with QuickBMS | crash at `0x64F992`: sizes and CRC in the file header stay the old ones | Game |
| Use a PS3 texture as it is | the pixel object must be converted; if a persistence field is left as on PS3, the game crashes at `0x805096` | Game |
| Edit shader sources on disk | rewritten from `GL.bra` at each launch | Game |
| Look for tree distances in the data | there are none, they are in the program | Code |

## Not a defect

These points are often reported as bugs of the PC version. They come from the original design, and the PS3 version does the same.

| Point | Explanation |
|---|---|
| The game slows down below 30 images per second | time advances by a fixed step; see [Game loop and timing](../3-program/engine-loop-and-timing.md) |
| Many thieves appear | their number grows with the money of the hero; see [NPCs and companions](../6-gameplay/npcs-and-companions.md) |
| Night comes in one step | the four periods of the day are separate sets of values; see [Day, night and sky](../5-world/day-night-and-sky.md) |

## Open questions

| Question | What I know | Level |
|---|---|---|
| Why can the game freeze during the event "The Day of the Execution" when scenes are skipped? | The sound code has 14 loops that wait for another thread without a time limit (between `0x5F7CC0` and `0x5FA012`). Only the last one has a way out, written by the developers. A sound request that never ends would freeze the game for ever. I have not reproduced the freeze | Assumption |
| Is the rare crash at `0x5F63CF` really explained? | `0x5F6760` adds a new sound to a list before clearing its memory, while the main thread reads the same list without a lock. The fault is certain in the code; the link with the only crash I saw is a deduction. A second path to the same crash was found later and provoked on purpose: see [Crashes and freezes](../1-start-here/known-defects.md#crashes-and-freezes). Both are repaired since 1.03 | Assumption for the first path, Game for the second |
| Does the game leak memory? | About 5 to 10 MB more after each "return to title, then new game", measured over 20 cycles on a modified program. The original was not measured | Assumption |
| What happens when PhysX cannot start? | The start function reports a failure and its caller tests it (`0x5C4C4A`). I did not follow the rest | Code |
| What do the two header fields I call "ignored" in a `.bra` mean? | The PC program does not read them | Code |
| Where are the unread fields of the PS3 tables used? | Some may only serve tools of the developers | Assumption |

If you can answer one of these, please open an issue.

## See also

- [Known defects of the PC version](../1-start-here/known-defects.md)
- [Tools and method](../1-start-here/tools-and-method.md)

---

Previous: [What Way of the Samurai 3 Plus adds](plus-content.md) · [Index](../README.md)
