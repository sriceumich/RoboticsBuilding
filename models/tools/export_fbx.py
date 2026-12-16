"""Run Blender 5.2 in background from the project root, passing the output directory after --."""

from contextlib import contextmanager
import json
from pathlib import Path
import struct
import sys

import bpy
from io_scene_fbx import encode_bin

ROOT = Path.cwd()
OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()


def load(source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with source.open("rb") as f:
        f.seek(12)
        size, kind = struct.unpack("<I4s", f.read(8))
        assert kind == b"JSON"
        doc = json.loads(f.read(size))
    result = bpy.ops.import_scene.gltf(filepath=str(source), merge_vertices=False, import_pack_images=True)
    assert result == {"FINISHED"}, source
    assert len(bpy.data.meshes) == len(doc["meshes"])
    for info in doc["images"]:
        image = bpy.data.images[info["name"]]
        assert info["mimeType"] == "image/jpeg" and image.packed_file
        image.filepath_raw = "//" + image.name + ".jpg"
    # FBX accepts an image directly on DiffuseColor. Resolve the glTF
    # multiplication node into its original texture and tint components.
    # Its two-channel roughness/metallic pack has no matching FBX slot.
    for record in doc["materials"]:
        pbr = record["pbrMetallicRoughness"]
        if "baseColorTexture" not in pbr:
            continue
        tree = bpy.data.materials[record["name"]].node_tree
        bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
        tex = doc["textures"][pbr["baseColorTexture"]["index"]]
        albedo = doc["images"][tex["source"]]["name"]
        color = next(n for n in tree.nodes if n.type == "TEX_IMAGE" and n.image.name == albedo)
        bsdf.inputs["Base Color"].default_value = pbr["baseColorFactor"]
        tree.links.new(color.outputs["Color"], bsdf.inputs["Base Color"])
        for slot, key in [("Metallic", "metallicFactor"), ("Roughness", "roughnessFactor")]:
            inp = bsdf.inputs[slot]
            for link in list(inp.links):
                tree.links.remove(link)
            inp.default_value = pbr[key]


@contextmanager
def portable_names(path):
    # Blender's binary exporter writes a redundant absolute copy of
    # each embedded image path and a dummy absolute document URL.
    # Normalize those metadata strings before FBX offsets are calculated.
    original = encode_bin.FBXElem.add_string_unicode

    def add(self, value):
        if value == "/foobar.fbx":
            value = path.name
        elif value.startswith(str(path.parent) + "/"):
            value = Path(value).relative_to(path.parent).as_posix()
        original(self, value)

    encode_bin.FBXElem.add_string_unicode = add
    try:
        yield
    finally:
        encode_bin.FBXElem.add_string_unicode = original


def export(folder, name):
    path = OUT / folder / (name + ".fbx")
    path.parent.mkdir(exist_ok=True, parents=True)
    with portable_names(path):
        result = bpy.ops.export_scene.fbx(
            filepath=str(path),
            check_existing=False,
            object_types={"MESH"},
            use_mesh_modifiers=False,
            use_custom_props=True,
            bake_anim=False,
            apply_unit_scale=True,
            apply_scale_options="FBX_SCALE_UNITS",
            axis_forward="-Z",
            axis_up="Y",
            path_mode="COPY",
            embed_textures=True,
        )
    assert result == {"FINISHED"}, path
    data = path.read_bytes()
    for token in (str(OUT).encode(), str(ROOT).encode(), b"/foobar.fbx"):
        assert token not in data, (path, token)


def robot(name, mesh):
    """Isolate one vehicle from a shared kit module at its source pivot."""
    used = {}
    coords, triangles, normals, uv = [], [], [], []
    subset = bpy.data.meshes.new(name)
    source_uv = mesh.uv_layers[0].uv
    for face in mesh.polygons:
        mat = mesh.materials[face.material_index]
        points = [mesh.vertices[i].co for i in face.vertices]
        if name == "quadrotor":
            if mat.name in ("oak", "charcoal") or min(p.z for p in points) <= 0.84:
                continue
        elif not all((p.x < 0) == (name == "rc_scanner") for p in points):
            continue
        if mat.name not in used:
            used[mat.name] = len(used)
            subset.materials.append(mat)
        coords.extend(points)
        triangles.append(used[mat.name])
        for loop in face.loop_indices:
            normals.append(mesh.corner_normals[loop].vector[:])
            uv.extend(source_uv[loop].vector)
    subset.from_pydata(coords, [], [(i, i + 1, i + 2) for i in range(0, len(coords), 3)])
    subset.polygons.foreach_set("material_index", triangles)
    subset.uv_layers.new().uv.foreach_set("vector", uv)
    subset.normals_split_custom_set(normals)
    subset.update()
    return subset


def single(name, mesh, folder):
    item = bpy.data.objects.new(name, mesh)
    item["module"] = name
    bpy.context.scene.collection.objects.link(item)
    bpy.context.view_layer.update()
    export(folder, name)
    bpy.data.objects.remove(item, do_unlink=True)


def kit():
    library = json.loads((ROOT / "modules.json").read_bytes())["library"]
    meshes = {m.name: m for m in bpy.data.meshes}
    assert set(meshes) == set(library)
    bpy.data.batch_remove(ids=list(bpy.data.objects))
    for name, source in [
        ("rc_scanner", "walk_rc_pair"),
        ("rc_target", "walk_rc_pair"),
        ("quadrotor", "fly_demonstrator"),
    ]:
        single(name, robot(name, meshes[source]), "robots")
    for name, mesh in meshes.items():
        assert len(mesh.polygons) == library[name]["triangles"]
        single(name, mesh, "kit")


if __name__ == "__main__":
    for i in range(3):
        load(ROOT / f"LOD{i}.glb")
        export("building", "Ford_Robotics" + (f"_LOD{i}" if i else ""))
        if i == 0:
            kit()
    for name in ("L1", "L2", "L3", "L4", "roof"):
        load(ROOT / "levels" / (name + ".glb"))
        export("levels", name)
