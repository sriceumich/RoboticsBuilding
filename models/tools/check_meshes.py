"""Use Blender to check each staged OBJ against the source geometry and its STL.

blender -b -t 10 --factory-startup --python-exit-code 1 -P models/tools/check_meshes.py -- STAGE [kit|Ford_Robotics|...]
"""

from pathlib import Path
import bpy
import json
import sys
import struct
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from rebuild import read_glb

args = sys.argv[sys.argv.index("--") + 1 :]
src = Path(args[0]).resolve()
folders = args[1:] or [
    "kit",
    "Ford_Robotics",
    "Ford_Robotics_LOD1",
    "Ford_Robotics_LOD2",
    "L1",
    "L2",
    "L3",
    "L4",
    "roof",
]
library = json.loads((ROOT / "modules.json").read_text())["library"]
extra = dict(rc_scanner=12804, rc_target=12564, quadrotor=6972)


def check(obj, count, instances):
    stl = obj.with_suffix(".stl")
    with stl.open("rb") as stream:
        stream.seek(80)
        assert struct.unpack("<I", stream.read(4))[0] == count
    assert stl.stat().st_size == 84 + 50 * count
    tri = np.memmap(stl, mode="r", offset=84, dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    xyz = tri["v"]
    for i in range(0, len(xyz), 100000):
        pts = xyz[i : i + 100000].astype(float)
        n = np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0])
        assert np.all(np.einsum("ij,ij->i", n, tri["n"][i : i + len(pts)]) > 0), stl
    bounds = np.array([xyz.min(axis=(0, 1)), xyz.max(axis=(0, 1))]) * 0.001
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=str(obj), forward_axis="Y", up_axis="Z")
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    assert len(meshes) == instances, (obj, len(meshes), instances)
    assert all(o.data.uv_layers and o.data.materials for o in meshes), obj
    total = sum(len(o.data.polygons) for o in meshes)
    assert total == count, (obj, total, count)
    corners = np.asarray([o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box])
    got = np.array([corners.min(axis=0), corners.max(axis=0)])
    assert np.allclose(got, bounds, rtol=0, atol=0.00003), (obj, got, bounds)
    for image in bpy.data.images:
        if image.source == "FILE":
            assert Path(bpy.path.abspath(image.filepath)).is_file(), image.filepath
    print("PASS", obj.stem, count, instances, flush=True)


for folder in folders:
    if folder == "kit":
        for name, part in {**library, **{k: {"triangles": v} for k, v in extra.items()}}.items():
            check(src / folder / (name + ".obj"), part["triangles"], 1)
    else:
        file = (
            "LOD0"
            if folder == "Ford_Robotics"
            else folder.split("_")[-1]
            if folder.startswith("Ford_")
            else "levels/" + folder
        )
        doc, _ = read_glb((ROOT / (file + ".glb")).read_bytes())
        placed = [n["mesh"] for n in doc["nodes"] if "mesh" in n]
        expected = sum(
            doc["accessors"][a["indices"]]["count"] // 3
            for k in placed
            for a in doc["meshes"][k]["primitives"]
        )
        check(src / folder / (folder + ".obj"), expected, len(placed))
