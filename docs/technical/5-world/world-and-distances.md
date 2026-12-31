# World and distances

[Index](../README.md) › [World](README.md)

This page describes the places of the game, how a map is chosen and loaded, what limits the view (camera, fog, objects, characters, trees), and how trees and grass are stored. The short version: the maps are small, about 100 to 200 m from end to end, and most distance limits are data or constants shared with the PS3 version. They are design choices for a console, not faults of the port.

## Contents

- [Units and axes](#units-and-axes)
- [Places](#places)
- [InfoData.l](#infodatal)
- [Loading a place](#loading-a-place)
- [Collision, castle variants and markers](#collision-castle-variants-and-markers)
- [Rooms and visibility](#rooms-and-visibility)
- [Camera](#camera)
- [What disappears, and at which distance](#what-disappears-and-at-which-distance)
- [Map objects](#map-objects)
- [Characters](#characters)
- [Objects that can be pushed](#objects-that-can-be-pushed)
- [Cost of the distance limits](#cost-of-the-distance-limits)
- [Fog](#fog)
- [Trees: SpeedTree](#trees-speedtree)
- [Grass and flat trees](#grass-and-flat-trees)
- [Open questions](#open-questions)
- [See also](#see-also)

## Units and axes

**10 units are 1 metre.** Level: **Read in code** (measured on the models). A futon is 21 × 14 units, a door 15 × 25, a barrel 10 high, a character 17.4 to 17.8 high, the first sword 9.1 long. The same scale gives consistent results on all maps.

The vertical axis of the maps is y. Tree files use z as the vertical axis: their y is the opposite of the z of the map.

## Places

The game has eight regions. Each one has a day place and a night place, with **two separate map files**. Two regions also have a rain place, used for battles. Level of the table: **Read in code**.

| Region | Name | Day | Night | Rain | Folder in `Common\Map\Scene\` |
|---|---|---|---|---|---|
| 0 | Kuchihagahara, the battlefield | 4 | 25 | 17 | `S3_battlefield_01` |
| 1 | Takatane Village | 5 | 21 | | `S3_hinson_01` |
| 2 | Omiki Town | 6 | 19 | | `S3_machi_01` |
| 3 | Castle Amana | 7 | 20 | 18 | `S3_castle_01` |
| 4 | The road | 8 | 24 | | `S3_kaido_01` |
| 5 | The Guard Gate | 9 | 23 | | `S3_sekisyo_01` |
| 6 | Castle Minori | 10 | 22 | | `S3_yamasiro_01` |
| 7 | The Posting Station (*syukuba*) | 28 | 29 | | `S3_syukuba_01` |

- The model files end in `_d` (day) and `_n` (night). Place 17 has its own model, `S3_battlefield_01_rain.nif`. Place 18 uses the **day** model of the castle.
- Place 27 is `OP\OP_01.nif`, an opening scene. It uses the rain sky.
- Places 0 to 3, 11 to 16 and 26 are test maps. Their names are still in the tables, and several of their models are still in `Common\Map\Scene\Test\`.
- `0x54B040` turns a region number into a place number: the night place if the hour is in the night period, the day place otherwise. It never chooses the rain place. **Read in code.**
- The object at `[0x96AC78]` holds the current place record at `+4`; `0x549BB0` returns its number. **Read in code.**

Sizes, computed from the map files. "Playable" is the greatest distance between two points a character can reach. "View" is the length of a free line of sight at eye height, typical and longest. Level of the table: **Read in code**.

| Map | Scenery (m) | Playable (m) | View, typical / longest (m) |
|---|---|---|---|
| Battlefield | 128 × 138 | 133 | 33 / 147 |
| Village | 142 × 167 | 151 | 23.5 / 159 |
| Town | 140 × 148 | 128 to 133 | 17 / 133 |
| Castle | 170 × 182, night 170 × 203 | 199 | 14.5 / 150 |
| Road | 125 × 149 | 132 | 22 / 120 |
| Guard Gate | 174 × 194 | 150 | 26.5 / 166 |
| Castle Minori | 146 × 154 | 138 | 21 / 143 |
| Posting Station | 75 × 104 | 100 | 10 / 87 |

The castle map is 46.5 m high. Its floors are at 80, 144 and 214 units, and the top at 274.

## InfoData.l

`Common\Map\InfoData.l` (2,246 bytes) lists the regions and the places. It is loaded by the function that starts at `0x54C210`. The PS3 file `InfoData.b` has the same values in big-endian. Level of this section: **Read in code**.

The file starts with two u16 (1, then the number of regions, 8). Then come the regions, a u16 with the number of places (30), and the places.

| Region record, 10 bytes | Type | Meaning |
|---|---|---|
| `+0` | u16 | region number |
| `+2` | u16 | day place |
| `+4` | u16 | night place |
| `+6` | u16 | rain place, or 0xFFFF |
| `+8` | u16 | id of the name in the text table |

In the file, a place is its number (u16) followed by the record below. In memory the record is `0x48` bytes and is found with `0x54BE50`.

| Place record, `0x48` bytes in memory | Type | Meaning | Level |
|---|---|---|---|
| `+0x00` | u16 | map model, an id of `ModelList.l` | Code |
| `+0x02` | u16 | sky dome model: 1 = normal, 31 = rain | Code |
| `+0x04` | u16 | second sky model: 32 = rain clouds, 0xFFFF = none | Code |
| `+0x06` | u16 | always 0xFFFF | Code |
| `+0x08` | u16 | forest, an entry of `SpeedTreeList.l`, or 0xFFFF | Code |
| `+0x0A` | u16 | 0, except 1 for places 15 and 17. Meaning unknown | Code |
| `+0x0C` | u16 | shadow model, `*_d_shadow.nif` | Code |
| `+0x0E` | u16 | collision, probably an entry of `CollisionList.l` | Assumption |
| `+0x10` | u16 | probably the paths of the characters | Assumption |
| `+0x12` | u16 | sound emitters, `*_Sound.nif`, or 0xFFFF | Code |
| `+0x14` | u16 | 0 to 5. Meaning unknown | Code |
| `+0x18 + 12 × period` | 3 floats | fog: far distance, depth `p`, density `c` | Code |

The Posting Station has no forest and no sound emitters.

Other small tables in the same folder: `ModelList.l` (id and file name of 43 models), `SpeedTreeList.l`, `CollisionList.l`, `ConnectData.l`, `PositionData.l` and `HDRParam.l`. The last one is loaded by the function at `0x54B550` and I found nothing that uses its content.

## Loading a place

- The day map and the night map are never swapped on the spot. The version is chosen when the player enters a place, from the game clock. That is why the clock waits at 17:59 and 5:59: see [Day, night and sky](day-night-and-sky.md). **Read in code.**
- The map file is read as a whole. Textures are inside it. Most Direct3D textures and buffers of a map are created while the map loads, on another thread. **Read in code.** See [Threads, memory and device](../3-program/threads-memory-device.md).
- In my tests a change of place takes a little over one second, with 0.2 to 0.4 s without a new image. **Confirmed in game.**
- In the original game, short freezes also come from shader compilation. The function at `0x676BA0` should return the folder of the shader cache. It returns nothing when the byte at `0x9A0EC8` is 0, so compiled shaders are not kept. **Read in code.** WotS3 Fixed gives the folder back, and the freezes at each new lighting are gone. **Confirmed in game.** See [Shaders](../4-picture/shaders.md).

## Collision, castle variants and markers

- Collision is not the visible model. `Collision\S3_<map>.nif` holds the shapes, and small `.l` tables next to it list the objects of each variant (`_d`, `_n`, `_open`, `_close`). **Read in code.**
- The castle has several object tables: `S3_castle_d`, `_n`, `_open`, `_close` and `_event`. They only differ by the doors that are open or closed. The choice is made at `0x54B0D0` from the state of the story. **Read in code.**
- Some castle windows are closed on the day map and open on the night map. **Read in code** (compared in the files).
- Map models hold text markers in `NiStringExtraData` blocks. `0x600E90` reads them and creates the effects at the same position. **Read in code.**

| Marker | Effect created |
|---|---|
| `CANDLE` | small flame and a halo |
| `FLAME` | brazier or torch |
| `SMOKE` | column of smoke |
| `TAKITUBO` | foam at the foot of a waterfall |

The pools of these effects are fixed: 30 candles, 10 braziers and 10 columns of smoke per place. **Read in code.** A mod that adds markers must stay below these numbers.

## Rooms and visibility

The maps use the room and portal system of Gamebryo (`NiRoomGroup`, `NiRoom`, `NiPortal`), mostly inside buildings. Outside, the only test is the view frustum. **Read in code.**

Scenery that is not under a `NiLODNode` has no distance limit. It is drawn up to the far plane, when it is in the frustum. **Read in code.** Terrain, walls, roofs and most buildings are in this case, so distant buildings do not pop. Small objects placed on them do.

The order in which opaque objects are drawn is on the [Rendering](../4-picture/rendering.md) page.

## Camera

Level of the table: **Read in code**, except where noted.

| Item | Value |
|---|---|
| Camera manager | `[0x969A5C]`; `0x40FCB0` returns the current camera, `0x40FCD0` a pointer to its data at `+8` |
| Near distance, `+0x4C` | 0.1 unit (constant at `0x85C5D0`) |
| Far distance, `+0x50` | 1000 at creation (constant at `0x85C5CC`), then replaced at each frame by the far value of the fog table |
| Far distance by day | 700 units; castle 970; battles in the rain 400 in the morning, 700 at noon and 390 in the evening |
| Far distance at night | 600 units |
| Setter | `0x40F490`, called by the fog update |
| Field of view | 80° **horizontal**, about 50.5° vertical in 16:9 (**Confirmed in game**, by measuring the frustum) |

The far plane therefore cuts the view at 70 m on most maps, 97 m at the castle and 60 m at night. The fog is opaque before or at that distance, so the cut itself is not visible.

Useful fields of the Gamebryo objects:

| Object | Offset | Content |
|---|---|---|
| `NiAVObject` | `+0x18` | parent |
| | `+0x2C`, `+0x50`, `+0x5C` | local rotation, translation, scale |
| | `+0x60`, `+0x84`, `+0x90` | world rotation, translation, scale |
| | `+0xA8` | flags; bit 0 = hidden |
| `NiNode` | `+0xB0`, `+0xB6` | children, number of children |
| `NiCamera` | `+0xEC` to `+0xF8` | frustum: left, right, top, bottom |
| | `+0xFC`, `+0x100` | near, far |

In the world rotation of a camera, column 0 is the direction of the view, column 1 is up and column 2 is right. Level: **Read in code**. Wide screens are covered in [HUD and resolution](../4-picture/hud-and-resolution.md).

## What disappears, and at which distance

| Element | Original limit | Transition | Where the limit is | Level |
|---|---|---|---|---|
| Far plane | 60 to 97 m | hidden by the fog | `InfoData.l` | Code |
| Fog | opaque at 22 to 97 m | gradual | `InfoData.l` | Code |
| Small map objects | 10 to 82 m, set for each object | fade | map model | Code |
| Characters, detail | 2.5 m and 6 m | direct swap | `0x41D490` | Code |
| Characters, hidden | 30 m, sometimes 25 m | fade | `0x41D490`, scripts | Code |
| Objects that can be pushed | 22 m | fade | double at `0x85FC30` | Code |
| Trees | full detail to 20 m, flat image from 40 m | cross-fade | `0x54EAEF` | Code |

The game code and the tables give the same limits on PS3 (**Read in code**). They show more on PC, because the image is sharper. In a 4K image, a character that vanishes at 30 m is still about 130 pixels high (computed).

WotS3 Fixed does not change these limits. Since 1.01, only the character you play is an exception: it always keeps its full model. See [Characters](#characters).

## Map objects

Furniture, tools, crates and other small objects are under a `NiLODNode`. Its first level is the object and its second level is an **empty node**. There is no simplified model: the object is drawn or it is not.

When the map loads, `0x4091B0` walks through the scene and replaces each `NiLODNode` with a class made by the developers, `RangeFadeNode`. Level of this section: **Read in code**.

| Address or field | Role |
|---|---|
| `0x408F90` | builds one `RangeFadeNode` from a `NiLODNode`; keeps only the first child |
| `0x409230` | constructor; the object is `0xE8` bytes |
| `0x409370`, `0x409550` | update: distance test and fade |
| `0x409248` | writes the default limit |
| `0x4090E4` | writes the limit that comes from the map file |
| `+0xDC` | **square** of the maximum distance |
| `+0xE0` | current opacity, 0 to 1 |
| `+0xE4` | state of the fade |

The distance is measured from the camera to the centre of the object, once per frame, for each object. Because `NiLODNode` is replaced, a general change of the Gamebryo LOD function (`0x6AD8E0`) has no effect on the maps.

Distance of the first hidden object, and median, computed from the files (**Read in code**):

| Map | Shortest limit (m) | Median limit (m) |
|---|---|---|
| Battlefield | 19.5 | 46.9 (32.1 in the rain) |
| Village | 18.4 | 36.7 (34.7 at night) |
| Town | 13.6 | 39.2 (29.1 at night) |
| Castle | 12.9 | 38.3 (27.1 at night) |
| Road | 12.7 | 34.7 |
| Guard Gate | 20.9 | 39.7 |
| Castle Minori | 10.0 | 44.1 |
| Posting Station | no limited object | |

**Principle of a change:** give `+0xDC` a very large value in the constructor and skip the write at `0x4090E4`. The objects then never fade out. In my tests this removes the pop completely. **Confirmed in game.**

## Characters

The character manager is at `[0x969A7C]`. Each character model has up to three levels of detail. Level of the table: **Read in code**.

| Address or field | Role |
|---|---|
| `0x41D490` | default limits: 25, 60 and 300 units (stored as squares: 625, 3600, 90000) |
| `0x41D4D0` | sets the three limits and squares them |
| `+0x64`, `+0x68`, `+0x6C` | the three squared limits in the manager |
| `0x41DFD0` | update of the levels; first comparison at `0x41E0B0` |
| `0x41E200` | variant used in another game mode |
| `0x424E70` | shows or hides the character with a fade |
| `0x57B0B0` | script function that changes the limits |
| `0x57EFD9` | automatic choice: fewer than 20 characters gives (0, 150, 300), more gives (0, 100, 250) |

| Level | Distance | What is drawn |
|---|---|---|
| 0 | up to the first limit | full model |
| 1 | up to the second limit | reduced body, hands and face |
| 2 | up to the third limit | strongly reduced |
| hidden | beyond | nothing |

As an example, a common villager has a body of 2,468, 1,429 and 656 triangles, and a face of 1,364, 316 and 166. Only the full face has all its bones. One character needs about 13 draw calls. **Read in code.**

**Principle of a change:** make the update use a distance of zero for the level choice and for the visibility test. Characters then keep their full model and never fade out. **Confirmed in game.**

**The character you play (defect of the original).** The outfits of the hero have a single level, but an unlocked villager or story character has three, and the update treats the played character like any other. The medium model replaces the full one as soon as the camera is 2.5 m away, so nearly always. The squared distance is stored at `0x41E0AA` (head and body) and `0x41E2EA` (hands). The principle of the fix: store 0 there when the dword at `+0x04` of the character is 1, the value of the player. It is fixed in WotS3 Fixed 1.01 (**Confirmed in game**).

## Objects that can be pushed

Crates, buckets, breakable doors, door curtains and other physics objects are handled apart. Level: **Read in code**.

| Address | Role |
|---|---|
| `0x5DB280` | creates the manager: 200 slots of `0x24` bytes |
| `0x5DCC70` | update, called once per frame at `0x5D4B6D` |
| `0x5DD0D8` | compares the distance with 220 units (double at `0x85FC30`) |
| `0x5DD0E3` | conditional jump of that test, bytes `75 25` |
| `0x5DA9A0`, `0x5DABB0` | fade in and fade out |

Beyond 22 m the object fades, then it is no longer drawn. The double at `0x85FC30` is shared with other code: change the jump, not the constant.

**Objects at the wrong place (defect of the original).** The model of an object is created at the origin of the map, then follows its physical body, but not while that body sleeps (test at `0x5C5F95`). A body that sleeps from the start leaves its model at the origin. At the castle, this puts a door and a jar in the middle of the bridge. Principle of the fix: when a body is placed (`0x5C4F22`, `0x5C5015`), let the model follow for the next 30 steps, asleep or not. With every body reported asleep on purpose, 66 models out of 66 were misplaced at the castle without the fix. With it there was one, still falling, 35 cm off. **Confirmed in game.** Repaired in WotS3 Fixed since 1.03.

`Common\PhysX\DyObjList.l` lists 45 kinds of objects: a header of 4 bytes, then 98 bytes for each, starting with the name of the model. It has no distance field. Their models are in `Common\PhysX\DynamicObjects\` and have 12 to 924 triangles. An object between the camera and the hero is made transparent on purpose.

## Cost of the distance limits

I removed all the limits above at once in a heavy scene with 24 characters. The time per frame rose from about 4.0 to 6.2 ms on a recent PC. **Confirmed in game.** Characters were the main part (1.5 ms), objects took 0.65 ms and trees almost nothing.

The engine sends one draw call for each triangle strip (`0x7EBA60`, `0x7EBDB7`), so the number of objects costs more than the number of triangles. The index format limits one mesh to 65,535 vertices. **Read in code.**

## Fog

### The table

Each place has three floats for each of the four [periods of the day](day-night-and-sky.md#periods-of-the-day): the far distance, a depth `p` and a density `c`. Level: **Read in code**.

- start = far × (1 − p)
- full = start + far × p / c
- between the two, the fog grows in a straight line with the depth.

`c` is the strength of the fog at the far distance. With `c` = 1 the fog is opaque exactly at the far plane. With `c` above 1 it is opaque before. Below 1 it never becomes opaque.

Results of the original table, in metres. "Hidden" is the share of the colour of an object replaced by fog at 25, 40 and 60 m. Level: **Read in code** (computed).

| Places | Period | Starts | Opaque | Hidden at 25 / 40 / 60 m |
|---|---|---|---|---|
| Ordinary maps | morning | 0 | 41 | 61 / 98 / 100 % |
| | noon | 19 | 70 | 12 / 41 / 80 % |
| | evening | 14 | 61 | 23 / 55 / 98 % |
| | night | 0 | 22 | 100 / 100 / 100 % |
| Castle | morning | 0 | 97 | 26 / 41 / 62 % |
| | noon | 19 | 97 | 8 / 27 / 53 % |
| | evening | 14 | 97 | 13 / 31 / 55 % |
| | night | 0 | 22 | 100 / 100 / 100 % |
| Battles in the rain (17, 18) | morning | 0 | 24 | 100 / 100 / 100 % |
| | noon | 0 | 23 | 100 / 100 / 100 % |
| | evening | 0 | 30 | 83 / 100 / 100 % |

The night values are the same for every place of the file. The night fog and the morning fog are the reason why distant scenery is often invisible, whatever the draw distance.

### The code

| Address | Role | Level |
|---|---|---|
| `0x635050` | update of everything that depends on the hour | Code |
| `0x6348F0` | reads the table, mixes two periods, sets the camera and the fog | Code |
| `0x549A60` | gives the fog colour, taken from the sky | Code |
| `0x7EF100` | stores `c` in the fog property (`+0x88`) and `1/c − 1` (`+0x84`) | Code |
| `0x7F7080` | turns the property into Direct3D start and end values | Code |
| `0x56C500`, `0x584870` | script functions that change the fog of a scene | Code |

The fog property also has the far distance at `+0x7C`, the range at `+0x80` and the depth at `+0x1C`.

The colour is an animation stored in the sky dome, read with the same hour as the sky. Typical values (red, green, blue from 0 to 1, **Read in code**): morning 0.75, 0.93, 1.0; noon 0.75, 0.92, 1.0; evening 0.91, 0.52, 0.10; night 0.01, 0.03, 0.04. In the rain it is a grey, 0.34, 0.36, 0.36.

### Behaviour worth knowing

- The fog uses the depth of the view, not the true distance. An object at the edge of the screen is less foggy than the same object in the centre, so it can appear when the camera turns. The shader text has an option for a radial fog, and the game does not use it. **Read in code.**
- Trees use the fixed fog of Direct3D 9 with the same values. **Read in code.**
- The fog is disabled on the sky dome and on the clouds. The ring of distant hills has no fog property at all. **Read in code.** From the high windows of the castle, these hills therefore stand out clearly above an empty foggy area. **Confirmed in game.**
- Additive effects such as flames also receive the fog colour. A flame in the fog then shows the square of its image. The lighter the fog, the clearer the square. This is an original defect. **Confirmed in game.** The principle of the fix is to use a black fog colour for additive surfaces, those whose alpha flags have a destination factor of "one".

## Trees: SpeedTree

The game uses SpeedTreeRT 4.1. **Read in code** (strings and classes of the program). The files are in `Common\Map\Scene\<map>\SPT\`.

| File | Content | Level |
|---|---|---|
| `*.spt` | one tree or grass model | Code |
| `*.stf` | placement of all the trees of a map, plain text | Code |
| `kiL.nif` | copy of each `.spt` of the map, used by the PC version | Code |
| `texL.nif` | leaf, grass and flat-image textures, used by the PC version | Code |
| `kiB.nif`, `texB.nif` | the same for PS3; present on PC but not read | Code |
| `Common\Map\Scene\SpeedTree\SpeedWind.ini`, `SpeedWind2.ini` | wind | Code |

**Trap:** a changed `.spt` file has no effect alone. The game reads the copy in `kiL.nif`. **Read in code.**

`Common.bra` holds 35 `.spt` and 18 `.stf` files. Seven `.stf` files are used, one for each map except the Posting Station; the others belong to test maps. A `.stf` file is a list of groups. Each group starts with the model name, a seed, a size, a variance and a count. Then each tree has seven numbers: position (3), angles (3) and scale. Level: **Read in code**.

Two traps for modders, both **Read in code**:

- a badly formed line makes the reader loop for ever;
- two groups that use the same `.spt` file crash at `0x777954`. The first group removes the model from a table and the second one no longer finds it.

### Level of detail

| Address | Role | Level |
|---|---|---|
| `0x54EAEF` | sets near = 200, far = 400 and slope = 0.005, at each frame | Code |
| `0x78F8BE` | default values, 300 and 1000. They are always overwritten | Code |
| `0x78ED10`, `0x78EF78`, `0x78F083` | level of each tree and state of each cell | Code |
| `0x7B7570`, `0x7B7A40`, `0x7B7F40` | update of the three states: visible, hidden, in transition | Code |
| `0x54D34E` to `0x54D366` | the four drawing calls: leaves, fronds, branches, flat images | Code |

The level is `1 − (distance − near) × slope`, limited to the range 0 to 1. Up to 20 m a tree has all its leaves. From 20 to 40 m it loses branches and leaves progressively. From 40 m its cell is drawn as flat images that face the camera. The change is a cross-fade of 30 frames.

Beyond the far distance a tree is no longer updated. If one raises only part of these limits, distant trees keep a frozen shape. **Confirmed in game.** To keep full trees everywhere, the near and far values and the test of the cells must be changed together.

A tree that hides the hero also fades, through the same transition state. The fade is counted in frames in the original game (`0x7B83B1`, `0x7B841C`); WotS3 Fixed makes it depend on time.

### Wind and bark

- The wind is read from the two `.ini` files and driven by the real clock, not by the game clock. **Read in code.**
- The bark is a texture of 128 × 256 pixels repeated about 4 times around the trunk and 6 to 12 times along it. The repetition is visible on large trunks. **Confirmed in game.** The repeat counts are inside the `.spt` file, in the section with number 50000, which describes the texture layers of each branch level. **Read in code.**

## Grass and flat trees

- Rice, susuki grass and tufts are SpeedTree models made of fronds only (`Obj_com_kusa*.spt`). **Read in code.**
- Other tufts are ordinary flat meshes of the map: 24 in the town, 90 on the road, 100 in the castle, 109 at the Guard Gate, 133 in Castle Minori. The village has 65 susuki, 116 patches of rice and 181 tufts. Their images share one atlas per map. **Read in code.**
- The trees of the background, beyond the playable area, are flat panels with a photo-like DXT1 texture of 512 pixels. **Read in code.** On some night maps their texture is also in the glow slot, so they look too bright in the dark: battlefield, town, road and post station. The night maps of the other places do not have this. **Confirmed in game.**

If you want to replace the flat trees, here is what I learned from my tests (**Confirmed in game**):

- two crossed panels show a vertical line where they cut each other;
- one panel per tree that turns towards the camera looks better;
- panels at the same depth flicker, so give each panel of a group a slightly different depth;
- check the foot of each trunk against the ground, because the original panels are sunk or floating in places.

## Open questions

- The meaning of the fields `+0x0A` and `+0x14` of a place record.
- The exact role of `ConnectData.l` and `PositionData.l`. From their names, the links between places and the arrival positions (**Assumption**).
- The purpose of `HDRParam.l`, loaded and apparently unused.
- Which scripts change the fog, scene by scene.

## See also

- [Day, night and sky](day-night-and-sky.md)
- [Models and textures](../2-files/models-and-textures.md)
- [Rendering](../4-picture/rendering.md)
- [Shadows and lights](../4-picture/shadows-and-lights.md)
- [Game loop and timing](../3-program/engine-loop-and-timing.md)
- [Known defects of the PC version](../1-start-here/known-defects.md)

---

Previous: [HUD and resolution](../4-picture/hud-and-resolution.md) · [Index](../README.md) · Next: [Day, night and sky](day-night-and-sky.md)
