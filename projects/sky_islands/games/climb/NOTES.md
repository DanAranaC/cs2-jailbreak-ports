# Sky climb: THE NIGHT GLOBE (map `climb`, addon `jail_sky_games`)
Load: `map_workshop jail_sky_games climb`. Build: `bash projects/sky_islands/games/build.sh climb` (CS2 closed). Only script and screens: `build_climb.py --script`. Test: `node projects/sky_islands/games/climb/climb.sim.mjs`.

João, 2026-12-27: "You decide. Make it look so cool that it doesn't look like cs2 anymore. Take inspiration in other games I have installed." About the old block climb: too easy, too straight, "more like a vertical bhop".

## João's first play test (2026-12-27, version 1)
"Overall good." Music really bad: he wants a real song. Feathers impossible. Cloud jump: he likes it, but it should also push forward, and he went through the globe. Easy and hard way looked the same (1:25 and 1:11, some parts with noclip). His idea: **the easy climb is part one, at its end a second, harder part opens with other mechanics: ladders, strafes, long jumps and so on.**

## Version 2
A marble clock tower with golden gears, on it a huge globe held by two wings: outside sun, inside night.
**THE TOWER** (climb 0): columns, clockwork (pendulums), feathers (hold 3 s), cloud jump, planets, star path. A beam of light lifts to the terrace over the globe.
**THE MOON** (climb 1, `moon.py`): starts there, around a crystal spire up to a crescent moon. Who falls stays up there.

| Part | What | Rise |
|---|---|---|
| Ladders | 17 hanging ladders, no floor: climb, let go of W, jump, catch the next one. The last 6 are violet and fall 2 s after somebody grabs them (hard 1.7, insane 1.4, impossible 1.25) | 480 |
| Long jumps | flat gaps, normal 175 to 198, hard 199 to 214, insane 212 to 225, impossible 228 to 244 | 0 |
| Hop | 9 small plates that hold 0.7 s, gap 150. Insane: 8 plates, gap 174, 0.5 s | 280 |
| Clock hands | half a clock face, hands sweep towards you: jump over gold, duck under silver | 0 |
| Wind | three streams lift you, inside you fly where you steer | 560 |
| Strafes | a glass wall in every gap: around it outside, inside, outside, inside. The harder, the longer the wall and the gap | 0 |

Guards: open climbs (both, tower only, moon only, none). A race with both goes on from the globe without a stop.

## Second play test (João, 2026-12-27): "overall it is pretty good and easy (except the ladder)"
- **Feathers "still impossible, the only hitbox is in the middle":** he was right. The solid part reached from 334 to 462, the picture from 150 to 520. Now the solid part is the same shape as the picture (`feather()`), and a test puts a player on many places of it.
- **Parts inside each other** (hop and wind, entrances of long jumps and clock hands): every part went 180 degrees around, so part k + 2 started at the same spot, only 180 higher. Now `TS` gives every part its own turn, the long jumps and the hop go on an outer ring. `crowded()` in `build_climb.py` stops the build when two parts touch, when something is in the room over a terrace, or in the way of a jump. With the old numbers it reports the places of his pictures.
- **Long jumps "not really long":** the gap was measured in the middle of the ring, at its inner edge it was 40 shorter. Now it is measured at the inner edge.
- **Difficulty** instead of Machines: normal, hard, insane. Moves and falls faster (`PACE` 1, 1.2, 1.4) and gives the moon other plates and walls (`lv` of a step, entities `long_0..2`, `strafes_0..2`, `hop_0_*`, `hop_1_*`). Best times are kept for each one. Speed a jump needs in the middle: 250 is the run, hard counts with 275, insane with 310 (`AIR`), so insane needs real strafing. Not proven that a person can do every insane jump.
- **Hold F for 2 seconds** = music off or on, only for that player (`music()` in `climb.js`). A short F is still the help card. On again starts the song from its beginning.
  - How: every place on the server has two `trigger_soundscape` over the whole map, `hear_N` (the song) and `hush_N` (a sound without volume), and a filter that lets only the player named `earN` count. Up to 64 players.
  - Measured in CS2 (2026-12-27, volume of the game in Windows): **leaving or switching off the song's trigger does not stop it reliably, a second soundscape must take over.** With both: off about 0.002, on about 0.045, three times in a row. The song repeats after its end (129 s). Tested with one player only.

