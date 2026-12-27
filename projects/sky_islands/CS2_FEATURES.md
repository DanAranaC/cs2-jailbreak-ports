# "Is this really CS2?" New features for our games

João, 2026-12-26: use what is new in CS2, so that people ask this question. Found in the files of CS2 on this PC (`point_script.d.ts`, `*.fgd`, `pak01`) and on the web.

Marks: **[played]** works in one of our maps | **[built]** in a map, João has not seen it yet | **[files]** Valve documents it, we never used it | **[open]** needs a small test first.

## The features
| Feature | What it can do | State |
|---|---|---|
| **Floor as a screen**: many small `func_brush`, `SetColor` by script | pictures, waves, countdown and shapes on the floor. Cells can also vanish | [built] Colors |
| **Third person camera**: `GetCustomCamera`, `FOLLOW_POSITION` | follows a player or **any entity**, does not go through walls, the mouse turns it | [built] winner of Colors |
| Camera at a fixed place or moved by script | from above, from the side, flights | [played] agar.io, paint |
| **Own screens**: `custom_hud_layout` | menus with mouse, cards, bars that shrink smoothly (css transition: one message, no traffic) | menus [played], smooth bar [built] |
| **Lights that change**: `light_omni2` dynamic, `SetColor`, `SetBrightnessScale`, `SetStyle` | the whole room gets the color of the order, storm, disco | [built] Colors |
| **Volumetric fog**: `env_volumetric_fog_controller`, light with `fog` on | beams of light you can see | [files]. Commented out in csgo.fgd, so [open] |
| **Particles**: `info_particle_system` | confetti [played], sparks [built], fireworks, lightning, snow, splash | |
| **Panorama on a wall**: `info_offscreen_panorama_texture` | an animated screen in the world, driven by css classes | [open]: does it work in a Workshop map? |
| Material with numbers from outside: `SetRenderAttribute` | one model changes its look, water rises, things dissolve | [files], for models |
| Outline: `Glow` | mark a target, the one who is it, who made a mistake | [played] |
| Other body: `SetModel`, `SetModelScale` | tiny or huge players, chickens | [open] for players |
| Grenades by script: `SpawnGrenadeProjectile` | smoke that fills a room, a rain of flashbangs | [files] |
| Spawn anything: `Entities.Spawn` | no need to prepare it in the map | [files], Valve calls it experimental |
| Keys: W A S D, jump, crouch, E, mouse buttons, R, F | drive, steer, play notes | [played] |
| Real shadows and light on moving things | flying islands | [played] |

**Not possible or not known:** reading letter keys, the place of the mouse (invisible buttons over a fixed camera do the job, `docs/10-own-assets-and-games.md`), a sound for only one player from the script.
**Always:** give back camera, cursor and movement at every way out (`docs/4-scripting.md`). Never take the camera of a guard.

## Ideas for every game
| Game | The "is this CS2?" moment |
|---|---|
| **Colors** | the floor is a screen, 30 commands, wrong cells fall away |
| **Timer deathrace** | blocks fill with light like a clock before they go, the whole island changes between green and blue light with the beat |
| **Arenas** | name against name on the screen before the fight, the walls sink into the floor, the ladder of winners as a live board |
| **Hide and run** | the guard sees through the camera of a drone, a cloud of smoke moves over the field, own cover that comes out of the ground |
| **Sky climb** | a ghost of the best run climbs next to you, wind you can see, the light changes with the height |
| **Wipeout** | third person like Fall Guys, big soft balls, water that rises |
| **Sky race** | third person flight with a trail behind you, rings light up in order, live places on the screen |
| **Slither** | camera from above, the snake glows in the color of the player, dead snakes become light dots |
| **Guitar hero** | notes run on a road of light, the crowd light follows how well you play |
| **Chess** and three more board games | [built] two giant hands pick up the pieces, every piece takes in its own way, screen like chess.com, computer player (`games/chess/NOTES.md`) |
| **Arcade machines** | the whole screen becomes the old machine: own HUD, camera in front of the picture |
| **The islands** | a camera flight over the new sky at round start, for the prisoners in the cells |

## Sources
- `point_script.d.ts`, `base.fgd`, `lights2.fgd`, `csgo.fgd` of this PC, addon `cs_script_demo`
- https://developer.valvesoftware.com/wiki/Counter-Strike_2_Workshop_Tools/Scripting
- https://community.skin.club/en/news/cs2-update-adds-map-scripting-tools-for-custom-huds
- https://cs2news.gg/cs2-update/cs2-update-2026-08-24-fd04856 (own screens and cameras are new since August 2026)
