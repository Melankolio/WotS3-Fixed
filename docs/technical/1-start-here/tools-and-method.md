# Tools and method

[Index](../README.md) › [Start here](README.md)

This page explains how to repeat the research: which public tools I used, how to unpack and rebuild the archives, how to go from something seen in the game to an address, how to compare with the PS3 version, and the mistakes that cost me the most time.

## Contents

- [Levels of proof](#levels-of-proof)
- [Public tools](#public-tools)
- [Unpacking an archive](#unpacking-an-archive)
- [Small scripts worth writing](#small-scripts-worth-writing)
- [From a symptom to an address](#from-a-symptom-to-an-address)
- [Watching the running game](#watching-the-running-game)
- [Comparing with the PS3 version](#comparing-with-the-ps3-version)
- [Changing the program](#changing-the-program)
- [Testing](#testing)
- [Traps](#traps)
- [Credits](#credits)
- [See also](#see-also)

## Levels of proof

| Level | Meaning |
|---|---|
| **Confirmed in game** (`Game` in tables) | seen or heard in the running game, or recorded there with a trace |
| **Read in code** (`Code`) | read in the machine code or in the data files, but not checked by playing |
| **Assumption** | a reasoned guess. Do not build on it without checking |

Reading code tells you what a function does, not whether the game ever calls it. Several "obvious" causes turned out to be dead code. Whenever a claim matters, get it to the first level.

## Public tools

| Tool | Use |
|---|---|
| [QuickBMS](https://aluigi.altervista.org/quickbms.htm) by Luigi Auriemma | extract `.bra` archives |
| [NifSkope](https://github.com/niftools/nifskope) | open `.nif` and `.kf` files, look at models and textures |
| [dojima](https://github.com/tcoppex/dojima) by tcoppex | convert models of Way of the Samurai 3 and 4 to glTF |
| [DKDave/Scripts](https://github.com/DKDave/Scripts) | QuickBMS and Noesis scripts for many games |
| [x32dbg](https://x64dbg.com/) | debugger for a 32-bit program |
| Python with `pefile` and `capstone` | read and disassemble the program from scripts |
| [vgmstream](https://github.com/vgmstream/vgmstream) | listen to and convert game audio |
| [Xdelta 3](https://github.com/jmacd/xdelta) by Joshua MacDonald | publish a change without publishing the game file |
| RPCS3 | run the player's own PS3 copy, to compare |

A disassembler with a graphical view (Ghidra, IDA) is comfortable but not required: everything here was done with small scripts and a debugger.

## Unpacking an archive

This QuickBMS script handles both archive layouts, because it reads the packed size from the header of each file:

```
comtype deflate
idstring "PDA\0"
get VER long
get INFO_OFF long
get FILES long
goto INFO_OFF
for i = 0 < FILES
    get DUMMY longlong
    get ZSIZE long
    get SIZE long
    get NAMESZ short
    get FLAGS short
    get OFFSET long
    getdstring NAME NAMESZ
    savepos TMP
    goto OFFSET
    get HSIZE long
    get HZSIZE long
    goto TMP
    math OFFSET += 0x10
    if SIZE == HZSIZE
        math OFFSET += 5
        log NAME OFFSET SIZE
    else
        clog NAME OFFSET HZSIZE SIZE
    endif
next i
```

The `+= 5` skips the header of a stored deflate block. It concerns six small files, see [the trap](../2-files/archives-and-formats.md#the-trap-stored-blocks).

Do **not** put files back with QuickBMS: rebuild the archive, as explained in [Rebuilding an archive safely](../2-files/archives-and-formats.md#rebuilding-an-archive-safely). And never publish extracted files: they belong to the game.

## Small scripts worth writing

Each of these was used every day. Mine are in the [`tools`](../../../tools/README.md) folder, with a page that says what each one does.

| Script | What it does |
|---|---|
| disassemble | prints a range of code from a virtual address |
| callers | lists every `call` or `jmp` whose target is a given address |
| references | lists every place where a 4-byte address appears, in code and in data |
| strings | finds ASCII and UTF-16 strings, and gives their address |
| RTTI | finds a class name (`.?AV…`), then its descriptor, its vtable and its methods |
| archive rebuild | see above; must give back an identical file when nothing changes |
| table converter | turns a PS3 table into a PC table and back, field by field |
| script disassembler | turns a `.sx` file into text and back, identical to the byte |
| save viewer | shows and changes named fields of a save |

RTTI is the best starting point. The program keeps its class names, so the vtable of `CMilesSource`, of a menu or of a camera can be found in a minute.

## From a symptom to an address

1. **Describe the symptom exactly**: where, when, how often, and whether the PS3 version does it too. Half of the reported "bugs" exist on PS3 as well, or are intended.
2. **Find an anchor.** A string (file name, command name, format such as `%s.sx`), a class name, a known constant (30.0, 250.0, a colour), or an imported function (`XInputGetState`, `Direct3DCreate9`).
3. **Go up** with callers and references until you reach something you recognise.
4. **Find the data**: which global pointer, which offset. Note the field and look for everything that writes to it.
5. **Predict** something you have not seen yet, then check it in the running game.
6. **Change one thing** and test again. If a fix works for a reason you do not understand, you have not found the cause.

For a crash, start with the minidump. The game writes one (`WayOfTheSamurai3_<date>.dmp`) in its own folder. The exception address and the stack usually name the system at once.

## Watching the running game

All of these only read the memory of the game, unless noted.

| Method | Good for |
|---|---|
| Read memory from another process, starting from a [main pointer](overview.md#main-global-pointers) | current map, hour, character states, list of lights |
| Breakpoint that logs and continues (x32dbg) | who calls a function, how often, with which values |
| Hardware breakpoint on write | who changes a value. Very effective, limited to four |
| Small debugger of your own | logging thousands of events without the cost of a graphical debugger |
| Direct3D 9 calls logged during two frames | order of the passes, render targets, render states |
| Sampling the instruction pointer | where the time goes; where a frozen game is stuck |

Notes:

- The game pauses when its window loses focus. A trace must be started with a key while the game is in front, or by a program that needs no focus.
- Never place a software breakpoint on bytes you have not proved to be code. The compiler puts jump tables between functions; a breakpoint there corrupts the table and the game closes.
- Start the game through Steam, or with a file `steam_appid.txt` holding `427510` next to the program while you debug. Remove it afterwards.

## Comparing with the PS3 version

The PS3 version is the reference: when PC and PS3 differ, the PC is usually wrong.

- The same C++ code was compiled for both. A function found on one side can be found on the other through its strings, constants and order of calls.
- PS3 code is big-endian PowerPC 64. An address in the program is the file offset plus `0x10000`. The Miles library inside it uses its own table of contents pointer (`0x139AF84`), different from the one of the game (`0x138AFA0`). With the wrong one, every constant is wrong.
- Data files can be compared directly once the byte order is swapped. Most tables are identical, which quickly clears the data and points to the code.
- For a mathematical function (sound law, colour curve), running the original function in a small emulator and comparing thousands of values is more reliable than reading it.

You need your own copy of the PS3 version. This documentation does not explain how to obtain or decrypt one.

## Changing the program

- **Compare before you write.** Check the fingerprint of the whole file, then the original bytes of each place.
- **Small change in place** when the new code fits. Otherwise replace the first bytes by a jump to new code in a section added at the end of the file.
- Before you replace instructions by a jump, make sure that no other jump lands in the middle of the bytes you overwrite.
- Keep the x87 stack and the flags as you found them. The game uses x87 floating point everywhere, with values left on the stack between two instructions.
- The free space at the end of `.text` (from about `0x859490` to `0x85A000`) is small.
- When a section is added, update the number of sections, the image size and the checksum.
- Publish differences, not game files.

## Testing

- Keep the original files in a separate folder that no tool ever writes to, with their SHA-256.
- Work on copies. Install only a version that was built from the originals by a script, so that it can be rebuilt.
- After each build, list every byte that differs from the original and check that each one is expected.
- A calculation can often be tested outside the game: load the bytes of the new function in a small program, call it with random values and compare with the expected result.
- For image changes, take two pictures at the same place, hour and weather. The day advances and changes the light within seconds; see [Day, night and sky](../5-world/day-night-and-sky.md).
- When a change alters a shader, use an empty shader cache. Otherwise the game may show the old one, and the test proves nothing.

## Traps

| Trap | Consequence |
|---|---|
| Editing the `.fx` files on disk | no effect, the game rewrites them from `GL.bra` at each launch |
| Re-importing with QuickBMS | the old size and CRC stay in the file header, and the game can crash at `0x64F992` |
| Relying on the table of a `.bra` for the packed size | 16 bytes too many or too few, depending on the archive |
| Counting frames as if they were time | right at 30 images per second only; see [Game loop and timing](../3-program/engine-loop-and-timing.md) |
| Taking an unread field for a used one | many table fields are never read by the PC program |
| Testing two changes at once | you do not learn which one worked |
| Trusting a function name of a library | on PC, several Miles functions exist but do nothing |

## Credits

Two of the changes against the crash during name entry come from [wardite](https://github.com/nathan-baggs/wardite), by Nathan Baggs. Details: [Threads, memory and device](../3-program/threads-memory-device.md).

## See also

- [Overview](overview.md)
- [Archives and file formats](../2-files/archives-and-formats.md)
- [Dead ends and open questions](../8-going-further/dead-ends-and-open-questions.md)

---

Previous: [Known defects of the PC version](known-defects.md) · [Index](../README.md) · Next: [Archives and file formats](../2-files/archives-and-formats.md)
