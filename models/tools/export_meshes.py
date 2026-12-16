"""Convert the published GLBs, leaving the original positions, UVs and poses intact.

Run from the repository root with Python 3.12 and NumPy.
    python models/tools/export_meshes.py /path/to/staging
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from rebuild import read_glb


STL = np.dtype([("normal", "<f4", 3), ("vertices", "<f4", (3, 3)), ("attr", "<u2")])
TITLE = "Ford Robotics Building | Sean Rice, University of Michigan"
EXTRACTS = {"walk_rc_pair": ("rc_scanner", "rc_target"), "fly_demonstrator": ("quadrotor",)}


def fmt(row):
    return " ".join("%.8g" % v for v in row)


def material_lib(folder, doc, raw, ids):
    mtl = ["# " + TITLE]
    for i in sorted(ids):
        m = doc["materials"][i]
        p = m["pbrMetallicRoughness"]
        *rgb, opacity = p["baseColorFactor"]
        mtl += [
            "",
            "newmtl " + m["name"],
            "Kd " + fmt(rgb),
            "d %.5f" % opacity,
            "illum 2",
            "Pr %.4f" % p["roughnessFactor"],
            "Pm %.4f" % p["metallicFactor"],
        ]
        for attr, record in [("map_Kd", p.get("baseColorTexture")), ("norm", m.get("normalTexture"))]:
            if record is None:
                continue
            image = doc["images"][doc["textures"][record["index"]]["source"]]
            assert image["mimeType"] == "image/jpeg"
            rel = "textures/" + image["name"] + ".jpg"
            dest = folder / rel
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                buf = doc["bufferViews"][image["bufferView"]]
                start = buf.get("byteOffset", 0)
                dest.write_bytes(raw[start : start + buf["byteLength"]])
            mtl.append(attr + " " + rel)
    (folder / "Ford.mtl").write_text("\n".join(mtl) + "\n")


def write_stl(f, vertices, faces):
    tri = vertices[faces] * 1000.0
    a, b, c = np.moveaxis(tri, 1, 0)
    n = np.cross(b - a, c - a)
    length = np.linalg.norm(n, axis=1)
    assert np.all(length > 0)
    records = np.zeros(len(faces), dtype=STL)
    records["normal"] = n / length[:, None]
    records["vertices"] = tri
    f.write(records.tobytes())


def obj_rows(values, prefix):
    return "".join(prefix + " " + fmt(r) + "\n" for r in values)


def indexed(a):
    # Separate position, normal and UV indices retain hard edges and seams.
    v, idx = np.unique(a, axis=0, return_inverse=True)
    return v, idx.ravel() - len(v)


def convert(job):
    out, label, src, parts = job
    doc, raw = read_glb((ROOT / src).read_bytes())
    meshes = doc["meshes"]
    used = set()
    out.mkdir(parents=True, exist_ok=True)

    def get(i):
        a = doc["accessors"][i]
        buf = doc["bufferViews"][a["bufferView"]]
        assert "byteStride" not in buf
        size = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
        dtype = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
        offset = buf.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(raw, dtype, a["count"] * size, offset).reshape(-1, size)

    @lru_cache(None)
    def section(key, index, extract):
        prim = meshes[key]["primitives"][index]
        attrs = prim["attributes"]
        pos, norm, uv = (get(attrs[k]).astype(float) for k in ("POSITION", "NORMAL", "TEXCOORD_0"))
        pos, norm = (v[:, [0, 2, 1]] * [1.0, -1.0, 1.0] for v in (pos, norm))
        uv[:, 1] = 1 - uv[:, 1]
        faces = get(prim["indices"]).reshape(-1, 3)
        if extract:
            # Each crop follows a gap between independent closed components.
            if extract == "quadrotor" and doc["materials"][prim["material"]]["name"] in ("oak", "charcoal"):
                return None
            axis, split, high = (
                (2, 0.84, True) if extract == "quadrotor" else (0, 0, extract == "rc_target")
            )
            mask = (pos[faces, axis] > split) == high
            assert np.all(mask == mask[:, :1])
            keep, indices = np.unique(faces[mask[:, 0]], return_inverse=True)
            if not len(keep):
                return None
            pos, norm, uv = pos[keep], norm[keep], uv[keep]
            faces = indices.reshape(-1, 3)
        verts, vi = indexed(pos)
        # Two neighbouring solids can share an entire opposing face.
        # Retain their original vertex splits when a weld would lose those faces.
        if len(np.unique(np.sort(vi[faces]), axis=0)) < len(faces):
            vi = np.arange(len(pos)) - len(pos)
        else:
            pos = verts
        uv, ti = indexed(uv)
        norm, ni = indexed(norm)
        # OBJ relative references are local to this block and independent of placement.
        refs = ["%d/%d/%d" % v for v in zip(vi, ti, ni)]
        polygons = "".join("f " + refs[a] + " " + refs[b] + " " + refs[c] + "\n" for a, b, c in faces)
        return pos, norm, vi[faces], obj_rows(uv, "vt"), polygons

    @lru_cache(2048)
    def rotated(key, index, extract, c, s):
        data = section(key, index, extract)
        if data is None:
            return None
        pos, norm, faces, texture, polygons = data
        rot = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]])
        return pos @ rot, faces, texture + obj_rows(norm @ rot, "vn") + polygons

    def write(name, instances, extract=""):
        count = 0
        with (
            (out / (name + ".stl")).open("wb") as stl,
            (out / (name + ".obj")).open("w", newline="\n") as obj,
        ):
            stl.write(struct.pack("<80sI", (TITLE + " | mm | Z up").encode(), 0))
            obj.write("# " + TITLE + " | metres | Z up\nmtllib Ford.mtl\n")
            for node in instances:
                key = node["mesh"]
                x, y, z = node.get("translation", (0, 0, 0))
                qx, qy, qz, qw = node.get("rotation", (0, 0, 0, 1))
                assert qx == qz == 0 and not ("matrix" in node or "scale" in node or "children" in node)
                obj.write("o " + node["name"] + "\n")
                for i, prim in enumerate(meshes[key]["primitives"]):
                    result = rotated(key, i, extract, 1 - 2 * qy * qy, 2 * qw * qy)
                    if result is None:
                        continue
                    pos, faces, tail = result
                    v = pos + [x, -z, y]
                    used.add(prim["material"])
                    obj.write("usemtl " + doc["materials"][prim["material"]]["name"] + "\n")
                    obj.write(obj_rows(v, "v"))
                    obj.write(tail)
                    write_stl(stl, v, faces)
                    count += len(faces)
            assert count > 0
            stl.seek(80)
            stl.write(struct.pack("<I", count))
        print(name, count, flush=True)

    if parts:
        for key, mesh in enumerate(meshes):
            name = mesh["name"]
            write(name, [dict(name=name, mesh=key)])
            for subset in EXTRACTS.get(name, ()):
                write(subset, [dict(name=subset, mesh=key)], subset)
    else:
        write(label, [n for n in doc["nodes"] if "mesh" in n])
    material_lib(out, doc, raw, used)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    jobs = [(args.out / "kit", "kit", "LOD0.glb", True)]
    for i in range(3):
        name = "Ford_Robotics" + ("_LOD" + str(i) if i else "")
        jobs.append((args.out / name, name, "LOD%d.glb" % i, False))
    for name in ("L1", "L2", "L3", "L4", "roof"):
        jobs.append((args.out / name, name, "levels/" + name + ".glb", False))
    with ProcessPoolExecutor(max_workers=9) as pool:
        list(pool.map(convert, jobs))
