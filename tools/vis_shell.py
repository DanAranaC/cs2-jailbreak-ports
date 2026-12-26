# Vis the Arcade way: vis ignores the detailed world and uses simple blockers inside the solid space of the original (from tools/bsp_solid_boxes.mjs). Not twice on one map.
# python tools/vis_shell.py IN.vmap BOXES.json OUT.vmap CELL
import sys, json; from vmap import *
src,boxes,out,size=sys.argv[1:5]; m=load(src); E=m["E"]; W=world(E); kids=W["a"]["children"][1]; old=[k for k in kids if E[k]["t"]=="CMapMesh"]; new=[]
for q in json.load(open(boxes)):
    lo=[max(v,-16384) for v in q[:3]]; hi=[min(v,16384) for v in q[3:]]
    if min(b-a for a,b in zip(lo,hi))<int(size): continue
    k=add_box(E,lo,hi,"materials/tools/visblocker.vmat",64,64); new.append(k)
    if k not in kids: kids.append(k)
for k in old: E[k]["a"]["visexclude"][1]=b"\1"
for k in new: E[k]["a"]["visexclude"][1]=b"\0"
assert not any("visblocker" in str(mesh_of(E,E[k])["materials"][1]) for k in old), "this map has its blockers already"
compact(m); save_checked(m,out); print(size,"blocks",len(new),"world meshes ignored",len(old))
