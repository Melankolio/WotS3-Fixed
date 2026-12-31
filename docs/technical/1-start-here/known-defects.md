# Known defects of the PC version

[Index](../README.md) › [Start here](README.md)

Every defect of the original PC game that I know of: what the player sees, where it comes from, how it can be repaired, and whether WotS3 Fixed repairs it. Each line is short. The linked page has the details.

## Contents

- [How to read the tables](#how-to-read-the-tables)
- [Crashes and freezes](#crashes-and-freezes)
- [Speed and frame rate](#speed-and-frame-rate)
- [Sound](#sound)
- [Picture](#picture)
- [Shadows and lamps](#shadows-and-lamps)
- [Characters, bodies and scenes](#characters-bodies-and-scenes)
- [Controls and camera](#controls-and-camera)
- [Menus and text](#menus-and-text)
- [Limits that only modders meet](#limits-that-only-modders-meet)
- [Same on PS3: design, not defects](#same-on-ps3-design-not-defects)
- [Open questions](#open-questions)
- [See also](#see-also)

## How to read the tables

- **Level** tells how sure the line is: `Game` the defect was seen or heard in the running game, `Code` it was read in the program or in the data, `Assumption` it is a reasoned guess. See [the index](../README.md#before-you-start).
- **Fixed** tells whether WotS3 Fixed repairs it. WotS3+ Fixed contains the same repairs. "1.01" or "1.03" means that the repair came with that version.
- A dash in the address column means that the cause is in the data files.

## Crashes and freezes

| Symptom | Cause | Address | Principle of the fix | Level | Fixed |
|---|---|---|---|---|---|
| Crash when entering a name for a new game | The window has 95 font pages with a table of `0x18` bytes each. The constructor clears only the first field, so drawing can use a page that never existed. The crash depends on what was in memory before | cleared at `0x4761D3`, read at `0x470AE0`, called from `0x470BB0` | clear the tables completely | Game | yes |
| Crash when the hero leaves for a battlefield | A function copies a weapon name as 64 bytes, even when the text is shorter. Near the end of a memory block it reads too far | `0x5AD770`, copy at `0x5AD796` | stop at the end of the text | Code | yes |
| Rare crash on the title screen | A new sound is put in the list before its memory is cleared, while the main thread walks through the same list without a lock | `0x5F6760` (list first, clearing at `0x5F6794`), crash at `0x5F63CF` | put it in the list last | Code; the link with the one crash I saw is an **Assumption** | yes |
| Same crash, mostly around the title screen, by another path | The table of the sounds being played starts empty and doubles when it is full. At the 33rd sound the loading thread frees the old table before it writes the address of the new one, and the main thread may read the freed one | `0x5F6760`, crash at `0x5F63CF` | make room for 1,024 sounds with the first one: the table never moves again | Game: provoked on purpose | 1.03 |
| Crash or loud noise in some scenes, among them the long final scene of one ending | Some sound tracks of the scenes hold a piece stored without compression. The reader loses its place after such a piece | `0x64F002`, `0x64F018`, crash at `0x64F992` | keep the right place in the file | Game | 1.03 |
| Crash when Windows takes the display away: screen waking up, sometimes Alt-Tab | The reset of the device fails once and is not tried again; the game then draws with freed textures. In another path two functions call each other without end | `0x7EDE22`, crash at `0x7F6054`; `0x7E89C0` and `0x7F2F10` | wait and try again for a few seconds, and stop the endless calls | Game | yes, up to about 10 seconds |
| Rare crash during a film, seen once in the opening film | the film thread asks for the address of its texture and copies the picture without testing the answer. The answer is 0 when Direct3D refuses, for example while the display is away | `0x651E37`, `0x651E60`, `0x652583`; lock at `0x7ECE70` | drop that picture, keep the film going | Game: refusals forced on purpose | 1.01 |
| The game closes when headphones are unplugged or Windows refuses a sound | an exception that nobody catches | `0x6515D0` | ignore the failure; the sound comes back after a restart | Game | yes |
| The game stops at start-up when Windows has no sound output at all | same kind of failure during creation | `0x652909` | go on without sound | Code | no |
| Possible freeze when scenes are skipped, reported for the event "The Day of the Execution" | 14 loops wait for the sound thread without a time limit. Only the last one has a way out | `0x5F7CC0` to `0x5FA012` | add a limit to each loop | Assumption: I did not reproduce the freeze | no |
| A little memory is lost at each change of resolution, and at each search for gamepads | the old object is forgotten and not freed | `0x60AB72`, `0x64AB7B` | keep the display object already in place; free the gamepad object | Code | yes |
| A program of 32 bits limited to 2 GB of memory | flag missing in the file header | file header | set the "large address" flag | Code | yes |

Details: [Threads, memory and device](../3-program/threads-memory-device.md), [Sound](../3-program/audio.md).

Two of the changes against the name entry crash come from [wardite](https://github.com/nathan-baggs/wardite), by Nathan Baggs.

## Speed and frame rate

| Symptom | Cause | Address | Principle of the fix | Level | Fixed |
|---|---|---|---|---|---|
| Limited to 30 images per second; with a higher `LockWindowFrameRate` the game runs wrong | half of the logic counts images instead of time | [full list](../3-program/engine-loop-and-timing.md) | measure the real time and correct each place | Game | yes |
| With `LockWindowFrameRate` at 60, pushed and thrown physical objects weigh half as much; above 60 they have no weight | gravity contains 60 divided by the rate, as an integer division | `0x5C4BEE` | keep the rate of the content at 30 | Code: not tried in game | yes |
| Short stops each time a new light or material appears, at every launch | the folder of the shader cache is never given, so each shader is compiled again | `0x676BA0`, name at `0x9A0EC8` | give the folder, and prepare the shaders once | Game | yes |
| Once the cache works: a crash or a white picture | a duplicate entry is skipped with a "seek" that does nothing. Hidden in the original game, which never uses the cache | `0x806F9D`, `0x82CFF0` | always read the code of the entry | Game | yes |
| Several images in a row without a wait after a long one | the limiter keeps a grid of dates and catches up | `0x403190` | start the grid again after a long image | Code | yes |
| One processor core is always busy at 100 % | the loop asks for the time without ever sleeping | `0x40D5F0`, `0x403190` | sleep 1 ms while more than 3 ms remain | Game | yes |
| The real frame rate drifts after hours at a high rate | time kept in a 32-bit float | `0x66B990` | keep the dates as 64-bit integers | Assumption: computed, not measured | yes |

Effects that become too fast with a higher frame rate, all corrected in WotS3 Fixed: clouds and sky (`0x5500F0`, `0x54F48D`), glow of flames (`0x60924D`, `0x609279`), splashes of rain (`0x609B10`, `0x609C56`), fade of trees (`0x7B83B1`, `0x7B841C`), pushed objects (`0x5DCCFB`, `0x5DD142`), people entering the streets (`0x62E690`).

Other parts of the game counted images, or moved in steps of 1/30 s, and only showed it above 30 images per second. Corrected since 1.03: falling bodies, the first actions of a movement (a sheathed sword jumped at the belt), the pauses of a fade to black, the exit icon of the shops, the second speech bubble of the merchants, and the steps of screens, speech bubbles, minigames and small animations. The exit icon and the second speech bubble were mistakes of WotS3 Fixed itself, not of the original game: see [Traps](../3-program/engine-loop-and-timing.md#traps).

Details: [Game loop and timing](../3-program/engine-loop-and-timing.md), [Shaders](../4-picture/shaders.md).

## Sound

Fifteen defects are described with their addresses in [Sound](../3-program/audio.md#defects-and-their-fix). In short:

| Symptom | Level | Fixed |
|---|---|---|
| Eleven music tracks stop at their end instead of looping | Game | yes |
| Area music goes on under the battle music | Game | yes |
| Wrong direction, distance and volume of the sounds placed in the world | Game | yes |
| Footsteps too loud | Game | yes |
| Ambient sounds still heard after leaving their area | Game | yes |
| Crackle when the Pause menu opens or closes, rare click at the start of a sound | Game | yes |
| After a skipped part of a scene, the next part plays the previous voice again (`0x722840` is empty on PC) | Game | yes |

## Picture

| Symptom | Cause | Address | Principle of the fix | Level | Fixed |
|---|---|---|---|---|---|
| Picture slightly blurred at any resolution other than 720p | half a pixel written for 1280×720 | `DoF.fx` | use the size of the real picture | Game | yes |
| Ground blurred when seen at a low angle | no anisotropic filtering | `0x7E64B9`, `0x96846C` | set the filter and its maximum | Game | yes |
| Stretched picture on screens wider than 16:9 | 16:9 is assumed everywhere | `0x66B270`, `0x411BF0`, `0x7E6E80` | widen the camera, keep the interface in proportion; cutscenes and menus were not designed for it | Game | experimental |
| Squares around flames and other glowing effects in fog | fog is added to effects that are themselves added | `0x7C36CF`, `0x7FB63B`, `0x7FD907` | black fog for these effects | Game | no |
| Wrong blur through rain, smoke and blood | transparent panels write their own distance over the one of the scenery | depth of field target | mask the second target for them | Game | no |
| White flashes on the black figures when the hero dies | the reflection map of blades is still added | `0x7FF4BB`, `0x5BE610`, `0x5C1660` | no reflection during this sequence | Game | no |
| Waterfall and some background trees glow at night | the colour image is also in the glow slot | – | remove the glow | Game | no |
| Hard edge of the shine on some clothes | the specular part is cut where the diffuse part ends | shader text at `0x874878` | fade it | Game | no |
| Curtains and other objects made of two sheets flicker after they came between the camera and the hero | they stay in the transparent list afterwards, and the order of two surfaces in the same place changes from one image to the next | `0x5DA9A0`, `0x5DABB0`, `0x6BD9F0` | a fixed order | Game | no |
| Flames start from nothing when a map appears | the effect is only advanced by 0.5 s | `0x601520` | advance it longer | Code | no |
| Faint square around the sun | the border of the image is not fully transparent | – | clean the image | Code | no |
| Colour tints of some scenes seem missing on PC | the PC uses a simpler blur technique that ignores the tint values it receives | `0x60D906` | use the values in the PC technique | Assumption: no scene compared side by side | no |

Details: [Rendering](../4-picture/rendering.md), [HUD and resolution](../4-picture/hud-and-resolution.md), [Models and textures](../2-files/models-and-textures.md).

## Shadows and lamps

| Symptom | Cause | Address | Principle of the fix | Level | Fixed |
|---|---|---|---|---|---|
| Edges of shadows crawl when the camera moves | the grid of the shadow map follows the camera freely | `0x5FCB72`, `0x5FCC07` | fixed axis, and move by whole pixels of the map | Game | yes |
| No shadow at all with `ShadowDetail` 3 or more | limits of 2048 pixels and 64 MB inside the engine | `0x6AE9F0`, `0x6AEDA0`, `0x6B04D5` | raise the limits | Game | yes |
| Characters do not cast their own shadow. It shows most with women, children and very large characters | the game has only two human shadow shapes, `chara_sdw_1` and `chara_sdw_2`, with the build of an average man, for everybody and for all outfits of the hero | – | one shape for each body, made from its simplest model | Game | 1.01 |
| The shadow of a character that is smaller or taller than normal is at the wrong height | the height of the hips is multiplied once too often by the scale of the character | `0x425D25` | leave out the second multiplication | Game | 1.01 |
| A character flickers at the edge of the light of a lamp | the flame moves and there is a single limit | `0x58E6D0` | a margin between "on" and "off" | Game | no |
| Lamps light up only when the hero is near | cut at 10 to 20 m | `0x58C690` | keep them on | Game | no |
| Dark patches of ground at the foot of a lamp | four lamps at most for each piece of the map | `0x58B770` | cut the ground into smaller pieces | Game | no |
| Light passes through walls and floors | lamps have no shadow map | – | shadow maps for lamps | Game | no |
| Candles that give no light | no lamp in the map file | – | add one | Code | no |

Details: [Shadows and lights](../4-picture/shadows-and-lights.md#one-shadow-shape-for-each-character).

## Characters, bodies and scenes

| Symptom | Cause | Address | Principle of the fix | Level | Fixed |
|---|---|---|---|---|---|
| An unlocked character that you play loses detail 2.5 m from the camera | the heroes have one level of detail, the other characters have three, and the game treats the played one like all others | `0x41E0AA`, `0x41E2EA` | count the distance as 0 for the character played | Game | 1.01 |
| Some objects that can be pushed are drawn at the origin of the map until someone touches them, for example a door and a jar on the castle bridge | the picture follows the physical body, and a sleeping body has not given its place yet | `0x5C4F22`, `0x5C5015`, `0x5C5F95` | draw the object where the game placed it while its body sleeps | Game | 1.03 |
| Bodies on the battlefield stand up and fall when the hero arrives | they are created standing, then killed and laid down in one call. The PS3 program has the same order | `0x624740`, `0x61B470` | lying pose first, death after | Game | no |
| Sound of a blow when a crow pecks a body | the animation of the crow is coded as an attack | `0x44C06E`, `0x43D2EB` | no hit sound on a dead body | Game | no |
| The large spray of blood of a death is never seen | it is created at the origin of the map and not on the body | `0x448090` | attach it to the body | Game | no |
| A dead story character may come back for a scene | the search by model does not look at the death bits | `0x57C0E0`, `0x57D26D` | test them | Code: never seen | no |
| Alt-Tab during a scene breaks it | the game stands still in the background while the voices go on | `0x40CCD9` | pause the scene properly | Game | yes |
| One chain of the technique list of 朧月夜 is linked by one branch of three | a value in `CHU.l` | – | correct the table. Fighting is not affected | Code | no |

Details: [World and distances](../5-world/world-and-distances.md#characters), [NPCs and companions](../6-gameplay/npcs-and-companions.md), [Characters and combat](../6-gameplay/characters-and-combat.md), [Scripts: .sx](../7-scripts/scripts-sx.md).

## Controls and camera

| Symptom | Cause | Address | Principle of the fix | Level | Fixed |
|---|---|---|---|---|---|
| "Horizontal camera: Normal" turns the wrong way with a gamepad | left and right of the right stick are crossed in the default table of the gamepad | `0x64B9DB`, `0x64BA46` | change the sign for the gamepad only | Game | yes |
| Catching the blade: pushing both sticks inwards fails | same crossing of the right stick | `0x63A697`, `0x63AAEC` | reverse the test for the gamepad | Game | yes |
| The mouse has a dead zone and loses movement when the picture is slow | the game reads the position of the cursor and not the movement of the mouse | `0x402130` | read the movement directly | Game | yes |
| A gamepad plugged in later is ignored | the search only runs from the key menu | `[0x96CA8C]` | search every two seconds | Game | yes |
| Keyboard and gamepad cannot be used in turn | one current device, chosen at the start or in the key menu | `[0x96CABC]` | follow the last device used | Game | yes |
| No vibration | the program never calls `XInputSetState` | `0x647F80` | call it | Code | no |
| The `FOV` key of the ini is only half connected: the view jumps in combat | two cameras use 80 written in the code | `0x412676`, `0x413371` | leave the key at 80 | Code | not needed |

Details: [Input](../3-program/input.md), [HUD and resolution](../4-picture/hud-and-resolution.md).

## Menus and text

| Symptom | Cause | Address | Principle of the fix | Level | Fixed |
|---|---|---|---|---|---|
| Accented letters are smaller and higher than the others | they were added to the font with another drawing | – | draw them again from the main letters | Game | yes |
| Thin dark lines beside large letters | no empty column between letters | – | add one | Game | yes |
| French: 39 lines of three merchants and blacksmiths in English | not translated | – | translate them | Game | yes |
| Faces of merchants, blacksmiths and companions are blurred in their menus | the near blur stays on | `gfDoFZNearScale` in `DoF.fx` | no near blur in these menus | Game | yes |
| Japanese: two texts on top of each other on the results screen | position made for the western text | `0x541974`, `0x54351B` | move the text | Game | yes |
| Title screen: a small dark square and stray lines | edges of the images | – | clean them | Game | yes |
| Some interface images in the wrong place after a change of resolution | perhaps the second display material that the game builds at each change. The fault went away when the first one was kept, but I cannot explain the link | `0x60AB72` | keep the one already in place | Assumption | yes; not tried in exclusive full screen |

## Limits that only modders meet

The original files never reach these limits.

| Situation | Result | Address | Level |
|---|---|---|---|
| A file put back in a `.bra` with its old size and CRC | crash in the decompression | `0x64F992` | Game |
| Files stored without compression | read wrongly before WotS3 Fixed 1.03; see [The reader of sound tracks and stored blocks](../2-files/archives-and-formats.md#the-reader-of-sound-tracks-and-stored-blocks) | `0x64F002` | Code |
| More than 16 events or zones for one phase | the others are ignored without a message | `0x5507A0`, `0x5507E0` | Code |
| Name of the next script longer than 64 bytes | memory is overwritten | `0x550650` | Code |
| Too many labels for NPC scripts | memory is overwritten | `0x6196E0` | Code |
| A wrong line in a `.stf` file | endless loop | `0x777954` | Code |
| Two groups with the same `.spt` tree | crash | `0x777947` | Code |
| More weapon parts, accessories or companions than the original | see [Limits in the program](../6-gameplay/items-shops-rewards.md#limits-in-the-program) | several | Code |

## Same on PS3: design, not defects

| Point | Explanation |
|---|---|
| The game slows down below 30 images per second | time advances by a fixed step. See [Game loop and timing](../3-program/engine-loop-and-timing.md#below-30-frames-per-second) |
| Characters disappear at 30 m, with simpler models from 2.5 m; pushed objects disappear at 22 m; trees become flat images from 40 m; small objects appear late | limits chosen for the console. See [World and distances](../5-world/world-and-distances.md) |
| Night comes in one step at 18:00, and the colours of dawn are never shown while playing | four separate sets of values. See [Day, night and sky](../5-world/day-night-and-sky.md) |
| A rich hero meets many thieves | their number grows with the money. See [NPCs and companions](../6-gameplay/npcs-and-companions.md#thieves-suspicious-people-and-killers) |
| People lying on the ground go on talking | they are knocked out, not dead. See [Dead or knocked out](../6-gameplay/npcs-and-companions.md#dead-or-knocked-out) |

## Open questions

- The freeze of "The Day of the Execution": a memory dump of the frozen program would show which loop is waiting.
- Why interface images move after a change of resolution (`0x60AB72`), and whether the colour tints of scenes (`0x60D906`) are really missing.

If you know a defect that is not here, please open an issue.

## See also

- [Dead ends and open questions](../8-going-further/dead-ends-and-open-questions.md)
- [Tools and method](tools-and-method.md)

---

Previous: [Overview](overview.md) · [Index](../README.md) · Next: [Tools and method](tools-and-method.md)
