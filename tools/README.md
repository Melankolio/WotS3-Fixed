# Research tools

These are the small scripts I used to study Way of the Samurai 3 on PC. What they helped to find is in the [technical documentation](../docs/technical/README.md). They are not needed to play or to install the fix.

## Before you start

- **Python 3.12 or later, 64-bit.** Most scripts need nothing else. The ones in `program` need `capstone` and `pefile`, and `pitchcmp.py` needs `numpy` and `soundfile`: `pip install capstone pefile numpy soundfile`.
- **Your own game files.** No file of the game is included. Work on copies, never on the installed files.
- **Three environment variables** say where your files are: `WOTS3_EXE` is the path of the game program, `WOTS3_FILES` the folder where you extracted `Common.bra` and `JP.bra`, and `WOTS3_TABLES` the folder of the tables to compare with `tblconv.py`.
- Each script explains its use at the top of the file.
- The addresses inside the scripts are those of the original Steam program. The tools that read the running game also work with the fix, but a few addresses may differ.

## `program`: reading the game program

| Script | Use |
|---|---|
| `x86dis.py` | disassembles from an address to the end of the function |
| `run.py` | disassembles ranges of a given length |
| `callers.py` | lists the direct calls to a function |
| `refs.py` | lists the places where an address is written |
| `raw.py` | searches the code for bytes |
| `rtti.py` | from a C++ class to its table of functions |
| `imp.py` | lists the imported libraries |

See [Tools and method](../docs/technical/1-start-here/tools-and-method.md).

## `game`: watching the running game

These attach to the game or start it. Save your game first.

| Script | Use |
|---|---|
| `crashcatch.py` | notes each exception, with the registers and the stack |
| `watchbyte.py` | finds which code writes to an address |
| `d3dtrace.py` | notes the creation of textures and render targets |
| `culltrace.py` | notes the Direct3D calls of two frames |
| `shadowdump.py`, `shadowlist.py` | state of the shadows, and the objects that cast them |
| `camdump.py` | cameras, and any object found by the name of its class |
| `lightdump.py` | lights of the map |
| `roomdump.py` | rooms of the map |

See [Rendering](../docs/technical/4-picture/rendering.md), [Shadows and lights](../docs/technical/4-picture/shadows-and-lights.md) and [Threads, memory and device](../docs/technical/3-program/threads-memory-device.md).

## `files`: archives, models, tables, saves

| Script | Use |
|---|---|
| `brapack.py` | replaces or adds files in a `.bra` archive |
| `nifio.py`, `nifhdr.py` | read a `.nif` model block by block, list its types of blocks |
| `niftexcheck.py` | finds the meshes that would show without their texture |
| `shadercache.py` | lists the programs of a shader cache |
| `tblconv.py`, `tblschemas.py` | convert the tables of the PS3 version to the PC format |
| `tblwiden.py` | writes a PC table in the wider format of 侍道３plus |
| `savetool.py` | shows and changes a save. Always keep a copy of your saves |

See [Archives and formats](../docs/technical/2-files/archives-and-formats.md), [Models and textures](../docs/technical/2-files/models-and-textures.md), [Data tables](../docs/technical/2-files/data-tables.md) and [Saves](../docs/technical/6-gameplay/saves.md).

## `scripts`: story and characters

| Script | Use |
|---|---|
| `sxtool.py` | reads and writes `.sx` scripts |
| `sxdec.py` | turns a `.sx` script into readable text |
| `asconv.py`, `asdump.py`, `asdis.py` | convert, list and disassemble the scripts of the characters |
| `plusnav.py` | prepares a save that leads to a given scene |
| `plusmap.py` | draws the map of the story events: conditions, choices, effects |

See [.sx scripts](../docs/technical/7-scripts/scripts-sx.md), [NPC scripts](../docs/technical/7-scripts/scripts-npc.md) and [Events and parameters](../docs/technical/7-scripts/events-and-parameters.md).

## `audio`: music and 3D sound

| Script | Use |
|---|---|
| `bgmloop` (Go) | adds the loop points to the music of `Sound.bra` |
| `oggloop.py` | the same for one Ogg file |
| `x3dsim.py` | compares the left and right volumes given by the PC and PS3 orientations |
| `pitchcmp.py` | measures the difference of pitch between two sounds |

See [Audio](../docs/technical/3-program/audio.md).

## Licence

MIT License: you may reuse, change and share these tools, as long as you keep the credit to Melankolio. See [rights and licences](../LICENSES.md).
