# Day, night and sky

[Index](../README.md) › [World](README.md)

This page explains the game clock, the four periods of the day, the sky dome and its layers, the clouds, the rain, and the tables that give colours and light by hour. The main idea: the clock is continuous, but many things that depend on it are not. The day map and the night map are two files, the clock waits at the border between them, and most light values change in one step.

## Contents

- [The clock](#the-clock)
- [Periods of the day](#periods-of-the-day)
- [From day to night](#from-day-to-night)
- [The update of the hour](#the-update-of-the-hour)
- [The sky dome](#the-sky-dome)
- [The hour of the sky](#the-hour-of-the-sky)
- [Sun, moon and stars](#sun-moon-and-stars)
- [Clouds and distant hills](#clouds-and-distant-hills)
- [Light by place and period](#light-by-place-and-period)
- [Lamps, candles and water at night](#lamps-candles-and-water-at-night)
- [Rain and mist](#rain-and-mist)
- [Changing the sky: lessons](#changing-the-sky-lessons)
- [Open questions](#open-questions)
- [See also](#see-also)

## The clock

One minute of the game lasts 1.25 seconds. A full hour lasts 75 seconds, and the twelve hours of a day 15 minutes. Level: **Read in code**.

The clock is one dword at `+0xAC` in the game state, `[0x969A78]`:

| Byte | Content | Level |
|---|---|---|
| `+0` | hour, 0 to 23 | Code |
| `+1` | minute | Code |
| `+2`, `+3` | milliseconds inside the minute, u16 | Code |

| Address | Role | Level |
|---|---|---|
| `0x635490` | advances the clock at each frame, from the time step and a speed factor (`+0x5974C` and `+0x59750` of the game state) | Code |
| `0x635270` | adds a number of milliseconds to the clock | Code |
| `0x635570` | moves the clock by a given duration, used by scripts and by sleep | Code |
| `0x6342E0` | converts an hour into milliseconds | Code |
| `0x634530` | converts back | Code |
| `0x6342B0` | gives the period of an hour | Code |
| `0x635470` | tells whether it is night; scripts read it as parameter 1016 | Code |

Scripts read the time as parameter 1000: hour × 100 + minute. See [Events and parameters](../7-scripts/events-and-parameters.md).

The clock drops the fraction of a millisecond at each frame. At 120 frames per second it is late by about 0.13 %. Nobody can notice it. **Read in code** (computed).

## Periods of the day

Most tables have four entries. The function at `0x6342B0` chooses the entry. Level: **Read in code**.

| Period | Hours | Name used here |
|---|---|---|
| 0 | 6:00 to 7:59 | morning |
| 1 | 8:00 to 15:59 | noon |
| 2 | 16:00 to 17:59 | evening |
| 3 | 18:00 to 5:59 | night |

`0x634360` gives the progress towards the next period, from 0 to 1. It is not zero in two cases only:

| Hours | Change | How |
|---|---|---|
| 7:00 to 8:00 | morning to noon | gradual |
| 15:00 to 16:00 | noon to evening | gradual |
| 18:00 | evening to night | **one step** |
| 6:00 | night to morning | **one step** |

The table of that function has borders for all four periods, but the code returns 0 for periods 2 and 3. So fog and light jump at 6:00 and at 18:00. In normal play the jump is hidden, because the place is loaded again at these hours. This is a choice of the original game, on PS3 too, and not an error of the port.

## From day to night

- Day places run from 6:00 to 17:59, night places from 18:00 to 5:59. **Read in code.**
- When the next step would go from evening to night, or from night to morning, `0x635490` does not advance the clock and sets a flag (bit 2 of `[0x96C95C]`). The clock therefore waits at 17:59 or 5:59. **Read in code.**
- When the player leaves the place, `0x635270` moves the clock to 18:00 or 6:00 and the other map file is loaded. **Read in code.**
- A player who stays in a place can therefore stay in the evening as long as he wants. **Confirmed in game.**
- Sleep and story scripts move the clock directly. **Read in code.**

```mermaid
flowchart LR
  A[Day place, 6:00 to 17:59] -->|clock waits at 17:59| B[Player leaves the place]
  B -->|clock set to 18:00| C[Night place, 18:00 to 5:59]
  C -->|clock waits at 5:59| D[Player leaves the place]
  D -->|clock set to 6:00| A
```

A mod that wants a real sunset must deal with three things together: the map file, the light tables and the sky. Changing only the light gives a dark day map with no lit lamps.

## The update of the hour

`0x635050` runs at each frame. It computes the period and the progress, then calls six functions in this order. Level: **Read in code**.

| Address | Role |
|---|---|
| `0x634780` | ambient and directional light of the place |
| `0x634C50` | light, not studied in detail |
| `0x634820` | light; reads the state byte `+0xB8` of the game state. Not studied in detail |
| `0x634ED0` | light, uses the manager at `[0x96C658]` |
| `0x6348F0` | camera far distance and fog, see [World and distances](world-and-distances.md#fog) |
| `0x634630` | sends the light to the manager at `[0x96C658]`, from the data at `[0x96C65C]` |

## The sky dome

All sky models are in `Common\Map\Scene\S3_BG\`. Level: **Read in code**.

| File | Content |
|---|---|
| `S3_BG_d_dome.nif` | the sky, **one file for day and night** |
| `S3_BG_d_dome_rain.nif` | grey sky for the rain: no sun, no moon, and its colour curve stops at 10:00 |
| `S3_BG_d_kumo.nif`, `_n`, `_rain` | moving clouds for day, night and rain |
| `S3_BG_d_enkei.nif`, `_n`, `_rain` | ring of distant hills |

The dome is a small model placed at each frame around the camera, 50 units lower (x, y − 50, z). It has its own drawing pass, `0x54D500`, before the scene. Sorting of transparent surfaces is off there, so **the order in the file is the order on screen**.

Main nodes of the dome, in the file:

| Node | Content |
|---|---|
| `BG` | sun, moon and stars |
| `sunset` | evening gradient and painted clouds, `S3_bg_sunset.dds` |
| `rizingsun` | sunrise gradient |
| `night` | night gradient |
| `day` | day gradient and painted cumulus, `S3_bg_day.dds` |

Colours, opacities and the fog colour are animations stored in this file. They have keys from 0 to 1.083, where 1 is 24 hours. The last value is 26 hours, which leaves room for the offsets described below.

The painted cumulus of `S3_bg_day.dds` do not move, and none is higher than about 47° above the horizon.

## The hour of the sky

The sky does not use the clock as it is. Level: **Read in code**.

| Real hour | Hour used by the sky |
|---|---|
| 0:00 to 4:59 | the same |
| 5:00 to 5:59 | 5:00, the minutes are set to zero |
| 6:00 to 16:59 | one hour later |
| 17:00 to 17:59 | 18:00, the minutes are set to zero |
| 18:00 to 23:59 | two hours later |

| Address | Role |
|---|---|
| `0x54F110` | sets the hour of the sky; keeps the offset (0, 1 or 2) at `+0x28` |
| `0x54F370` | update at each frame, with the same rules |
| `0x5500D0` | the same rules again, for the clouds and the hills |
| `0x54F1A0` | starts a sky command: type, duration, start, end. It can play the sky from an hour to another, whatever the clock |
| `0x54F2B0` | ends the command |
| `0x54D3A0`, `0x54D3B0` | public entries of these two functions |

Two parts of the animation are therefore never shown by the clock: **5:00 to 7:00, the sunrise, and 18:00 to 20:00, the dusk**. They exist in the file. Only a sky command can play them. I did not check which scenes use it (**Assumption**: some story scenes do).

The offsets have a purpose. They make the sky match the map file: full day at 6:00, and full night at 18:00.

## Sun, moon and stars

- They are flat images in the dome. Their path in the sky is an animation of the same file. **Read in code.**
- The day, sunset, sunrise and night gradients are drawn **after** the sun and the moon, so they veil them between about 6° and 47° of elevation. **Read in code.** Below about 1° the band of the horizon hides them.
- The border of the sun image is not fully transparent: its alpha is 16 out of 255. A faint square can be seen when the sky behind is made darker. **Read in code.**
- The moon is always full. There is only one image. **Read in code.**
- The dome turns with a constant speed. The code writes that rotation only to the ring of hills node, not to the sun or the moon (`0x54F48D`, `0x54F4C1`). **Read in code.**
- The program contains a Gamebryo lens flare effect. I found no use of it. **Read in code.**
- The sun that lights the scene is not the one in the picture: its direction comes from `LightData.l`, see [Light by place and period](#light-by-place-and-period).

A NIF node has one scale for the three axes. To flatten the sun or the moon near the horizon, the image must be tilted or its vertices changed. A scale cannot do it.

## Clouds and distant hills

- The day clouds move by sliding their texture. `0x5500D0` adds 0.00001 (double at `0x85FE20`) at each update. **Read in code.** The original game does this once per frame, so clouds move faster at a higher frame rate. The same is true for the rotation of the dome. WotS3 Fixed makes both depend on time. See [Game loop and timing](../3-program/engine-loop-and-timing.md).
- The night clouds hardly move. **Confirmed in game.**
- The double at `0x85FE20` is also read at `0x48DA73`. Change the instruction, not the constant.
- The ring of distant hills has no fog property, while the scenery in front of it disappears in the fog. See [Fog](world-and-distances.md#fog).

## Light by place and period

`Common\Light\LightData.l` (4,070 bytes) holds five sections, each with its own count. Level of the layout: **Read in code**. The rendering itself is described in [Shadows and lights](../4-picture/shadows-and-lights.md).

| Section | Records | Content | Level |
|---|---|---|---|
| A | 2 × (id, 32 floats) | 8 colours RGBA, by hour | Code |
| B | 6 × 6 floats | direction of the sun and of the moon: 3 keys each | Code |
| C | 29 × (place, 28 floats) | light of each place: 4 ambient colours, 4 directional colours, 4 intensities, one per period | Code |
| D | 1 × (id, 24 floats) | 8 colours RGB. Exact use not studied | Code |
| E | 64 floats | colours RGBA by hour. Exact use not studied | Code |

| Address | Role | Level |
|---|---|---|
| `0x5EB770` | returns the section C record of a place | Code |
| `[0x96C65C]` | loaded table | Code |
| `[0x96C658]` | light manager; `+0xC4` is the sun, the light that casts the shadows | Code |

What the numbers say (**Read in code**):

- the directional intensity is 1.4 in the morning, 1 at noon, 1 in the evening and 1.2 at night, for most places;
- the night values are the same for all places: ambient 0.6, 0.6, 0.7 and directional 0.3, 0.3, 0.33. The place changes the look of a night only through its lamps and its map file;
- places 17 and 18 have their own darker values;
- place 26, a test map, has odd intensities (1.21).

## Lamps, candles and water at night

- Lamps have no hour of their own. A lamp exists in the night map file and not in the day one, so all lamps are "switched on" by the change of map at 18:00. **Read in code.** They are also switched off by distance (`0x58C690`). See [Shadows and lights](../4-picture/shadows-and-lights.md).
- Some candles have a flame but no light: seven in the castle and twelve in the tower of the Guard Gate. **Read in code** (compared in the files). They do not light the room around them.
- Flames start from an empty state when a place is loaded. The program only runs them for half a second in advance, so they grow in the first moments. **Read in code** (`0x601520`).
- The halo around a flame pulses: its size goes from 0.92 to 1.08 and back, with a fixed step of 0.002 per frame (`0x609220`). **Read in code.** In the original game it pulses faster at a higher frame rate. WotS3 Fixed makes it depend on time.
- Water uses black vertices and a small picture of a stormy sky. The picture is the same by day and by night, so rivers do not follow the hour. **Read in code.**
- The waterfall and its foam are drawn with their own brightness, and glow in the dark. **Confirmed in game.** This is in the data, not in the program.

## Rain and mist

- Rain is a property of the place: 17 and 18 are the rain battles, 27 is an opening scene. There is no random weather. **Read in code.**
- `0x549AB0` prepares the sky of a place. It is called at a change of scene, at a jump of the clock, or by a script. **Read in code.**
- Rain does not fall inside: a height map of each place, `Common\Effect\RainHeightmap.l`, probably tells where the drops stop. **Assumption**, from the name of the file.
- Splashes on the ground are drawn once per frame (`0x609B10`), so there are more of them at a higher frame rate in the original game. WotS3 Fixed corrects it.
- The rain places have a very thick fog, opaque at 23 to 30 m. See [Fog](world-and-distances.md#fog).
- The "mist" of the morning is only the fog table of period 0: it starts at the camera and is opaque at 41 m. It becomes lighter from 7:00 to 8:00. There is no separate mist effect. **Read in code.**

## Changing the sky: lessons

These come from my own tests. Level: **Confirmed in game**. WotS3 Fixed changes nothing in the sky, the light tables or the maps.

- Sky, ground and fog must follow the same curve. If only one of them gets darker, the horizon shows a hard line.
- The fog colour comes from the dome file. A new sky colour needs a new fog colour in the same file.
- The golden streaks of the sunset image turn olive green when they are only darkened. Reduce green faster than red.
- One hour lasts 75 seconds. A sunrise spread over 30 minutes of the game lasts about 37 seconds, which is enough to be seen and short enough to look alive.
- A lighter night fog shows more scenery, and also makes the squares around flames more visible. See [Behaviour worth knowing](world-and-distances.md#behaviour-worth-knowing).
- Take comparison pictures at the same hour. The light changes within seconds.

## Open questions

- Which story scenes play the sunrise and the dusk with a sky command.
- The exact role of sections A, D and E of `LightData.l`.
- The details of `0x634C50` and `0x634820`.

## See also

- [World and distances](world-and-distances.md)
- [Shadows and lights](../4-picture/shadows-and-lights.md)
- [Rendering](../4-picture/rendering.md)
- [Game loop and timing](../3-program/engine-loop-and-timing.md)
- [Events and parameters](../7-scripts/events-and-parameters.md)
- [Known defects of the PC version](../1-start-here/known-defects.md)

---

Previous: [World and distances](world-and-distances.md) · [Index](../README.md) · Next: [NPCs and companions](../6-gameplay/npcs-and-companions.md)
