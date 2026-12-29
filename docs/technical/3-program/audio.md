# Sound

[Index](../README.md) › [Program](README.md)

The game logic for sound is the same C++ code on PS3 and PC. What changed is the layer under it: the PS3 uses the Miles Sound System, while the PC version replaces Miles with a small library called `ProphetLite`, built on XAudio2 2.7 and X3DAudio 1.7. Most sound defects of the PC version come from what that replacement does not do. This page gives the architecture, the addresses, the rules used to start, place and stop a sound, and the differences measured between the two platforms.

## Contents

- [From script to speaker](#from-script-to-speaker)
- [Sound types and rules](#sound-types-and-rules)
- [How many sounds at once](#how-many-sounds-at-once)
- [3D sound](#3d-sound)
- [Ambient sounds](#ambient-sounds)
- [Music](#music)
- [Fades](#fades)
- [Functions](#functions)
- [Structures](#structures)
- [Device and threads](#device-and-threads)
- [PC and PS3 compared](#pc-and-ps3-compared)
- [Defects and their fix](#defects-and-their-fix)
- [Open questions](#open-questions)
- [See also](#see-also)

Unless a line says otherwise, everything on this page was **read in code**, in the original PC program for the PC side and in the American PS3 program (BLUS30398) for the PS3 side.

## From script to speaker

```mermaid
flowchart LR
  A[Scripts, animations, menus] --> B[Sound manager<br/>0x96C844]
  B --> C[Sound database<br/>0x96C850]
  B --> D[Sample or stream object]
  D --> E[Wrapper with the Miles functions<br/>set volume, position, loop count]
  E --> F[ProphetLite voice, 128 slots<br/>0x97625C]
  F --> G[XAudio2 source voice]
  G --> H[Mastering voice]
```

1. The caller gives an id. The database returns the record described in [soundDb.l](../2-files/archives-and-formats.md#sounddbl).
2. The manager checks the mute bits, then looks for a free place.
3. A sample (from a bank) or a stream (from disk) object is created. On PC a sample starts one frame later, a stream is opened by another thread.
4. Every frame, the manager updates positions, volumes and fades.

## Sound types and rules

Volume at start: `volume = clamp(group volume × gain / 10, 0, 1)`.

| Type | Content | Distances (near / far) | Priority | Level |
|---|---|---|---|---|
| 0 | ambient sounds | from the record (`+0x28`, `+0x2A`) | 30 (river 35, rain 100) | Code |
| 1 | effects | 50 / 120, fixed in the program | 40 (`info_*` 100) | Code |
| 2 | character voices | 50 / 120, fixed in the program | 70 | Code |
| 3 | music | not placed in 3D | 100 | Code |
| 4 | scene voices | from the record | 0 | Code |
| 5 | scene tracks (`MA`) | not placed | | Code |

- Distances are in world units; 10 units are one metre (see [World and distances](../5-world/world-and-distances.md)). Internally the PC stores them divided by 10, then multiplies them back.
- A sound attached to an object is not started at all when it is 250 units or more from the listener (the program tests the squared distance against 62,500).
- Pitch: each play may vary by ± the record value. On PS3 the base pitch is 0.91875, which only compensates 44.1 kHz files on a 48 kHz output: I measured the same final pitch on both platforms.
- Volume options: 0 to 10 in the menu, 8 by default. Each group has its own volume; see [Structures](#structures).
- Voices are muted when the window is inactive or minimised, or when the Steam overlay is open. The byte at `0x97810C` holds the overlay state (written by `0x6688E0`).

## How many sounds at once

| Limit | Value | Where |
|---|---|---|
| Samples | 32 places | created at `0x5F7860`, the number 32 is at `0x5F7887` |
| Streams | 5 | tested at `0x5F83B0` |
| XAudio2 voices | 128 | table at `0x97625C`; never the real limit |

When all places are taken (`0x5F82D0`), the manager cuts the **first** sound, in starting order, whose priority is **strictly lower** than the new one. It cuts only one. If there is none, the new sound is dropped without any message. The PS3 has the same limits and the same rule.

In a 12-minute recording of voice activity, played in various places, the limit was reached 96 times and ambient sounds held about three quarters of the places. During fights, sounds other than ambient ones never used more than 18 places. So the limit costs a few ambient sounds, not sword hits. Level: **Confirmed in game** for the counts.

A normal sound gives its place back on the frame after it ends. There are two exceptions: a finished ambient sound keeps its place until the hero leaves its range, and no place is given back during a global fade.

## 3D sound

The listener is the camera. The structure given to X3DAudio is at `0x96C7E8`: forward vector at `0x96C7EC`, up vector at `0x96C7F8`. The z axis is reversed between the game and X3DAudio.

| Point | PS3 (Miles) | PC (X3DAudio) |
|---|---|---|
| Gain with distance | 1 up to the near distance, then `near / distance` | `near / distance` as well |
| Beyond the far distance | silent | ignored: still audible up to 250 units |
| Record gain | counted once below the near distance, twice beyond it | counted once |
| Up vector of the listener | the real one | always (0, 1, 0), so left and right are wrong when the camera looks down |
| Stereo law | speakers at ±45° plus a virtual rear one, then a power curve | linear: left + right = 1 |
| Sound in front, left / right | 0.962 / 0.962 | 0.5 / 0.5 (about 5.7 dB lower) |
| Sound at the side | 1 / 0.27 | 1 / 0 |
| Sound behind | about 7 dB lower than in front | same as in front |
| Stereo file placed in 3D | mixed to mono first | both channels are added: 6 dB too loud |
| Doppler, cones, reverb | none | none |

- Most files are mono, but 11 effects and 13 scene voices are stereo and are placed in 3D (`amb_bell2`, `horseshoe`, `shell`, `rest1`, `work_finish` and others).
- The game registers its own distance curve through the Miles-like function `0x5F61A0`. On PC that function only stores the pointer: nothing calls it back.
  This is why the far distance has no effect on PC.

## Ambient sounds

The model `S3_*_Sound.nif` of each map holds named emitters (`SND_*`). Section 3 of `soundDb.l` links each name to a sound.

Each frame, for each emitter (`0x5F4390`, then `0x5F41E0`):

1. Read the period of the day (0 to 3) and the state byte `+0xB8` of the game state, and test the matching mask of the record.
2. Outside the range (`+0x2A`): stop the sound and draw a new random delay, up to `+0x3C` seconds, counted in game steps (30 per second).
3. Inside the range: count the delay down, then start the sound if a place is free.
4. When the period no longer matches: stop the sound. A sound that is asked to finish by itself receives a random loop count from 1 to 5 instead (`0x5F448C`). **This has no effect on PC**: the XAudio2 voice was created with an endless loop, and the count is only read when a voice ends.

The rain (id `0x29`, 41 in decimal) follows the camera.

## Music

- Each area has a day track and a night track. The choice is made at `0x5F5BD0`.
- Requests go through a small command queue read by `0x5F4CE0`. A command is 20 bytes: sound handle, kind (4 = start, 5 = fade out), a flag, target volume, duration.
- When the track changes, the current handle becomes the previous one (`0x5F51B0`), the old track fades out (`0x5F5261`) and the new one starts (`0x5F9E60`).

| Id | Track | Loops on PS3 |
|---|---|---|
| 0, 1, 2 | main theme, two ending themes | no |
| 3 to 8 | battlefield, village, castle, town, fort, road | yes |
| 9 | night | yes |
| 10 | evening | no |
| 11, 12, 13 | normal battle, boss, last battle | yes |
| 14 | menu | yes |
| 15 | title screen | no |
| 16 to 23 | scene themes | no |
| 1512 and above | other scene music | only 1512 |

**Looping.** On PS3 the loop count of the record is passed to Miles, and 0 means endless over the whole file. On PC the start function (`0x668100`) loops only if the wrapper asks for it, or if the Ogg file has a `LOOPDEFS=start,end` comment. No original file has one, so the eleven tracks that should loop stop at the end. Adding the comment is enough to repair them. **Confirmed in game.** Changing the loop byte of the record alone has no effect on PC. **Confirmed in game.**

## Fades

A fade has a start volume, a target, a duration and an elapsed time. The PC computes `volume = start + elapsed × (target - start)` (`0x5F6439`): the division by the duration is missing. A 1-second fade is right, a half-second fade stops half-way, a longer one ends too early.

The function also skips a fade whose duration is zero. When a battle starts, the program asks for a fade out of duration 0 (`0x5F5275` to `0x5F5289`), so on PC the area music keeps playing under the battle music. On PS3 the same request most likely cuts the music at once (**Assumption**, the request exists there too).

A side effect to know before repairing the fades: the program contains one fade whose values look swapped (target 5000, duration 0, `0x5F514C`). It was harmless as long as zero-length fades were skipped. Once they are honoured, the volume must be limited to 1, or the sound becomes extremely loud in the inn town. **Confirmed in game.**

## Functions

| Address | Role | Level |
|---|---|---|
| `0x5F7980` | returns the sound manager, `[0x96C844]` | Code |
| `0x5F9C30` | manager constructor | Code |
| `0x5FAC30` | returns the sound database, `[0x96C850]` | Code |
| `0x5F9380` | starts a sound: sample or stream | Code |
| `0x5F82D0`, `0x5F83B0` | finds a place for a sample, for a stream | Code |
| `0x5F76B0`, `0x5FA600` | takes, gives back a place | Code |
| `0x5F4590`, `0x5F6D20` | start parameters of samples, of streams | Code |
| `0x5F6A90` | builds the path of a stream; the names ending in `.mp3` are changed to `.ogg` at `0x5F6810` | Code |
| `0x5F4130` | volume of the group of a record | Code |
| `0x5FA050` | plays an effect, not placed | Code |
| `0x5FA090` | plays an effect at a position | Code |
| `0x5FA0E0` | plays a voice on an object | Code |
| `0x5F9FA0` | plays a scene voice | Code |
| `0x5F9EE0` | plays an entry of section 5 | Code |
| `0x5F9E60` | plays a music track by id | Code |
| `0x5F95F0` | stops or fades a channel | Code |
| `0x5F8170` | stops a sound by id | Code |
| `0x5F89B0`, `0x5F8750` | pauses, resumes everything | Code |
| `0x5F9B10`, `0x5F9B40`, `0x5F9B70` | sets the volume of effects, music, voices | Code |
| `0x5F63A0` | update of all sounds, once per frame | Code |
| `0x5F4950` | update of the samples; `0x5F4060` updates one position | Code |
| `0x5FA570` | starts a fade | Code |
| `0x5F6360` | sets the listener | Code |
| `0x5F5FF0` | sets a sound position; also turns the 3D flag on | Code |
| `0x5F5F80` | sets the near and far distances | Code |
| `0x5F61A0` | registers a distance curve; never called back on PC | Code |
| `0x722840` | "set stream position": an empty function on PC | Code |
| `0x6679E0` | creates the XAudio2 voice and starts it (`0x667BBC`) | Code |
| `0x667620` | 3D calculation; the matrix is sent at `0x6676C9` | Code |
| `0x667700` | sets the volume of a voice | Code |
| `0x6667A0` | takes one of the 128 voices | Code |
| `0x666990`, `0x666D00`, `0x668100` | Ogg stream: constructor, decoding, start | Code |

Script commands, registered at `0x5887B0`:

| Address | Command |
|---|---|
| `0x588390` | `Sound.Stop` |
| `0x588670` | `Sound.Music` |
| `0x5882D0` | `Sound.PlayBGM` |
| `0x588710` | `Sound.PlaySE` |

## Structures

Level: **Read in code**.

**Sound manager** (`[0x96C844]`)

| Offset | Meaning |
|---|---|
| `+0x40` | number of streams in use |
| `+0x44`, `+0x48`, `+0x4C`, `+0x50` | volume of effects, music, voices, ambient sounds |
| `+0x54`, `+0x55` | music allowed, ambient sounds allowed |
| `+0x58`, `+0x5C` | state and timer of the global fade |
| `+0x60` | mute bits: 1 music, 2 effects, 8 voices |

**Sound handle** (0xE9 bytes, fields not aligned)

| Offset | Meaning |
|---|---|
| `+0x09` | index of the XAudio2 voice, -1 if none |
| `+0x39` | pitch |
| `+0x3D` | fade: current value |
| `+0x41`, `+0x49` | fade: start, target |
| `+0x4D`, `+0x51` | fade: duration, elapsed time |
| `+0x55` | volume |
| `+0x5D` | user data (gain of the record) |
| `+0x69` | X3DAudio emitter |
| `+0x7D` | 3D flag |
| `+0x81` | position |
| `+0xC5`, `+0xC9`, `+0xCD` | distance scale, far distance, near distance |
| `+0xE1` | distance curve |
| `+0xE5` | remaining loops |

## Device and threads

- `0x652880` looks for a device, `0x665B40` starts the engine, `0x665BC7` creates the mastering voice and `0x665C0C` reads the device details. The channel count goes to `0x9760E2` and the speaker mask to `0x9760F4`.
- The number of channels comes from the device. Some stereo setups announce 8 channels (virtual surround). X3DAudio then computes for 7.1 and part of the sound goes to speakers that do not exist.
- Streams are decoded in their own thread (`0x665E30`).
- Every XAudio2 failure goes through `0x6515D0`, which throws a C++ exception. In the main thread it is caught by the outer frame of the program, which shows a message and closes the game. In the stream thread nothing catches it. This is why unplugging a headset could end the game.

## PC and PS3 compared

| Point | PS3 | PC |
|---|---|---|
| Files | MP3, 24 to 44.1 kHz | Ogg, 44.1 kHz |
| Scene tracks | padded with silence to the length of the film | cut after the last sound (163 of them by more than a second) |
| Footsteps (`f_step1` to `f_step6`) | gains of the database, 1 to 5 | gain forced to 4 while loading (`0x5FC088` to `0x5FC09D`) |
| Start of a stream at a given time | works | empty function: always from the start |
| 3D flag of a reused voice | cleared at each new sound | never cleared |
| Inactive window | does not exist | silent |

## Defects and their fix

Every line below is fixed in WotS3 Fixed and was **confirmed in game**, unless noted.

| Symptom | Cause | Principle of the fix |
|---|---|---|
| Music stops at the end of the track | no `LOOPDEFS` comment in the files | add the comment to eleven tracks |
| Area music plays under the battle music | zero-length fade ignored (`0x5F5275`) | give the fade one second |
| Menu sounds come from one side, or are missing | the 3D flag (`+0x7D`) of a voice is never cleared | clear it each time a sound is loaded (`0x5F6731`) |
| Wrong left/right when the camera looks down | fixed up vector (`0x5F6360`) | copy the real vector, which the caller already passes |
| Sounds in front too weak, no difference behind | stereo law of X3DAudio | compute the Miles law from the same data |
| Sounds heard too far away | far distance ignored | silence beyond it |
| Wrong volume on headsets that announce 8 channels | X3DAudio computes for 7.1 | compute for two channels when the output is stereo |
| Fades of the wrong length | no division by the duration (`0x5F6439`) | divide, honour zero, limit the volume to 1 |
| Footsteps too loud | gain forced to 4 (`0x5FC09D`) | keep the gain of the database |
| Insects or river still heard after leaving | loop count changed on a voice that loops natively | leave the XAudio2 loop when the count changes |
| Stereo sounds too loud in 3D | both channels added | mix to mono first |
| Crackle when the Pause menu opens or closes | about 18 voices stopped or started at once (`0x5F89B0`, `0x5F8750`) | short fade of the master volume |
| Rare tick at the start of a sound | the voice starts at full volume (`0x667BBC`) before its volume is set (`0x66667B`) | set the volume to 0 before starting. The defect is too rare to prove it is gone |
| After skipping a part of a scene, the next part replays the previous sound | "set stream position" is empty (`0x722840`) | skip decoded data up to the requested time |
| The game closes when the sound device is lost or refused | exception at `0x6515D0` | ignore the failure; the sound comes back after a restart |

## Open questions

- The exact effect of a zero-length fade on PS3 was read, not recorded.
- If Windows has no sound output at all when the game starts, the game still stops (`0x652909`). I have not handled that case.
- A sound that is cut in the middle to make room for another one has no short fade, which could be heard as a tick. I could not hear one for certain.
- The stereo law was rebuilt from the PS3 code alone. It sounds very close, but it was not compared with a recording.

## See also

- [Archives and file formats](../2-files/archives-and-formats.md)
- [Known defects of the PC version](../1-start-here/known-defects.md)
- [Scene scripts](../7-scripts/scripts-sx.md)

---

Previous: [Input](input.md) · [Index](../README.md) · Next: [Settings and achievements](settings-and-achievements.md)
