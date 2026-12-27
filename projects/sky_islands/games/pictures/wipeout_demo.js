// only for pictures: demo.py puts it behind the script in the CS2 folder for a minute and takes it out again
{ const me = () => players.find(p => !p.bot), D = "demo", at = (t, f) => later(t, () => { const p = me(); if (p) f(p); }, D), go = (t, cp, x, y, z, yaw) => at(t, p => { p.cp = cp; p.thrownAt = 0; move(p, [x, y, z], yaw); });
let begun = false; const old = game_.tick.game; game_.tick.game = dt => { old(dt); if (begun || now < 1 || !me()?.alive || me().team !== 2) return; begun = true; addBots(9);
  at(3, () => { options.play.level = "normal"; options.play.safe = "all but one"; start(); Console.Log("DEMO 0"); });
  go(14, 0, -270, -670, 70, 0); go(18, 1, 690, -330, 3, 90); go(21, 2, 650, 100, 3, 90); go(24, 3, 455, 672, 6, 180); go(27, 4, -640, 440, 6, 270); go(30, 5, -680, -190, 60, 270); go(33, 5, -680, -640, 262, 90);
  at(42, () => { options.play.mode = LAST; options.adv.film = "off"; options.adv.arms = "three"; start(); }); }; }
