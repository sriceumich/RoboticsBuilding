"""Reopen every FBX in Blender 5.2 and compare its contents with the source GLBs."""

import hashlib
import json
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Quaternion, Matrix
import numpy as np

ROOT = Path.cwd()
OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()


def read(source):
    blob = memoryview(source.read_bytes())
    size, kind = struct.unpack_from("<I4s", blob, 12)
    assert kind == b"JSON"
    return json.loads(bytes(blob[20 : 20 + size])), blob[28 + size :]


VEHICLES = {"rc_scanner": "walk_rc_pair", "rc_target": "walk_rc_pair", "quadrotor": "fly_demonstrator"}


def check_mesh(mesh, original, doc, data, images):
    def array(k):
        info = doc["accessors"][k]
        view = doc["bufferViews"][info["bufferView"]]
        dtype = {5125: "<u4", 5126: "<f4", 5123: "<u2"}[info["componentType"]]
        w = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[info["type"]]
        return np.frombuffer(data, dtype, count=info["count"] * w, offset=view["byteOffset"]).reshape(
            (-1, w)
        )

    def field(group, name, width, dtype=np.float32):
        values = np.empty(len(group) * width, dtype=dtype)
        group.foreach_get(name, values)
        return values.reshape((-1, width))

    assert len(mesh.uv_layers) == 1, mesh.name
    assert len(mesh.loops) == 3 * len(mesh.polygons)
    verts = field(mesh.vertices, "co", 3)
    idx = field(mesh.loops, "vertex_index", 1, np.int32).ravel()
    xyz = verts[idx]
    uv = field(mesh.uv_layers[0].uv, "vector", 2)
    slots = field(mesh.polygons, "material_index", 1, np.int32)
    pos = 0
    for primitive in original["primitives"]:
        record = doc["materials"][primitive["material"]]
        indices = array(primitive["indices"]).reshape(-1, 3)
        vertices = array(primitive["attributes"]["POSITION"])
        if mesh.name in VEHICLES:
            points = vertices[indices]
            if mesh.name == "quadrotor":
                if record["name"] in ("oak", "charcoal"):
                    continue
                indices = indices[points[:, :, 1].min(axis=1) > 0.84]
            elif mesh.name == "rc_scanner":
                indices = indices[points[:, :, 0].max(axis=1) < 0]
            else:
                indices = indices[points[:, :, 0].min(axis=1) > 0]
            if not len(indices):
                continue
        for texture in (
            record["pbrMetallicRoughness"].get("baseColorTexture"),
            record.get("normalTexture"),
        ):
            if texture:
                source = doc["textures"][texture["index"]]["source"]
                image = doc["images"][source]
                view = doc["bufferViews"][image["bufferView"]]
                start = view["byteOffset"]
                images[image["name"]] = hashlib.sha256(data[start : start + view["byteLength"]]).digest()
        indices = indices.ravel()
        points = vertices[indices]
        coords = array(primitive["attributes"]["TEXCOORD_0"])[indices]
        end = pos + len(indices)
        slots_used = np.unique(slots[pos // 3 : end // 3])
        assert [mesh.materials[i].name for i in slots_used] == [record["name"]], (
            mesh.name,
            pos,
            record["name"],
        )
        pts = points[:, [0, 2, 1]]
        pts[:, 1] *= -1
        coords[:, 1] = 1 - coords[:, 1]
        delta = np.max(np.abs(xyz[pos:end] - pts))
        assert delta < 2e-5, (mesh.name, pos, "vertices", delta)
        delta = np.max(np.abs(uv[pos:end] - coords))
        assert delta < 1e-5, (mesh.name, pos, "UV", delta)
        pos = end
    assert pos == len(mesh.loops), mesh.name


def verify(path, source, kit=False):
    doc, data = source
    label = path.relative_to(OUT).as_posix()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.wm.fbx_import(filepath=str(path), use_anim=False) == {"FINISHED"}
    assert all(o.type == "MESH" for o in bpy.data.objects)
    images = {}
    if kit:
        meshes = [m for m in doc["meshes"] if m["name"] == VEHICLES.get(path.stem, path.stem)]
        assert len(meshes) == len(bpy.data.objects) == 1
        obj = bpy.data.objects[0]
        assert obj.name == obj.data.name == path.stem
        assert np.max(np.abs(np.asarray(obj.matrix_world) - np.eye(4))) < 1e-6
    else:
        meshes = doc["meshes"]
        nodes = [n for n in doc["nodes"] if "mesh" in n]
        assert len(nodes) == len(bpy.data.objects)
        for node in nodes:
            obj = bpy.data.objects[node["name"]]
            assert obj.data.name == meshes[node["mesh"]]["name"]
            x, z, ny = node["translation"]
            qx, qz, nqy, qw = node["rotation"]
            pose = Matrix.Translation((x, -ny, z)) @ Quaternion((qw, qx, -nqy, qz)).to_matrix().to_4x4()
            delta = np.max(np.abs(np.asarray(obj.matrix_world) - np.asarray(pose)))
            assert delta < 2e-5, (obj.name, delta)
    assert len(meshes) == len(bpy.data.meshes)
    for item in meshes:
        check_mesh(bpy.data.meshes[path.stem if kit else item["name"]], item, doc, data, images)
    packed = {Path(i.name).stem: hashlib.sha256(i.packed_file.data).digest() for i in bpy.data.images}
    assert images == packed, (label, set(images) ^ set(packed))
    triangles = sum(len(o.data.polygons) for o in bpy.data.objects)
    print("Verified", label, len(meshes), len(bpy.data.objects), triangles, len(packed), flush=True)
    return triangles


if __name__ == "__main__":
    for i in range(3):
        source = read(ROOT / f"LOD{i}.glb")
        suffix = f"_LOD{i}" if i else ""
        verify(OUT / "building" / ("Ford_Robotics" + suffix + ".fbx"), source)
        if not i:
            for name in VEHICLES:
                verify(OUT / "robots" / (name + ".fbx"), source, kit=True)
            for item in source[0]["meshes"]:
                verify(OUT / "kit" / (item["name"] + ".fbx"), source, kit=True)
    for label in ("L1", "L2", "L3", "L4", "roof"):
        verify(OUT / "levels" / (label + ".fbx"), read(ROOT / "levels" / (label + ".glb")))
    print(
        "All FBXs match source placements, indexed triangles, UVs, face materials and embedded color and normal maps."
    )
