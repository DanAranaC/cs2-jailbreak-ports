// Nothing to simulate: only that all model files are there
import fs from "fs";
const out = process.env.GAMES_OUT || "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games", all = "eye mask crown moth wolf spider serpent ram hand kraken whale".split(" "), miss = ["models/dragon/head.vmdl", ...all.flatMap(n => [`models/monsters/${n}.vmdl`, `models/monsters/${n}.obj`, `models/monsters/${n}_phys.obj`, ...["game", "normal", "rough", "ao"].map(t => `materials/monsters/${n}_${t}.png`)])].filter(f => !fs.existsSync(`${out}/${f}`));
if (miss.length) { console.log("PROBLEM run models.sh first:", miss.join(" ")); process.exit(1); } console.log(`monsters ok, ${all.length + 1} models are there`);
