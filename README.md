<p align="center"><img src="assets/header.png" alt="WotS3 Fixed" width="640"></p>

<p align="center"><b>English</b> · <a href="docs/README.fr.md">Français</a> · <a href="docs/README.de.md">Deutsch</a> · <a href="docs/README.ja.md">日本語</a></p>

# WotS3 Fixed

*A fix by Melankolio.*

**Unofficial fix for Way of the Samurai 3 (PC, Steam)**

It repairs the faults of the PC version, brings back what worked on PS3, and adds a few settings. The story, the content and the look of the game stay the same.

## Download

Get **`WotS3_Fixed_1.00.zip`** from the [latest release](https://github.com/Melankolio/WotS3-Fixed/releases/latest) and extract it.

## Installation

1. Start from the Steam game without any other mod. If in doubt, in Steam: right-click the game > Properties > Installed Files > Verify integrity of game files.
2. Put the `WotS3_Fixed` folder in the game folder, next to `WayOfTheSamurai3.exe`.
3. Close the game, then double-click `Install.bat` in the `WotS3_Fixed` folder.

If a file is not the original one, `Install.bat` says so and leaves the game as it was.

## First launch

Launch the game from Steam. A bar fills for about a minute while the game prepares its graphics effects. This happens only once.

If you had set the horizontal camera to "Inverted" to make up for the fault of the PC version, set it back to "Normal".

## Saves

Saves from the Steam game work. Saves made with content from Way of the Samurai 3 Plus can crash the game.

## Removal

Close the game, then double-click `Uninstall.bat` in the `WotS3_Fixed` folder: your original files come back. Your saves and settings are kept.

## What 1.00 fixes and adds

**(PS3)** = works as on PS3 again.   **(New)** = did not exist in the original game.

### Sound

- **(PS3)** Eleven tracks loop again: maps, night, battles and menu. They used to stop at the end of the track.
- **(PS3)** The area music fades out when a battle starts, instead of playing under the battle music.
- **(PS3)** Direction, distance and volume of sounds placed in the world.
- **(PS3)** Footsteps keep their intended volume.
- **(PS3)** Ambient sounds stop once you leave their area.
- **(PS3)** After you skip part of a scene, the next part plays its own voices and music.
- No more crackle when the Pause menu opens or closes.
- No more brief click when some sounds start.
- The game no longer closes when headphones are unplugged or Windows refuses a sound. Restart the game to get the sound back.

### Stability

- Fixed: crash when entering a name for a new game.
- Fixed: rare crash when leaving for a battlefield.
- Fixed: rare crash on the title screen.
- `Alt-Tab` during a scene no longer breaks it.
- **(New)** The game can use up to 4 GB of memory instead of 2.

### Smoothness

- **(New)** Frame rate of your choice: 30, 60, 90, 120, 150, 180, 210 or 240, at normal game speed. 60 by default. If the value is too high for your screen, the game picks the closest one below. V-Sync is always on. Below 30, the game slows down, as it always did.
- **(PS3)** No more stutter at each new lighting: the effects are prepared once and kept.

### Controls and camera

- **(PS3)** Horizontal camera: "Normal" turns the right way.
- **(PS3)** Catching the blade with bare hands: with a gamepad, the sticks now follow the instructions on screen.
- The camera follows the mouse directly: no more dead zone, and nothing is lost when the picture is slow. **(New)** Mouse speed from 25 to 300%.
- **(New)** In the menus, the mouse wheel moves up and down and Esc goes back.
- Switch between gamepad and keyboard at any time, without restarting. The cursor hides when you use the gamepad.
- **(New)** Recentre the camera behind the hero: R3 on the gamepad, R on the keyboard. Can be changed in the controls.
- **(New)** Left and right mouse buttons can be assigned to an action (attack, guard...) in "Remap Controls". Each action has two slots, so the key can stay. Nothing changes until you assign them. Esc cancels.

### Menus and text

- **(PS3)** Accented letters in French and German: same size and same line as the others.
- French version: 39 lines from three merchants and blacksmiths had stayed in English. They are translated.
- The faces of merchants, blacksmiths and companions are no longer blurred in their menus.
- Japanese version: two texts no longer overlap on the results screen.
- Title screen: the small dark square and the stray lines around the menu are gone.
- **(New)** When you quit: title screen, desktop or stay.
- **(New)** An explanation for every setting, including the original ones, and an Image tab. The other new settings are in the tabs of the game: Settings, Camera and Display Settings.
- **(New)** The logos and videos at launch can be skipped.
- **(New)** HUD size from 50 to 150%.
- **(New)** The game can keep running in the background (Settings > Display Settings). Windowed or borderless mode only, not full screen.

### Image

- **(New)** Experimental: screens wider than 16:9 (21:9, 32:9). The scenery fills the whole screen, the HUD moves to the edges, and these resolutions are always in the list, even on a 16:9 screen. The cutscenes and menus of the game were not designed for this format: menus stay in the centre, and cutscenes may show things at the edges that were meant to stay hidden. For the intended picture, choose a 16:9 resolution.
- The edges of the game's own shadows no longer crawl. **(New)** Shadow quality can be chosen.
- **(New)** Render scale from 50 to 200%: finer image or faster game. 100% by default.
- The picture was slightly blurred at any resolution other than 720p. It is now sharp.
- **(New)** Anisotropic filtering: 2x, 4x, 8x or 16x. 16x by default.
- **(New)** Anti-aliasing: FXAA or SMAA. Off by default.
- **(New)** Image sharpness: Off, Light, Medium or Strong. Off by default.
- **(New)** Depth of field can be turned off in the menu.

## What is in the patches

The patches in the `patches` folder only hold the differences with your own files. They cannot be read as text, so the `changes` folder describes them in plain text: files changed, addresses in the program, graphics code, music loops, translated lines.

They are useless without the original game. The only picture stored in full is the font, because its letters were redrawn.

Xdelta 3, by Joshua MacDonald, applies the patches. Its licence is in the `tool` folder.

## Notes

- The patches only work with your own Steam copy of the game.
- Unofficial fan fix. Way of the Samurai 3 is a trademark of its respective owners.
