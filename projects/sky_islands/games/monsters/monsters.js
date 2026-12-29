// No game here. The script only checks with traces that every monster is solid, and writes one line into the console.
import { Instance } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
function check() {
    const bad = MAP.check.map(([n, x, y, from, least]) => [n, Instance.TraceLine({ start: { x, y, z: from }, end: { x, y, z: -60 }, ignorePlayers: true }).end.z, least]).filter(q => q[1] < q[2]);
    Instance.Msg(`monsters: ${bad.length} problems ${bad.map(q => `${q[0]} ${q[1].toFixed(0)} wanted ${q[2]}`).join(", ")}\n`);
}
Instance.OnScriptInput("check", check); Instance.SetThink(check); Instance.SetNextThink(Instance.GetGameTime() + 4);
