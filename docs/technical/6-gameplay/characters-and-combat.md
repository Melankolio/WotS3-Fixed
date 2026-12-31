# Characters and combat

[Index](../README.md) › [Gameplay](README.md)

How the program stores a character, how a hit becomes damage, and what difficulty, weapons and guarding change. Weapon records and their data are also covered in [Items, shops and rewards](items-shops-rewards.md). Who appears in the world is covered in [NPCs and companions](npcs-and-companions.md).

## Contents

- [Character object](#character-object)
- [Actions and animations](#actions-and-animations)
- [From contact to hit](#from-contact-to-hit)
- [Damage](#damage)
- [Difficulty](#difficulty)
- [Weapon in play](#weapon-in-play)
- [Techniques](#techniques)
- [Camera shake](#camera-shake)
- [Guard, evade and Instant Kill](#guard-evade-and-instant-kill)
- [Hits without effect](#hits-without-effect)
- [Known defects](#known-defects)
- [Open questions](#open-questions)
- [See also](#see-also)

In this page `g` is the global game state, whose address is stored at `0x969A78`. Its fields are listed in [Saves](saves.md). Unless a line says otherwise, everything here was **read in code**.

## Character object

A character is made of a main object C and several parts. The class of the hero is `CCharacterPlayer` (virtual table `0x85D784`). Its set-up function is `0x43AC60`.

| Pointer | Content | Level |
|---|---|---|
| `C+0x08` | D, the data of the character | Code |
| `C+0x14` | M, the current action | Code |
| `C+0x60` | index of the entity in the physics manager | Code |

Fields of D:

| Offset | Type | Meaning | Level |
|---|---|---|---|
| `+0x04` | i32 | index of the character; 0 is the hero | Code |
| `+0x90` | u32 | state flags, see below | Code |
| `+0xCC` | i32 | stance or weapon class; 8 and 9 use two weapons, `0xA` has none | Code |
| `+0xF0`, `+0xFC`, `+0x108` | pointer | the three carried weapons | Code |
| `+0x114` | i32 | current HP | Code |
| `+0x118` | i32 | maximum HP | Code |
| `+0x124` | u32 | timed bonuses: 1 attack × 1.5, `0x10` attack × 0.5, 2 defence × 1.5, `0x20` defence × 0.5 | Code |
| `+0x128`, `+0x12C` | u32 | slot (0 to 2) of the weapon in the main hand and in the other hand | Code |
| `+0x132` | u8 | not zero: strikes with the back of the blade | Code |
| `+0x140` | i32 | voice group | Code |
| `+0x150` | u32 | flags; bits 1, 2 and `0x10` drive a special "kills in one blow" rule | Code |
| `+0x15C` | u32 | bit `0x80`: killing this character is a fault, counted in `g+0x2D4` | Code |
| `+0x190` | i32 | floor: damage cannot bring HP below it | Code |
| `+0x194` | f32 | multiplier of the damage dealt | Code |
| `+0x198` | f32 | divisor of the defence | Code |

Known bits of `D+0x90`:

| Bit | Meaning | Level |
|---|---|---|
| `0x10` | a fall has started | Code |
| `0x80` | invincible, set by a script | Code |
| `0x10000` | guard was just pressed | Code |
| `0x20000` | guard was tapped (released quickly) | Code |
| `0x100000`, `0x200000` | dying, dead | Code |
| `0x400000` | knocked out | Code |

Related managers:

| Global | Content | Level |
|---|---|---|
| `0x969A7C` | characters | Code |
| `0x969AF4` | attacks | Code |
| `0x969A84` | effects and attack data | Code |
| `0x96C784` | physics | Code |
| `0x96C7A8` | techniques | Code |
| `0x96C7DC` | Instant Kill | Code |
| `0x96C8DC`, `0x96C8E0` | companion data, current companions | Code |

Useful functions:

| Address | Role | Level |
|---|---|---|
| `0x43B520` | puts an accessory on a character; refuses one that is already worn | Code |
| `0x438F10` | plays a voice of the character | Code |
| `0x4466E0` | swings hair and sleeves | Code |
| `0x442DFE` | turns the head towards a target | Code |
| `0x42BBF0` | jump | Code |
| `0x437E30` | fall | Code |
| `0x43A727` | keeps the feet on the ground | Code |
| `0x43106F` | moves an attacker towards the target | Code |
| `0x43FCB0` | reads the controls of the hero | Code |
| `0x447A20` | death or knock-out: counters and achievements | Code |

All of this logic runs in steps of 1/30 second. See [Game loop and timing](../3-program/engine-loop-and-timing.md).

## Actions and animations

The files are in `Character.bra`, folder `Common\Character\Action\`. They are identical on PC, on the American PS3 version and in 侍道３plus. Level: **Read in code**.

| File | Content |
|---|---|
| `SequenceList.bin` | number and name of each animation |
| `EventSequenceList.bin` | the same for story scenes |
| `ActionList.bin` | number and name of each action |
| `SeqPackPath.l` | list of the animation packs |
| `ActionPack.l` | stances |
| `*.mpk` | packs of animations; ordinary NIF files, big-endian even on PC. `RESIDENT.mpk` (24.8 MB) stays in memory |
| `MotionDatabase`, `ActionTable`, `AttackDatabase`, `AttackPartTable`, `DamageTable` | links between actions, attack shapes and reactions |

- An animation carries timed marks. The windows are read at `0x43B2D0` and `0x43D040`; changes from one animation to another happen at `0x43247C` and `0x432E85`.
- The record of the current action has a flag `0x40` at `+0x10`. A character who is hit during such an action takes double damage.
- A dialogue that makes a character draw plays a three-second close-up, then the sword is back in its sheath behind a fade. 110 scripts do this. It is original, not a defect.

## From contact to hit

```mermaid
flowchart LR
  A[Attack opens<br>0x431C30] --> B[Search for contacts<br>0x5C83D0]
  B --> C[Sort contacts<br>0x5C6930]
  C --> D[Check guard and evade<br>0x44B200, 0x44C390]
  D --> E[Damage<br>0x4481B0]
  E --> F[Death or reaction<br>0x447A20]
```

| Address | Role | Level |
|---|---|---|
| `0x431C30`, `0x44A090` | create the attack shape | Code |
| `0x5C7E10` | pool of 32 contacts | Code |
| `0x5C83D0` | search for contacts; keeps six values at `0x96C738` to `0x96C74C` | Code |
| `0x5C6930` | handles each contact | Code |
| `0x44C390`, `0x44B200` | decide hit, guard or parry, and play the guard sounds | Code |
| `0x4337A5` | short pause of both characters on impact | Code |
| `0x4376D0` | counts down the short invincibility | Code |
| `0x437BC0` | push in the air | Code |

## Damage

Everything below was **read in code** in `0x4481B0` (attacker, victim, attack data) and the functions it calls.

1. **Base.** The attack gives a base value (i16 at `+0x1A` of its data, 10 when there is none).
2. **Broken weapon.** If the attacker's weapon is broken, the result is 1.
3. **Attack** (`0x447310`). Base is multiplied by a factor that depends on the weight of the weapon, then the attack value of the weapon is applied:

   | Weight | 0 | 1 | 2 | 3 |
   |---|---|---|---|---|
   | Factor | 1.0 | 1.2 | 1.4 | 1.6 |

   `raw = base × factor × (1 + attack / 100)`. With an attack of −100 or less, `raw = base × factor / 100`.
4. **Back of the blade.** `raw × 0.9`.
5. **Personal multiplier** `D+0x194`. The minimum is 1.
6. **Defence** (`0x440A10`). `F = 1 + |defence| / 100`. A positive defence divides by F, a negative or zero defence multiplies by F.
7. **Vulnerable action** of the victim: × 2.
8. **Difficulty**, see below. The minimum is again 1.
9. **Special cases.** Some actions and flags replace the result by the whole current HP of the victim. Protected characters take 0.
10. The floor `D+0x190` is applied, then the new HP value is written.

With two weapons (classes 8 and 9), attack and defence are the better of the two and the weight is their average (`0x440950`, `0x440A10`, `0x440AE0`).

Attack types `0x77` to `0x7A` and `0x7F` to `0x82` skip steps 3 to 7 and use the base as it is.

The base PS3 version is reported to have a fault with a defence below −101. The formula above has no such fault: the PC version is sound on this point.

The function returns 1 for a death and 2 for a knock-out. When the victim is the hero, the loss is added to `g+0x2E8`, up to 999,999. Killing a character marked `0x80` in `D+0x15C` adds 1 to `g+0x2D4`, which costs 50 samurai points at the end of the game (`0x447420`).

## Difficulty

The level is a byte at `g+0xA1`. The program reads it in 16 places.

| Value | Level | Damage dealt by the hero | Damage received by the hero | Proof |
|---|---|---|---|---|
| 0 | easy | × 1.5 | × 0.5 | Code |
| 1 | normal (default of a new game) | × 1 | × 1 | Code |
| 2 | hard | × 0.5 | × 1.5 | Code |
| 3 | Instant Kill | all the current HP | all the current HP | Code |
| 4 | very hard, 侍道３plus only | × 0.3 | × 5 | Game |

In one-hit kill, bare-handed attacks keep normal damage. The switch is at `0x44837E`.

The original program does not know the value 4. It has no crash protection either: the name shown on the status screen (`0x5355B5`) would be an empty pointer.

Other uses:

| Address | Use | Level |
|---|---|---|
| `0x5324C8` | writes the choice made in the menu, without any limit | Code |
| `0x532540` | builds the menu in code; entries 2 and 3 need `g+0xA2` and `g+0xA3` | Code |
| `0x41AB19` | bonus of the final evaluation, floats at `0x85CBCC`: 5, 10, 20, 30; the total is limited to 120 | Code |
| `0x41B343` | chooses the points in the table `Evaluation` | Code |
| `0x43C1C5`, `0x43C45B`, `0x43DDC6` | choose what an enemy drops | Code |
| `0x5B0BDD` | chooses the weapons of an NPC | Code |
| `0x5A0979`, `0x62E910` | choose the strength of an NPC, table `NpcDefinition` | Code |
| `0x543B18` | achievement for finishing the game | Code |

The random spread of a new weapon also depends on the difficulty. Two tables in the program hold minimum and maximum values:

| Table | Rows | Reader | Content | Level |
|---|---|---|---|---|
| `0x869228` | 4 × 4 pairs | `0x5AFFE3` | four values of a new part (which kind of part: assumption) | Code |
| `0x8692E8` | 4 × 5 pairs | `0x5B1122` | attack, defence, durability, a field at `+0x6C`, weight | Code |

In the second table, attack and defence vary by ±1 in easy, ±3 in normal, ±7 in hard and ±10 in one-hit kill.

## Weapon in play

A weapon in play is an object of `0x164` bytes (created at `0x5B2241`, filled by `0x5B10E0`). The 116-byte (`0x74`) weapon record is copied at `+0x20`.

| Offset | Type | Meaning | Level |
|---|---|---|---|
| `+0x20` | u16 | number in `BladeList` | Code |
| `+0x64` | i16 | attack | Code |
| `+0x66` | i16 | defence | Code |
| `+0x68` | i16 | durability, 0 to 5; 0 is broken | Code |
| `+0x6A` | i16 | fourth value a blacksmith can raise | Code |
| `+0x6E` | i16 | weight, 0 to 3 | Code |
| `+0x80` | u32 | experience | Code |
| `+0x88` | i16 | level, 1 to 50 | Code |
| `+0xCC` | u8 each | techniques: 0 not learned, 1 learned, 2 replaced | Code |
| `+0x124` | u32 | flags; 4 = broken | Code |
| `+0x130` | i32 | wear | Code |
| `+0x134` | i32 | strain while two blades are locked | Code |

**Wear** (`0x5ADBF0`). Each guarded or parried blow adds wear. When wear reaches `durability × 600`, one point of durability is lost and wear starts again at 0. At 0 the weapon breaks.

**Level** (`0x5AD820`). At level 50 the durability is set back to 5, and the weapon never wears again.

**Locked blades** (`0x4371D7`). Strain grows to `600 × min(5, sum of both durabilities)`; then both weapons lose one point (`0x5ADC80`). If one of the two weapons is at level 50, nothing happens to either of them. The same test exists for the blade-lock screen (`0x463DA0`).

侍道３plus changes this rule: level 50 is no longer enough. Only a sixth value of durability, bought from a blacksmith, stops wear. See [What 侍道３plus adds](../8-going-further/plus-content.md).

A script command can break the weapons of a character (`0x578A70`).

## Techniques

| Data | Content | Level |
|---|---|---|
| `Common\Skill\SkillData.l` | 951 techniques of 118 bytes | Code |
| `KATATE.l`, `CHU.l`… | order of the technique list, one file per stance | Code |
| `g+0x50020` | 1,024 bytes: technique learned, by number in `SkillData` | Code |
| `g+0x50420` | 1,024 bytes: technique already evaded, so evaded automatically afterwards | Code |
| `g+0x50820` | u16: number of techniques learned | Code |
| `g+0x50822` | u16: number of weapons whose techniques are all learned | Code |

- Techniques are learned when a weapon gains a level (`0x5ADCF0`, `0x5ADE10`).
- The eleven stances counted by the achievements are high, middle, low, one-handed, side, spear, bare hands, quick draw, ninja, two swords and two ninja swords.
- `0x5E4C80` counts the techniques learned in a stance, `0x5E4CF0` the ones that exist.

## Camera shake

In a fight, the picture shakes when a strong blow of the player lands. The enemies' blows do not cause it.

| Item | Where | Level |
|---|---|---|
| Mark of the technique | flag 4 of byte 21 of its record in `SkillData.l`, byte `+0x17` of the record in memory. 441 of the 951 techniques have it, mostly strong blows and the last blow of a combo | Code |
| Start of the shake | `0x44862C` sets byte `+0xB6` of the fight camera (`CCameraBattle2`). It is the only place that does so | Code |
| Strength | float `+0xB8`, 1 at the start, then × 0.9 per update (`0x4130B7`) | Code |
| Movement | `0x412F40` moves the camera, and clears the byte at the end | Code |

The eye moves by up to 3.7 units, about 37 cm. **Confirmed in game.** Leaving the byte at 0 removes the shake. Starting the strength at 0.5 halves it (1.8 units measured), with the same duration. WotS3 Fixed offers both since 1.03.

The shakes written in story scenes are another mechanism (`0x441CF0`).

## Guard, evade and Instant Kill

- **Tap guard.** Pressing guard sets a flag and a counter (`0x436800`). Releasing within five steps of 1/30 s (`0x436830`) turns it into a tap. The tap is tested on impact at `0x44C219`. Level: **Read in code**.
- **Learning to evade.** When a technique that can be learned this way hits a tap, there is about one chance in five to remember it in `g+0x50420`. After that the hero evades it alone, as long as the setting `g+0x1B` is on (`0x44C1F7`). Level: **Read in code**.
- **Instant Kill** is a separate module (`0x5F1500` to `0x5F4000`). Its input window lasts 0.55 s and is counted down at `0x5F1960`.
- **Catching a blade with bare hands.** The program tests the wrong stick movement on PC, so the instructions on screen do not work with a gamepad. **Confirmed in game.** After a success, the hands open after about half a second while the blade stays still for about 1.9 s. This is the original animation, the same on PS3.

## Hits without effect

While I was adding a "back to the title" choice, I met a state where blows went through every enemy although everything seemed to move. The cause is worth knowing. **Confirmed in game.**

- The physics only moves when the game clock (`0x969A00`) has passed the time of its last step (`0x74E660`).
- The Start menu stops this clock with a byte at `+0xC` (`0x5BDD22`) and starts it again when it closes (`0x5BCE20`).
- Characters keep moving with a stopped clock, because their animations use the fixed step stored at `0x969A0C`.

If the menu is left by another way, the clock stays stopped: characters walk and strike, but nothing touches. In the original program this path cannot be reached, because leaving from the Start menu closes the game. A mod that adds a return to the title must start the clock again **before** the world is torn down (`0x5BD270`).

## Known defects

| Symptom | Cause | Address | Principle of the fix | Level | WotS3 Fixed |
|---|---|---|---|---|---|
| Catching the blade: stick instructions do not work | wrong stick test on PC | see [Input](../3-program/input.md) | test the sticks as on PS3 | Game | fixed |
| Rare crash when leaving for a battlefield | the function that names a weapon always copies 64 bytes, even from a shorter text | `0x5AD770`, copy at `0x5AD796` | stop at the end of the text | Code | fixed |
| In the technique list, one chain of the weapon 朧月夜 is linked by only one of its three branches | data (`CHU.l`) | none | correct the table; combat is not affected | Code | no |

## Open questions

- Meaning of most bits of `D+0x90` and `D+0x150`.
- Meaning of the fields `+0x6A` and `+0x6C` of a weapon.
- Field layout of `ActionTable`, `AttackDatabase` and `DamageTable`.
- Who fills the multipliers `D+0x194` and `D+0x198`.

## See also

- [Items, shops and rewards](items-shops-rewards.md)
- [Data tables](../2-files/data-tables.md)
- [NPCs and companions](npcs-and-companions.md)
- [Game loop and timing](../3-program/engine-loop-and-timing.md)
- [Known defects of the PC version](../1-start-here/known-defects.md)

---

Previous: [NPCs and companions](npcs-and-companions.md) · [Index](../README.md) · Next: [Items, shops and rewards](items-shops-rewards.md)
