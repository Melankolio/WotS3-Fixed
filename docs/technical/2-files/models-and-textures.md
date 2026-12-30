# Models and textures

[Index](../README.md) › [Files](README.md)

This page describes the model, animation and texture files: how a file is built, how textures are stored and filtered, how a character is assembled, and which traps wait for someone who converts a PS3 model or replaces textures. The game uses standard Gamebryo files, so public tools such as NifSkope and PyFFI open most of them.

## Contents

- [Files](#files)
- [Structure of a NIF file](#structure-of-a-nif-file)
- [Byte order](#byte-order)
- [Animations: .kf and .mpk](#animations-kf-and-mpk)
- [Textures](#textures)
- [Texture filtering](#texture-filtering)
- [Vertices, normals and tangents](#vertices-normals-and-tangents)
- [Material and property flags](#material-and-property-flags)
- [Characters](#characters)
- [From PS3 to PC](#from-ps3-to-pc)
- [Replacing textures](#replacing-textures)
- [Memory](#memory)
- [Physics data](#physics-data)
- [Open questions](#open-questions)
- [See also](#see-also)

## Files

Level: **Read in code**.

| Archive | Content |
|---|---|
| `Common.bra` | 704 `.nif`: maps, sky, weapons, items, objects, effects |
| `Character.bra` | 460 `.nif` (bodies, heads, accessories), 5,318 `.kf` and 154 `.mpk` (animations) |
| `GL.bra`, `US.bra`, `JP.bra`, `EU.bra` | logos, interface sprites, fonts |

| Extension | Content |
|---|---|
| `.nif` | model, with its textures inside |
| `.kf` | one animation |
| `.mpk` | pack of animations |

How to take files out of an archive: [Archives and file formats](archives-and-formats.md).

## Structure of a NIF file

All files are version 20.3.0.9. The order in the file is as follows. Level: **Read in code**.

| Part | Content |
|---|---|
| text line | `Gamebryo File Format, Version 20.3.0.9` and a line feed |
| version | u32, `0x14030009` |
| byte order | u8: 1 = little-endian, 0 = big-endian |
| user version | u32 |
| number of blocks | u32 |
| block types | u16 count, then the names with their length |
| type of each block | u16 for each block |
| size of each block | u32 for each block |
| strings | count, longest length, then each string with its length |
| groups | u32 count, then the groups |
| blocks | the data |
| footer | root blocks |

The table of block sizes is very useful. A tool can skip the blocks it does not know and copy them unchanged. When a block changes size, its entry in this table must change too.

## Byte order

The loader of the PC program (`NiStream`, around `0x6A6C10`) accepts files in both byte orders. It swaps big-endian files while loading. The message for a wrong byte order exists, but the check depends on a byte that nothing sets, `0x9A0DD8`. **Read in code.**

I loaded 274 weapon models of a PS3 version without converting the numbers, and they work. **Confirmed in game.** The numbers are not a problem. The textures can be: see [From PS3 to PC](#from-ps3-to-pc).

## Animations: .kf and .mpk

`.mpk` files are Gamebryo files with many animations. There are 154 of them, from 40 KB to 24.7 MB. The largest is `Action\RESIDENT.mpk`, with the animations that stay in memory. They are big-endian **even on PC**. Level of this section: **Read in code**.

| Block | Role |
|---|---|
| `NiControllerSequence` | one animation: name, duration, list of the bones |
| `NiTransformInterpolator`, `NiTransformData` | plain keys |
| `NiBSplineCompTransformInterpolator`, `NiBSplineData`, `NiBSplineBasisData` | compressed curves |
| `NiTextKeyExtraData` | text marks, `start` and `end` |
| `NiIntegerExtraData`, `NiBooleanExtraData` | small values |

- There is no script in these files. The events of an action (hits, sounds, effects) are in the tables of the characters, see [Characters and combat](../6-gameplay/characters-and-combat.md).
- `SeqPackPath.l` gives the file of each animation pack. The common folder is `Character/Sequence/` and the extension `.kf`.
- Bones are found **by name**. A model with other bone names does not move.

## Textures

Textures are inside the models. A `NiSourceTexture` block points to a `NiPixelData` block. Level of this section: **Read in code**.

| Archive | DXT1 | DXT3 | DXT5 | Uncompressed |
|---|---|---|---|---|
| `Common.bra` | 5,107 | 210 | 207 | 25 |
| `Character.bra` | 1,747 | 198 | 141 | 51 |

| Group | Textures | Different ones | Typical size |
|---|---|---|---|
| Maps | 2,361 | 842 | 256 to 512 |
| Characters | 2,137 | 895 | 256 to 1024 |
| Objects | 669 | | 128 to 256 |
| Weapons | 1,067 | | small |

- The same picture is often copied in several files. If you replace a texture, replace every copy.
- Most map textures, 2,157 of 2,361, have only **three mipmap levels**. Far away, the smallest level is still too large, so the ground and the roofs shimmer.
- The mipmaps of hair stop early on purpose. With more levels, the thin locks would disappear at a distance.
- Detail is uneven: about 110 pixels per metre on the maps, 600 on clothes and 1,800 on faces.

Layout of a `NiPixelData` block:

| Part | Content |
|---|---|
| pixel format | 59 bytes: format, bits per pixel, platform values, channels |
| palette | reference, normally −1 |
| number of levels, bytes per pixel | 2 × u32 |
| for each level | width, height, offset (3 × u32) |
| number of pixels, number of faces | 2 × u32 |
| pixels | all levels, one after the other |

In memory, the class has its table of functions at `0x8809D8`, the widths at `+0x54`, the heights at `+0x58`, the offsets at `+0x5C` and the number of levels at `+0x60`.

DXT blocks are 4 × 4 pixels. Small levels still take a full block. If the size of a level is wrong by one block, all the smaller levels are shifted. This happens easily with widths that are not a power of two: one texture of the characters is 192 pixels wide.

## Texture filtering

Each texture slot of a material has a filter mode. The program has a table of 12 bytes per mode at `0x9B08B8`, with the Direct3D values for reduction, enlargement and mipmaps. Level: **Read in code**.

| Mode | Meaning |
|---|---|
| 0 | nearest |
| 1 | bilinear |
| 2 | trilinear, the usual mode |
| 3 | nearest, nearest mipmap |
| 4 | nearest, mipmaps blended; five textures only |
| 5 | bilinear, nearest mipmap |

| Address | Role |
|---|---|
| `0x7E64B9` | fills the table |
| `0x7FFAB0` | reads it when a texture is set |
| `0x96846C` | default value of the anisotropy sampler state, 1 |

No mode of the original game asks for anisotropic filtering, and the maximum anisotropy stays at 1. The ground is therefore blurred at a low angle. This limit exists in the engine version, not in the files.

WotS3 Fixed adds anisotropic filtering: it writes the anisotropic value in the table for the trilinear mode and raises the maximum, 16 by default. Trees and some effects set their filters in their own `.fx` files and do not use this table.

## Vertices, normals and tangents

Level of this section: **Read in code**, by analysis of the files.

**Vertex colours.** The maps use painted vertex colours, mostly greys from 0.63 to 0.90. They hold a soft painted shadow at the foot of the walls. They are the same on the day and night maps. Water surfaces have **black** vertices with an alpha of 0.41 to 0.68: do not turn them white.

**Normals.** On the maps, 7 to 19 % of the vertex normals point more than 30° away from the real surface, mostly at the bottom of walls. For characters and weapons it is 5 to 15 %. With the original lighting this is hidden by the painted colours. It becomes visible as dark or light patches when the lighting is computed for each pixel. **Confirmed in game.**

**Tangents without a normal map.** A fence of the village, `Poor_hatake_saku_02`, has tangents in its vertex data (data flags `0x3001`) but no normal map. It is in 44 meshes of the day map and 41 of the night map. The original lighting does not care. With per-pixel lighting the program chooses a shader for a normal map that is not there, and the fence is flat brown. **Confirmed in game.** The solution is to remove the tangents from these meshes.

**Glow.** Texture slot 4 is the glow slot. A texture there ignores the light. Some night maps put the base image in this slot for the background trees, which makes them shine at night. See [Grass and flat trees](../5-world/world-and-distances.md#grass-and-flat-trees).

## Material and property flags

Frequent values. Level: **Read in code**.

| Property | Value | Meaning |
|---|---|---|
| texture flags | `0x3200` | filter mode 2 (trilinear), texture repeated |
| | `0x3500` | filter mode 5 (bilinear, nearest mipmap), texture repeated |
| alpha flags | `0x0CEC` | no blending and no test |
| | `0x12EC` | alpha test, usually with a threshold of 128 |
| vertex colour flags | `0x28` | vertex colours used by the lighting |

- Blending is on when bit 0 of the alpha flags is set. An additive surface has a destination factor of "one": `flags & 0x1E1` equals 1.
- Almost all weapons have a specular colour of 0, so their blade does not shine by itself. The first katana is an exception, with a specular of 0.35 and a gloss of 20.
- Texture transforms are only used on water.

How materials become shaders: [Shaders](../4-picture/shaders.md).

## Characters

A character is made of a body file, a head file, optional accessories and a simple shadow model. Level of this section: **Read in code**.

| Part | Remarks |
|---|---|
| body | clothes, arms and legs; three levels of detail; often separate hands |
| head | face and hair; the full level has the bones of the face, 24 for a common villager |
| accessories | glasses, masks and similar; attached to a bone |
| shadow model | `chara_sdw_1`, 386 triangles; six common shapes are shared by the characters: 1 and 2 for all humans, 3 to 6 for animals |
| hair | flat strips with an alpha test |

`Common\Character\Model\List\ModelList.l` joins the files:

| Part | Content |
|---|---|
| header | 4 × u16: number of bodies, heads, shadows and strings |
| two strings | folder and extension |
| bodies | 24 bytes each |
| heads | 16 bytes each |
| shadows | pairs of numbers |
| strings | file names |

`ModelSet` then gives a body, a head and a shadow shape to each character, **by position in the list**. If you insert a line in the middle, every following character changes. Add new lines at the end. Each line has 8 × i16; the second is the head, the third the body, the fourth the shadow shape. The program has no limit on the number of shadow shapes.

WotS3 Fixed 1.01 adds [one shadow shape for each body](../4-picture/shadows-and-lights.md#one-shadow-shape-for-each-character). The shapes and both lists are in `GL.bra`, which the game reads before `Character.bra`: a mod that replaces one of these two lists in `Character.bra` has no effect while they are there.

`JointExtra` gives extra data on the bones, such as hair and parts of clothes that swing. See [Data tables](data-tables.md) and [Content of 侍道３plus](../8-going-further/plus-content.md).

The distances at which the levels of detail change are in [World and distances](../5-world/world-and-distances.md#characters).

The short curtains at the door of shops (*noren*) are not characters but physics objects, `Obj_machi_norenA_01.nif` to `norenC`. I did not study how their movement is computed.

## From PS3 to PC

Most models are the same on the two platforms. Of the 5,882 textures of the American PS3 version, 5,861 are identical to the PC ones, byte for byte. For 侍道３plus it is 4,696 of 4,725 compared textures. Level: **Read in code**.

| Subject | What to do | Level |
|---|---|---|
| Numbers | nothing, the loader swaps them | Game |
| Textures in `NiPixelData` | nothing | Game |
| Textures in `NiPersistentSrcTextureRendererData` | convert, see below | Code |
| Tables `.b` | swap to `.l`, see [Archives and file formats](archives-and-formats.md#data-tables-l-and-b) | Code |

`NiPersistentSrcTextureRendererData` is a texture already prepared for the PS3. The American version does not use it. 侍道３plus has 116 of them, 112 in DXT1 and 4 in DXT3. The PC program stops with an access violation at `0x805096` when it meets one.

To convert:

1. Rename the block type to `NiPixelData`.
2. Remove the padding field and the platform field, which exist only in the PS3 block. Keep the number of pixels and the number of faces.
3. In the `NiSourceTexture` block, set "persist render data" from 1 to 0.
4. Correct the size of the block in the header.

The compressed pixels themselves do not change.

## Replacing textures

The method that worked in my tests, on all the maps and on the characters (**Confirmed in game**):

1. Decompress the first level, enlarge or repaint the image, and compress it in the **same format**.
2. Put the new large levels in front of the original ones, and keep the original small levels as they are. From far away the image does not change, and the colours stay right.
3. Update the list of levels, the number of pixels and the size of the block.
4. Replace the same picture in all the files that contain it.

Traps:

| Trap | Advice |
|---|---|
| Textures that repeat | enlarge them with their edges wrapped, or a line appears at each repeat |
| Atlases, several pictures in one | enlarge each cell apart, or neighbours leak into each other |
| Transparent images | extend the colour under the transparent area, or a dark border appears |
| Colour | correct the average colour to that of the original |
| Textures with one level | leave them with one level |
| Interface images | many are placed by their size in pixels. A larger file is drawn larger. See [HUD and resolution](../4-picture/hud-and-resolution.md) |
| Automatic enlargement | it can invent hair, cracks, diagonal patterns or false characters on signs. Look at each result |

Sizes: 2048 works on maps and characters. The font of the game is a texture of 1024 × 7380 and loads without a problem. I did not test 4096. Heights above 8192 are not safe on old graphics cards.

Two upscaling models gave me usable results: 4x-PBRify_UpscalerV4 by Kim2091 (CC0 1.0) and 4xFaceUpLDAT by Philip Hofmann (CC BY 4.0). Their licences cover the models. They do not give any right on the pictures of the game: do not publish the game's textures, original or enlarged.

WotS3 Fixed does not change any model or texture of the maps and characters.

## Memory

The program is a 32-bit program. The size of the textures is a real limit. Level: **Read in code** for the sizes, **Confirmed in game** for the peaks.

| Textures, decompressed from the archive | Original | Almost all enlarged, 2 to 4 times |
|---|---|---|
| `Common.bra` | 336 MB | 2,222 MB |
| `Character.bra` | 278 MB | 1,081 MB |

Only one map and its characters are loaded at the same time. With all these textures enlarged, I measured peaks of 2.4 to 2.7 GB of address space. This is more than the 2 GB that the original program can use, so it needs the "large address aware" flag, which WotS3 Fixed sets. See [Threads, memory and device](../3-program/threads-memory-device.md).

## Physics data

| File | Content | Level |
|---|---|---|
| `Common\PhysX\DynamicObjects\*.nif` | 45 models of objects that can be pushed or broken, sliding doors and curtains included | Code |
| `Common\PhysX\StaticObjects\` | fixed objects | Code |
| `Common\PhysX\DyObjList.l` | 4 bytes, then 45 records of 98 bytes that start with the name of the model | Code |
| `Common\Map\Scene\*\Collision\*.nif` | collision shapes of each map | Code |

The visible model and the collision shape are different files. A change of the visible model does not move the collision.

## Open questions

- The exact layout of the bone data in `JointExtra`, and how hair and clothes swing.
- How the movement of the curtains is computed.
- The meaning of each field of the 98-byte records of `DyObjList.l`.
- Textures of 4096 pixels.

## See also

- [Archives and file formats](archives-and-formats.md)
- [World and distances](../5-world/world-and-distances.md)
- [Shaders](../4-picture/shaders.md)
- [Characters and combat](../6-gameplay/characters-and-combat.md)
- [Data tables](data-tables.md)
- [What Way of the Samurai 3 Plus adds](../8-going-further/plus-content.md)

---

Previous: [Data tables](data-tables.md) · [Index](../README.md) · Next: [Game loop and timing](../3-program/engine-loop-and-timing.md)
