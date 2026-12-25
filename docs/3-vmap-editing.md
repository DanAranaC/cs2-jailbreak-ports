# Editing .vmap files with code

Prefabs written by the importer are DMX `binary 9`, format `vmap 40`. `tools/vmap.py` reads and writes them byte for byte: `save(load(x)) == x`, checked on all prefabs of Electric Revamp and used for every edit there. The top-level `MAP.vmap` is text (keyvalues2) and is best edited in Hammer. If Hammer saves a prefab in another format, `load()` refuses it instead of guessing.

## Pattern
```python
import sys; sys.path.insert(0, "tools")
from vmap import *
f = r"...\maps\prefabs\MAP\MAP_gameplay.vmap"
m = load(f); E = m["E"]; n = 0
for i, e in entities(E):
    if cls(E, e) == "func_button" and max(abs(a - b) for a, b in zip(origin(e), (-484, -1196, 126))) < 2:
        setp(E, e, "use_sound", "Buttons.snd9"); n += 1
assert n == 1, n          # always assert how many things changed
save_checked(m, f)
```

## Structure
- `CMapWorld.children` lists every world mesh and entity. A brush entity is a `CMapEntity` whose `children` are `CMapMesh` nodes.
- Entity keyvalues live in `EditGameClassProps` (`props(E, e)`), all strings.
- Outputs are `DmeConnectionData` elements in `connectionsData`: `outputName, targetName, inputName, overrideParam, delay, timesToFire`.
- Mesh positions are relative to the node's `origin`. Half-edge mesh: use `faces()`, `loops()`, `stream()`.
- `CVisibilityMgr` keeps lists that run in parallel. Remove nodes only with `drop_nodes()` + `compact()`.
- New nodes need a new guid, a unique `nodeID` and a new `referenceID`: `clone()` does this.

## Mesh values that matter
| Attribute | Values |
|---|---|
| `physicsType` | `default`, `none`, `convex_single`, `convex_multi`, `mesh` |
| `visexclude` | `b"\1"`: does not block visibility. Use it on walk-through panels |

Texture scale of the imported brick walls: 128 units per repeat (`measure_uv` returns it for any face).

## Making new geometry **[compiles; ramps tested in game]**
`tools/meshgen.py` makes closed meshes, brush entities, lamps, probe volumes and world text from Valve's template. Small example: `projects/undertale/tests/surf_course/build_surf_course.py`. Whole map: `projects/undertale/build_full.py` and `6-hand-conversion.md`.

## Surf ramps **[confirmed in game, 2026-12-24]**
Use the original pieces as separate `convex_single` meshes inside a `func_brush`. One welded clip mesh (`physicsType` `mesh`) stopped players dead at the joints: 15 of 160 launches, 30 of 160 with a finer curve, against 0 of 160 for separate pieces. All about surf: `7-surf-and-movement.md`.
