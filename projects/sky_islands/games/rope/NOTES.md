# Jump rope (started 2026-12-28)
`map_workshop jail_sky_games rope`. Simulator: `node rope/rope.sim.mjs` (7 s).

A bridge of 16 slabs over the open sky, one giant rope turns around it. White rope: jump. The last one on the bridge wins, podium and waiting room like Arenas.
- **Tricks**, they always begin on top, with a word and a color: turns back, stops, two ropes, high rope (duck). Settings: none, some, many, and each one on or off.
- **Bridge falls:** slabs blink red for 3 s, then drop, from both ends to the middle. There is always room for everybody.
- **Modes:** last one, colors (stand on the called color and keep jumping), teams.
- **Speeds:** never two passes within .88 s (`AIR`), a jump lasts .75 s. Arcade had .67 s, that could not be survived for long.
- The hit is the line of the rope against a slim body, checked every 2 degrees, 4 units of the feet do not count.
- The script turns the rope itself (`Move`), so what it checks and what is drawn is the same angle.

**Only the game can show:** does the rope look smooth, is the hit fair with ping, is the direction of the turn the same as in the script (`roll`), is `sv_staminajumpcost 0` enough for the tenth jump in a row.
