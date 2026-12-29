# Rendering

[Index](../README.md) › [Picture](README.md)

This page describes how the game draws a frame: the renderer, the order of the passes, the render targets, the sorting of transparent surfaces, the additive effects, the depth of field pass and what my own experiments (ambient occlusion, antialiasing, multisampling) revealed about the engine. Shader texts and caches are in [shaders.md](shaders.md). Shadows, lamps and water are in [shadows-and-lights.md](shadows-and-lights.md). The interface is in [hud-and-resolution.md](hud-and-resolution.md).

## Contents

- [The renderer](#the-renderer)
- [Order of a free-play frame](#order-of-a-free-play-frame)
- [The six scene roots](#the-six-scene-roots)
- [Render targets](#render-targets)
- [Opaque and transparent objects](#opaque-and-transparent-objects)
- [The stored distance and its defects](#the-stored-distance-and-its-defects)
- [Additive surfaces and square flames](#additive-surfaces-and-square-flames)
- [The post-processing chain](#the-post-processing-chain)
- [Depth of field](#depth-of-field)
- [Tone, HDR, bloom](#tone-hdr-bloom)
- [The half-pixel defect](#the-half-pixel-defect)
- [Texture filtering](#texture-filtering)
- [The red death sequence](#the-red-death-sequence)
- [Blood](#blood)
- [Loss of the display](#loss-of-the-display)
- [What added passes teach about the engine](#what-added-passes-teach-about-the-engine)
- [Relative costs](#relative-costs)
- [Open questions](#open-questions)
- [See also](#see-also)

## The renderer

Level of this section: **Read in code**.

The game uses Direct3D 9 (not 9Ex) through the Gamebryo class `NiDX9Renderer`. The library is loaded by name, without a path, at `0x7E5EF1`. Compiled effects go through `d3dx9_43.dll`.

| Address | Role |
|---|---|
| `[0x9A10F0]` | the renderer; `+0x7D0` is the 2D projection used for interface images, `+0x680` the default render target, `+0x158` and `+0x159` the window mode flags |
| `0x7F2F90` | the only `Present` of the program |
| `0x40DDA0` | the device is created with the multithreaded flag |
| `0x7ED460` | presentation parameters; a lockable back buffer is requested, though nothing seems to need it |
| `0x7F5E40` → `0x7F8BD0` → `0x7FCBB0` | per object: shader constants sent to the card |
| `0x7FBCA0` | per object: textures and states |
| `[0x9A145C]` | table of the global shader constants |
| `0x6C2250` | `(name, size, data)`: updates one global constant; an unknown name has no effect; the value stays until the next write |
| `0x6AA920` | `(node, type)`: returns a property of a node; type 2 is the fog property |
| `0x6AA830` | updates a node and its children |

The multithreaded flag cannot be removed. The loading thread creates textures and buffers while the main thread draws. Without the flag the game crashed at the title screen (**Confirmed in game**).

## Order of a free-play frame

`0x5BE740` draws one frame of free play. Mission play and the red sequences have their own functions with the same building blocks. The steps below were **read in code** in call order.

```mermaid
flowchart TD
  A[Effects upload their vertices] --> B[Shadow map: simplified models, then trees]
  B --> C[Open the scene targets: colour + distance]
  C --> D[Sky]
  D --> E[Trees and grass]
  E --> F[Scene: opaque, then sorted transparent]
  F --> T[Fading trees]
  T --> G[Post-processing: one pass, depth of field]
  G --> H[HUD, menus, texts]
  H --> I[Fades]
  I --> J[Present]
```

| Order | Call | Role |
|---|---|---|
| 1 | `0x6009C0` | particle, blood and flame geometry of the frame |
| 2 | `0x5FEEF0` | shadow manager: the sun or moon shadow map |
| 3 | `0x549980`, `0x5499C0` | the trees: update, then drawing into the shadow map that was opened last |
| 4 | `0x5BAE50` | opens the scene targets. With an active effect it uses the targets of the post-processing chain, otherwise a plain target |
| 5 | `0x549A00` → `0x54D500` | the sky, as a separate root with depth switched off |
| 6 | `0x5499C0` → `0x54D210` | SpeedTree: leaves `0x7771D0`, fronds `0x773A90`, branches `0x773830`, flat images `0x774060` |
| 7 | `0x5BA360` → `0x6BEDF0` | the scene, through the culling and sorting described below |
| 8 | `0x54A5B0` | trees that are fading in or out, for the current map and the map being loaded |
| 9 | `0x5BAEB0` | closes the scene and runs the post-processing chain |
| 10 | `0x454740` | interface windows |
| 11 | `0x4C4D20` | a second set of interface windows |
| 12 | `0x5E0C00` | full-screen fades |

The program labels several steps itself, with the texts "Draw Shadow", "Draw Pre SPT", "Draw Fade SPT" (SPT is the SpeedTree file type) and "Draw UI", passed to a profiling function at `0x6196D0`. These texts are a good way to find update and drawing functions.

The main thread does all of this. There is no batching: one object is one draw call. In my measurements the original game sends 400 to 700 draws per image (**Confirmed in game**).

## The six scene roots

`[0x96C6F4]` holds the scene. Level: **Read in code**.

| Field | Content |
|---|---|
| `+0x00` | root A: everything that is seen |
| `+0x04` | its children: 0 the shadow receiver ground, 1 the map, 2 the characters, 3 the movable objects and particles, 4 the 30 effect lights, 5 other |
| `+0x0C` | root B: invisible simplified models that cast shadows (`chara_sdw_*`, map `*_shadow`) |
| `+0x14` | S: the ground that receives shadows, detached from the map |
| `+0x44` | the post-processing manager |

Other globals used by the renderer side:

| Global | Role |
|---|---|
| `[0x96C658]` | light manager |
| `[0x96C854]` | shadow manager |
| `[0x969A5C]` | camera manager; `0x40FCB0` returns the current camera |
| `[0x96AC78]` | map manager; `0x54A3A0` returns the root of the current map, `0x549BB0` its number, `0x54A120` swaps maps |

Camera fields: `+0x60` world rotation, `+0x84` to `+0x8C` world position, `+0xEC` left, `+0xF0` right, `+0xF4` top, `+0xF8` bottom, `+0xFC` near, `+0x100` far. `0x6B6430` sets the frustum. Left, right, top and bottom are tangents of half angles.

## Render targets

Level: **Read in code**, except where noted.

| Target | Format | Content |
|---|---|---|
| Scene colour | A16B16G16R16F | linear colour, values above 1 allowed |
| Scene distance | A16B16G16R16F | `1 − z/w` in x; y and z unused |
| Depth buffer | shared by both | not readable by a shader |
| Quarter-size image | same as the colour | created for the depth of field, never drawn on PC |
| Shadow map | A16B16G16R16F | see [shadows-and-lights.md](shadows-and-lights.md) |

The scene is drawn into the colour and distance targets at the same time. The class that owns the distance target is `CColorDepthBuffer` (constructor `0x60AAF0`, format chosen at `0x60AB65`). It becomes the second target at `0x60DC9F`. Almost every material shader writes both values: 810 of the 812 pixel shaders in one of my caches did (**Confirmed in game**).

The distance uses half floats. Near 1 the steps are about 0.08 % of the distance, or about 4 mm at 5 m. This is enough in normal views. In zoomed scenes, with a field of view under about 20°, the steps become visible to any effect that uses them. A 32-bit single-channel format is accepted next to the 16-bit colour target and removes the steps (**Confirmed in game**).

To turn the stored value `s` into a distance, with near plane `n` and far plane `f`:

`d = n · f / (n + s · (f − n))`

## Opaque and transparent objects

Level: **Read in code**; the figures were measured in game.

| Address | Role |
|---|---|
| `0x6BED60` | visibility test of a root against the camera |
| `0x451040` | registers one visible shape. Opaque shapes keep the order of the scene tree. They are not sorted |
| `0x451130` | end of the pass: draws the opaque list, sorts the transparent one, draws it |
| `0x6BD9F0` | the depth sort. It is not stable: two surfaces at the same depth can swap from one image to the next |
| `0x450F69`, `0x6BD65D`, `0x6BDC07` | its callers |

Consequences:

- Overdraw is moderate outdoors and higher indoors: 2.1 to 2.7 writes per pixel in the rooms I measured.
- Drawing only the big, close shapes first gives 5 to 16 % more speed indoors at 4K. A full front-to-back sort costs the processor more than it saves.
- The engine already filters redundant states well. There is little to gain there.
- Two coincident transparent sheets flicker, because of the unstable sort.

When a movable object stands between the camera and the hero, `0x5DA9A0` and `0x5DABB0` give all its shapes a white material and alpha blending. The object stays in the blended list afterwards, even when it is fully opaque again. This is harmless for one-sided objects, but any object with coincident sheets starts to flicker from then on.

## The stored distance and its defects

These are defects of the original game. Level: **Confirmed in game**, with the cause **read in code**.

Transparent surfaces that do not write the depth buffer still write the second target. The distance of the whole panel then replaces the distance of the scenery, even where the panel is invisible.

| Surface | Effect on the distance |
|---|---|
| Rain sheets (4 m × 20 m panels) | vertical bands with a wrong distance |
| Blood, smoke, flames, splashes, waterfall | rectangles with a wrong distance |
| `DOWNPOUR` rain and `GUARD` sparks | also write the depth buffer |
| Hair, beards, clothes, grass, river | write their own, correct distance |

A close panel makes the scenery behind it look close, so the depth of field treats it wrongly. The principle of a fix: when alpha blending is on and depth writing is off, mask the writes to the second target (`COLORWRITEENABLE1`, never used by the game). The sky must be excluded: it is drawn with depth off on purpose, in `0x54D500`, and the last sky layer must leave a far value. WotS3 Fixed does not include this change.

The sky writes a distance too. It is placed 50 units under its reference point (`0x54EDD3`) and folds sharply at the horizon. Any effect based on distance needs a cut-off before the sky; in my tests the sky was never closer than 195 units.

The distance is computed per vertex and interpolated. On a big triangle that passes close to the camera the interpolation is wrong: I read 8.5 units for a real distance of 14.4, with a jump at the edge between two triangles.

## Additive surfaces and square flames

Defect of the original game. Level: **Confirmed in game**, cause **read in code**.

Flames, sparks and halos use the additive blend. In fog, a material shader returns a mix of the surface colour and the fog colour. For an additive surface the invisible parts of the panel then return the fog colour, which is *added* to the image. Distant flames show their whole square.

| Address | Role |
|---|---|
| `0x7C36CF` | fog colour for `.fx` shaders |
| `0x7FB63B` | fog colour sent as a constant |
| `0x7FD907` | fog colour used in a computed constant |

Principle of a fix: send a black fog colour when the surface is additive (destination factor "one"). The effect then fades out with distance. WotS3 Fixed does not include this change.

## The post-processing chain

Level: **Read in code**.

`PostProcessManager` (vtable `0x86DF04`) keeps a list of effects at `+0x20` and their number at `+0x28`. `0x60E140` adds one, `0x60DF00` draws them in order. The design allows a chain: each effect receives the image of the previous one. The game adds a single effect, `CDoFScene`, at `0x5BA298`.

| Address | Role |
|---|---|
| `0x5BA230` | creates the chain; tests `EnableDOF` at `0x5BA259` |
| `0x5BA4A0` | recreates the targets and the effect when the resolution changes |
| `0x60DB90` | number of active effects |
| `0x60D6B0` | initialises the depth of field effect |
| `0x60C9D0` | draws it |
| `0x60A270` | creates one full-screen step |
| `0x60A8E0` | gives the step its size and target |
| `0x6C5E80`, `0x609FE0` | choose a technique by name |
| `0x60A520`, `0x60A550` | set the textures of a step |
| `0x6C5870` | draws a step |

With `EnableDOF=0` in the INI file the original game removes the whole chain, including the second target. In WotS3 Fixed the pass always runs, because it also carries the sharpness and antialiasing options; the setting then only removes the blur.

In the shader, `BaseTex` is the scene colour and `Shader0Tex` is the distance.

## Depth of field

Level: **Read in code** unless noted.

`DoF.fx` contains several techniques: `DoFBlur`, `DoFBlurDS4`, `DoFBlurDS4Depth`, `DoFBlurDS4Mono`, `DoFBlurTest`, and `DoFDownScale4` for the reduced image.

| | PC | PS3 (BLUS30398) |
|---|---|---|
| Technique | `DoFBlur` (selected at `0x60D906`) | `DoFBlurDS4Mono` (selected at `0x5F2500` in the PS3 program) |
| Samples | 13, in a diamond | 13 fine and 13 wide, in a reduced image |
| Radius | 4 pixels of the real resolution | 4 and 16 pixels of 1280×720 |
| Scene colour tint | constants sent, never used by this technique | applied |

Two consequences:

- The PC blur is fixed in real pixels. At 4K it is three times narrower than at 720p and almost invisible.
- The PS3 technique reads `gvDoFColorScale`, `gvDoFMonoColor` and `gvDoFColorOffset`. The PC still sends them, but its technique ignores them. Scenes that use a colour tint may therefore be missing it on PC (**Assumption**: I have not compared such a scene side by side).

The blur is a mix of the sharp and the blurred image. It grows from 150 to 560 units (15 to 56 m) by default. A near blur covers the range from 10 down to 5 units.

| Address | Role |
|---|---|
| `0x582D80` | scripts: focus follows one character |
| `0x582DE0` | scripts: focus covers all visible characters |
| `0x582E00`, `0x582E40` | scripts: explicit values, with a transition |
| `0x582E80` | scripts: back to default |
| `0x60B990`, `0x60C1B0` | free-play values |
| `0x60DAC0` | sends `gvDoFSampleParam`: x is the strength, y and w are exponents, z is unused |

**Blurred merchants.** Shop, forge and companion menus place the camera 9 to 10 units from the character, inside the near blur. The face is then soft. `gfDoFZNearScale` controls the near part: with 0 the near blur is gone and the background stays as it was. This defect is fixed in WotS3 Fixed (**Confirmed in game**).

## Tone, HDR, bloom

Level: **Read in code**, measurements in game.

- The scene is in floating point and does go above 1. The final pass clips it. At one village at 13:00, a quarter of the lower half of the picture was above 1. The PS3 clips a comparable share (15 to 32 %). It is the look the developers chose.
- `HDRScene.fx` and `Luminance.fx` are in the archive, and `HDRParam` is loaded at `0x54B550`. Nothing in the program reads the parameters or calls their techniques. There is no bloom and no automatic exposure on PC.
- In `HDRScene.fx` the tone mapping line itself is commented out.
- A lens flare class exists. No data uses it.

## The half-pixel defect

`DoF.fx` contains a fixed sample offset of half a pixel of 1280×720. At 720p this is correct. At any other resolution the whole picture is moved and softened by the bilinear filter: 1.5 pixels at 4K, for example. The principle of the fix is an offset of half a *real* pixel. It is fixed in WotS3 Fixed (**Confirmed in game**). Most of what looks like "a slightly soft port" at high resolution comes from this one line.

## Texture filtering

Level: **Read in code**, effect confirmed in game.

A texture chooses one of six filter modes: nearest, bilinear, trilinear, and three variants for the mipmaps. `0x7E64B9` fills a table of three Direct3D values (reduction, enlargement, mipmap) per mode at `0x9B08B8 + 12 · mode`. `0x7FFAB0` is its only reader. The original never uses anisotropic filtering, so ground and roofs are blurred at a low angle. One frequent mode also takes the nearest mipmap, which shows as lines on the ground.

`D3DSAMP_MAXANISOTROPY` is part of the default state list at `0x968420` (value 1, at `0x96846C`), applied to the 16 stages by `0x7F7670`. Anisotropic filtering needs two changes: this value, and the "reduction" entry of the modes that use mipmaps. WotS3 Fixed offers 2x to 16x.

## The red death sequence

When the hero dies, characters become black silhouettes on a red background. Level: **Read in code**.

| Address | Role |
|---|---|
| `0x5BFDB0`, `0x5BE610` | free play: entry and drawing (state 2 of `CGamePartAction`) |
| `0x5C1BE0`, `0x5C1660` | mission: update and drawing (state 8 of `CGamePartMission`) |

The background is red for 232 steps, then turns black until step 313. The player can skip it. The game turns off the sun, the lamps, the shadows and the weather. It does not turn off two things:

- the environment map of the blades: it is unlit and additive, so white lines flash on the black silhouettes (defect of the original, **confirmed in game**);
- the fog: distant silhouettes take the fog colour instead of black.

`0x7FF4BB` is where the renderer tests for an environment map. Making it answer "none" during these two drawings is enough. WotS3 Fixed does not include this change.

## Blood

Level: **Read in code** unless noted. The three effects are in `Effect.nif`, which is identical on PC and PS3.

| Effect | Use | Size |
|---|---|---|
| `BLOOD_0` | normal hit | up to 250 drops |
| `BLOOD_1` | strong hit | 9 drops and 20 liquid planes, about 0.7 s |
| `BLOOD_2` | death | 180 drops and 20 planes, 3.3 s |

- At most five instances of each effect live at once. Beyond that, a hit shows no blood.
- The drops use white textures, tinted by the blood colour setting (12 values). `0x6004A0` and `0x5FFBD0` create the effect and apply the colour.
- `BLOOD_2` has a single call, in `0x448090`, which passes no position. The death spray is therefore created at the origin of the map, not on the victim. This is a defect of the original. In my test the effect was visible once attached to the chest (**Confirmed in game**). WotS3 Fixed does not include this change.
- Blood never leaves traces on the ground or the walls.

## Loss of the display

Defect of the original game. Level: **Read in code** and **confirmed in game**.

When Windows takes the display away (Alt+Tab in exclusive full screen, a sleeping screen, a change of monitor), the device must be reset. `0x7EE9F0` calls `0x7EDA10` for this. If the reset fails at `0x7EDE22`, the game goes on and draws with textures that were already freed. It then crashes at `0x7F6054`. A second path fails in `0x7E89C0`: when a target cannot be opened, the function `0x7F2F10` is asked for the default target, which cannot be opened either, and so on until the stack overflows.

Principle of the fix: repeat the reset in place, with a short wait, for a few seconds, and never fall back from the default target to itself. This is fixed in WotS3 Fixed.

After a change of resolution the game also builds a second copy of the display material (`0x60AB72`). In my tests some interface images were misplaced after going from 4K to 1080p. The fault went away when the first copy was kept, but I have not proven the link (**Assumption**). WotS3 Fixed keeps the first copy.

## What added passes teach about the engine

These are results of my own experiments. They are not features of WotS3 Fixed, except antialiasing and sharpness. Level: **Confirmed in game**.

| Experiment | Result |
|---|---|
| Multisample antialiasing (MSAA) | impossible. Two targets at once with multisampling is outside what Direct3D 9 supports. The driver reports no error and writes nothing |
| Reading the hardware depth buffer | the usual readable format is refused with multisampling, and a depth copy is refused too. The distance target is the only source |
| Temporal antialiasing | impossible without motion data, and the engine keeps none |
| FXAA and SMAA | possible inside the final pass, because the HUD is drawn afterwards. FXAA removes slightly more of the staircase and costs less |
| Forcing antialiasing in the driver | no effect |
| Ambient occlusion | possible from the distance target alone. New steps go just before the final step, built with the game's own functions |
| Ambient occlusion against light leaks at the foot of walls | useless. The leak comes from the shadow map |
| A wide, soft depth of field | possible, but too strong next to the original look |
| A Vulkan translation layer (DXVK) | works in short tests. It is much faster when the processor is the limit, about even or slightly slower in some views at 4K. Not tried in long play, rain or combat |

Practical rules for a new pass:

1. Mask the distance writes of transparent surfaces first, or rain and smoke will appear in the effect.
2. Fade the effect with the fog. The colour image already contains the fog.
3. Cut the effect before the sky.
4. Take samples in opposite pairs. This hides the interpolation error on big triangles.
5. Switch the effect off in the red sequences.

## Relative costs

Measured in my own tests; only the proportions are useful. Level: **Confirmed in game**.

| Item | Share |
|---|---|
| Game logic, animation, scripts | about 40 % of the main thread |
| Direct3D 9 runtime | about 25 % of the main thread |
| Shader constants | 17 to 22 % of the main thread |
| Visibility tests | about 3 % |
| Final pass at 4K | about 10 % of the graphics time |
| FXAA at 4K | about 4 % |
| SMAA at 4K | 10 to 20 % |
| Ambient occlusion at 4K | 7 to 11 % |
| Sun shadow filter by day, with a wide filter | up to 20 % |

The original game is limited by its single main thread far more often than by the graphics card. Below 4K, image effects are almost free, and each extra drawn object costs time.

## Open questions

- Whether scenes with a colour tint look different on PS3.
- Why some interface images move after a change of resolution.
- Whether the quarter-size image was dropped on purpose or by a mistake in the port.

## See also

- [Shaders](shaders.md)
- [Shadows and lights](shadows-and-lights.md)
- [HUD and resolution](hud-and-resolution.md)
- [Game loop and timing](../3-program/engine-loop-and-timing.md)
- [Threads, memory and device](../3-program/threads-memory-device.md)
- [Day, night and sky](../5-world/day-night-and-sky.md)
- [World and distances](../5-world/world-and-distances.md)
- [Known defects of the PC version](../1-start-here/known-defects.md)

---

Previous: [Settings and achievements](../3-program/settings-and-achievements.md) · [Index](../README.md) · Next: [Shaders](shaders.md)
