# Shadows and lights

[Index](../README.md) › [Picture](README.md)

The game has one real-time shadow map, for the sun or the moon. Only simplified models cast into it, and only one ground mesh per map receives it. Everything else is painted into the maps. Lamps are point lights computed per pixel, without shadows. This page describes the shadow system, the lights and their limits, the water and the paper surfaces, and compares PC and PS3.

One unit is 0.1 m. A character is about 17.8 units tall.

## Contents

- [The shadow system in short](#the-shadow-system-in-short)
- [Classes and fields](#classes-and-fields)
- [Who casts, who receives](#who-casts-who-receives)
- [One shadow shape for each character](#one-shadow-shape-for-each-character)
- [The shadow map each frame](#the-shadow-map-each-frame)
- [Resolution and the ShadowDetail setting](#resolution-and-the-shadowdetail-setting)
- [Filter, bias and faces](#filter-bias-and-faces)
- [The engine's shadow generators](#the-engines-shadow-generators)
- [Rooms](#rooms)
- [PC against PS3](#pc-against-ps3)
- [The lights of a map](#the-lights-of-a-map)
- [Lamps](#lamps)
- [Flames, candles and markers](#flames-candles-and-markers)
- [Water](#water)
- [Paper and cloth](#paper-and-cloth)
- [Lessons for extending the shadows](#lessons-for-extending-the-shadows)
- [Open questions](#open-questions)
- [See also](#see-also)

## The shadow system in short

```mermaid
flowchart LR
  subgraph Casters
    A[Simplified characters chara_sdw]
    B[Map part named _shadow]
    T[SpeedTree trees]
  end
  L[Shadow sun or moon] --> M[Shadow map: 45 m wide square around the camera]
  A --> M
  B --> M
  T --> M
  M --> R[Ground mesh shadow_map, the only receiver]
```

The shadows of buildings on the ground are not computed. They are painted in textures and vertex colours. A character standing in the painted shade of a house is lit as if it were in the sun.

## Classes and fields

Level: **Read in code**.

`CShadowManager` (vtable `0x86D2F4`, global `[0x96C854]`), created by `0x5FF1E0`:

| Field | Content |
|---|---|
| `+0x0C` | the `CShadowDataManager` |
| `+0x14` | the receiving ground node |
| `+0x18` | the former parent of that node, to put it back |

`CShadowDataManager` (vtable `0x86B70C`, constructor `0x5FD300`):

| Field | Content |
|---|---|
| `+0x08` | map size in pixels |
| `+0x0C` | width covered: 450 units (45 m) |
| `+0x10` | depth covered: 1200 units |
| `+0x20` | node that carries the light |
| `+0x24` | the light itself, called "shadow sun" below |
| `+0x28` | the engine's shadow generator, created at `0x5FD6A2`, with fixed near, far and width |

`[0x9A1234]` is the engine's own shadow manager, shared by all generators. It holds the generator lists at `+0xE0` and `+0xF0`, the current camera at `+0xC0`, and a limit of 8 active generators at `+0xB4`.

## Who casts, who receives

Level: **Read in code**, **confirmed in game**.

`0x5FF3B0` runs when a map is shown. It looks for the node named `shadow_map`, detaches it from the map and hangs it under its own root S. A map without such a node uses the whole map instead. `0x5FF500` then tells the light to affect only two roots: B, the invisible simplified models, and S, the ground. S is registered as a non-caster. The ordinary sun of the scene is told to ignore S (`0x5FF567`), so the ground is not lit twice.

| Object | Casts | Receives |
|---|---|---|
| Hero, characters | yes, through a simplified `chara_sdw_*` model | no |
| Map walls and roofs | only the parts named `*_shadow`, on some maps | no |
| Trees | yes | no |
| Ground `shadow_map` | no | yes |
| Movable objects, weapons, grass | no | no |

In two buildings the interior shell belongs to the `shadow_map` node, so walls receive the shadow there. The original draws only about 4 to 11 objects into the map per image.

| Address | Role |
|---|---|
| `0x5FD160` | `(casters, receivers, flag)`: builds the lists of the light |
| `0x5FCE70` | adds a node to the non-casters |
| `0x6BAB20`, `0x6BABF0` | attach a node to a light, or exclude it |
| `0x5FC990` | clears the lists when the map is unloaded |

## One shadow shape for each character

Level: **Read in code**, **confirmed in game**. In WotS3 Fixed since 1.01.

**Defect of the original.** Two human shapes, `chara_sdw_1` (legs) and `chara_sdw_2` (robe), serve for everybody: men, women, children, giants, and all outfits of the hero. Both have the build of an average man. The shadow model follows the bones of the visible one, but only with their rotation, so the proportions stay those of the shape.

**Second defect.** At each image, `0x425D20` copies the height of the hips to the shadow and multiplies it by the scale of the character. That height is already the real one. The shadow of a woman (scale 0.90 to 0.96) was up to 8 cm too low, and the shadow of a tall character too high. The principle of the fix: multiply by 1 (`0x425D25`).

How to build a shape that the game accepts:

- **Skeleton.** Keep the nodes of `chara_sdw_2`, in the same order: the game pairs them with the bones of the character by their order, not by their name.
- **Scale.** Divide the positions by the scale of the body in `ModelList`: the game multiplies the shadow by it.
- **Mesh.** One block, without texture, at most 17 bones. Bones that the shadow does not have (sleeves, ribbons, toes, hair) follow the nearest bone that it has.
- **Source.** The simplest level of the body and its usual head is enough. Another head changes the outline by 5 % at most. The outfits of the hero have only the full level, so their shapes have 3,600 to 6,700 triangles.
- **Lists.** Add the shape to `ModelList`, and its number to the lines of `ModelSet`. See [Models and textures](../2-files/models-and-textures.md#characters).

Bodies that differ only by their textures can share a shape. Outside the game, the outline of the original shape covered 45 to 89 % of the outline of the character; the new ones cover 90 to 97 %. I measured no cost, even with 23 characters near the camera.

## The shadow map each frame

Level: **Read in code**.

`0x5FCA80` places the shadow camera on every image:

1. It copies direction, colour and strength from the sun of the scene.
2. The centre of the square is the camera position plus half the width along the view direction.
3. The light is moved back along its direction by part of the depth.
4. The horizontal axis of the square is taken from the *camera's* right vector (`0x5FCB72`, `0x5FCC07`).

**Crawling edges (defect of the original).** Because of step 4 the pixel grid of the map turns with the camera, and the position is not aligned to whole pixels of the map either. Shadow edges crawl whenever the camera moves or turns. The principle of the fix: use a fixed reference axis, then round the centre to whole map pixels. It is fixed in WotS3 Fixed (**Confirmed in game**). Because the sun turns by about 0.15° per second, a slow, regular step remains.

## Resolution and the ShadowDetail setting

Level: **Read in code**, limits **confirmed in game**.

`ShadowDetail` is read from the INI file without any check. The size is `1 << (ShadowDetail + 9)` pixels (`0x5FF21D`).

| ShadowDetail | Size | Result |
|---|---|---|
| 0 | 8 | shadows off: the manager is emptied on each image (`0x5FEEA0`) |
| 1 | 1024 | same as PS3; the default in the program |
| 2 | 2048 | the default of the INI file |
| 3 and more | 4096 and more | no shadows at all, and the texture is created again on every image |

The last row is a defect of the original. The engine limits a shadow map to 2048 pixels (`0x6AE9F0`, `0x6AEDA0`) and the total to 64 MB (`0x6B04D5`). Both limits must be raised for larger maps; WotS3 Fixed raises them. A map of 2048 over 45 m gives one pixel per 2.2 cm.

Creating the map again while the game runs crashes, because other parts keep a pointer to the old one. A change of this setting must wait for a restart.

## Filter, bias and faces

Level: **Read in code**.

| Property | Value |
|---|---|
| Techniques in the engine | standard (`0x6B0AA2`), percentage-closer (`0x6B0BA0`), variance (`0x6B0C9C`) |
| Technique used | a custom one of the game, `NiCustomShadowTechnique` (`0x5FED2A`, selected at `0x5FD703`) |
| Map format | A16B16G16R16F (`0x5FEE42`) |
| Depth step | about 0.59 units, because of half floats over 1200 units |
| Filter | 4×4 samples, with a fade towards the border of the square |
| Faces drawn | back faces (table `0x9684BC`, decision `0x6EE330`) |
| Darkness | never full: a second light without shadow stays on |

Drawing back faces avoids false self-shadows, but light then leaks along the foot of walls. It also fails on open shapes: many walls and fences have no back faces at all.

## The engine's shadow generators

Level: **Read in code**. This part is generic engine code with game settings, useful to anyone who wants more shadows.

| Address | Role |
|---|---|
| `0x6E4F60` | a generator is processed according to its light type |
| `0x6E5ED0` | point light: six faces of a cube |
| `0x6E5620` | creates the cube map |
| `0x6C3200` | builds the caster list |
| `0x6C3280` | builds the receiver list |
| `0x6C2770` | walks a node. It ignores hidden flags and enters all levels of detail |
| `0x6C30E0` | removes an object from the lists |
| `0x6A1E70` | rebuilds the lists when the "changed" bit of the generator is set |
| `0x6D7AF0` | adds a view to a shadow map |
| `0x6AE910` | registers a generator; one can also come from a NIF file (`0x6C2CB0`), though no map uses this |

Flags of a generator at `+0x08`: bit 1 "changed", bit 2 "static", which stops redrawing. The lists contain plain pointers without reference counting.

Cube shadow maps for lamps therefore exist in the engine, with shader and material (`NiPointShadowWriteMat`, `0x6B06FB`). The game never switches them on.

## Rooms

Level: **Read in code**, **confirmed in game**.

Interiors use the engine's room system. A `RoomGroup_*` node contains `Room_*` nodes, connected by invisible `PortalWall_*` shapes. Only the rooms seen through the portals are drawn.

- `0x76D920` draws a room group. `0x76D6B0` finds the room that contains the camera.
- When the camera is in no room at all, the last known room is used.
- A shadow map must not use this system. Seen from the sun or from a lamp, the camera is outside, and only one room would be drawn.

## PC against PS3

Level: **Read in code** (PS3 program BLUS30398 for the PS3 column).

| | PC | PS3 |
|---|---|---|
| Class layout | constructor `0x5FD300` | constructor `0x5BE6E8`, same fields |
| Area | 450 × 1200 units | 450 × 1200 units |
| Size | 512 to 2048 by setting | 1024, fixed |
| Filter | 4×4 samples | same fragment |
| Casters and receivers | as above | the same |

The PC version is not poorer than the PS3 version. `ShadowDetail=1` is the PS3 setting.

## The lights of a map

Level: **Read in code**.

| Light | Shadow | Role |
|---|---|---|
| Scene sun (`[0x96C658]+0x44`) | no | sun or moon for walls, objects and characters |
| Shadow sun | yes | a copy of the scene sun, for the ground `shadow_map` only |
| Second light | no | same direction. It keeps shaded areas readable |
| ambient | – | by hour and place |
| point lights | no | lamps, fires |

Example at one hour of the day: sun strength 1.8 with a slightly warm white, second light 1.0, ambient around 0.3 / 0.25 / 0.2.

| Address | Role |
|---|---|
| `0x635050` | every update: chooses the hour slot and calls the six functions that set lights, fog and view distance |
| `0x634360` | computes the slot and the fraction between two slots |
| `0x58E040` | interpolates the angles of the sun and the moon (three keys each) |
| `0x5EB770` | returns the colours of a place for each slot |
| `0x58C220` | attaches the lights when a map is loaded |
| `0x58DB20` | adds one new object to the lights |
| `0x58C570` | removes it |
| `0x58BD9F`, `0x58C13B`, `0x58C467`, `0x58C4C8`, `0x58C548` | places where a light is told to ignore a node |

The hour slots and colours are described in [day-night-and-sky.md](../5-world/day-night-and-sky.md).

## Lamps

Level: **Read in code**; the effects were **confirmed in game**.

The night maps contain 58 point lights in total. They are `NiPointLight` objects inside the map file. The lamp manager is `[0x96C658]`; a lamp is wrapped in the class `CLightPoint` (vtable `0x868CEC`).

The light at distance `r` is:

`light = dimmer / max(1, c + l·r + q·r²)`

The lamps of the original have `c = l = 0`. The range is the distance where the divisor reaches 10 (`0x58E480`). A flicker changes the strength by about 6 %, and the flame also moves a little.

| Rule | Address | Effect |
|---|---|---|
| Scenery gets its lamps at load time, 4 at most per group node, plus those of its parents | `0x58B770` | A big ground mesh gets 4 lamps out of many. Others do not light it: the ground at the foot of a lantern can be black, with a straight border |
| A shader takes 8 lights, lamps first, then the moon | `0x6D2300` | An object with 8 lamps loses the moon |
| Characters get up to 4 lamps, by the distance of the feet, on each image | `0x58E6D0` | A character at the edge of a lamp flickers, because the flame moves. I counted 70 changes in 29 seconds |
| Movable objects share one node, so they all get all the lamps that are on | `0x58E6D0` | With many lamps on, they would pass the limit of 8 |
| Once the camera has moved by 3 m, lamps are switched on or off by distance: on within 10 m, or along the view up to 20 m | `0x58D180` → `0x58C690` | Walls and ground light up late when the player approaches |
| Lamps have no shadow | – | Light goes through walls and floors. In the castle, about half of the light of a candle reaches the other side of a wall |

All of these are limits or defects of the original. WotS3 Fixed leaves them alone. Principles that worked in my tests:

- *Black ground:* split large ground meshes into parts of moderate size, so that each part has its own four lamps.
- *Flicker of characters:* take a lamp away only 1 m beyond the distance where it was given.
- *Late lamps:* keep them all on, but then give each movable object only the lamps in reach.
- *Light through walls:* only shadow maps solve it. They are possible with the engine's cube maps, but expensive: 24 to 38 % of the graphics time at night indoors in my tests.

`0x58CC50` turns all lamps off for cutscenes and the red sequences.

## Flames, candles and markers

Level: **Read in code**.

A flame is not a light. Map files contain markers, read at `0x600E90`, which tell the game to place an effect:

| Marker | Effect |
|---|---|
| `CANDLE` | small flame and a round halo |
| `FLAME` | large flame with sparks |
| `SMOKE` | smoke |
| `TAKITUBO` | foam of a waterfall |

- The halo is a square of 18 units with additive blending, from a pool of 30 (`0x609310`, placed by `0x609150`, animated by `0x609220`).
- The flames have no distance limit. `0x600040` hides a flame only when it is outside the view.
- 23 flames have no lamp near them in the original data. They burn without lighting anything.
- In some stone lanterns the lamp is 2 to 4 units above the flame, inside the roof.
- Particles start from nothing when the map appears, and the game only pre-runs them for half a second. A brazier needs about two seconds to look complete.

## Water

Level: **Read in code** (map files).

| Kind | How it is drawn |
|---|---|
| Rivers | two layers, with a normal map and specular. No environment map. Their own light (emissive) is fixed, so they stay grey at night |
| Moats, ponds, puddles | a plane with black vertex colours. Everything visible comes from an environment cube with a daytime sky, the same by day and by night |

There is no real reflection of the scenery anywhere. The renderer tests for an environment map per surface at `0x7FF4BB`. Because water has no specular in the second kind, neither the moon nor the lamps glitter on it.

## Paper and cloth

Level: **Read in code** (map files), result confirmed in game.

The original has no translucent material. Sliding paper doors are opaque: a lit room looks dark from outside. Only the paper of lanterns has some light of its own at night. Many pale walls of the castle look like paper but are plaster.

| Surface | Geometry |
|---|---|
| Flags and banners | two sheets back to back |
| Camp curtains | one sheet, visible from both sides |

Two cheap techniques worked in my tests, with data changes only for the first:

- *Paper:* give the paper part of the door some light of its own, computed from the lamps behind it.
- *Cloth against the sun:* add a second copy of the sheet with reversed normals, blended additively. It then shows the light that falls on the other side. It needs the fog correction described in [rendering.md](rendering.md#additive-surfaces-and-square-flames).

## Lessons for extending the shadows

I extended the shadow system in experiments: real characters and buildings as casters, everything as receivers, shadows for lamps. These points cost the most time. Level: **Confirmed in game**. None of this is part of WotS3 Fixed.

- **Raw pointers.** The caster lists do not keep objects alive. A script command can destroy and recreate all movable objects of a map (`0x5845B0` → `0x5D29A0` → `0x5D8970`); 66 scene scripts use it. Any list you fill must be emptied at that moment, or the game crashes later in a random place.
- **Hidden objects.** The list builder ignores hidden flags and levels of detail. Hidden weapons and all levels of a tree cast shadows unless you filter them.
- **Faces.** Drawing front faces with a bias that follows the slope removes the light line at the foot of walls. Back faces leak by about 0.1 unit.
- **Format.** Use a 32-bit single-channel map. With half floats the steps of 0.59 units show as bands.
- **Normals.** 7 to 19 % of the vertices of the maps have a normal more than 30° away from their face. The painted light hides it; a computed shadow does not.
- **Wide map.** One map for 45 m stays soft whatever its size. Variance shadows and random sampling did not help on this content.
- **Trees.** They are drawn into the map that was opened last. With several maps, the sun or moon must come last.
- **Missing textures.** Some fence meshes have tangents but no normal map. They lose their texture as soon as they receive a shadow.
- **Cost.** Each object drawn into the shadow map costs about as much processor time as an object of the scene. A complete character is about 13 draws.

## Open questions

- Why the game has a second, unshadowed light in the same direction as the sun, instead of a stronger ambient.
- Whether other lists than the shadow lists keep pointers to destroyed objects.
- Whether the lamp rules are identical on PS3. The data are, but I did not compare the code.

## See also

- [Rendering](rendering.md)
- [Shaders](shaders.md)
- [Day, night and sky](../5-world/day-night-and-sky.md)
- [World and distances](../5-world/world-and-distances.md)
- [Models and textures](../2-files/models-and-textures.md)
- [Known defects of the PC version](../1-start-here/known-defects.md)
- [Dead ends and open questions](../8-going-further/dead-ends-and-open-questions.md)

---

Previous: [Shaders](shaders.md) · [Index](../README.md) · Next: [HUD and resolution](hud-and-resolution.md)
