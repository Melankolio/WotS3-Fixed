# Input

[Index](../README.md) › [Program](README.md)

The game reads the keyboard and the mouse with DirectInput 8 and gamepads with XInput. Each device has a table that links 24 actions to keys. Once per frame the actions of **one** device become a set of bits, the same bits as on PS3, which the rest of the game tests. Most control defects of the PC version come from this translation. This page also covers the camera controls.

## Contents

- [From the key to the game](#from-the-key-to-the-game)
- [Devices](#devices)
- [Gamepads](#gamepads)
- [Key tables](#key-tables)
- [The 24 actions](#the-24-actions)
- [Input bits](#input-bits)
- [Key codes](#key-codes)
- [One device at a time](#one-device-at-a-time)
- [Menus](#menus)
- [Camera options and camera axes](#camera-options-and-camera-axes)
- [Mouse camera](#mouse-camera)
- [Recentring the camera](#recentring-the-camera)
- [Cursor](#cursor)
- [Vibration](#vibration)
- [Skipping logos and scenes](#skipping-logos-and-scenes)
- [Free camera](#free-camera)
- [Defects and their fix](#defects-and-their-fix)
- [Open questions](#open-questions)
- [See also](#see-also)

Unless a line says otherwise, everything here was **read in code**.

## From the key to the game

| Step | Address | Role | Level |
|---|---|---|---|
| 1 | `0x64A9D0` | reads all devices, once per frame, at the end of the frame. Does nothing while the Steam overlay is open (`[0x97810C]`) | Code |
| 2 | `0x64B400`, `0x64B280` | gives each action a value from 0 to 1, from the key table of the device | Code |
| 3 | `0x76EBD0` | builds the sticks and the bits. Called at `0x40CD08`, only when the window is active | Code |
| 4 | everywhere | the game tests the bits | Code |

The result is in the object at `[0x9A2938]` (created at `0x40C9E0`):

| Offset | Content | Level |
|---|---|---|
| `+0x10` | pointer to the sticks: left X, left Y, right X, right Y, integers from -100 to 100 | Code |
| `+0x1C` | pointer to the bits of the previous frame | Code |
| `+0x24` | bits held now, also copied to `[0x96CBF4]` | Code |
| `+0x28` | bits pressed in this frame (`0x76EFD2`) | Code |
| `+0x40` | Gamebryo keyboard object | Code |
| `+0x44` | Gamebryo mouse object | Code |

A new press lasts one frame. If your code does not look at each frame, keep the press until it is read.

## Devices

| Address | Content | Level |
|---|---|---|
| `[0x977898]` | keyboard. One byte per key at `+0x7DC` + DirectInput code: bit `0x80` = pressed, bit `0x02` = already used by a menu | Code |
| `[0x97789C]` | mouse. Buttons left, right, middle at `+0x7EC`, `+0x7ED`, `+0x7EE`; movement at `+0x7E0` and `+0x7E4`; wheel at `+0x7E8` | Code |
| `0x977680`, `0x977688` | number of devices, array of devices. `0x64D490` adds one | Code |
| `0x64B050` | "has the mouse moved?", used by most menus | Code |

After the window becomes active again, keys that are still held are blocked until they are released (`0x654950`), so that Alt+Tab does not trigger an action. Enter is ignored while Alt is held, because Alt+Enter changes the window mode.

## Gamepads

`LegacyInput` in `WayOfTheSamurai3.ini` chooses the interface: 0 for XInput (default), 1 for DirectInput joysticks. I never tested 1.

- An XInput gamepad is an object of `0x83C` bytes, built by `0x64A1F0`. The raw state starts at `+0x82C`. `0x649970` turns a code into a value.
- Four gamepads are looked for.
- Dead zone: 0.2 (`0x85B704`), and anything under 0.05 after the correction counts as 0.

**Defect: a gamepad plugged in after the start is ignored.** The search for new gamepads only runs when the byte `[0x96CA8C]` is set, at most once per second (`0x96CA90`). Only the key menu sets it (`0x50EFDF`). In the original, opening that menu is enough to wake up a new gamepad. Principle of the fix: set the byte every two seconds. **Confirmed in game.**

If you do that, handle the leak as well. For each connected gamepad the search builds a new object, sees that the gamepad is already in the list, and forgets the object without freeing it (`0x64AB7B` to `0x64AB91`).

## Key tables

There is one table per device (`0x64C620`), in an array: count at `0x96CAE8`, pointer at `0x96CAF0`. The table in use is `[0x96CABC]`.

| Offset in the table | Content | Level |
|---|---|---|
| `+0x00` | device | Code |
| `+0x04` | number of actions, 24 | Code |
| `+0x0C` | array of actions | Code |

| Offset in an action | Content | Level |
|---|---|---|
| `+0x04` | float, value from 0 to 1 | Code |
| `+0x08` | state: `0x80` above 0.5, `2` blocked until released | Code |
| `+0x0C`, `+0x10`, `+0x14` | list of sources: count, capacity, pointer to pairs (type, code) | Code |

In the ini file, one section `[Controller {…}]` per device, and one line per action:

```
InputNN=type,code,type,code
```

There are two sources per action. The second one is `0,0` when it is not used. `{6F1D2B60-D5A0-11CF-BFC7-444553540000}` is the keyboard and `{00}` the first XInput gamepad. `Controller=` in `[System]` names the table to use at the start (`0x64C780`). The lines are read by `0x64C758`.

To add an action, these places assume 24: `0x64B501`, `0x64B540`, `0x64C758`, `0x64B20C`, `0x50EC33`, `0x50F683`, `0x50F9A6`. The name shown in the menu comes from `0x64B0E0` and the picture of the key from `0x45864D`. WotS3 Fixed adds one action this way, number 24.

## The 24 actions

Default keys. The names of the gamepad buttons are those of an Xbox controller.

| No. | Keyboard | Gamepad | Bit | Level |
|---|---|---|---|---|
| 0 | Up | D-pad up | `0x1` | Code |
| 1 | Down | D-pad down | `0x2` | Code |
| 2 | Left | D-pad left | `0x4` | Code |
| 3 | Right | D-pad right | `0x8` | Code |
| 4 | W | left stick up | left stick Y | Code |
| 5 | S | left stick down | left stick Y | Code |
| 6 | A | left stick left | left stick X | Code |
| 7 | D | left stick right | left stick X | Code |
| 8 | I | right stick up | right stick Y | Code |
| 9 | K | right stick down | right stick Y | Code |
| 10 | J | right stick **right** (see [below](#camera-options-and-camera-axes)) | right stick X | Code |
| 11 | L | right stick **left** | right stick X | Code |
| 12 | F | Y | `0x100` | Code |
| 13 | Enter | A | `0x200` | Code |
| 14 | E | X | `0x400` | Code |
| 15 | Backspace | B | `0x800` | Code |
| 16 | Space | Start | `0x4000` | Code |
| 17 | Q | Back | `0x8000` | Code |
| 18 | Page Up | left bumper | `0x10` | Code |
| 19 | Page Down | right bumper | `0x40` | Code |
| 20 | Z | left trigger | `0x20` | Code |
| 21 | C | right trigger | `0x80` | Code |
| 22 | M | left stick click | `0x1000` | Code |
| 23 | Left Shift | none | `0x8000000` | Code |

## Input bits

Besides the bits above:

| Bit | Meaning | Level |
|---|---|---|
| `0x2000` | right stick click on PS3. **Never set on PC** | Code |
| `0x10000`, `0x20000` | left stick Y, both directions | Code |
| `0x40000`, `0x80000` | left stick to the left, to the right | Code |
| `0x100000`, `0x200000` | right stick Y, both directions | Code |
| `0x400000`, `0x800000` | right stick X: negative, positive | Code |
| `0x1000000`, `0x2000000`, `0x4000000` | left, right, middle mouse button (`0x76EF84` to `0x76EFCB`), whatever the current device is | Code |

Sticks set their bits beyond half of their travel (`0x76EEC9` to `0x76EF7D`).

Combinations used by the game: confirm `[0x92A284]` = `0x200`, cancel `[0x92A288]` = `0x2000800` (written at `0x40DCF9` and `0x40DD03`), guard `0x4000040`, skip `0x1008000`.

## Key codes

| Type | Meaning | Codes | Level |
|---|---|---|---|
| 0 | nothing | | Code |
| 1 | key | DirectInput code, decimal | Code |
| 2 | axis | 0 left stick left, 1 left stick right, 2 left stick up, 3 left stick down, 4 right trigger, 5 left trigger, 6 right stick left, 7 right stick right, 8 right stick up, 9 right stick down | Code |
| 3 | button (table `0x86EFB4`) | 0 A, 1 B, 2 X, 3 Y, 4 left bumper, 5 right bumper, 6 Back, 7 Start, 8 left stick click, 9 right stick click | Code |
| 4 | D-pad | 0 up, 1 down, 2 left, 3 right | Code |

These codes are for XInput gamepads.

## One device at a time

The table in use (`[0x96CABC]`) is chosen at the start or in the key menu (`0x50F602`). The other device then does nothing in the game. `0x64AF70` tells whether the current device is the keyboard; the game uses it to choose the icons.

This is a limit of the original. Principle of the fix: when a key of the other device is pressed, make its table the current one, unless a key of the current device is still held. A movement of the mouse selects the keyboard. **Confirmed in game**, fixed in WotS3 Fixed.

## Menus

| Address | Role | Level |
|---|---|---|
| `0x76F740` | repeat of a held key: first after 10 updates, then every 2 | Code |
| `0x453A20`, `0x453A30`, `0x453A40`, `0x453A50` | repeated direction, one function per direction | Code |
| `0x50ED50` | key menu, update | Code |
| `0x50F971` | key menu, writes the new key | Code |
| `0x50F7C7` | key menu, refuses the mouse buttons | Code |

The original menus ignore the mouse wheel and the Esc key. Wheel and Esc are both read by the game (Esc is key 1, so `+0x7DD` of the keyboard), but no menu looks at them. WotS3 Fixed adds them.

## Camera options and camera axes

The options are the first bytes of the game state `[0x969A78]`. Default values are written by `0x41D0A0`.

| Offset | Option | Default | Level |
|---|---|---|---|
| `+0x00` | vertical direction, 1 = normal | 1 | Code |
| `+0x01` | horizontal direction, 1 = normal | 1 | Code |
| `+0x02` | turning speed | 2 | Code |
| `+0x03` | follow speed | 2 | Code |
| `+0x04` | avoid obstacles | 1 | Code |
| `+0x05` | automatic height | 1 | Code |

The menu changes the two directions at `0x5075B0` and `0x5075D0`. The cameras read the horizontal direction at `0x413178`, `0x4141E0`, `0x4146D6`, `0x41510E`, `0x417CEE` and `0x415D98`. The first-person camera (`CCameraFirstPerson`) ignores it. The turning speed is given in [Game loop and timing](engine-loop-and-timing.md#catalogue-cameras).

**Defect: with a gamepad, the camera turns the wrong way.** The right stick is computed as action 11 minus action 10 (`0x76EE7E`). The default table of the gamepad gives the right direction of the stick to action 10 (`0x64B9DB`) and the left direction to action 11 (`0x64BA46`): the two are crossed. The keyboard and the mouse are not crossed. That is why reversing the option repairs one device and breaks the other. A fix must handle the gamepad separately. Players who had set the option to "Inverted" must set it back.

**The same crossing breaks another scene.** To catch a blade with bare hands, the player must push both sticks. The game tests `0x400000` with `0x80000` (`0x63A697` held, `0x63AAEC` pressed). With a crossed right stick, the instruction on the screen asks for one direction and the game expects the other. With a gamepad the test must use `0x800000`. On the keyboard, D and J work.

Both were **confirmed in game** and are fixed in WotS3 Fixed.

## Mouse camera

`0x402130` does not read the movement of the mouse. It reads the **position of the cursor**, measures the distance to the centre of the window, divides it by the size of the window, multiplies it by 75, and puts the cursor back in the centre (`0x402255`). Consequences:

- small movements are lost in a dead zone (0.15, about 2 to 3 pixels at 1280×720);
- the pointer acceleration of Windows applies;
- a movement stops at the edge of the window, so part of a fast movement is lost during a long frame.

Only `CCameraBattle2` (`0x4133BF`) and `CCameraFollow2` (`0x415F98`) use it.

Principle of the fix: use the raw movement that DirectInput already gives in the mouse object (`+0x7E0`, `+0x7E4`), without dead zone, and do not multiply it by the frame time, since it is already a distance. **Confirmed in game**, fixed in WotS3 Fixed.

## Recentring the camera

The code that puts the camera behind the hero is still there. It tests bit `0x2000`, the click of the right stick, at `0x43EA3F` (and `0x4D9E9C` in a preview window). Nothing sets that bit on PC, because the table has no action for it. Principle of the fix: add an action that sets it. **Confirmed in game**: WotS3 Fixed uses the right stick click and the R key.

## Cursor

| Address | Role | Level |
|---|---|---|
| `0x402440` | update. After the camera has used the mouse, it puts the cursor back where it was | Code |
| `0x402630` | drawing | Code |
| `0x9699D0`, `0x9699D4` | saved position | Code |
| `0x9699E0` | time since the last movement | Code |
| `0x92A28C` | updates since the camera last used the mouse, 10 at most | Code |

The cursor disappears after 30 s without movement, with a fade of 1 s. With a gamepad it therefore stays on the screen for 30 s. WotS3 Fixed hides it as soon as the gamepad is used.

## Vibration

The vibration code of the console version is still in the program, but nothing makes a gamepad vibrate through XInput: only `XInputGetState` is imported, not `XInputSetState`.

| Address | Role | Level |
|---|---|---|
| `[0x96C97C]` | vibration manager | Code |
| `0x648100` | request: player, type 0 to 4 | Code |
| `0x647F80` | start: gives two motor values to the Gamebryo gamepad object | Code |
| `0x6480D0`, `0x648090` | timers, in seconds. Called once per frame at `0x40CD17` | Code |
| `0x647FF0`, `0x648140` | stop one, stop all | Code |
| `0x942328` | table of the types, 16 bytes each | Code |

| Type | Priority | First motor | Second motor | Seconds | Level |
|---|---|---|---|---|---|
| 0 | 0 | 0.5 | 0.5 | 0.4 | Code |
| 1 | 1 | 0.1 | 1.0 | 0.3 | Code |
| 2 | 255 | 0.5 | 0.5 | 1.6 | Code |
| 3 | 255 | 0.25 | 0.25 | 1.6 | Code |
| 4 | 255 | 0.1 | 0.1 | 1.6 | Code |

The game still asks for vibration in ten places: `0x43E131`, `0x43E161`, `0x4486A6`, `0x44B821`, `0x44C972`, `0x44CB4C`, `0x50F550`, `0x5F3893`, `0x5F3C63` and `0x646D91`. A mod could bring vibration back by replacing `0x647F80` and `0x647FF0` with calls to `XInputSetState`. I have not tried it (**Assumption**).

## Skipping logos and scenes

| Address | What it tests | Level |
|---|---|---|
| `0x5C407A`, `0x5C35A3` | skip of a film | Code |
| `0x5C2C25` | logos at the start | Code |

## Free camera

Two attempts of mine to add a free camera failed. What I learned may help the next person.

| Address | Role | Level |
|---|---|---|
| `[0x969A5C]` | camera manager. The current camera number is at `+0x44` | Code |
| `0x40FCB0` | gives the current Gamebryo camera (object at camera `+4`) | Code |
| `0x40F3F0` | update of the cameras, called at `0x5C132A`, after the characters | Code |
| `0x411BD0` | applies the new position to the scene node (`0x6AA830`) | Code |
| `0x41DB90` | may write the camera again later in the frame | Assumption |
| `0x5BA377`, `0x5D97EF`, `0x54D294` | other places that read the camera | Code |

In a Gamebryo node, local rotation, position and scale are at `+0x2C`, `+0x50`, `+0x5C`, and the world values at `+0x60`, `+0x84`, `+0x90`. For a camera, column 0 of the rotation is the view direction, column 1 is up and column 2 is right. Y is the vertical axis of the world.

Both attempts changed the camera at the end of `0x40F3F0` (`0x40F473`). Nothing moved on the screen, and I did not find the cause: either the key was never seen, or the position was written again later (**Assumption**). First check that your code runs, then that your key is read, for example with the keyboard bytes described [above](#devices).

The program also contains `CCameraDebug` and `CCameraDebugKeyboard`, two debug cameras that nothing creates.

## Defects and their fix

| Symptom | Cause and address | Principle of the fix | In WotS3 Fixed | Level |
|---|---|---|---|---|
| Camera turns the wrong way with a gamepad | crossed default codes, `0x64B9DB`, `0x64BA46` | change the sign for the gamepad only | fixed | Game |
| Blade catch fails although the sticks follow the screen | same, `0x63A697`, `0x63AAEC` | test the other bit with a gamepad | fixed | Game |
| Camera cannot be recentred | bit `0x2000` never set, `0x43EA3F` | add an action | fixed | Game |
| Gamepad plugged in later is ignored | `[0x96CA8C]` only set by the key menu | set it regularly | fixed | Game |
| One object lost per gamepad search | `0x64AB7B` to `0x64AB91` | free it | fixed | Code |
| Keyboard and gamepad cannot be used together | one current table, `[0x96CABC]` | switch at a new press | fixed | Game |
| Mouse camera loses small and fast movements | cursor position, `0x402130` | raw movement | fixed | Game |
| Wheel and Esc do nothing in the menus | never read there | send them as directions and cancel | fixed | Game |
| Mouse buttons cannot be assigned | refused at `0x50F7C7` | accept them | fixed | Game |
| Cursor stays 30 s when a gamepad is used | `0x402440` | hide it | fixed | Game |
| No vibration | no `XInputSetState` | see [Vibration](#vibration) | not done | Code |

## Open questions

- `LegacyInput=1`, and several gamepads at the same time, were not tested.
- Can the Gamebryo gamepad object used by the vibration code exist on PC? If it does with `LegacyInput=1`, old gamepads may vibrate.
- Why the free camera attempts had no effect.

## See also

- [Game loop and timing](engine-loop-and-timing.md)
- [Threads, memory and device](threads-memory-device.md)
- [Settings and achievements](settings-and-achievements.md)
- [Characters and combat](../6-gameplay/characters-and-combat.md)
- [World and distances](../5-world/world-and-distances.md)
- [Dead ends and open questions](../8-going-further/dead-ends-and-open-questions.md)

---

Previous: [Threads, memory and device](threads-memory-device.md) · [Index](../README.md) · Next: [Sound](audio.md)
