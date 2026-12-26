# Sky islands: THE PLAN

Our first own map. Started 2026-12-26. Working name `jail_sky_islands`, the real name comes later.
Test map 1 is made, not played yet: `tests/sky_test1/NOTES.md`. Numbers here are starting values, the gray map decides.

Marks: **[tested]** worked in our maps | **[files]** it is in the files of CS2, we never used it | **[open]** must be tested first (part 9).

![Top view](topview.png)

## 1. The idea in one minute
A prison on islands in the sky. **Every round the islands fly to new places**, while the prisoners watch from their cells. The warden grows living roads to the islands he wants. Prisoners look for seeds, and grow their own roads when nobody looks.

Three things that people should remember:
1. **The shuffle:** the islands glide into place at the start of every round. Every island is a `func_tracktrain` (the best of three ways, João 2026-12-26). Nobody can jump while the islands move.
2. **The living road:** a vine grows in front of you, and you run on it while it grows.
3. **The seed:** prisoners can grow a secret way, but it is loud, visible and can be cut.

If an idea does not make one of these three better, or the normal round better, it waits.

## 2. Rules of the map
1. The normal round comes first: cells, orders, walking to a game, playing it, last request.
2. Eight great games, not 25 okay ones.
3. Each game is understood in 10 seconds, starts with one button and works with 3 and with 30 players.
4. The random things change **where** and **how**, never **if**. All core games are there every round.
5. Everything a prisoner can do, a guard can hear, see or stop.
6. Nobody dies without understanding why.
7. The map works without server plugins.
8. Only our own work, things from CS2, or things with a clear license. So we **can** publish for everyone.

## 3. How a round goes
| Time | What happens |
|---|---|
| 0:00 | Prisoners wake up in open cells with a view of the sky. The islands start to glide |
| about 0:12 | Islands stand still. A horn sounds, the weather of this round is shown |
| 0:12 to 1:00 | Cell games. Guards take guns, the warden looks at the sky table |
| 1:00 | Cells open by themselves, if the warden did not do it before |
| after that | The warden grows a road, everybody walks, they play, he picks the next one |
| always | Seeds, secret ways, rebels |
| end | Last request on the old bridge |

Round time 10 minutes, no freeze time (as in Electric Revamp).

## 4. The places
Height 0 = the grass of the main island. The clouds are at -2200, below them you die.

| Place | Size | Moves? | What |
|---|---|---|---|
| **Main island** | 3200 x 1800 | never | cells, yard, armory, lighthouse |
| **6 docks**, 3 north and 3 south | 1600 x 1600 each | their islands change every round | 6 game islands |
| **Surf island**, west | 3000 x 4400 | never | surf needs exact ramps and its own light |
| **Mystery place**, east | 1400 x 1400 | empty in most rounds | a guest island |
| **The Roots**, under the main island | caves | never | secret ways, ledges that save you |

A player runs 250 units per second. Roads to the middle docks are about 1000 units (4 s), to the corner docks about 1700 (7 s), to the surf 2300 (9 s). Goal: at most 20 seconds from the cells to every game.

### Main island
- **Cells:** 12 cells in the cliff wall, for up to 36 prisoners. Bars and open sky on one side, the yard on the other.
- **Yard:** flat grass, visible from everywhere. Soccer (game 1) is played here.
- **Lighthouse:** the place of the warden, with the **sky table** on top.
- **Armory:** in the rock behind the lighthouse. Guns hang on a simple wall, as João liked it. Two ways in for guards, one secret way for prisoners.
- **Old bridge:** a broken stone bridge for last requests.

### The docks: every place feels different
Moving islands is only decoration when all places are the same. So the places have a character:

| Dock | Character | What it changes |
|---|---|---|
| North west | high, +400 | good view, hard to reach by jumping |
| North | near and flat | the easy one |
| North east | low, -300 | the armory can not see it |
| South west | low, -300, near the Roots | best for escapes |
| South | near and flat | cells look at it |
| South east | high, +400 | the lighthouse sees everything |

- Small **stepping stones** between neighbour docks: a risky way without a road. The docks have different heights, so most stones only work downwards. Up needs a mushroom. New neighbours every round = new escape ways.
- **The dock rule:** every game island has a landing in the south **and** in the north, always at the same point, and fits in its box. Then every island fits every dock, and the 6 roads are built only once.
- Islands **slide, they never turn**. That keeps shadows, buttons and games simple.

## 5. The eight games
**Not decided (João, 2026-12-26): he has own ideas for the games. The base of the map comes first, then we make this list new.** Until then it only shows what fits on the islands.

