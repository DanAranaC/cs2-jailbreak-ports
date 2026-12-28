// The showroom has no rules to simulate: only that the list fits the models
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
const here = path.dirname(fileURLToPath(import.meta.url)), all = JSON.parse(fs.readFileSync(path.join(here, "../models/models.json"), "utf8"));
const out = process.env.GAMES_OUT || "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games", js = fs.readFileSync(path.join(out, "maps/scripts/showroom.js"), "utf8");
const MAP = JSON.parse(js.match(/MAP = (\{.*\});/)[1]), list = MAP.models, missing = Object.keys(all).filter(n => !list.some(q => q[0] === n) && !MAP.turning.includes(n) && all[n].group !== "part"); if (missing.length) { console.log("PROBLEM not in the showroom:", missing.join(" ")); process.exit(1); }
console.log(`showroom ok, ${list.length} models`);
