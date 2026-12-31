<p align="center"><img src="assets/header.png" alt="WotS3 Fixed" width="640"></p>

<p align="center"><b>English</b> · <a href="docs/README.fr.md">Français</a> · <a href="docs/README.de.md">Deutsch</a> · <a href="docs/README.ja.md">日本語</a></p>

# WotS3 Fixed & WotS3+ Fixed

*Two fixes by Melankolio.*

**Unofficial fixes for Way of the Samurai 3 (PC, Steam)**

Two versions, to choose from. Both repair the faults of the PC version, bring back what worked on PS3 and add a few settings. **WotS3+ Fixed** also brings the content of Samurai Dou 3 Plus, released on PS3 in Japan only.

## Choose your version

| | WotS3 Fixed | WotS3+ Fixed |
|---|---|---|
| **What it is** | The original game, repaired. The story, the content and the look stay the same. | Everything from WotS3 Fixed, plus [the content of Plus](#the-content-of-plus-wots3-fixed-only), translated into English, French and German. |
| **What you need** | The Steam game | The Steam game and [your own disc image of Plus](#the-disc-image-for-wots3-fixed) |
| **Free space** | 500 MB | 2.5 GB |
| **Version** | 1.03 | 1.03 |
| **Download** | [Windows](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-1.03/WotS3_Fixed_1.03_win64.zip)<br>[Linux and Steam Deck (experimental)](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-1.03/WotS3_Fixed_1.03_linux64.zip) | [Windows](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-plus-1.03/WotS3%2B_Fixed_1.03_win64.zip)<br>[Linux and Steam Deck (experimental)](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-plus-1.03/WotS3%2B_Fixed_1.03_linux64.zip) |
| **Small update from the previous version** | [Windows](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-1.03/WotS3_Fixed_1.03_update_win64.zip)<br>[Linux and Steam Deck (experimental)](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-1.03/WotS3_Fixed_1.03_update_linux64.zip) | [Windows](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-plus-1.03/WotS3%2B_Fixed_1.03_update_win64.zip)<br>[Linux and Steam Deck (experimental)](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-plus-1.03/WotS3%2B_Fixed_1.03_update_linux64.zip) |

All packages need a 64-bit PC. Install only one version at a time.

## New in 1.03, and how to update

1.03, for both versions, fixes a rare crash and the crash or loud noise of some scenes, adds a setting for the camera shake in fights, and makes falling bodies, screens and small animations right above 30 frames per second.

In WotS3+ Fixed 1.03, the secret outfits of the companions can also be unlocked for your character: turn the outfit on in Secret Settings, then defeat the companion with the blunt side of the blade while she wears it.

Before that, 1.02 repaired the memory of a wife in New Game+ (WotS3+ Fixed only), and 1.01 gave every character its own shadow (**[comparison images, 1.00 and 1.01](https://imgur.com/a/wots3-wots3-fixed-v1-00-vs-v1-01-3TPuIvj)**).

If you have the version just before (WotS3+ Fixed 1.02, or WotS3 Fixed 1.01), the small update is enough. For WotS3+ Fixed, you do not need the disc image again. Your saves and settings are kept.

With an older version, apply the missing updates in order: WotS3 Fixed [1.01](https://github.com/Melankolio/WotS3-Fixed/releases/tag/fixed-1.01), WotS3+ Fixed [1.01](https://github.com/Melankolio/WotS3-Fixed/releases/tag/fixed-plus-1.01) and [1.02](https://github.com/Melankolio/WotS3-Fixed/releases/tag/fixed-plus-1.02).

1. Extract the update, then put the `WotS3_Fixed_Update` or `WotS3+_Fixed_Update` folder in the game folder, next to `WayOfTheSamurai3.exe`. Leave the folder of the patch where it is.
2. Close the game. On Windows, double-click `Update.bat` in that folder. On Linux, open a terminal in that folder and type `bash Update.sh`.

If your game files are not those the update expects, it says so and changes nothing.

## The disc image, for WotS3+ Fixed

WotS3+ Fixed does not contain the game Plus: it takes its content from a disc image (.iso) of your own copy of Samurai Dou 3 Plus. It has to be the Japanese PS3 disc **BLJS50009, version 1.00**, decrypted. The installer checks it and refuses any other. This page does not say where to find it.

## Installation

There is also a [guide on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3867550502), with the installation, the update, the recommended settings and common questions.

1. Start from the Steam game without any other mod. If the other version is installed, [remove it](#removal-or-changing-version) first. If in doubt, in Steam: right-click the game > Properties > Installed Files > Verify integrity of game files.
2. Extract the package, then put the `WotS3_Fixed` or `WotS3+_Fixed` folder in the game folder, next to `WayOfTheSamurai3.exe`. To find the game folder, in Steam: right-click the game > Manage > Browse local files.
3. WotS3+ Fixed only: put your disc image in the `WotS3+_Fixed` folder.
4. Close the game, then:
   - **Windows**: double-click `Install.bat` in that folder.
   - **Linux**: open a terminal in that folder and type `bash Install.sh`. On Steam Deck, switch to desktop mode first.

WotS3+ Fixed takes up to three minutes to install. If a file or the disc image is not the right one, the installer says so and leaves the game as it was. Nothing is downloaded.

On Windows, an antivirus can raise a false alarm, because the program of the game is modified.

Linux: you need a 64-bit system (x86_64) from 2022 or later, and Python 3 for WotS3+ Fixed. Steam Deck already has it. The installation was tested on Linux, but the game itself was not: that is why it is experimental.

## First launch

Launch the game from Steam. A bar fills for about a minute while the game prepares its graphics effects. This happens only once.

If you had set the horizontal camera to "Inverted" to make up for the fault of the PC version, set it back to "Normal".

## Saves

Saves from the Steam game work with both versions. Keep a copy of them before you play WotS3+ Fixed: once you have saved with content from Plus, the save can crash the original game and WotS3 Fixed.

## Removal, or changing version

Close the game. On Windows, double-click `Uninstall.bat` in the folder of the installed version. On Linux, open a terminal in that folder and type `bash Uninstall.sh`. Your original files come back. Your saves and settings are kept. You can then install the other version.

## Report a problem

Look at the [known problems](https://github.com/Melankolio/WotS3-Fixed/issues/1) first, then [open a report](https://github.com/Melankolio/WotS3-Fixed/issues/new/choose). A short form asks for what is needed. You can write in English, French, German or Japanese. You need a free GitHub account.

## The content of Plus (WotS3+ Fixed only)

- 40 weapon parts, sold or found in the game.
- Sixteen accessories and three items: oil, whetstone, and a remedy that brings maximum vitality back to 1000.
- Osei, Itsuse, the Princess and Sensei can become your wife, with their own conversations.
- More rewards at the end of a game. The 12 accessories sold as paid content for the PC game are not given.
- A fifth difficulty to unlock, "Very Hard".
- From level 50, the blacksmith can make a weapon that never wears out.
- New outfits, and a heroine with her own voice.
- Secret outfits for the companions, to unlock.
- Everything is translated into English, French and German, with the words of the official version. The Japanese text is the original one.
- **(New)** A list of achievements in the game: the 50 of Steam and 10 for Plus, with a message on screen. The 10 for Plus are not on Steam: the game keeps them in an unused part of System.dat, next to your saves.
- The logo of Plus on the title screen, while loading and in the Pause menu.

## What 1.03 fixes and adds (both versions)

**(PS3)** = works as on PS3 again.   **(New)** = did not exist in the original game.

### New in 1.03

- Fixed: rare crash while the game was loading its sounds, mostly when going back to the title screen.
- Some scenes crashed or made a loud noise, because the game lost its place in their sound file. The long final scene of one ending was one of them. They now play normally.
- **(New)** Camera shake in fights: the picture shakes when your strong blows land. Choose None, Reduced or Normal (Settings > Camera). Normal by default, as before.
- Above 30 frames per second, some things still followed the original pace. Now: bodies fall smoothly instead of in jerks; the sheathed sword no longer jumps at the belt when you change movement; the black screen between two places is no longer cut short; in the shops, the exit icon no longer vanishes and the merchant's second line no longer stays too long.
- Some menus, speech bubbles, minigames and small animations moved only 30 times per second, whatever your setting. They now move at your frame rate, with the same duration.
- At the castle, a door and a jar could appear in the middle of the bridge. They are now drawn in their own place, like the other objects you can push.

### New in 1.01

- Every character and every outfit now casts its own shadow. The game had only two shapes for everybody, with the build of an average man: it showed most on women, children and very large characters. The shadow of a character smaller or taller than normal is also at the right height.
- An unlocked character that you play keeps its full detail. Its model used to become coarser as soon as the camera was 2.5 m away.
- Fixed: crash when Windows takes the display away for a moment while a video plays.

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
- Fixed: crash when Windows takes the display away for a moment (screen waking up, sometimes `Alt-Tab`).
- `Alt-Tab` during a scene no longer breaks it.
- **(New)** The game can use up to 4 GB of memory instead of 2.

### Smoothness

- **(New)** Frame rate of your choice: 30, 60, 90, 120, 150, 180, 210 or 240, at normal game speed. 60 by default. If the value is too high for your screen, the game picks the closest one below. V-Sync is always on. Below 30, the game slows down, as it always did.
- The game no longer keeps a whole processor core busy just to wait for the next frame: less heat and noise.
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

## What is in the packages

The patches hold the differences with your own files. They are useless without the Steam game. A few reworked pictures come whole, or nearly whole: the font, the title screen and pictures of the menus. The shadow shapes were built from the simplest models of the game (and of Plus, in WotS3+ Fixed), and two lists of characters come with them. In WotS3+ Fixed, the logo of Plus and the 60 pictures and Japanese texts of the achievement list come from Plus.

The patches cannot be read as text, so the `changes` folder describes them in plain text. The installer of WotS3+ Fixed can be read too: `tool/WotS3Plus.cs` on Windows, `tool/WotS3Plus.py` on Linux.

## For the curious

The [technical documentation](docs/technical/README.md) explains how the game and its engine work, with the tools used to study them.

## Notes

- The patches only work with your own Steam copy of the game.

## Rights, licences and credits

- Way of the Samurai 3 and Way of the Samurai 3 Plus belong to their rights holders: **©Spike Chunsoft Co., Ltd. Developed by ACQUIRE Corp. All Rights Reserved.** PC version by Ghostlight Ltd. These patches are unofficial, neither made nor approved by these companies.
- My own work is free to reuse, change and share, as long as you credit Melankolio: MIT License for the code, CC BY 4.0 for the texts. This does not cover anything that comes from the game. Details: [rights and licences](LICENSES.md).
- [Xdelta 3](https://github.com/jmacd/xdelta) 3.3.0, by Joshua MacDonald, applies the patches: Apache License 2.0.
- [libsndfile](https://github.com/libsndfile/libsndfile) 1.2.2, by Erik de Castro Lopo and others, converts the voices of the heroine in WotS3+ Fixed: LGPL 2.1. It includes mpg123 and LAME (LGPL), and FLAC, Ogg, Opus and Vorbis (BSD).
- Two of the changes against the crash when entering a name come from [wardite](https://github.com/nathan-baggs/wardite), by Nathan Baggs: Boost Software License 1.0. Many thanks.
- The licences of Xdelta 3 and libsndfile are in the `tool` folder of the packages.
- These patches were built with the help of Claude, the AI made by Anthropic, for technical assistance.