| # | Game | Where | How | From |
|---|---|---|---|---|
| 1 | **Yard soccer** | main island | two teams, first to 3. A ball over the edge comes back with an eagle sound | Electric Revamp **[tested]** |
| 2 | **Color temple** | island | Colors with commands: old stone floor, big pictures on the wall, timer | Arcade, Undertale **[tested]** |
| 3 | **Stone heads** (Simon) | island | 4 big stone heads sing and shine, repeat the row. No pause after the last one | Undertale **[tested]**, plus saved modes |
| 4 | **Sky whale** (dodge course) | island | you stand on a small flying whale that circles the island: rocks, beams, wind | Undertale **[tested]** as a platform |
| 5 | **Cloud floor** (spleef) | island | cloud tiles vanish when you shoot or step on them, low gravity | Undertale **[tested]**, plus saved modes |
| 6 | **Vine race** | island | see part 6. Lanes side by side, the road grows and dies behind you | **new** |
| 7 | **Wind sumo** | island | round platform. Flags show where the next wind comes from. Stay on. The guard picks strength and speed | **new** |
| 8 | **Sky surf** | west, fixed | 3 ways, damage choice, first places on a podium. The end flies through a waterfall | Undertale **[tested]** |

For all games:
- One panel in the same place on every island: **Start, Stop, Mode, Damage (0, 25, 50, deadly), Stop when N are left**.
- F opens the short help card. The rules also stand on the wall with one picture.
- A stand for guards that sees the whole game.
- Falling in a game follows the rule of the game, not the rule of the map.
- Every winner gets something.

**Guest islands** (after the core is finished): drawing garden (paint, Draw and guess), treasure island, cloud party with music, a duel arena. A guest comes in about 1 of 3 rounds.

**Later updates:** a new game island is one new part that fits a dock. With 8 islands for 6 docks, two are missing each round. The map can grow for years without a rebuild.

## 6. Ways to travel
| Way | Who | How it feels | How we make it |
|---|---|---|---|
| **Warden's road** | warden | grows from the main island to a dock in 4 to 8 s and stays until he closes it. It blinks 5 s before it falls | pieces that appear one by one |
| **Wild road** (Mario Odyssey idea) | everyone on it | press the seed, it grows, **you must go with it**. Too slow = it dies under you, press again | same pieces, and the tail dies |
| **Wind stream** | everyone | visible leaves carry you up or across | push by script, like the trampoline **[tested]** |
| **Bounce mushroom** | everyone | jump on it, always the same height | trampoline, 955 **[tested]** |
| **Falling rocks** | the brave | fall 0.6 s after your step, back after 8 s | like the tiles of spleef **[tested]**, but moving |
| **Climbing vines** | secrets | slow and quiet, under the islands | ladders **[tested]** |

### The living road, in detail
In Mario Odyssey a switch makes a flower road grow, and it does not stay. Our own version is a big vine, with our own look.
- A road is a line of pieces, 48 units long, 96 wide and at least 6 thick.
- Head speed: calm 170, normal 210, fast 235 units per second. A player with a knife runs 250, so he can always follow, but not sleep. Players with heavy guns are slower: check each gun.
- The tail dies 2.5 s after the head passed (calm 4 s). Pieces shake 0.7 s before they go.
- A road may turn, climb, make a loop around a rock, leave a gap to jump and split in two, where one way is shorter and harder.
- New start: 3 s after the last piece is gone, the seed glows again.
- Many players: the first one starts it, the others see a ring and a countdown of 3 s. Nobody is left behind by surprise.
- **Vine race modes:** normal, last one loses, no way back (one life), relay, mirror (you see the road only for 1 s).
- Sound tells the speed: each piece plays the next note of a scale. We make the notes ourselves.

### The seed: the prisoners' tool
- Each round 3 seeds hide in 3 of 12 places. E takes one. You see it in your hand line on the screen, others see a small green light on you.
- There are 8 pots with earth, 4 of them are awake each round. Seed + pot = a wild road to a dock, to the armory side or to the Roots.
- **Guards can answer:** the growing is loud and bright. The root has 150 health, shoot it and the road dies.
- A seed never gives a gun. It gives a **way**.

## 7. What changes every round
| What | How many |
|---|---|
| places of the 6 islands | 720 orders, 265 are allowed after each round (see the rule below) |
| weather | 6 kinds |
| awake pots and seeds | 4 of 8, 3 of 12 |
| open secret ways | 2 of 5 |
| guest island | about 1 of 3 rounds |

Rules for chance: an island never stays in the same dock twice. The same weather never comes twice in a row. Cards from a shuffled pack, no plain random (lesson of Arcade).

