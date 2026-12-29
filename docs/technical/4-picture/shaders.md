# Shaders

[Index](../README.md) › [Picture](README.md)

The game has two families of shaders: a few `.fx` files stored in an archive, and hundreds of material shaders that the program writes itself from small HLSL fragments. This page explains both, how a material key is built, how the cache files work, and why the original PC game stutters at each new lighting.

## Contents

- [Two families](#two-families)
- [The .fx files](#the-fx-files)
- [Material shaders](#material-shaders)
- [The descriptor key](#the-descriptor-key)
- [Fragments worth knowing](#fragments-worth-knowing)
- [Constants and budget](#constants-and-budget)
- [Cache files](#cache-files)
- [The compilation stutter](#the-compilation-stutter)
- [The duplicate entry defect](#the-duplicate-entry-defect)
- [Rules for changing a shader](#rules-for-changing-a-shader)
- [Open questions](#open-questions)
- [See also](#see-also)

## Two families

Level: **Read in code**.

| | `.fx` files | Material shaders |
|---|---|---|
| Source | text files in `GL.bra` | HLSL fragments inside the program |
| Compiled by | `D3DXCreateEffect` (`0x7C0090`) | `D3DXCompileShader` (called at `0x810529`) |
| Profile | `fx_2_0` effects, with shader model 2.b and 3.0 programs | `vs_3_0` and `ps_3_0` |
| When | at start and when an effect is created | the first time a combination is drawn |
| Used for | depth of field, SpeedTree | everything else: characters, maps, objects, text, shadow maps |
| Cache | none | `*.cache` files, but not used by the original PC game |

## The .fx files

Level: **Read in code**.

`GL.bra` contains ten `.fx` files in two groups:

| Folder in the archive | Files | Used on PC |
|---|---|---|
| `Common\Shaders\Win32\Program\Scene` | `DoF.fx` | yes |
| same | `HDRScene.fx`, `Luminance.fx`, `PathThru.fx` | no call found for the HDR and luminance techniques |
| SpeedTree folder | branches, fronds, leaves, flat images and shared functions | yes |

At each start the game writes these files to the disk (`0x66ABB0`, list used at `0x66AD55`), then compiles them. Editing the files on disk is therefore useless: they are overwritten. The change has to be made in `GL.bra`. See [archives-and-formats.md](../2-files/archives-and-formats.md) for the archive format.

Compile time grows with the number of techniques. `DoF.fx` repeats a long body for each technique. Emptying the techniques that the PC never selects, while keeping their names, removes about 70 % of its compile time (**Confirmed in game**).

The leaf shaders use the `ps_2_b` profile, which has fewer instructions than the material shaders. Trees use the hardware linear fog, while materials compute their fog in the shader.

## Material shaders

Level: **Read in code**.

Almost every surface uses the material class `CColorDepthMaterial` (vtable `0x86DADC`). It is the standard Gamebryo material plus one output: the distance in a second target (see [rendering.md](rendering.md#render-targets)). `0x60AC70` places it on a whole tree of nodes.

```mermaid
flowchart LR
  A[Shape: lights, textures, fog, shadows] --> B[Descriptor: 4 numbers]
  B --> C{In memory?}
  C -- yes --> G[Draw]
  C -- no --> D{In the cache file?}
  D -- yes --> G
  D -- no --> E[Assemble the fragments into one HLSL text]
  E --> F[Compile: tens of milliseconds]
  F --> G
```

| Address | Role |
|---|---|
| `0x672B60` | creates the shader of a shape (virtual function `+0x4C` of the material) |
| `0x695970` | vertex program for a descriptor |
| `0x6965B0` | pixel program for a descriptor |
| `0x698EF0` | assembles the pixel program |
| `0x670AA8` | looks a fragment up by name |
| `0x6708CB` | writes the final text: constants, functions, main body |
| `0x66EB10` | writes a readable description between comment marks into the text |
| `0x676270` | adds a text fragment |
| `0x810501` | compile flags: the shader's own flags combined with `[0x9B0A5C]` |

If a fragment is missing, the assembly fails without a safe exit. The case I met: an animated texture (which needs `TexTransformApply`) on an object drawn into a shadow map. In the original game no such object casts a shadow, so this only matters when you add casters.

## The descriptor key

Level: **Read in code** (key names and cache content).

The key of a program is its descriptor: four 32-bit numbers, written as text in the cache as `XXXXXXXX-XXXXXXXX-XXXXXXXX-XXXXXXXX`. Its content follows from the light, texture and shadow state of the surface. Two bits are identified exactly; the other rows are only known to change the key:

| Information in the key | Remarks |
|---|---|
| Base texture present | bit `0x100` of the first number of a pixel key |
| Per-pixel lighting | bits `0x6` of the first number of a pixel key |
| Vertex colours, how they are used | |
| Alpha test and its function | |
| Extra maps: normal, gloss, glow, environment | |
| Number of directional lights and point lights | one program per combination, up to 8 lights per object |
| Specular | |
| Shadow received from a directional light | `DirShadow` |
| Shadow map per point light | `SHADOWMAPFORLIGHT` (`0x67551C`), never used by the game |
| Skinning, instances | vertex keys |
| Fog type | |

**The key does not contain the shader text.** If a fragment is modified in the program, old cache entries still match and still run the old code.

A light that reaches a surface changes its key. This is why a lamp, a torch or a flash of light can trigger a compilation.

## Fragments worth knowing

Level: **Read in code** unless noted.

| Fragment | Text at | Behaviour |
|---|---|---|
| `PositionToDepthNormal` | `0x86D9DC` | writes `1 − z/w` into the second target |
| `TransformPosition` | `0x871F00` | vertex position in the world |
| `TransformNormal` | `0x87B388` | vertex normal in the world |
| Light | `0x874878` | one light: attenuation, diffuse and specular. It multiplies the result by a shadow value that is left at 1 for lamps |
| Shadow lookup, `ps_3_0` | `0x86B730` | 4×4 percentage-closer filter, with a fade at the edge of the map |
| Shadow lookup, `ps_2_0` | `0x86CA38` | 2×2 bilinear |
| Shadow write | `0x86D178` | depth into colour, for the shadow map |

**Hard specular edge.** The light fragment cuts the specular part to zero as soon as the surface turns away from the light. Diffuse light fades to zero at that point, but a broad specular does not. On clothes with a wide, weak specular this draws a visible border. The principle of a fix is to fade the specular over the last degrees instead of cutting it. This is a limit of the original; WotS3 Fixed does not change it.

**Fog.** The fragment text contains two distances, spherical (real distance) and planar (distance along the view axis). The key chooses with `FogRange`, which the game leaves off. Fog is therefore planar: an object at the edge of the screen is a little less foggy than the same object in the centre.

**Specular of the second sun light.** A map is lit by two directional lights with the same direction, and only one receives the shadow. See [shadows-and-lights.md](shadows-and-lights.md#the-lights-of-a-map).

## Constants and budget

Level: **Read in code**.

A typical lit pixel program uses at most about 400 instructions, constants up to `c58` out of 224, 6 texture samplers out of 16 and 14 temporary registers out of 32. There is room for a longer shadow filter or one more texture.

Global constants are shared by all shaders and set by name with `0x6C2250`. The depth of field uses these:

| Name | Role |
|---|---|
| `gvDoFSampleParam` | strength and exponents |
| `gfDoFZNear`, `gfDoFZNearScale` | near blur range |
| `gfDoFZFar`, `gfDoFZFarScale` | far blur range |
| `gvDoFColorScale`, `gvDoFMonoColor`, `gvDoFColorOffset` | scene tint, ignored by the PC technique |

Sending constants is the most expensive part of drawing one object: 17 to 22 % of the main thread in my measurements (**Confirmed in game**).

## Cache files

Level: **Read in code**, behaviour confirmed in game.

The engine can save compiled programs, one file per material and profile, named `material_profile_DX9.cache`. The original PC game never does: the folder it should use is never set (see the next section). Once the folder is set, these files appear in `Common/Shaders/Win32`:

| File | Content |
|---|---|
| `ColorDepthMaterial_vs_3_0_DX9.cache` | vertex programs of the scene |
| `ColorDepthMaterial_ps_3_0_DX9.cache` | pixel programs of the scene |
| `FontCustomMaterial_*` | text |
| `NiDirShadowWriteMat_*` | drawing into the sun shadow map |
| `NiPointShadowWriteMat_*` | drawing into lamp shadow maps; never needed by the original scenes |

A file is a sequence of entries read until the end, with no count.

| Address | Role |
|---|---|
| `0x7E8550` | gives a material its cache object (`NiD3DGPUProgramCache`, constructor `0x807370`) |
| `0x676BA0` | returns the cache folder; empty in the original |
| `0x961EAC` | setting: load the cache (1) |
| `0x961EAD` | setting: save each new program at once (1) |
| `0x961EAE` | setting: also write a readable debug file (1) |
| `0x676B50` | writes a descriptor as text |
| `0x82EC60` | reads one entry |
| `0x82A9D0` | tests whether a key is already known |
| `0x806EC0` | reads the code of an entry |
| `0x807AB0`, `0x82D7F0` | insert a new program, write it to the file |
| `0x82F500` | frees the memory of an entry |

`DoF.fx` and the tree shaders are in none of these files.

## The compilation stutter

Defect of the PC version. Level: **Confirmed in game**, cause **read in code**.

Loading and saving the cache are both switched on, but the folder is never given: `0x676BA0` returns an empty text. No file is read, none is written. The original PC game therefore compiles every combination of lights, textures and fog again, in the middle of play, each time it is started. The first walk through a town at night, with lanterns and torches, is a series of short freezes. The PS3 disc ships ready-made caches of this kind; the PC version ships none.

Principle of the fix, used in WotS3 Fixed:

1. return an existing folder name, so that the engine keeps its cache, and switch the debug file off;
2. at the first start, ask for each known key once, with the material's own functions `0x695970` and `0x6965B0`. This takes about one minute, only once. A key that is already in the cache costs one lookup.

The list of keys contains only numbers. It contains no game shader. The programs are compiled by the game on the player's computer.

## The duplicate entry defect

Latent defect of the engine code. Level: **Read in code**, reproduced in my tests. It cannot happen in the original, which has no cache. It matters as soon as the cache is switched on.

If a cache contains the same key twice, the reader wants to skip the code of the second entry. It calls the "seek" function of the file object. For this kind of file (`NiProphetFile`, vtable `0x85C51C`) that function is empty (`0x82CFF0`: it only returns). The reader then takes compiled code for the next entry. The result is a crash or an endless white screen at start.

A player can cure it by deleting the `.cache` files. The principle of the fix is to always read the code, even when it is not needed (test at `0x806F9D`). WotS3 Fixed includes it.

## Rules for changing a shader

1. After any change of a fragment, delete the `ColorDepthMaterial` caches. Delete the shadow-writing caches too if the change concerns positions. Without this, the test means nothing, because the old programs still run.
2. Never delete the `.fx` files instead: they are not caches.
3. Keep the meaning of the key. Two surfaces with the same key must be able to share one text.
4. The same fragments are used for the interface, the shadow maps and the scene. A projection without perspective has a zero column in its matrix: protect every division.
5. Some programs declare only the view matrix, others only the combined view and projection matrix.

## Open questions

- The exact bit layout of the four numbers beyond the bits listed above.
- Which scenes, if any, were meant to use the HDR shaders.
- What writes a duplicate entry into a cache in practice.

## See also

- [Rendering](rendering.md)
- [Shadows and lights](shadows-and-lights.md)
- [Models and textures](../2-files/models-and-textures.md)
- [Archives and file formats](../2-files/archives-and-formats.md)
- [Threads, memory and device](../3-program/threads-memory-device.md)
- [Known defects of the PC version](../1-start-here/known-defects.md)

---

Previous: [Rendering](rendering.md) · [Index](../README.md) · Next: [Shadows and lights](shadows-and-lights.md)
