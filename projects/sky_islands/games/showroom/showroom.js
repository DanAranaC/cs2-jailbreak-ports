// The showroom has no game. The script only checks the collision of every model with traces and writes one line into the console: SHOWROOM ...
import { Instance } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
const V = (x, y, z) => ({ x, y, z });
let before = new Map();
function wheels() {       // does everything that should turn really turn? Compared with the last check
    const now = new Map(Instance.FindEntitiesByClass("func_rotating").map(e => { const a = e.GetAbsAngles(); return [e.GetEntityName(), [a.pitch, a.yaw, a.roll]]; })), still = [...now].filter(([n, a]) => before.has(n) && Math.max(...a.map((v, i) => Math.abs(v - before.get(n)[i]))) < .1).map(q => q[0]);
    Instance.Msg(`WHEELS ${now.size}, ${before.size ? still.length + " stand still " + still.join(" ") : "first look"} | ${[...now].map(([n, a]) => n + " " + a.map(v => v.toFixed(0)).join(",")).join(" | ")}\n`); before = now;
}
function check() {
    wheels();
    const bad = []; let solid = 0;
    for (const [name, at, touch, hi] of MAP.models) {
        const x = at[0] + (touch[0] ?? 0), y = at[1] + (touch[1] ?? 0), hit = Instance.TraceLine({ start: V(x, y, at[2] + hi[2] + 60), end: V(x, y, -20), ignorePlayers: true });
        if (touch.length) { solid++; if (!hit.didHit || hit.end.z < at[2] + Math.min(touch[2] - 1, hi[2] * .3)) bad.push(`${name} is not solid (${hit.end.z.toFixed(1)}, wanted ${touch[2]})`); }
        else if (hit.end.z > 2) bad.push(`${name} should not be solid (${hit.end.z.toFixed(1)})`);
    }
    Instance.Msg(`SHOWROOM ${MAP.models.length} models, ${solid} solid, ${bad.length} problems ${bad.join(" | ")}`); return bad;
}
Instance.OnScriptInput("check", check);
Instance.SetThink(check); Instance.SetNextThink(Instance.GetGameTime() + 4);
