# Surf, bhop and movement

Found with jb_undertale, 2026-12-24/25. Full records: `projects/undertale/tests/ramp_test/NOTES.md` and `tests/surf_course/NOTES.md`.

## Ramps: the short answer
**Use the original pieces. Each one is an own convex hull (`physicsType` `convex_single`) inside a `func_brush`.** João finished all three difficulties and called it "way better than the current ports".

| Way to build the same ramp | Dead stops in 160 launches |
|---|---|
| original pieces, world mesh (what an import gives) | 0 |
| one welded clip mesh, 5 degree curve | **15** |
| one welded clip mesh, 1 degree curve | **30** |
| **original pieces, hulls in a `func_brush`** | **0** |
| fine 1 degree hulls | 0, but 9 speed losses |

- The advice in surf mapping guides (one welded, very smooth mesh) was the **worst** choice here. The compiled mesh was clean, so it is the engine that stops the player at the joints. Why is not known.
- Valve changed surfing several times (2025-07-28, 2025-11-04, 2026-01-21). Advice on the internet may be older. **Test again after a big CS2 update.**
- The world mesh was clean too. `func_brush` was chosen because ramps for each difficulty must switch on and off.

**Look for ramps outside the surf room too.** Arcade has a small surf inside one jail, made of plain rock pieces without the ramp texture: the same stops, found only when João asked.

**Fewest joints:** two straight pieces with the same shape, end to end in one entity, become one long piece (`surf_ramps()` in Undertale). `!auto` had 0 stops there, João still got one by hand.

## Steps between ramps
Undertale had two steps of 8 units down. João felt them as "not connected". We moved the corners so the surface is closed, and left everything else as it was. Look for steps before the first test: `ramps.py` lists the joints.

## The ramp needs a second, visible copy
An entity gets no baked light. So each ramp has a copy in the world without collision (`physicsType` `none`) that is a little larger.
- Move every face **straight out** by 0.25 (`rooms.lifted`). Growing the corners along x, y and z let the real ramp stick out and made hard diamond-shaped shadows. The fix is calculated, not yet seen in the game.
- Leave faces against the next piece where they are, or an edge sticks out at each joint.
- When corners are moved, update normal **and** distance of the face.

## Test it with numbers
- **`!auto`:** the script puts the player on the ramp before every joint at several heights and speeds, waits 14 ticks and counts stops and losses. It found the same places where João was stopped by hand. 408 launches super easy, 636 hard: 0 real stops.
- Launch points must be in free air. Two "stops" were only launch points inside another ramp.
- A loss of 2 to 7 percent happened 7 times by hand, mostly landings. Four of them came after a curve, cause unknown.
- **Order: one ramp, then the whole course, then the map.** João surfs each one.

## Settings
| Setting | Value |
|---|---|
| `sv_airaccelerate` | 300 in Undertale and Arcade, set by the map script. A server may set its own |
| `sv_enablebunnyhopping` | true |
| `sv_jump_precision_enable` | false |
| `mp_solid_teammates` | 0 |

## Movement in the script
| Thing | How |
|---|---|
| Auto bhop | hold jump. On landing, `Teleport({velocity})` with up speed 301.99 and the flat speed of the last moment in the air |
| Low or high gravity | every tick in the air: up speed + 800 × (1 - gravity) × tick time |
| `trigger_push` | CS:GO **adds** the push to the player's own speed. Running into the jump pad = 250 + 650. In the air add it once, on the ground friction works against it every tick. João: "trampoline is perfect" |
| Slower or faster player | there is no maximum speed in the script API. Slower works by scaling the speed down. Faster (Arcade's car, measured with walking bots): set the **whole** speed with `Teleport({velocity})` every tick on the ground. Adding only a part of the difference gets eaten by friction, `Move({velocity})` reaches 315 instead of 380. The pushed player counts as in the air for a tick and can not climb steps: when he hardly moved, stop pushing for 0.2 s |
| Forward ban (backwards race) | compare the view angle, send the player back |
| Fall damage off | keep a mark per player, cancel the damage in the event |

`Move({velocity})` keeps the client smooth for small corrections, `Teleport` is for real changes of speed.