| Weather | Chance | What it does |
|---|---|---|
| Clear | 40% | nothing |
| Strong wind | 15% | wind streams are stronger, new ones appear |
| Thick clouds | 15% | you see only 1200 units. Good for prisoners, the horn of the guards is ready twice as often |
| Moon round | 10% | low gravity outside of the games |
| Storm | 10% | lightning hits marked rocks after a 2 s warning. A hit rock breaks |
| Golden round | 10% | two more seeds, winners get double |

No day and night: the light is baked into the map. Weather uses fog, sound and particles.

**Tools of the warden, all on the sky table:** a small model of the sky that shows which island is where. Press an island = its road grows. Press again = it closes. Also: open cells, stop all games, ring the horn (shows everybody who left the main island for 3 s, once every 60 s).

## 8. Falling and fairness
**Falling into the clouds kills**, prisoners and guards alike. But:
- Under the main island, 3 of 6 ledges are open each round. Who falls there lands in the Roots.
- After the fall starts you can steer for about 2 seconds. Good players save themselves.
- Roads have small raised edges, so nobody falls by walking straight.
- First 20 seconds after the cells open: a fall brings you back to the yard. Then the rule is real.

**Balance:** 1 guard for 2 to 3 prisoners. Weapons for prisoners are only at the end of a secret way that takes at least 40 s, and never more than 2 guns per round. We count how many rounds each team wins, and change numbers, not places.

**Secrets:** 5 ways, 3 small jokes and 1 big secret that needs several players and several islands. The big one is planned after the core games.

## 9. What CS2 can do, and what we must test first
Already sure:
- Platforms with players, pistons, tiles, surf, Simon, Colors, physics ball, one-player camera, menus, records. **[tested]**
- The script can teleport small parts, change their size and color **[tested]**, and give them a parent **[files]**
- Fog can be changed while playing (`SetFogStartDistance`, `SetFogEndDistance`, `SetFogColor`, ...). **[files]**
- `info_visibility_box` can switch hidden parts off while playing. **[files]**
- CS2 has cliffs, ferns, palms, ivy, banyan vines, leaf and waterfall particles, wind and thunder sounds. **[files]** It has no mushroom and no floating island: we make those.

**The hard truths:**
| Problem | Answer |
|---|---|
| A moving island has **no baked light** | in the open the sun does most of the work, so it may look fine. Dark rooms stay on the main island. Test T1 |
| In an open sky **almost everything is visible**. In Undertale only 4% of the map was drawn, here vis helps little | few polygons, simple far versions, far background islands in the small sky map. Frames are measured from the first day |
| The **radar** is one fixed picture | it shows the main island and the docks as circles. Icons for islands: test T8 |
| **Bots** can not walk on moving islands | tests use a simulator and real players |
| Games know fixed positions | every game counts from the **middle of its island**, from the first line of code |
| A round restart puts everything back | the script moves the islands after the restart, and sends it again after 1 and 3 s (lesson of Arcade) |

### Test map 1: eight questions, before any beautiful work
All gray, one small map `sky_test1`. Each test has a clear end.

| Test | Question | Good when | If not |
|---|---|---|---|
| T1 | does a whole island as one moving group look and work right? | no wrong shadows, you can walk, shoot, throw grenades on it | plan B |
| T2 | can it glide in while people watch? | smooth on João's screen | hide the move in a cloud |
| T3 | living road: is it fun? | João wants to run it again | change speed, width, tail |
| T4 | living road with several players | nobody falls through | bigger pieces, earlier collision |
| T5 | wind stream and mushroom | you land where you expect | fixed flight path by script |
| T6 | fall, steer, land on a ledge | João can do it 1 of 3 times | bigger ledges |
| T7 | frames with 8 islands full of plants | not more than 20% under Undertale on the same PC | fewer plants, simple far models |
| T8 | fog, storm and radar icons | they switch while playing | leave them out |

**Plan B, if islands can not move well:** the islands stay, with perfect baked light. Clouds cover the sky at the start, and the roads, streams, pots, stones and weather change every round. The design above still works, only the shuffle is lost.
**Plan C, a mix:** open islands move, islands with rooms stay.