## Third play test (João, 2026-12-27): insane too easy in the tower, too hard in the jumps
João: clockwork, cloud jump ("auto") and hop too easy, wind too, long jumps and strafes too hard for insane (1 in 20 tries for the last two walls): make a mode "impossible". Allow skips, reward good players.
- **Four difficulties.** `lvs` / `lv` = list of the difficulties (0 to 3) a thing is there for. `MAP.only` = all entities the script shows and hides for that. Old insane (226 to 241, wall speed 280) is now impossible, a little longer (228 to 244, 285). Insane is between hard and that (212 to 225, wall speed 256).
- **Skips:** on his own climb nothing sends a player back any more. A terrace further up saves and says SKIP. Ladders: start at any one, but only coming from the terrace over the globe, not from the moon down (that would be a cheated time).
- **Fast lane:** golden springs (`pad`) far outside in columns, clockwork and star path, on every difficulty. They only throw up (480), speed and way are the player's own. Not in planets: there the shell of the globe is in the way.
- **Star path has three ways:** stars (take turns), crystals inside (always there, fall at once), springs outside. In the middle stars and crystals are at the same height: change there.
- Columns, clockwork, stars: own smaller steps for insane and impossible, a pendulum over nearly every gap (30 higher than on normal, so it can not be jumped over).
- Clouds: insane drift and throw on in the direction the player flies (first it was the key he held: who strafed with A or D was thrown sideways, "kinda bugged"), impossible only up with his own speed. The last one always shoots through the hole.
- Hop: first try too hard (João: "all perfect, just hop that is too hard"; pendulums over 2, 4, 4, 7 gaps, plates held .7, .54, .32, .23 s, gaps up to 195). Now 1, 2, 2, 3 pendulums with free gaps between them, shorter gaps. He then needed 17 minutes ("I liked it a lot, just nerf a bit"): plates a little bigger, they hold .7, .65, .6, .5 s (`HOP`), and these pendulums hit only from 29 instead of 36 away. They swing as a wave: beat = one jump + 0.14 s, always the same period (2.6 s).
- Wind: turns around its middle (`SWIRL`), on insane and impossible it also rests (`BREATH`). Idea for good players: leave on the side where it blows to the next stream.
- Feathers and crystals fall sooner: `FALL` 1, 1.3, 2.2, 3.

## The ladder climb (second try, 2026-12-27)
João about the first one (floors behind every ladder): "when I said to add a ladder climb, I meant it", look at jb_mreow, "it needs the right tone". Mreow, measured from its collision data: 21 ladders, 24 wide, about 96 high, no floor, the foot of the next one mostly 40 to 90 lower than the top of the last one. Ours was calculated and came out nearly the same (105 high, jumps fall 62 to 86). Only ideas and sizes were taken.
- Few ladders far apart do not work: players then arrive at the side of a ladder. `moon.py` stops if one is seen from less than 23 degrees off its side.
- Every ladder looks at the place 24 in front of the next one. Counted from the last to the first.
- The ladder you hold shines and plays its note. Since the third play test everybody may start at any ladder and skip.

## Gears (2026-12-27)
João saw gears inside other models. `overlaps()` in `build_climb.py` now turns every gear, wheel and pendulum in the calculation and stops the build if one touches something, or if something goes through a clock. The old places gave 5 hits, the ones he saw among them. `--look` only prints them.

## How it is made
- `fly()` registers every jump. The builder stops when something is in the way, when a jump needs more than 93% of the speed that the run-up gives (`pace`), or when a body goes through the globe outside the hole.
- Feathers and hop plates: `solid_NAME` stands still, only the picture shakes. **Never shake the solid part under a player.**
- Clouds calculate the throw to the next cloud. S = straight up. The last one shoots steeply up through the hole.
- Music: `song.wav` (not in git) and its length in seconds in `song.wav.txt`. Without it the map has no music. Made 2026-12-27 with João's ElevenLabs account (Music v2.5, full orchestra, 126 bpm, drop with a flute solo). `song_original.mp3` = uncut. Cut at 15.3 s, a new phrase, because the start was too slow for him. **Check before publishing: does his plan allow this music in games?** Heard up to 4500 from the middle, so not on other islands.
- Sounds are our own (`noises`). Trees on the far islands are flat palms of CS2 (`art.FAR`). The song is an mp3 (`song_mp3` in `common.py`, 3 instead of 23 MB), the script starts it again at its end.

## Found by the checks
- Version 1 went through the globe because clouds brought you to the shell almost sideways: the body needed 270 of way, the hole is 172 wide.
- A test player with full speed at once hides bad jumps (hard feathers: 128 of gap after 46 of run-up). Now the run-up is calculated.
- The glass walls first needed 309 of speed at the takeoff, now under 250.

## Not known yet
Only the game can show: how hard and insane feel, whether the insane jumps are possible for good players, how the wind feels. A player moved by the console caught the first three ladders in the engine, not more.

## Tested in CS2 (2026-12-27, build of this round)
- Script switched off (`ent_fire game_script Kill`), a player dropped on every plate and standing still = solid: all 7 feathers from the tower end to 100 outside the middle, long jumps and strafe plates of normal, hard and insane, hop (normal), clock floor. Insane plates also after switching while the script ran.
- For such a test: with the script on it sends the player back in the air ("wrong way"), that looks like a landing. And a player who fell deep keeps his speed in noclip and shoots through the next plate: check him standing, not only not falling.
- Build after the third play test: all fixed plates of the four difficulties hold a standing player (43, 38, 33, 32). Not tested by a person: the new insane, impossible, springs, wind, hop beat. Not seen in pictures: the new steps of insane and impossible.
- **Pictures that are all the same: the game window is behind another window, then CS2 does not draw.** The player does move (getpos).

**2026-12-28 (João):** THE TOWER starts right behind its gate now (angles -24 to -72, radius 330 to 522), everybody looks through it. Before it was the empty side of the plaza. The hub brings players to the same place (`world.py`). The star sphere and the telescope stand at the edge of the plaza at 225 and 195 degrees.
