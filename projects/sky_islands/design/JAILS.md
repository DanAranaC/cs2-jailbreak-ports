# The twelve jails, part 1: ideas (2026-12-28, João likes the pictures, the games below are a PROPOSAL)

João: three parts. **1 ideas** (pictures from Google Flow as reference), **2 creation**, **3 improving**. "Remember that the jail will have something in there and decoration too."

![reference](concepts/jails_reference.jpg)
Left outside, right inside. Computer pictures, only the direction: we build our own models, with OUR monsters (they are finished). Originals: Flow project "Criar imagem" of João. Sheet made by `concepts/jail_sheet.py`.

## Rules for all
- **Every jail has its own shape**, so that people know it from far away. That replaces "the same jail for all" in `DESIGN.md`. The same for all stays only what must work: three floor sizes, one door size, one way of flying.
- Free floor inside (proposal): for 1 about 224 wide, for 2 about 320, for 4 about 448. At least 160 high. A person is 72 high.
- The monster is always **outside** the bars and chained, never in front of the door. From inside it is seen through the roof or the bars.
- **One toy in the middle**, decoration along the walls, the way to the door stays free. Decoration has no collision or a simple one, so that nobody gets stuck.
- **No toy gives anything or opens the door.** Prizes come only from winning a minigame (below).
- Toys that move people (web) are off during the flight, people are frozen then.

## One by one
| | Shape | Toy | Decoration | Moves |
|---|---|---|---|---|
| 1 Eye (1) | giant astrolabe, cell on a column | telescope: look at the plaza | small painted eyes, candles, lenses | the three rings turn, the eye looks at the prisoner |
| 2 Moth (1) | lantern on a marble arch | lever: lamp on and off, the moth trembles at the light | hammock, butterflies in boxes, cocoons | lantern swings a little, dust of light |
| 3 Crown (1) | tower of three rings | throne: sit down and the empty king bows | torn banners, cups, broken crowns | rings turn against each other, the robe blows |
| 4 Mask (1) | the mask is the back wall | mirror: shows the mask laughing behind you | small masks, incense, carpets | the eyes glow, the lock shakes |
| 5 Wolf (2) | kennel with two arches | rope with a ball: kick it to each other | straw, bowls, bones, claw marks | the two heads pull against each other |
| 6 Spider (2) | low cage with eight sides, spider on the roof | web as a trampoline | cocoons, purple lamps, webs | legs pull at the clamps, cocoons twitch |
| 7 Serpent (2) | round temple, the body around it | eggs: one of them moves and hisses when touched | shed skin, moss, pool | the body slides slowly around the columns |
| 8 Ram (2) | gate with a heavy beam | gong: loud over the whole map, long pause after each hit | hay, trough, red signs | the ram hits the beam, dust falls |
| 9 Dragon (4) | big dome with marble arches | hill of gold to climb, coins fly | egg, fire bowls, burnt marble | breath of the dragon through the bars |
| 10 Hand (4) | cage in the palm | board game on a stone table (we have games for tables) | cracked floor with embers, rings | fingers pull at the chains |
| 11 Kraken (4) | glass ball with the cage on top | glass floor and ship wheel: turn it, the eye below follows | nets, corals, shells | water, arms, the eye |
| 12 Whale (4) | long gondola under the whale | organ of ribs: every key a tone | bunks, lamps | heart beats, gondola swings |

## Minigames in the jails (João, 2026-12-28)
João: "some of the jails to have minigames and stuff that the T can do to win something, like in the duo, they play a minigame against each other to win something (fast)". All details here are a proposal.

**Rules**
1. A game takes **20 s at most**. It starts by itself 3 s after the round starts, no button, one line of text explains it.
2. **OPEN of the guards works only after 25 s.** The guards take their guns in that time, and every game can end. Nobody plays during the flight.
3. Every jail plays **once per round**. A draw gives nothing.
4. Somebody alone in a jail for 2 or 4 plays against the monster (a time or number to beat).
5. **Prizes** (third version. João: "Serpent is too strong. Not every reward needs to do so much, full armor, bang, he, smoke, taser, deagle with 3 bullets are fine"). Mostly normal items, only Ram and Dragon give a power. Armor comes at once. Everything that can hurt or blind (proposal: 60 s after landing) comes later, so that no round ends in the first seconds. The winner glows gold for 5 s after landing.
6. Losing costs nothing (only the Crown is a bet). Nobody dies in the jail.

| Jail | Game, about 15 to 20 s | Prize |
|---|---|---|
| Wolf (2) | **Tug of war:** press E at the right moment, the ball moves to one of the two heads | **taser**, one shot |
| Spider (2) | **Jump the leg:** a leg sweeps over the web, faster and faster, who is hit is out | **smoke and bang** |
| Serpent (2) | **Hot egg:** give the shaking egg to the other one, who holds it when it hatches loses | **HE grenade** |
| Ram (2) | **Gong duel:** the eyes of the ram turn red, first on the gong wins, too early loses the point. Best of 3 | **Charge:** rush forward, everybody in the way is thrown back, 1 time |
| Dragon (4) | **Steal the gold:** take coins while it sleeps. It opens the eye: who moves loses his coins. Most coins wins | **Fire breath:** 3 s of fire in front of you, about 60 damage, 1 time. And full armor |
| Kraken (4) | **Leave the field:** the eye looks at a part of the floor, an arm hits there. Last one standing wins (alone: survive 7 hits) | **Deagle with 3 bullets**, no more ammo |
| Whale (4) | **Together:** the heart plays tones, all four repeat them on the organ | **full armor** for all four |
| Mask (1) | **The wrong mask:** one of the small masks on the wall is different, find it in 10 s | **bang** |
| Crown (1) | **The bet:** sit on the throne or not. Half the time 200 health, half the time 30 | the bet itself |

Eye, Moth and Hand keep only their toy (telescope, lamp, board game), so that not everything is a game.
Spider can use what was learned with the jump rope, Kraken with Colors, Whale with Simon of Undertale. **All twelve are built (2026-12-28), see `games/jails/NOTES.md`. The simulator plays every game, João has not played them yet.** The script counts wins, then change numbers. Open: balance, a jail for 4 gives a chance of 1 in 4, a duo 1 in 2.

## What the pictures do wrong (do not copy)
- Mask: the platform is far too big and the cell too small. Only mask, slab and cell stay.
- Moth: it must be pinned over the back of the lantern, not beside it.
- Hand and Crown: the cell is too small for its people.
- Wolf inside: only wolf heads of stone. Ours look in through the roof.
- Letters and signs on the walls: our own runes.

## Not known yet
- Which toys the game really can do. Sure is only what is built and played. Mirror and telescope are the least certain ones.
- How many moving parts twelve jails can have at the same time.
- Weight: a limit for the jails together is needed (the monsters have 49 MB). Proposal: also 50 MB, one set of marble, gold and glass for all twelve.

## Part 2, proposal
First ONE jail completely: outside, inside, toy, door, light. Proposal: the **Dragon**. It is the biggest, and the flight test needs a jail for 4. The other eleven after João likes it.
