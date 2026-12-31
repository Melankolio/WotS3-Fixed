# Archives and file formats

[Index](../README.md) › [Files](README.md)

The game keeps almost all of its data in seven `.bra` archives. This page describes that container byte by byte, the map of the folders inside, and every file format found so far, with a pointer to the page that explains the content.

## Contents

- [The .bra archive](#the-bra-archive)
- [Rebuilding an archive safely](#rebuilding-an-archive-safely)
- [What is where](#what-is-where)
- [Formats at a glance](#formats-at-a-glance)
- [Sound banks](#sound-banks)
- [soundDb.l](#sounddbl)
- [Streams: Ogg Vorbis](#streams-ogg-vorbis)
- [Data tables: .l and .b](#data-tables-l-and-b)
- [Models and animations: .nif, .kf, .mpk](#models-and-animations-nif-kf-mpk)
- [Font](#font)
- [Trees: .spt and .stf](#trees-spt-and-stf)
- [Shaders and shader caches](#shaders-and-shader-caches)
- [PS3 container: CPK](#ps3-container-cpk)
- [Open questions](#open-questions)
- [See also](#see-also)

## The .bra archive

Level of this section: **Read in code**, and checked on all 20,330 entries of the seven original archives. All numbers are little-endian.

### Header, 16 bytes at offset 0

| Offset | Type | Meaning |
|---|---|---|
| `+0x00` | 4 bytes | `PDA` and a zero byte |
| `+0x04` | u32 | version, always 2 |
| `+0x08` | u32 | offset of the table, which runs to the end of the file |
| `+0x0C` | u32 | number of files |

### Table entry, variable length

| Offset | Type | Meaning |
|---|---|---|
| `+0x00` | u32 | looks like a Unix time (December 2008 in `Common.bra`, December 2015 in `Sound.bra`); zero in the language archives. Level: Assumption |
| `+0x04` | u32 | unknown; almost always different from one file to the next; zero in the language archives |
| `+0x08` | u32 | stored size, see the two layouts below |
| `+0x0C` | u32 | size once unpacked |
| `+0x10` | u16 | length of the name field, a multiple of 4 |
| `+0x12` | u16 | flags: 33 everywhere, except 32 for 87 of the 88 entries of `Sound.bra`; meaning unknown |
| `+0x14` | u32 | offset of the file block |
| `+0x18` | bytes | path with backslashes; if there is room, a zero byte and then leftover bytes. Cut the name at the first zero |

### File block

At the offset given by the table: a header of 16 bytes, then one raw deflate stream (no zlib header, window bits -15).

| Offset | Type | Meaning |
|---|---|---|
| `+0x00` | u32 | size once unpacked |
| `+0x04` | u32 | size of the packed data |
| `+0x08` | u32 | CRC-32 of the unpacked data, or 0 |
| `+0x0C` | u32 | `0x01250006`, `0x00180006` or `0x00000006` |
| `+0x10` | bytes | raw deflate stream |

### Two layouts

| Archives | Stored size in the table | CRC-32 | Last header word | Entries |
|---|---|---|---|---|
| `Common.bra`, `Character.bra`, `Sound.bra` | packed size **+ 16** | real | `0x01250006`, one `0x00180006` in `Sound.bra` | contiguous |
| `US.bra`, `EU.bra`, `JP.bra`, `GL.bra` | packed size | 0 | `0x00000006` | contiguous |

An extractor that relies on the table therefore cuts 16 bytes off one of the two families. Read the packed size in the **file header** instead: it is right in both cases.

### The trap: stored blocks

Six files do not shrink, so their deflate stream holds a single "stored" block. For these, the packed size in the file header equals the unpacked size, but the real stream has **5 more bytes** (the header of the stored block). The table holds the true length: stream + 16.

| Archive | Files |
|---|---|
| `Common.bra` | `Common\AI\ZakoPos\battlefield_ZakoPos.l`, `sekisho_ZakoPos.l`, `syukuba_ZakoPos.l` |
| `Character.bra` | `Common\Character\Action\EventDatabase.bin`, `EventSequenceList.bin`, `SeqPackPath.l` |

A tool that takes "packed size = unpacked size" to mean "copy the bytes as they are" damages these six files.

### Reading side in the program

| Address | Role | Level |
|---|---|---|
| `0x64D640` | opens an archive and adds it to the search list; 13 calls | Code |
| `0x64F002` | end of the reading of a block | Code |
| `0x64F992` | Huffman decoding loop of inflate; the place where a damaged archive crashes | Code |

### The reader of sound tracks and stored blocks

Sound tracks are read 4,096 bytes at a time, through a window of 32 KB. This reader has two defects with stored blocks:

- **The window fills in the middle of a stored block.** `0x64F002` marks the block as finished before it checks. If the read stops exactly there, the next one takes sound data for the header of a new block. Result: a crash at `0x64F992`, or the end of the track is cut. 27 tracks of `US.bra` and 27 of `JP.bra` have a stored block that crosses a limit of the window, and none in `Sound.bra`.
- **A stored block ends and others follow.** `0x64F018` always sends the window back to its start. The compressed blocks that follow copy from the window, so they copy from the wrong place: noise in the rest of the track. This must be done for the last block only, as the program already does after a compressed block.

**Confirmed in game**: the crash happens in the long final scene of one ending. To check the repair, the reader of the running game was compared with zlib on every track of `US.bra` and `JP.bra` that holds a stored block, 507 and 411: all correct. With the first repair alone, 18 tracks of `US.bra`, all sound effects of scenes, were still wrong. Repaired in WotS3 Fixed since 1.03. My tools still never write new stored blocks.

## Rebuilding an archive safely

- QuickBMS extracts everything with a short script (see [Tools and method](../1-start-here/tools-and-method.md)).
- QuickBMS re-import (`-w -r`, or `-w -r -r` to append) writes the new data but does **not** update the 16-byte file header. The size and CRC stay those of the old file. With a shorter music file, the game crashed at `0x64F992`. **Confirmed in game.**
- The safe way is to rebuild the archive: write each block with its own header, recompute sizes, offsets and CRC, then write the table. Unchanged blocks can be copied as they are. Archives rebuilt this way load without trouble, whatever the size of the new files. **Confirmed in game.**
- Always force real compression (level 6 or more), so that no new stored block appears.
- A good self-test: rebuild without any change and compare. The result must be identical to the original, byte for byte.

## What is where

Level: **Read in code** (tables of the original archives). In the language archives, the first folder is `US`, `JP`, `FR` or `GE`.

| Archive | Folder | Files | Content |
|---|---|---|---|
| `Common.bra` | `Common\AI\` | 19 | combat AI, paths, starting positions of soldiers |
| | `Common\Accessory\`, `Item\`, `Skill\`, `Weapon\`, `UI\` | | tables and models, see [Items, shops, rewards](../6-gameplay/items-shops-rewards.md) and [Data tables](data-tables.md) |
| | `Common\Debug\` | 26 | leftovers of the development tools; `Debug\Map\MapList.l` is still used as the list of maps |
| | `Common\Event\` | 106 | models used by scenes |
| | `Common\Map\Scene\S3_*\` | | maps: `_d` day, `_n` night, `_rain`, `_Sound` (sound emitters), `Collision\`, `SPT\` (trees) |
| | `Common\Map\Scene\S3_BG\` | 9 | sky and far background |
| | `Common\Map\Scene\Test\`, `SpeedTree_test\` | 30 | test maps left in the game |
| | `Common\PhysX\` | 105 | movable and breakable objects |
| | `Common\Script\Start.sx` | 1 | table of story phases, see [Scripts: .sx](../7-scripts/scripts-sx.md) |
| | `Common\Tosei\` | 7 | part-time jobs and mini-games |
| | `Common\Transition\` | 4 | placement and definition of NPCs |
| `Character.bra` | `Common\Character\Model\` | 133 | characters; `Part\` holds 326 body and outfit parts |
| | `Common\Character\Action\` | 14 | lists of actions and animations |
| | `Common\Character\Sequence\Action\`, `Event\`, `Facial\` | 5,318 | single animations |
| | `Common\Character\Sequence\Pack\` | 154 | animation packs |
| `Sound.bra` | `Common\Sound\` | 3 | `mapPk.l`, `sePk.l`, `soundDb.l` |
| | `Common\Sound\Stream\MP3\BGM\` | 70 | music. The folder is still called MP3, the files are Ogg |
| | `Common\Sound\Stream\MP3\` | 15 | long effects of the part-time jobs |
| `US.bra`, `JP.bra` | `Sound\Stream\MP3\` | 2,987 | streamed voices; plus `EVENT\` (1,007) and `MA\` (257) |
| | `Sound\charPk.l` | 1 | short voices kept in memory |
| `US`, `JP`, `EU` | `Font\`, `GameText\`, `NPCName\`, `Item\`, `Skill\`, `Weapon\` | | texts |
| | `Script\` | about 400 per language | scenes, shops, partner |
| | `Transition\` | 783 | NPC scripts, see [Scripts: NPC bytecode](../7-scripts/scripts-npc.md) |
| | `UI\` | 26 | menu pictures and their layout table `UI\UV\UIChipUVMT.l` |
| `GL.bra` | `Common\Shaders\Win32\Program\Scene\` and `SpeedTree\` | 10 | shader sources |
| | `<language>\LangSprites.nif`, `UI\LogoUI.nif` | 8 | title menu sprites and logos |

French and German have no voices of their own: they use the English ones.

## Formats at a glance

| Extension | Content | Status |
|---|---|---|
| `.bra` | archive | fully described above |
| `.nif`, `.kf` | Gamebryo models, textures and animations, version 20.3.0.9 | public tools read them |
| `.mpk` | animation pack: a NIF file with big-endian content | structure known |
| `.l` | either a data table or a sound bank | 22 tables described, see [Data tables](data-tables.md) |
| `.sx` | compiled scene script, starts with `TH00` | grammar fully known, see [Scripts: .sx](../7-scripts/scripts-sx.md) |
| `.bin` | lists of actions and animations | structure known |
| `.spt`, `.stf` | SpeedTree model, placement of trees | placement partly known |
| `.ogg` | stream | standard Ogg Vorbis with a private comment |
| `.fx` | HLSL source | plain text |
| `.cache` | compiled shaders kept by Gamebryo | structure known, see [Shaders](../4-picture/shaders.md) |
| `.ol`, `.nff` | PhysX test file, debug font | not studied |

## Sound banks

`mapPk.l`, `sePk.l` and `charPk.l` hold short sounds that stay in memory. Level: **Read in code**.

| Field | Type | Meaning |
|---|---|---|
| flag | u32 | 0 for `mapPk`, 1 for `sePk`, 2 for `charPk` |
| count | u32 | 35, 171 and 488 sounds |
| then, for each sound | | |
| name | 32 bytes | name without extension |
| size | u32 | size of the data |
| data | bytes | a complete Ogg file |
| padding | 0 to 3 bytes | the next entry starts on a multiple of 4 |

The PS3 banks (`.b`) have the same structure in big-endian, with MP3 data.

## soundDb.l

`Common\Sound\soundDb.l` (303,260 bytes) describes every sound of the game. It holds no audio. It is made of five sections one after the other, each a `u32` count followed by fixed-size records. Level: **Read in code**. All 6,900 records are identical on PC and PS3, apart from the byte order.

| Section | Records | Size | Content | Type byte |
|---|---|---|---|---|
| 1 | 300 | 40 | sound effects | 1 |
| 2 | 1,673 | 44 | scene voices, `EVENT/…` | 4 |
| 3 | 42 | 64 | ambient sounds, `amb_*` | 0 |
| 4 | 4,560 | 44 | character voices | 2 |
| 5 | 325 | 44 | 71 tracks `BGM/…` (type 3) and 254 scene tracks `MA/…` (type 5) | 3, 5 |

| Offset | Type | Meaning | Level |
|---|---|---|---|
| `+0x00` | 32 bytes | name | Code |
| `+0x20` | u16 | id | Code |
| `+0x22` | u8 | gain in tenths; 0 = silent | Code |
| `+0x23` | u8 | random pitch variation, in tenths | Code |
| `+0x24` | u8 | type, see above | Code |
| `+0x25` | u8 | number of plays; 0 = endless | Code |
| `+0x26` | u8 | 1 = streamed from disk, 0 = from a bank | Code |
| `+0x27` | u8 | priority, see [Sound](../3-program/audio.md#how-many-sounds-at-once) | Code |
| `+0x28` | u16 | nearest distance (types 0 and 4). In section 5: volume group, 0 music, 1 effects, 2 voices | Code |
| `+0x2A` | u16 | farthest distance (types 0 and 4) | Code |
| `+0x2C` | 16 bytes | section 3 only: name of the emitter in the map, `SND_*` | Code |
| `+0x3C` | u8 | section 3 only: random delay before the next play | Code |
| `+0x3D` | u8 | section 3 only: periods of the day in which the sound plays when the state byte `+0xB8` of the game state is 0. Bits 1, 2, 4 and 8 stand for periods 0 to 3 | Code |
| `+0x3E` | u8 | the same mask, used when that byte is not 0 | Code |

How these fields are used is on the [Sound](../3-program/audio.md) page.

## Streams: Ogg Vorbis

Standard files. The program reads two Vorbis comments (**Read in code**, `0x666C56` and `0x666CAC`):

| Comment | Format | Meaning |
|---|---|---|
| `BUFFERSIZE` | number | bytes once decoded: samples × channels × 2 |
| `LOOPDEFS` | `start,end` | loop points in samples; none of the original files has it, which is why music does not loop on PC |

## Data tables: .l and .b

PC tables end in `.l`, PS3 tables in `.b` ("little" and "big"). Both have the same size and order; only the 16-bit and 32-bit numbers are swapped. Some 32-bit fields are already little-endian on PS3. There is no common header: each table has its own counters, records and strings. Strings are ASCII or UTF-16. Level: **Read in code**, on 22 tables converted and compared byte for byte. The list is in [Data tables](data-tables.md).

The lists of `Common\Character\Action\` (`SequenceList.bin`, `ActionList.bin`, `EventSequenceList.bin`, `SeqPackPath.l`) are simple: a u16 id, a length byte and an ASCII name.

## Models and animations: .nif, .kf, .mpk

- Header text `Gamebryo File Format, Version 20.3.0.9`. The byte after the version number gives the byte order: 1 = little, 0 = big.
- The PC program accepts big-endian files: it swaps them while loading. Models taken from the PS3 version load as they are. **Confirmed in game.** The check that would refuse them depends on a byte at `0x9A0DD8` that nothing ever sets (**Read in code**).
- Textures are inside the models (`NiPixelData`). Some models of 侍道３plus use `NiPersistentSrcTextureRendererData` instead, a PS3-only layout that has to be converted first.
- `.mpk` files are ordinary NIF files that hold many animations, with big-endian content even on PC. They contain no script.

Details: [Models and textures](models-and-textures.md).

## Font

Level: **Read in code**. The font files are the same size in the four languages.

| File | Layout |
|---|---|
| `Font\FontDatabase.l` | u16 number of letters, u8 height of a cell (32 on PC, 36 on the American PS3 version), u8, u32, then 8 bytes per letter: u16 Unicode code, u16 x, u16 y, u8 width, u8 zero |
| `Font\FontTexture.nif` | one DXT3 texture, 1024 × 7380, pixels from byte 252 |

The accented letters of French and German were drawn separately and added at the end of the texture. They are smaller and sit one or two pixels too high. This is one of the [known defects](../1-start-here/known-defects.md).

## Trees: .spt and .stf

`.spt` files are SpeedTree 4.1 models. A `.stf` file places them on a map. `SPT\tex*.nif` holds their textures. See [World and distances](../5-world/world-and-distances.md).

## Shaders and shader caches

`GL.bra` holds readable HLSL sources. The game writes them to `Common\Shaders\Win32\` **at every launch**, so editing the files on disk has no effect: the archive must be changed. **Confirmed in game.** See [Shaders](../4-picture/shaders.md).

## PS3 container: CPK

The PS3 versions store their files in a CRIWARE CPK archive: a `CPK ` header followed by a big-endian `@UTF` table with the columns `DirName`, `FileName`, `FileSize`, `ExtractSize` and `FileOffset`. Public tools read it. Folder names are the same as on PC, which makes comparison easy.

This documentation does not explain how to copy or decrypt a PS3 disc.

## Open questions

- Meaning of the second word of a table entry, of the flags (32 or 33), and of the values `0x0125` and `0x0018` in the file header.

## See also

- [Overview](../1-start-here/overview.md)
- [Data tables](data-tables.md)
- [Tools and method](../1-start-here/tools-and-method.md)

---

Previous: [Tools and method](../1-start-here/tools-and-method.md) · [Index](../README.md) · Next: [Data tables](data-tables.md)
