"""Makes jails: pictures, and models for CS2.   blender -b --factory-startup --python-exit-code 7 -P jail.py -- eye,moth OUT_FOLDER [CONTENT_FOLDER or -] [front,inside]"""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from frame import *
A = sys.argv[sys.argv.index("--") + 1:]; WHERE = dict(eye="small", moth="small", crown="small", mask="small", wolf="pair", spider="pair", serpent="pair", ram="pair", hand="big", kraken="big", whale="big")
for n in A[0].split(","): bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); getattr(importlib.import_module(WHERE[n]), n)().finish(A[1], A[2] if len(A) > 2 else None, A[3].split(",") if len(A) > 3 else ["front", "inside"])
print("done")
