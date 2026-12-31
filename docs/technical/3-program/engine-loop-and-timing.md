# Game loop and timing

[Index](../README.md) › [Program](README.md)

The game was written for a console that shows 30 frames per second. One pass of the loop is one step of the game: it reads the controls, runs the scripts, moves everything, draws and shows the picture. About half of the code measures time in seconds and works at any frame rate. The other half counts frames. This page describes the loop, the clocks, and what I know of everything that counts frames, so that the game can be run faster or slower without breaking it.

## Contents

- [The main loop](#the-main-loop)
- [What one update does](#what-one-update-does)
- [Clocks and time values](#clocks-and-time-values)
- [The frame limiter](#the-frame-limiter)
- [Below 30 frames per second](#below-30-frames-per-second)
- [Presentation and V-Sync](#presentation-and-v-sync)
- [Why LockWindowFrameRate=60 is not enough](#why-lockwindowframerate60-is-not-enough)
- [How to make the game independent of the frame rate](#how-to-make-the-game-independent-of-the-frame-rate)
- [PhysX](#physx)
- [Animations](#animations)
- [Smooth at every frame](#smooth-at-every-frame)
- Catalogue of the places that depend on the rate
  - [Scripts and NPCs](#catalogue-scripts-and-npcs)
  - [Fighting](#catalogue-fighting)
  - [Cameras](#catalogue-cameras)
  - [Characters, cloth and hair](#catalogue-characters-cloth-and-hair)
  - [Objects and physics](#catalogue-objects-and-physics)
  - [World and effects](#catalogue-world-and-effects)
  - [Scenes, menus and HUD](#catalogue-scenes-menus-and-hud)
  - [Mini-games](#catalogue-mini-games)
- [What is already correct](#what-is-already-correct)
- [Traps](#traps)
- [Other approaches](#other-approaches)
- [Open questions](#open-questions)
- [See also](#see-also)

Unless a line says otherwise, everything here was **read in code**.

## The main loop

| Address | Role | Level |
|---|---|---|
| `0x40D200` | start-up before the loop; starts the clock at `0x40D3A8` | Code |
| `0x40D5B0` | main loop. It handles Windows messages with `PeekMessageW`, and calls the frame when there is none | Code |
| `0x40C990` | one frame | Code |
| `0x403190` | frame limiter and game clock. Only caller: `0x40C996`. Returns 0 when it is too early | Code |
| `0x40CCC0` | update, called through slot `+0x20` of the application | Code |
| `0x40CDE0` | drawing, slot `+0x24` | Code |
| `0x5F63A0` | sounds that follow an object (call at `0x40C9B4`) | Code |
| `0x653CD0` | sound engine, then reading of all controllers (call at `0x40C9BF`) | Code |

The picture is shown last, through slot `+0x28`, and only if the update returned 1.

The loop never sleeps. While it waits for the next frame it calls the limiter again and again, so one processor core works at 100 % at any frame rate. In my measurements the main thread was busy 97 to 98 % of the time at 60 frames per second. Sleeping 1 ms while more than 2 to 3 ms remain brings it down to 41 to 49 %, with the same regularity. The game already asks Windows for a 1 ms timer (`timeBeginPeriod`, `0x7D3663`). **Confirmed in game.** WotS3 Fixed does this when more than 3 ms remain.

Drawing and game logic share this one thread. See [Threads, memory and device](threads-memory-device.md).

## What one update does

`0x40CCC0`, in order:

1. If the window is not active (`GetActiveWindow`, `0x40CCD9`), or is minimised, or if the Steam overlay is open (`[0x97810C]`), it returns at once. The picture is still drawn and shown, but the game stands still.
2. Reads the controls (`0x76EBD0`). See [Input](input.md).
3. Updates the vibration timers (`0x6480D0`), the current game part, the trees and the sounds.
4. Sets a flag for one frame each real second: byte `+0x59754` of the game state `[0x969A78]`. The play time (`0x40C6F8`) and a few other counters use it, so they follow real time.

The "action" part of the game (`CGamePartAction`, table at `0x8695C8`) is updated by `0x5C0730` and drawn by `0x5C0320`. The update chooses one of 13 modes from the table at `0x5C07FC`: free play, pause, loading, battle and so on.

Inside a mode, a typical world update such as `0x5C1130` runs in this order:

| Step | Address | Content | Level |
|---|---|---|---|
| 1 | `0x552DF0` | scripts | Code |
| 2 | `0x41E6B0` | characters: `0x41DED0` calls `0x43C740` for each one, then `0x41DF50` calls `0x43E300` and `0x43D330` | Code |
| 3 | `0x5D48F0`, flag 1 | waits for the result of the physics step started in the previous frame | Code |
| 4 | `0x5D48F0`, flag 2 | character controllers read their result (`0x5CF6F0`) | Code |
| 5 | `0x41F580` | characters: final position (`0x43A8D0`), bones and scene nodes. Skipped in some scenes, where `0x41F780` or `0x41D420` is called instead | Code |
| 6 | `0x5D48F0`, flag 4 | movable objects | Code |
| 7 | `0x5D48F0`, flag 8 | character controllers move (`0x5CDD40`), then the next physics step starts | Code |
| 8 | `0x40F3F0` | cameras | Code |
| 9 | `0x5A9DF0` | time and events of the day | Code |
| 10 | `0x454530` | windows of the interface, each through its slot `+0xC` (`0x454600`) | Code |

NPC behaviour has its own loop: `0x615880`, `0x61E0B0`, `0x625430`, `0x6251F0`. The character manager is `[0x969A7C]` and the camera manager `[0x969A5C]`.

Two consequences matter to anyone who changes the timing. Scripts run before the world, so a script always sees the world of the previous frame. Physics results also arrive one frame late.

## Clocks and time values

| Address | Type | Content | Level |
|---|---|---|---|
| `0x92A2D0` | int | content rate, 30. 825 places in the program use this address | Code |
| `0x969A0C` | float | time step, 1 / rate. 68 uses | Code |
| `0x969BCC` | float | copy of the time step for the interface, made **once** at start-up (`0x851D80`). 68 uses | Code |
| `0x969A04` | float | rate / 2. Used as a duration by loading loops (`0x5BE53B`, `0x5BE57C`, `0x5BEF72`, `0x5BEFB2`) and once as a screen offset (`0x61F4D9`): do not reuse it | Code |
| `0x969A08` | float | rate / 4, never read | Code |
| `0x969A00` | pointer | clock object, see below | Code |
| `0x96C690`, `0x96C698` | int | rate / 2, for enemy behaviour. Set at start-up | Code |
| `0x96C68C` | int | 10 × rate, same | Code |
| `0x85B660` | constant | 1/30 written in the code, 11 uses | Code |

`0x403120` sets the rate and the step. It is called once, at `0x66AE22`, with `LockWindowFrameRate` from `WayOfTheSamurai3.ini` (section `[Graphics]`, 30 when absent, read by `0x648550`).

Clock object at `[0x969A00]`:

| Offset | Type | Content | Level |
|---|---|---|---|
| `+0x00` | float | date of the next frame | Code |
| `+0x04` | float | last time the grid was restarted | Code |
| `+0x08` | float | game clock: grows by one time step per frame. Gamebryo animations, effects and cameras read it | Code |
| `+0x0C` | byte | clock running | Code |
| `+0x10` | float | accumulated delay | Code |
| `+0x14` | byte | delay flag | Code |

Opening the Start menu stops the clock (`0x5BDD22`) and closing it starts it again (`0x5BCE20`). While it is stopped, PhysX computes nothing.

Real time comes from `0x66B990`: the performance counter, minus its value at start-up, divided by its frequency, **stored as a 32-bit float**. That is the source of the next problem.

## The frame limiter

`0x403190` keeps a grid: the next date is the previous date plus one time step. If the current time is earlier, the frame is refused. Once per second (0.999, double at `0x85B678`) the grid restarts at the current time.

Two weaknesses:

- **After a long frame, several frames follow without any wait**, until the grid is caught up or restarted.
- **The time loses precision.** A 32-bit float has 24 significant bits. After an hour it can only count steps of about 0.24 ms, so the real rate drifts. The table is computed, not measured (**Assumption**):

| Target | After | Real rate |
|---|---|---|
| 120 | 17 min | 120.5 |
| 120 | 2 h 17 min | 113.8 |
| 120 | 4 h 33 min | 128 |
| 60 | 4 h 33 min | 56.9 |
| 60 | 9 h | 64 |
| 30 | 10 h | 28.4 |

At 30 frames per second nobody notices. At a high rate the principle of the fix is to keep the dates as 64-bit integers, in ticks of the performance counter, and to divide only the difference.

The game clock (`+0x08`) is a float as well and only returns to 0 when the program starts. It loses precision in the same way when the game runs for many hours.

## Below 30 frames per second

The time step is fixed. When the machine cannot reach the target, each frame still counts for 1/30 of a second, so the game slows down. **Confirmed in game**:

| Frames per second | Speed of the game |
|---|---|
| 28 | 93 % |
| 25 | 83 % |
| 20 | 67 % |
| 15 | 50 % |

Voices and music keep their real speed, so they run ahead of the picture during a slow scene.

This is the original design, not a defect of the PC version. The PS3 program does the same (PS3, BLUS30398: loop `0x473F0`, limiter `0x25D10`, constant step set at `0x25CE4`). The PS3 has one exception. A command of the scene timetable switches a scene to real time, and 13 scripts use it 27 times. On PC the same command (`0x570D10`, then `0x572130`) always writes 0, so the code that catches up the delay (`0x571E60`) never runs. The flag, `+0x1AA` of the scene object, is written in four places and always with 0: `0x571D92`, `0x572132`, `0x572950`, `0x5734C5`.

WotS3 Fixed keeps this behaviour below 30.

## Presentation and V-Sync

- V-Sync is always on. The device is created and reset with a presentation interval of one (`0x40DF26` and `0x40DF90`, converted by `0x7E5840`), and no ini key changes it.
- The refresh rate is left to the driver (0). There is one `Present` in the program (`0x7F2F90`).
- The interval belongs to the device. Changing it while playing has no effect until the next reset. In my tests a change of resolution applied it, and Alt-Tab in a window did not. **Confirmed in game.**
- If `LockWindowFrameRate` is higher than the refresh rate of the screen, V-Sync wins and the game slows down, since each picture still counts for a fixed step.

For window modes and the loss of the device, see [Threads, memory and device](threads-memory-device.md).

## Why LockWindowFrameRate=60 is not enough

The key changes both values at once: the step becomes 1/60 and the rate 60.

- Code that adds the step stays right: animations, day clock, many fades.
- Durations written as `seconds × rate` stay right.
- **Counters with a literal number of frames run twice as fast**: guard timing, menus, cameras, waits of the NPCs.
- **Per-frame steps and per-frame damping run twice as fast**: thrown objects, steering of characters, hair.
- **PhysX gravity is halved at 60, and is zero above 60** (see [PhysX](#physx)).
- Content that was made at 30 (key tables of the motions, scene scripts) no longer matches the counters that read it.

Result: story scenes, physics and fights go wrong. **Confirmed in game** for scenes and fights.

## How to make the game independent of the frame rate

This is the design that worked for me, from 30 to 240 frames per second. **Confirmed in game.**

1. **Keep the content rate at 30.** `[0x92A2D0]` must never change: PhysX, motion tables and AI use it as a unit.
2. **Measure the real step.** `dt` = time since the previous frame, limited to at most 1/30 s. The upper limit keeps the original slowdown below 30.
3. **Compute `K = 30 × dt`.** It is 1 at 30 frames per second, 0.5 at 60, 0.25 at 120.
4. **Keep a 30 Hz tick.** Add `K` to a counter; when it reaches 1, subtract 1 and mark the frame as a tick frame. At most one tick per frame.

Then each place needs one of five treatments. The catalogues below use these letters:

| Letter | Original code | Treatment |
|---|---|---|
| **K** | `x = x + step` each frame | `x = x + step × K` |
| **P** | `x = x × c` or `x = a·x + (1-a)·target` each frame | power: `c^K` instead of `c`, `a^K` instead of `a` |
| **T** | integer counter, or a random draw each frame | run it only on tick frames |
| **S** | `n = seconds × rate`, then `n - 1` each frame | count in 1/30 s units: subtract `K` instead of 1 |
| **B** | a whole subsystem that thinks in frames | run it only on tick frames, with `dt` set to 1/30 during the call |

The script virtual machine needs **B**. It is by far the safest choice: scripts contain thousands of waits, comparisons and exact times written for 30 steps per second.

Two rules go with it:

- **Keep button presses until the next tick.** A press lasts one frame. If that frame is not a tick, the script never sees it.
- **Never multiply twice.** A movement measured between two frames is already proportional to `dt`. If a limit is compared with it, scale the limit, not the movement.

Things that move at 30 Hz look jerky next to a smooth world. A script that moves a camera or an object once per tick needs interpolation between its last two positions, and a test that detects a cut, or the camera glides from one shot to the next.

## PhysX

- The engine runs PhysX 2.8 with a step of `1 / (2 × rate)`, so 1/60 s (`0x5D4737`).
- World gravity is computed from the rate too: `-(60 / rate) × 9.8 × scale`, with an **integer** division (`0x5C4BEE`, given to the scene at `0x5C4DF6`). At 30 the factor is 2. At 60 it is 1, so objects weigh half as much. Above 60 it is 0: no gravity at all.
- `0x74E660` starts the work, called at `0x5C4A12`. The number of steps is the elapsed game time × 60, rounded up, 8 at most (`0x74E6E4` to `0x74E70C`).
- `0x5C5F40` waits for the result at the next frame.
- If the content rate stays 30, the step and the gravity keep their values at any frame rate. Physics is then right without change, with one exception.

**The exception: forces.** `addForce` in its default mode applies the force during the whole next simulation call. At 30 frames per second a force covers two steps. From 60 up it covers one step, but it is given again at each frame. Objects then receive a different total push. The five places are `0x5CF4E9`, `0x5C70E2`, `0x5D5283`, `0x5DD87A` and `0x5D9AC4` (wind). Principle: use the impulse mode, with the force divided by 30 and multiplied by `K`.

Characters are not dynamic bodies. Each one is a kinematic capsule controller plus a dynamic capsule without gravity that pushes objects. Pushing strength between characters was the same at 30 and 120. **Confirmed in game.**

**Falling bodies.** A character who falls is handed to PhysX: up to 64 of them, 11 parts each, read by the loop at `0x5DDD90`. PhysX computes 60 positions per second whatever the frame rate, and the game copies the last one as it is. Above 60 frames per second the body stands still on some frames and jumps on the others. During a fall, 47 % of the frames showed the same pose as the frame before at 120, and 66 % at 240. **Confirmed in game.** The speed and the final position are right.

- Principle of the fix: right after a part has been read (`0x5DDFB4`), keep its last two poses with their time, and show the pose between them.
- Take the time of the previous update of the game. It always lies between the two poses, so nothing is guessed. Pushed objects are already shown this way by Gamebryo (`NiPhysXTransformDest`).
- Start again from the current pose when the body is new, was at rest, or moved too far in one step. Otherwise it slides across the map.

I found no PhysX cloth: none of the 1,234 models of `Common.bra` and `Character.bra` contains any. Clothes and hair are bones, computed at every frame. **Read in code.**

## Animations

`0x434000` adds the step to the clock of the character (`0x4340C4`) and passes it to the Gamebryo controller manager in seconds. Blend times are in seconds too. **Animations play at the right speed at any rate.**

What goes wrong is around them: windows expressed in motion frames. `0x43B2D0` and `0x43D040` fire an event when the motion clock passes a key. The width of the test window is half a frame (`0x42F779`). With a variable step the windows must be contiguous: test "previous time < key ≤ current time". Otherwise a key can fire twice or never, and with it a sound, a hit or a change of state.

**The first keys of a movement need one more rule.** A key placed at frame 0 is played as if it were at frame 1, so 1/30 s after the start. 768 of the 1,296 action keys of `MotionDatabase.l` and 234 of its 9,225 sound and effect keys are there. When a movement changes (`0x43B2E6`), the game first puts the scabbard back on the belt and the sword back in its usual hand; the first keys of the new movement then restore what it needs. At 30 frames per second both happen in the same update and nothing shows. At 120 the keys come three frames later: with the quick draw stance, the sheathed sword jumped back to the belt at each start, stop, turn or attack. Principle of the fix: in the update that starts a movement (byte `+0x45` of the movement), the window covers at least one frame of the animation. In the same series of actions, 50 jumps became 0, as in the original at 30. **Confirmed in game.**

## Smooth at every frame

A counter that moves only on tick frames gives the right duration, but the picture then moves 30 times per second: at 120 the same picture is shown four times. This is easy to see next to a smooth world. The principle that worked for screens, speech bubbles, mini-games and small animations:

- Leave the counter alone. The duration, the first and last picture, and the moment when a button is accepted stay the same.
- Draw with `counter + part`, where `part` is the share of the current 1/30 s already spent, from 0 to 1. Add nothing once the counter has reached its end.
- Look at the order. If the counter moves after the drawing, add one more step on the tick frame. Otherwise the picture goes back a little 30 times per second.
- For objects that are moved by a step of 1/30 s, such as the cut pieces of the cooking mini-games, draw them between their last two places. A very long step means that the piece was put elsewhere: do not smooth it.
- A screen that is updated on tick frames only, such as the game over (`0x5385EC`), can be drawn on the frames in between as well, without moving its counter and without playing its sound again.

WotS3 Fixed does all this since 1.03. At 30 frames per second nothing is added. **Confirmed in game.**

## Catalogue: scripts and NPCs

"Effect" is what happens at 120 frames per second when nothing is done. Letters: see [the table above](#how-to-make-the-game-independent-of-the-frame-rate).

| What | Address | Effect | Fix | Level |
|---|---|---|---|---|
| Virtual machine of the scene scripts | `0x5562B0`, called by `0x552DF0`, `0x552160`, `0x552EC0`, `0x552F10` | everything runs 4 × too fast | B | Code |
| Kind of script now running: 0 none, 2 scenario, 3 other, 4 companion | `[[0x96ACAC]+0x70]`, set by `0x553C50` | useful to know which scripts need interpolation | | Code |
| `Wait` | `0x568650`, count set at `0x5689B9` | shorter waits | B | Code |
| Scene clock | `0x572760` (`+0x150`, end at `+0x148`) | scene ahead of its voices | B | Code |
| "Go there in N frames" | `0x57B2C0`, `0x5778C0` | actors run | B | Code |
| Time limit of a battle | `0x58B0F0` | shorter battle | B | Code |
| NPC waits | `0x625339` (`+0xAC`, `+0xB0`), `0x61D85D`, `0x62191E` | shorter | T | Code |
| NPC turn, 20° per frame | `0x61FC82` | 4 × faster | K | Code |
| NPC warp, 54 frames, a sound every 18 | `0x61FE5E`, constants `0x941908`, `0x941904` | 4 × shorter | T | Code |
| NPC random choice of a command | `0x61EEE9`, `0x61EE30` | | T | Code |
| Random street events | `0x62E6B9` | drawn 4 × more often | T | Code |
| Bow, apology and its duel rule | `0x628B5A`, `0x628C9B`, `0x629652`, `0x629753`, `0x58ABAC` | timing too short | T | Code |
| Reaction of passers-by | `0x5F4272` | faster | T | Code |

## Catalogue: fighting

| What | Address | Effect | Fix | Level |
|---|---|---|---|---|
| Tapped guard: a guard released within 5 updates | `0x436800`, `0x436830`, `0x4375E0`, `0x4375F5`; tested at the hit, `0x44C219` | window falls from about 133 ms to 33 ms | S | Code |
| Dodge, 4 updates | `0x4376D0` | 4 × shorter | S | Code |
| Pause at impact, 4, 5 or 10 updates | `0x4337A5` | 4 × shorter, hits feel weak | S | Code |
| Effect at impact | `0x437654` | shorter | S | Code |
| Release of the stick, rate / 8 and rate / 4 | `0x43EAEA`, `0x43EBEF`, `0x449064`, `0x44972C` | moves become hard to do | S | Code |
| Short or long press of the right trigger (input bit `0x80`), 5 updates | `0x43ED6E`, `0x43ED8D` | everything becomes a long press | S | Code |
| Turning to the target: 10 to 25° per update | `0x42FE00` | 300°/s becomes 1200°/s | K | Code |
| Free turning, 25° per update | `0x4310F0`, helper `0x447690` | 4 × faster | K | Code |
| Lunge, 1.7 units per update | `0x43106F` (float at `0x92CB54`) | 4 × longer | K | Code |
| Push in the air, 0.55 per update | `0x437C1B` | 4 × | K | Code |
| Damping in the air, 0.95 | `0x437B84` | jumps shorter | P | Code |
| Jump and fall | `0x42BC86`, `0x42BCA7`, `0x437F3A`, `0x43A6A4`, `0x437D7A` | | K | Code |
| Contact with the ground | `0x43A727` | | P | Code |
| Two counters of each carried sword (`+0x130`, `+0x134` of the weapon) that lose 10 per update | `0x5AC1D0`, `0x5AC220` | 4 × faster | T | Code |
| Trail of the blade | `0x606F60`, `0x606947` | 4 × shorter | T | Code |
| End of that trail, once its points are added 30 times per second | called at `0x609D8D` | the trail stays behind the blade | add the next point at once and let it follow the blade until its time comes | Game |
| Enemy: length of an action | `0x5A4154`, `0x5A44F6` | nervous enemies | T | Code |
| Enemy: random decisions | `0x5A2B54` | drawn 4 × more often | T | Code |
| Enemy: stuck against a wall | `0x5A5085`, `0x5A518C`, `0x5A51B2`, `0x5A5327`, limit `0x5A523F` | changes its mind too early | T, and scale the limit | Code |
| Enemy: kick, charm, chase | `0x5A9026`, `0x5A90D6`, `0x5A80D3`, `0x5A8503` | | T | Code |
| Enemy: turns of 10, 20 or 30° per update | `0x5A28DD`, `0x5A847A`, `0x5A7B17`, `0x5A8D34`, `0x5A8FB1`, `0x5A974E` | 4 × faster | K | Code |
| Defeated enemy, delay before removal | `0x59FFE9` | shorter | T | Code |

The contact of the blade is a sweep between two positions (`0x5C83D0`), with one hit per target and per blow. It is right at any rate.

Two enemy timers live in one byte: `0x5A4A3C` compares a signed byte with rate / 2 and `0x5A339E` an unsigned one. If the content rate were raised instead of kept at 30, the first would never fire above 254.

## Catalogue: cameras

| Camera | Function | Places | Fix | Level |
|---|---|---|---|---|
| `CCameraBattle2` | `0x413390` | input smoothing `0x4133DF`, rotation `0x4135C9`, `0x4135E5`, tilt of 2.5° `0x413A84`, `0x413A92` | P for the smoothing, K for the rest | Code |
| `CCameraFollow2` | `0x415F50` | `0x415FB0`, `0x416133`, `0x416145` | same | Code |
| `CCameraFollow` | `0x4150A0` | `0x4150C7`, `0x4151F7` | same | Code |
| `CCameraRun` | `0x417C80` | `0x417CA7`, `0x417DC1` | same | Code |
| `CCameraFirstPerson` | `0x414A60` | rotation | K | Code |
| `CCameraScript` | `0x418470`, `0x418C60` | `0x4184C7`, `0x418D24`, `0x419037`; moves in N steps set at `0x418673`, `0x4189D0`, `0x418A70` | S | Code |
| `CCameraThrow` | `0x419C70` | | K | Code |
| Following the hero | `0x412F46`, `0x41310A`, `0x41311C`, `0x416369`, `0x416373`, `0x416ED2` | keeps 0.92 of the delay per update | P | Code |
| Sway | `0x4130B7` | × 0.9 per update | P | Code |

At 30 updates per second:

- input: `v = 0.4 × v + 0.6 × stick`
- turning speed: `0.6 × setting + 2` degrees per update. With the default setting 2 this is 96° per second.

## Catalogue: characters, cloth and hair

| What | Address | Effect | Fix | Level |
|---|---|---|---|---|
| Hair, sleeves and other swinging bones, `CCharacterJointSwing` | `0x4466E0`, drag at `0x4467F3` | stiff: the drag comes from the movement of one frame | B, or divide the movement by `K` | Code |
| Clothes that fall | `0x44F214`, `0x44F3DC`, `0x44F40B` | faster | K and P | Code |
| Feet on the ground, `CCharacterJointIK`. Only when standing | `0x443A3E`, `0x443A5F`, `0x443A98`, `0x443ACC`, called at `0x4389E6` | faster | P | Code |
| Head and neck looking at something | `0x442DE7`, `0x442DFE`, `0x442E20`, `0x441757`, `0x441780` | faster | K | Code |
| Small movements of the eyes | `0x441D67`, `0x441DA4` | faster | T | Code |
| Fade of characters, 1/16 per update | `0x424DB4`, `0x424DF1` | faster | K | Code |

Swinging bones run inside the character jobs, not only in the main thread. A counter shared by all characters is not safe there.

## Catalogue: objects and physics

| What | Address | Effect | Fix | Level |
|---|---|---|---|---|
| Dropped and thrown objects: gravity 0.08, friction 0.97, no `dt` | `0x5D0180`, called at `0x5D1961` | they fall and stop 4 × faster | B, or K and P together | Code |
| Their spin, 0.7156 rad per update | `0x5D0DE9` | faster | K | Code |
| Life of debris. Table `DyObjList.l`, field `+0x5A`, in 1/10 s | `0x5DCCFB`, set at `0x5DA74F` and `0x5DBC53` | shorter | S | Code |
| Delay between impact sounds | `0x5DD142` | more sounds | T | Code |
| Character controller | `0x5CDD40` (table `0x869AA8`), counter `0x5CDD53` | see below | | Code |
| Search for the ground | `0x5CECE0`, `0x5CEF1B` | | scale the margins | Code |
| Step down | `0x5CE572`, `0x5CE59C` | on stairs the hero slides or falls | K | Game |
| Pull to the ground | `0x5CE97C` | same | K | Game |
| Smoothed height | `0x5CF7DD`, `0x5CF810` | | P | Code |
| "Is it moving?" limits | `0x5CDDD1`, `0x5CDDE4`, `0x5CDEB5`, `0x5CDECC`, `0x5CE049`, `0x5CE699` | a slow walk counts as standing | multiply the limits by `K` | Code |
| Push to the side | `0x5CF5B2`, `0x5CF67D` | | see [PhysX](#physx) | Code |

There are 64 controller slots, in the array at `[0x96C784]+0xFC`. The move of the controller itself is at `0x5CEAD4`.

## Catalogue: world and effects

| What | Address | Effect | Fix | Level |
|---|---|---|---|---|
| Rotation of the sky | `0x54F48D` | faster | K | Game |
| Clouds | `0x5500F0` | faster | K | Game |
| Fade between two levels of detail of a tree, 1/30 per update | `0x7B83B1`, `0x7B841C` | 0.25 s instead of 1 s | K | Code |
| Pulse of lights, 0.002 per update | `0x60924D`, `0x609279` | flicker | K | Code |
| Splashes of rain | `0x609C56` | 4 × more | T | Code |
| Ambient sounds, delay | `0x54AE34`, `0x54AEBE`, `0x54AED9` | more often | T | Code |
| Release of a voice, 60 updates | `0x666521` | shorter | T | Code |
| Event stopwatch, tenths of a second cut off | `0x6341A2` | time is lost at each frame | keep the remainder | Code |
| Full-screen transition, 70 updates | `0x6340A7` | shorter | T | Code |

## Catalogue: scenes, menus and HUD

| What | Address | Fix | Level |
|---|---|---|---|
| Camera of a scene script | `0x5831A0`, `0x5833C0`, `0x584C60`; pose read from `0x5831FF` to `0x583284`; angle `0x572230` | B, then interpolate | Code |
| Animated objects of a scene | `0x569DD0` | interpolate | Code |
| Credits | `0x56A643`, `0x56B065` | K | Code |
| Subtitles, fade | `0x56ABF6`, `0x56AD24` | K | Code |
| Images over the scene | `0x56C96D`, `0x56CB2C`, `0x56CCD4`, `0x56CE38`, applied by `0x478750` | S | Code |
| Wipes | `0x5E0CDA`, `0x5E0CF8`, `0x5E0D36`, step `0x5E0C8C` | S | Code |
| Fade to black: five short pauses around it, two before and three after, counted in frames. 0.17 s in all at 30, 0.04 s at 120, so the black is cut short | `0x5E0C70`, state at `+0x10` | T, for the pauses only | Game |
| Timer of an interface element | `0x47766A`, `0x4785E2` | S | Code |
| Repeat of a held key: 10 updates, then every 2 | `0x76F740` | T | Code |
| Pressed button, 5 steps; leaving a menu waits for it | `0x478711`, `0x490FC0` | K | Code |
| Pressed button, slide of its picture: a shift added at every frame, so it goes too far | `0x47813B`, `0x477D93` | shift of the frame = place to reach minus the shifts already made | Game |
| Shop: cursor and sliding lines | `0x48DEE1`, `0x48CF7F` | K | Code |
| Item menu | `0x519293` | T | Code |
| Blacksmith | `0x49C133`, `0x49C1E5` | T and K | Code |
| Speech bubbles | `0x4C777A`, `0x4C7CF1`, `0x4C6A25` | T and K | Code |
| Map and small map | `0x4FE380`, `0x4FFE2F`, `0x50083A`, `0x501010` | T and K | Code |
| Options, save, dialog boxes | `0x50CF11`, `0x532FCC`, `0x45781E` | T | Code |
| Title: menu and glow | `0x479EAA`, `0x479EFC`, `0x479F50`, `0x47A000`, `0x479B5C` | T and K | Code |
| Name entry, blinking | `0x476571`, `0x4765A1` | K | Code |
| Introduction of an event | `0x476D7E`, `0x476E1D` | K | Code |
| Names and gauges above characters. The icon at `0x46F1C0` moves and fades by constants: scale both, or it hardly fades | `0x46F1C0`, `0x466D20`, `0x46B4E0`, `0x46EF67` | K | Code |
| Red trail of the life gauge, 1 pixel per frame | `0x46C038`, `0x46BF82`, `0x46BFD9` | K | Code |
| Rotation of the accessory preview | `0x4D9DCF`, `0x4D9E18` | K | Code |
| Sleep screen, arrows | `0x4CEF56`, `0x4CFF36` | K | Code |
| Game over, 313 steps | `0x5385EC`, `0x538600` | T | Code |
| Delay when entering an area, 60 updates | `0x5C05F8` | T | Code |

## Catalogue: mini-games

| Game | Address | Fix | Level |
|---|---|---|---|
| Common clock, introduction and end (40 updates) | `0x645B60`, `0x635E70`, `0x646C55` | T | Code |
| Rice pounding | `0x639C9C`, `0x639B41`; interface `0x45F035`, `0x45F5B1`, `0x45F66A`, `0x45FB20`, `0x46024B` | T | Code |
| Bell | `0x63E971`, `0x63F415` | T | Code |
| Catching the blade with bare hands | `0x63C649`, `0x63A8F3`, `0x639F04`, `0x63A878`, `0x63AABB`, `0x63A09E` | T | Code |
| Vegetables | `0x642B80` | T | Code |
| Tuna | `0x643340`, called at `0x64517C`, `0x64518C`, `0x64519C` | T | Code |
| Carrying a wooden beam (`CPartnerMissionMokko`). The code is there, but this mission is not in the game | `0x6368C1`, `0x637070`, `0x6452DC` | T and K | Code |

## What is already correct

These use seconds and need nothing, as long as the time step is the real one: animations and their blends, the day clock (`0x635490`), fades that use `0x969A0C`, the window of quick-time events (0.55 s, `0x5F1960`), the results screen, doors and routes, particles, wind in the trees (`0x772F70`), effects (`0x600620`). Sounds and films (DirectShow) follow real time.

One exception: **the interface has its own copy of the step** (`0x969BCC`), taken once at start-up. With a variable step it must be refreshed at each frame.

## Traps

- **Black screen while loading.** Some scripts poll in the same frame until a counter moves. If that counter only moves on ticks, the loop never ends. It happened with NPC commands of zero duration (`0x625430` with the counter at `0x625339`), with the queue of the blacksmith (`0x5644D0`, `0x564230`) and with interrupt timers that count polls (`0x628300`, `0x62845E`). Never gate a counter that can end a loop within one frame. **Confirmed in game.**
- **Damping is not a step.** Multiplying a damping factor by `K` instead of raising it to the power `K` changes the final speed. With `K` close to 0 the movement never stops.
- **Steps to a target.** For "turn at most N degrees", scale N. For "turn by the whole angle if it is small", do not scale.
- **A random draw per frame** is a probability per frame. Gate it, do not scale the result.
- **A counter that moves on ticks, with its end tested at every frame.** I made this mistake in the shops: the timer of the exit icon counts first, then the icon is hidden when the timer is at 0. On the frames where nothing was counted, 0 was still tested, and an icon without a time limit disappeared at once, three times out of four at 120. Gate the test together with the counter.
- **Two units for one duration.** Another mistake of mine: the second speech bubble of the merchants (`0x5870FB`) had its duration in seconds × the real rate, but was counted 30 times per second. A bubble of 1 s stayed 4 s at 120. Both sides must use the content rate.
- **Do not write `0x969A04`.** It looks unused and is also a pixel offset.
- **The clock and the title screen.** If you leave a game through your own path, start the clock again (`[0x969A00]+0x0C = 1`). The game does it at `0x5BD74C` and `0x40C6C8`. Otherwise the next game has no physics and no blow touches. **Confirmed in game.**

## Other approaches

| Approach | Good | Bad | Level |
|---|---|---|---|
| Keep 30 updates and interpolate the draw calls between two of them. The clock seen by `0x403190` is replaced | nothing in the game logic changes, so no speed can be wrong | up to 33 ms more delay; controls are read 30 times per second | Code |
| Change the rate and correct the worst places only: rate, limiter, `Wait`, sound keys, gauges, scenes kept at 30 | small | most of the catalogue above remains | Code |
| Correct every place, scripts at 30 Hz. My choice | smooth controls and picture | a lot of work, and each missed place is a small defect | Game |

## Open questions

- I found these places by following every use of `0x92A2D0` and of the time steps, and by reading the update functions. A second pass, for 1.03, compared the running game at 30, 120 and 240: fights, falls, menus, maps, shops, mini-games and some of the scenes. It found the cases added on this page. Not every scene was compared, so something may still be missing.
- `CCameraInterpolationFollow` (`0x41A800`) and `CCameraDebug` seem never to be used.
- Why the real-time mode of scenes was removed on PC is unknown.
- `LockWindowFrameRate` below 30 was not tested.

## See also

- [Threads, memory and device](threads-memory-device.md)
- [Input](input.md)
- [Scene scripts](../7-scripts/scripts-sx.md) and [NPC behaviour scripts](../7-scripts/scripts-npc.md)
- [Characters and combat](../6-gameplay/characters-and-combat.md)
- [Day, night and sky](../5-world/day-night-and-sky.md)
- [Dead ends and open questions](../8-going-further/dead-ends-and-open-questions.md)

---

Previous: [Models and textures](../2-files/models-and-textures.md) · [Index](../README.md) · Next: [Threads, memory and device](threads-memory-device.md)
