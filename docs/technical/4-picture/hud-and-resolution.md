# HUD and resolution

[Index](../README.md) › [Picture](README.md)

The interface is drawn in a fixed frame of 1280×720 that is stretched to the screen. The camera believes that every screen is 16:9. This page explains the frame, how images and letters are drawn, where the windows are, how to support wide screens without stretching, how the field of view works, and which interface defects exist in the original.

## Contents

- [The 1280×720 frame](#the-1280720-frame)
- [How an image and a letter are drawn](#how-an-image-and-a-letter-are-drawn)
- [Windows of the HUD](#windows-of-the-hud)
- [Display options in memory](#display-options-in-memory)
- [Screen formats other than 16:9](#screen-formats-other-than-169)
- [Resolution and render scale](#resolution-and-render-scale)
- [Field of view](#field-of-view)
- [Text rendering](#text-rendering)
- [The settings menu](#the-settings-menu)
- [Interface defects of the original](#interface-defects-of-the-original)
- [Performance notes](#performance-notes)
- [Open questions](#open-questions)
- [See also](#see-also)

## The 1280×720 frame

Level: **Read in code**.

`0x66B270` sets up a block with the reference size 1280×720 at start. It is never changed afterwards, and the interface code reads it in about 266 places. Every position in a window is given in this frame. The renderer then stretches the frame to the real screen.

| Address | Role |
|---|---|
| `0x669E20`, `0x669E50` | width and height of image number n, from the table `[0x969BD0]` (32 bytes per entry, fields `+0x18` and `+0x1C`) |
| `0x669C60` | height of a text for a given scale |
| `0x7E6E80` | screen projection of the renderer: places the frame on the real target |
| `[0x9A10F0] + 0x7D0` | the 2D projection used for images |
| `0x411BF0` | camera setup; always for the whole screen |
| `0x6534A0` | tests whether the mouse pointer (`0x96CAC8`) is inside a rectangle |

The interface is drawn after the depth of field pass (see [rendering.md](rendering.md#order-of-a-free-play-frame)). It is never blurred, and effects added to the scene do not touch it.

## How an image and a letter are drawn

Level: **Read in code**.

Interface images are rectangles. They use the 2D projection of the renderer. Letters take another way:

```mermaid
flowchart LR
  W[Window draw function] --> I[Image rectangles]
  W --> T[Text object]
  I --> P[2D projection of the renderer]
  T --> L[One function per letter 0x7CE4A0]
  L --> S[Sent as a batch by 0x7CE360]
  P --> D[Screen]
  S --> D
```

`0x7CE4A0` is the only function that places a letter. This makes interface scaling simple: to resize a window around a fixed point, change the 2D projection and the letter positions while that window is being drawn, then restore both. In WotS3 Fixed the HUD size can be set from 50 to 150 % in this way.

| Address | Role |
|---|---|
| `0x454740` | draws all windows; the program itself labels this step "Draw UI" |
| `0x4547F0`, `0x465F44` | the places where one window is drawn |
| `[0x969B20]` | the interface manager |

One window is one C++ object with its own class name. The names start with `CUI` and can be read in the program (131 classes).

## Windows of the HUD

Positions are in the 1280×720 frame. Level: **Read in code**, positions **confirmed in game**.

| Window | Class | Vtable | Place |
|---|---|---|---|
| Life, sword, items | `CUIPlayerGauge` | `0x85EC28` | bottom left, x 60 to 490, y 540 to 690 |
| Companion | `CUIPartnerPlate` | `0x85EF38` | above the life bar |
| Opponents (5 at most) | `CUINPCPlate` | `0x85EED8` | top left, one every 165 |
| Clock | `CUITime` | `0x85E8E8` | top right |
| Time limit | `CUITimeLimit` | `0x8610E4` | below the clock |
| Name of the place | `CUITitle` | `0x85FA3C` | top centre |
| Messages | – | – | bottom right and top right |
| Names, target icon | – | – | follow a point of the scene |

Things to know before moving or resizing them:

- Five opponent plates touch the clock from about 120 % size on.
- In the pause menu the clock is part of a 16:9 background. It must stay in place there.
- Names and icons above heads are projected from the scene to the frame. On a wide screen their horizontal position needs its own correction.

## Display options in memory

Level: **Read in code**. The options are bytes in the settings block `[0x969A78]`, with defaults set by `0x41C620`.

| Offset | Option |
|---|---|
| `+0x09` | subtitles |
| `+0x0A` | blood |
| `+0x0B` | blood colour, 0 to 11 |
| `+0x0F` | blood colour choice unlocked |
| `+0x15` | combat target |
| `+0x16` | HUD |

The meaning of the other settings and the INI file are described in [settings-and-achievements.md](../3-program/settings-and-achievements.md).

## Screen formats other than 16:9

Defect of the original. Level: **Read in code**, **confirmed in game**.

The game takes the list of resolutions from the graphics card, then keeps a single mode per width: the one closest to the shape of the screen (`0x6542E4` to `0x6546A8`). On a 21:9 screen the wide modes can therefore be chosen, but on a 16:9 screen 3840×1620 is dropped in favour of 3840×2160. When a wide mode is used, the picture is simply stretched:

| Screen | Distortion in the original | Horizontal angle needed for the original height |
|---|---|---|
| 16:10 | squeezed by 10 % | 74° |
| 16:9 | none | 80° |
| 21:9 | stretched by 33 % | 96 to 97° |
| 32:9 | stretched by 100 % | 118° |

Principle of the correction for screens wider than 16:9, with `k` the screen ratio divided by 16/9:

1. multiply the horizontal tangents of the scene camera by `k` and leave the vertical ones alone;
2. for interface images and letters, place the 16:9 frame in the centre: `x' = 0.5 + (x − 0.5) / k`;
3. leave full-screen passes and fades at full width;
4. apply the inverse of step 2 to the mouse pointer, and to points of the scene that are projected into the frame.

WotS3 Fixed does this: the scenery fills the whole screen, menus and text keep their shape, and the HUD windows can move to the edges. Modes of 2.2:1 and wider are always listed, one per height, even on a 16:9 screen.

**This format is experimental.** The cutscenes and menus of the game were not designed for it. Menus stay in the central 16:9 frame, and cutscenes may show things at the edges that were meant to stay hidden, because they were framed for 16:9. Use a 16:9 resolution for the intended picture.

## Resolution and render scale

Level: **Read in code**.

| Address | Role |
|---|---|
| `[0x975CD8] + 0x204` | list of display modes, 24 bytes each |
| `0x509980` | applies a new mode from the settings menu |
| `0x508CE0` | full screen or window |
| `0x5BA4A0` | recreates the scene targets after a change |

The scene and the interface do not need the same size. The scene is drawn into its own target, then copied to the screen by the final pass, and the interface comes afterwards. A render scale therefore only changes the size of the scene target. Text and menus stay sharp. WotS3 Fixed offers 50 to 200 %.

At any resolution other than 1280×720 the original softens the whole picture. The cause is in the final pass, not in the HUD: see [the half-pixel defect](rendering.md#the-half-pixel-defect).

## Field of view

Level: **Read in code**.

All angles in the game are *horizontal* angles for a 16:9 picture. 80° horizontal is 50.5° vertical.

| Situation | Angle | Where |
|---|---|---|
| Walking | value of `FOV` in the INI file, 80° by default | `0x4158DD`, `0x4159AE`, `0x4159C2` |
| Combat | 80°, fixed | `0x412676`, `0x413371` |
| Special actions, throws | 75° | camera code |
| Dialogues | 75°, then the value of the script | camera code and scripts |
| Cutscene shots | 13.7° to 71.5° | scripts |
| Menus | their own cameras | – |
| First-person | 90°; I have not found where it is used | – |

The camera update is `0x415890` and `0x415940`; `+0x38` is the current angle. The setting is an integer at `[0x975C90] + 0x25C`.

**The FOV setting is only half connected.** It changes walking, but not combat. With any value other than 80 the framing jumps each time a fight starts or ends. On PS3 (BLUS30398) both values are 80° and fixed. For this reason I do not recommend changing `FOV`, and WotS3 Fixed offers no such setting; wide screens are handled by the correction above, which works in every situation.

## Text rendering

Level: **Read in code**.

The font is an atlas: one texture and a table, `FontDatabase.l`, with one entry per character: code, position in the texture, width. The width is also the advance. The cell height is 32 pixels on PC and 36 on the US PS3 version. The texture is 1024×7380 in DXT3 format with a single mipmap level. The text is white with the shape in the alpha channel.

| Address | Role |
|---|---|
| `0x4CADA0` | sets the text of a text object (0x234 bytes each) |
| `0x4CB8D0` | draws it |
| `0x4CBBC0` | tests whether the mouse is on it |
| `0x7CD9B0` | measures the width of a text |
| `0x7CD8E4` | line break |
| `0x7CB0E0`, `0x7CB100` | open and close a batch in the text system `[0x9B0004]` |
| `0x7CFDEA` | reads the real size of the atlas |

The size of the atlas is read from the texture, so a larger font texture is possible without a change in the program. Large still images in stories are also sized by their real texture (`0x478AD2` to `0x478B13`), so a replaced image must keep its size or its ratio.

The texture has neither borders nor mipmaps. When the text is enlarged, bilinear filtering takes pixels from the neighbour. Transparent pixels coded in black then show as thin dark lines beside a letter.

## The settings menu

Level: **Read in code**.

| Class | Vtable | Content |
|---|---|---|
| `CUISettings` | `0x865CC8` | the window with the tabs |
| `CUISettingsScene` | `0x8649B8` | container of the pages |
| `CUISettingsBase` | `0x864754` | base class of a page |
| `CUISettingsDisplay` | `0x864844` | display: update `0x509C10`, drawing `0x507F10` |
| `CUISettingsOptions` | `0x8648D4` | options |
| `CUISettingsSound` | `0x864A5C` | sound |
| `CUISettingsSpecial` | `0x864CF8` | special |

- The display page has seven lines and "Back". Their vertical positions are a small table of numbers at `0x8647EC`: 146, 191, 248, 306, 351, 408 and 453.
- The labels are text, drawn with the font. The words "on" and "off" are images.
- The settings object is `[0x975C90]`: `+0x255` legacy input, `+0x256` depth of field, `+0x258` shadow detail, `+0x25C` field of view. It is read by `0x6486E0` and written by `0x6484D0`. The `[Graphics]` section is read by `0x648550` and written by `0x648670`.

## Interface defects of the original

| Defect | Cause | Level | WotS3 Fixed |
|---|---|---|---|
| Stretched picture on wide screens | 16:9 assumed everywhere | Game | fixed, experimental |
| Accented letters too small and too high | they were added to the atlas in another drawing, with another baseline | Game | fixed |
| Dark vertical lines beside large letters | no empty column between glyphs, black transparent pixels | Game | fixed |
| Stray lines and a small dark square on the title screen | edges of the title images | Game | fixed |
| Two texts on top of each other in the Japanese results screen (`0x541974`, `0x54351B`) | positions of the Japanese layout | Game | fixed |
| Crash in the name entry window | `0x4761D3` clears one word in six of a table and leaves the rest undefined | Game | fixed |
| Combat framing jumps with a changed `FOV` | combat uses a constant | Code | not needed: keep 80 |
| Some images misplaced after a change of resolution | not proven; the game creates a second display material each time (`0x60AB72`). Keeping the first one made the fault go away in my tests | Assumption | fixed |

## Performance notes

Level: **Confirmed in game**.

- The HUD costs about 38 draw calls.
- An overlay from the game platform adds 250 to 580 draw calls while it is open.

## Open questions

- Where the 90° first-person angle is used.
- The exact cause of the misplaced images after a change from a high to a lower resolution.

## See also

- [Rendering](rendering.md)
- [Settings and achievements](../3-program/settings-and-achievements.md)
- [Input](../3-program/input.md)
- [Game loop and timing](../3-program/engine-loop-and-timing.md)
- [Archives and file formats](../2-files/archives-and-formats.md)
- [Known defects of the PC version](../1-start-here/known-defects.md)

---

Previous: [Shadows and lights](shadows-and-lights.md) · [Index](../README.md) · Next: [World and distances](../5-world/world-and-distances.md)