## 10. How we build it
- **Code makes the map**, as in Undertale: change a number, get a new map quickly. No copied map this time, so we need a small set of building tools: island ground, landings, roads, panels, signs.
- **One island = one folder:** its shape, its game, its tests. Two islands never know each other.
- **João's hand work is safe:** decoration made in Hammer lives in its own prefab files. The code never writes into them.
- **One script** with a small core (round, shuffle, roads, help, panel, damage, winners) and the games as parts. Taken from `undertale.js`, `jail_arcade.js` and `projects/undertale/extras`.
- **Tests:** every game in the simulator, 1000 shuffles without a mistake, every island in every dock, every road walked at each speed.
- `DEBUG` switch and test commands from the first day: `!shuffle`, `!dock color north`, `!weather storm`, `!road 3 fast`, `!seed`, `!go`.
- Made on one PC only. Suggested: felipe, the stronger graphics card (RTX 3060, 12 GB).

### Order, with a gate after every step
| Step | What | Gate: go on only when |
|---|---|---|
| 0 | this plan | João says yes |
| 1 | test map 1 | T1 to T8 answered, plan A, B or C chosen |
| 2 | gray map: main island, 6 empty islands, roads, shuffle | walking around is fun without any game |
| 3 | the normal round: cells, armory, sky table, seeds, falling | a real evening with friends |
| 4 | games, one after the other: Color temple, Stone heads, Vine race, Cloud floor, Sky whale, Wind sumo, soccer, surf | each one is played and accepted before the next starts |
| 5 | second evening with friends | what is boring goes out |
| 6 | look: one island first, completely finished | João loves this one island |
| 7 | the look of all others, light, sounds, music | frames are still good |
| 8 | secrets, weather, guest islands | every secret found by its real way |
| 9 | last bug hunt, final build, publish | the checklist in `docs/5-lighting-and-builds.md` |

**If it gets too big, this goes first:** guest islands, storm, moon round, big secret, Wind sumo. **This never goes:** shuffle, living road, cells, armory, Color temple.

## 11. The look (later, but we already know the direction)
- Warm orange and brown rock, dark green plants, deep blue sky, white clouds, thin waterfalls. Strong shapes: arches, holes, hanging points, one island like a needle.
- Every island has its own shape **and** one own color, so you know it from far away.
- João's two pictures are **inspiration only**. We do not know who made them. Never copy them or give them to an AI tool.
- **Ground to walk on:** made by us, smooth and simple, own collision. **Cliffs, rocks and special things:** models, also with AI.
- One AI model must pass this before it goes in: license allows publishing, few polygons, simple far version, simple collision, same colors as the rest.

**AI tools for models:** first look, from articles and not from the licenses. Read the real license on the day we choose.
| Tool | What was written |
|---|---|
| TRELLIS / TRELLIS.2 | open, MIT license, runs on an own PC. Unknown if 12 GB is enough. **Look at this first** |
| Meshy | articles disagree about the free plan. Paid plan: commercial use |
| Tripo | free plan mostly described as not for commercial use |
| Hunyuan3D 2.1 | own license, not for the EU, UK and South Korea. A Workshop map is worldwide, so rather not |

Blender is needed to clean the models. It was not found on PC felipe.

## 12. Risks
| Risk | What we do |
|---|---|
| Too big, never finished | gates, one game at a time, the list of what goes first |
| Islands do not move well | test it before anything else, plan B is ready |
| Low frames | measured in every step, also on the PC of a friend |
| Beautiful but boring | gray first. The look starts only after two evenings with friends |
| Random feels unfair | all games always there, warnings before everything that hurts |
| A CS2 update breaks something | small tests stay in the project and can run again |
| Everything looks like three different games | one finished island is the example for all |

## 13. João decides
My suggestion is what the plan uses now.
| # | Question | Suggestion |
|---|---|---|
| 1 | Does falling kill? | yes, with ledges and 20 safe seconds after the cells open |
| 2 | Which games? | **open**, João brings his ideas after the base is settled |
| 3 | Seeds for prisoners? | yes, this is what makes the map ours |
| 4 | How many players normally? | made for 10 to 30, up to 36 prisoners |
| 5 | Can the warden choose where islands go? | no, only which roads grow. Surprise is the point |
| 6 | Name | later. The name must be free on the Workshop |

## Sources
- Our own maps: `docs/4-scripting.md`, `docs/7-surf-and-movement.md`, `docs/8-minigames.md`, `docs/9-next-port.md`
- CS2 files on this PC: `base.fgd`, `csgo.fgd`, `point_script.d.ts`, `pak01_dir.vpk`
- Flower roads: https://www.mariowiki.com/Flower_Road
- AI models: https://www.tripo3d.ai/blog/commercial-use-ai-3d-models , https://www.3daistudio.com/blog/best-free-ai-3d-model-generators-2026 , https://www.krea.ai/blog/best-ai-3d-model-generators-2026 (some are written by sellers)
