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
| Ladders | 17 hanging ladders, no floor: climb, let go of W, jump, catch the next one. The last 6 are violet and fall 1.3 s after somebody grabs them | 480 |
| Long jumps | flat gaps of 160, 172, 182, 190 | 0 |
| Hop | small plates that hold 0.7 s | 180 |
| Clock hands | half a clock face, hands sweep towards you: jump over gold, duck under silver | 0 |
| Wind | three streams lift you, inside you fly where you steer | 560 |
| Strafes | a glass wall in every gap: around it outside, inside, outside, inside | 0 |

A flat part always follows a rising one: part k and k + 2 are above each other and need 170 of room.
Guards: open climbs (both, tower only, moon only, none). A race with both goes on from the globe without a stop.

## The ladder climb (second try, 2026-12-27)
João about the first one (floors behind every ladder): "when I said to add a ladder climb, I meant it", look at jb_mreow, "it needs the right tone". Mreow, measured from its collision data: 21 ladders, 24 wide, about 96 high, no floor, the foot of the next one mostly 40 to 90 lower than the top of the last one. Ours was calculated and came out nearly the same (105 high, jumps fall 62 to 86). Only ideas and sizes were taken.
- Few ladders far apart do not work: players then arrive at the side of a ladder. `moon.py` stops if one is seen from less than 23 degrees off its side.
- Every ladder looks at the place 24 in front of the next one. Counted from the last to the first.
- The ladder you hold shines and plays its note. The script lets nobody skip more than one.

## Gears (2026-12-27)
João saw gears inside other models. `overlaps()` in `build_climb.py` now turns every gear, wheel and pendulum in the calculation and stops the build if one touches something, or if something goes through a clock. The old places gave 5 hits, the ones he saw among them. `--look` only prints them.

## How it is made
- `fly()` registers every jump. The builder stops when something is in the way, when a jump needs more than 93% of the speed that the run-up gives (`pace`), or when a body goes through the globe outside the hole.
- Feathers and hop plates: `solid_NAME` stands still, only the picture shakes. **Never shake the solid part under a player.**
- Clouds calculate the throw to the next cloud. S = straight up. The last one shoots steeply up through the hole.
- Music: `song.wav` (not in git) and its length in seconds in `song.wav.txt`. Without it the map has no music. Made 2026-12-27 with João's ElevenLabs account (Music v2.5, full orchestra, 126 bpm, drop with a flute solo). `song_original.mp3` = uncut. Cut at 15.3 s, a new phrase, because the start was too slow for him. **Check before publishing: does his plan allow this music in games?** Heard up to 4500 from the middle, so not on other islands.
- Sounds are our own (`noises`). Trees on the far islands are borrowed (`art.far_island`): replace before publishing.

## Found by the checks
- Version 1 went through the globe because clouds brought you to the shell almost sideways: the body needed 270 of way, the hole is 172 wide.
- A test player with full speed at once hides bad jumps (hard feathers: 128 of gap after 46 of run-up). Now the run-up is calculated.
- The glass walls first needed 309 of speed at the takeoff, now under 250.

## Not known yet
Nobody has played version 2. Only the game can show: how the ladder climb feels, how the wind feels, how hard the walls are, the look of the spire and the moon. Version 1 ran with 170 to 197 fps on felipe.
