// Nothing to simulate: only that the model files are there
import fs from "fs";
const out = process.env.GAMES_OUT || "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games", miss = ["models/dragon/head.obj", "models/dragon/head_phys.obj", "models/dragon/head.vmdl", ...["color", "normal", "rough", "ao"].map(n => `materials/dragon/skin_${n}.png`)].filter(f => !fs.existsSync(`${out}/${f}`));
if (miss.length) { console.log("PROBLEM make the model first (NOTES.md):", miss.join(" ")); process.exit(1); } console.log("dragon ok, model files are there");
