"""Generate a self-contained Unity package from the FRB GLBs, then import it in a clean project.

Run with Python 3.10+ and Unity 6000.6.10f1. No Python dependencies or glTF runtime plugins.
"""
import argparse
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import os
import re
import shutil
import struct
import subprocess
import tempfile

SOURCE = Path(__file__).resolve().parent
KIT = SOURCE.parent.parent
PACKAGE = "FordRobotics.unitypackage"
UNITY_VERSION = "6000.6.10f1"
MODULES = ("ai", "physics", "imageconversion", "jsonserialize")
INPUTS = ("LOD0.glb", "LOD1.glb", "LOD2.glb", "collision.glb", "site.glb")


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def unpack(path):
    raw = path.read_bytes()
    magic, version, length, count, tag = struct.unpack_from('<4sIII4s', raw)
    if (magic, version, length, tag) != (b'glTF', 2, len(raw), b'JSON'):
        raise ValueError(f"Invalid GLB header in {path}")
    doc = json.loads(raw[20:20 + count])
    n, binary = struct.unpack_from('<I4s', raw, 20 + count)
    if binary != b'BIN\x00' or n != len(raw) - count - 28:
        raise ValueError(f"Bad binary chunk in {path}")
    return doc, memoryview(raw)[count + 28:]


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def stage(out):
    """Make a temporary flat table of offsets for Unity's built-in JsonUtility."""
    out.mkdir(parents=True, exist_ok=True)
    materials = {}
    table = []
    counts = []
    hashes = {}
    for index, filename in enumerate(INPUTS):
        path = KIT / filename
        doc, binary = unpack(path)
        hashes[filename] = sha256(path.read_bytes()).hexdigest()

        def image(spec):
            if not spec:
                return ""
            img = doc["images"][doc["textures"][spec["index"]]["source"]]
            view = doc["bufferViews"][img["bufferView"]]
            start = view.get("byteOffset", 0)
            pixels = binary[start:start + view["byteLength"]]
            ext = {"image/jpeg": ".jpg", "image/png": ".png"}[img["mimeType"]]
            leaf = sha256(pixels).hexdigest()[:18] + ext
            if not (out / leaf).exists():
                (out / leaf).write_bytes(pixels)
            return leaf

        def material(which):
            if filename == "collision.glb":
                return ""
            mat = doc["materials"][which]
            p = mat["pbrMetallicRoughness"]
            occ = mat.get("occlusionTexture")
            mr = p.get("metallicRoughnessTexture")
            name = mat["name"]
            require(re.fullmatch(r"[\w-]+", name), "Unsafe material name")
            data = dict(name=name, tint=p.get("baseColorFactor", [1, 1, 1, 1]),
                        metal=p.get("metallicFactor", 1), roughness=p.get("roughnessFactor", 1),
                        transparent=mat.get("alphaMode", "OPAQUE") == "BLEND",
                        emission=mat.get("emissiveFactor", [0, 0, 0]), albedo=image(p.get("baseColorTexture")),
                        normal=image(mat.get("normalTexture")), orm=image(mr), ao=image(occ),
                        scale=mat.get("normalTexture", {}).get("scale", 1),
                        strength=(occ or {}).get("strength", 1))
            # LODs share materials when their texture tier and factors match.
            if name in materials and materials[name] != data:
                name += "_tier" + str(index)
                data["name"] = name
            materials[name] = data
            return name

        def stream(accessor, typ):
            if accessor is None:
                return dict(offset=-1, count=0, stride=0)
            a = doc["accessors"][accessor]
            v = doc["bufferViews"][a["bufferView"]]
            size = {5123: 2, 5125: 4, 5126: 4}[a["componentType"]]
            if typ == 'SCALAR':
                require(a["componentType"] in (5123, 5125), "Unexpected index format")
            else:
                require(a["componentType"] == 5126, "Expected float attribute")
            stride = size * {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[typ]
            require(a["type"] == typ and v.get("byteStride", stride) == stride, "Unexpected stream layout")
            return dict(offset=v.get("byteOffset", 0) + a.get("byteOffset", 0), count=a["count"], stride=stride)

        groups = []
        for mesh in doc['meshes']:
            require(re.fullmatch(r"[\w-]+", mesh['name']), "Unsafe mesh name")
            prims = []
            for prim in mesh["primitives"]:
                attrs = prim["attributes"]
                require(prim.get("mode", 4) == 4, "Expected triangle list")
                prims.append(dict(positions=stream(attrs["POSITION"], "VEC3"),
                                  normals=stream(attrs.get("NORMAL"), "VEC3"),
                                  tangents=stream(attrs.get("TANGENT"), "VEC4"),
                                  uv=stream(attrs.get("TEXCOORD_0"), "VEC2"),
                                  indices=stream(prim["indices"], "SCALAR"), material=material(prim["material"])))
            groups.append(dict(name=mesh["name"], prims=prims))
        layout = []
        for node in doc["nodes"]:
            attrs = node.get('extras', {})
            require(node.get("scale", [1, 1, 1]) == [1, 1, 1] and "matrix" not in node and "children" not in node,
                    "Expected an unscaled flat placement")
            layout.append(dict(name=node["name"], mesh=node.get("mesh", -1), group=attrs.get("group", ""),
                               piece=attrs.get("piece", -1), module=attrs.get("module", ""),
                               xyz=node["translation"], quat=node["rotation"]))
        if index < 3:
            counts.append(sum(part['indices']['count'] // 3 for row in layout if row['mesh'] >= 0
                              for part in groups[row['mesh']]['prims']))
            if index:
                require(layout == table[0]["nodes"], "LOD transforms differ")
                require([m['name'] for m in groups] == [m['name'] for m in table[0]["meshes"]], "LOD mesh order differs")
        filename_bin = str(index) + '.bin'
        (out / filename_bin).write_bytes(binary)
        table.append(dict(file=filename_bin, meshes=groups, nodes=layout))

    models, hulls = table[0], table[3]
    by_piece = defaultdict(list)
    for row in hulls['nodes']:
        placed = models['nodes'][row['piece']]
        require(row['piece'] >= 0 and all(placed[k] == row[k] for k in ['module', 'xyz', 'quat']),
                "Hull placement differs from rendering placement")
        by_piece[row['piece']].append(row['mesh'])
    hull_sets = {}
    for i, row in enumerate(models['nodes']):
        if row['mesh'] < 0:
            continue
        require(hull_sets.setdefault(row['mesh'], by_piece[i]) == by_piece[i], "Collision varies across instances")
    table[3]['nodes'] = []
    source = dict(scenes=table, materials=list(materials.values()), hulls=[dict(parts=hull_sets[i]) for i in range(len(hull_sets))])
    save(out / "table.json", source)
    plan = json.loads((KIT / 'engine_check.json').read_bytes())['plans'][0]
    walk = plan['walk']
    expect = dict(triangles=counts, pieces=len(models['meshes']), instances=sum(n['mesh'] >= 0 for n in models['nodes']),
                  colliders=sum(bool(by_piece[i]) for i in range(len(models['nodes']))),
                  hulls=sum(len(parts) for parts in by_piece.values()),
                  start=walk['start'], targets=[dict(name=n, xyz=p) for n,p in zip(walk['target_rooms'],walk['targets'])])
    expect.update(materials=len(materials), albedos=sum(bool(m['albedo']) for m in materials.values()),
                  normalMaps=sum(bool(m['normal']) for m in materials.values()),
                  metallicSmoothnessMaps=sum(bool(m['orm']) for m in materials.values()))
    save(out / "expected.json", expect)
    return hashes


def run_editor(editor, project, method, stage_dir):
    project.mkdir()
    for folder in ("ProjectSettings", "Packages", "Assets/Editor"):
        (project / folder).mkdir(parents=True)
    (project / "ProjectSettings/ProjectVersion.txt").write_text(f"m_EditorVersion: {UNITY_VERSION}\n")
    save(project / "Packages/manifest.json", {"dependencies": {"com.unity.modules." + m: "1.0.0" for m in MODULES}})
    script = "ExportFord" if method == "Build" else "CheckFord"
    shutil.copy2(SOURCE / (script + ".cs"), project / "Assets/Editor")
    log = project.parent / (method + ".log")
    env = dict(os.environ, FORD_STAGE=str(stage_dir.resolve()))
    args = [str(editor), "-batchmode", "-quit", "-projectPath", str(project.resolve())]
    if method == "Check":
        # Unity completes asynchronous package import after executeMethod.
        # Close the import session before checking persisted assets on a clean reload.
        import_log = project.parent / 'Import.log'
        print("Import editor log", import_log, flush=True)
        subprocess.run([*args, "-importPackage", str((stage_dir / PACKAGE).resolve()), "-logFile", str(import_log)],
                       env=env, check=True, cwd=project)
        require((project / 'Assets/FordRobotics/Showcase.unity').is_file(), 'Package import did not finish')
    args += ["-executeMethod", f"{script}.Run", "-logFile", str(log)]
    print(method, "editor log", log, flush=True)
    subprocess.run(args, env=env, check=True, cwd=project)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--editor", required=True, type=Path)
    cli.add_argument("--work", type=Path, help="Parent of the isolated test projects")
    cli.add_argument("--output", type=Path, default=SOURCE.parent)
    args = cli.parse_args()
    with tempfile.TemporaryDirectory(prefix='frb-unity-', dir=args.work) as d:
        directory = Path(d)
        data = directory / 'input'
        hashes = stage(data)
        try:
            run_editor(args.editor.resolve(), directory / 'producer', 'Build', data)
            run_editor(args.editor.resolve(), directory / 'consumer', 'Check', data)
        except Exception:
            for log in directory.glob('*.log'):
                print(log.read_text(errors='replace')[-4000:])
            raise
        report = json.loads((data / "verification.json").read_bytes())
        require(report['passed'], 'Unity checks failed')
        report['sha256'] = {**hashes, PACKAGE: sha256((data / PACKAGE).read_bytes()).hexdigest()}
        args.output.mkdir(parents=True, exist_ok=True)
        save(args.output / 'verification.json', report)
        for file in [PACKAGE, 'showcase.png', 'atrium.png', 'portal.png', 'eigen.png', 'walk_lab.png', 'robot_garden.png']:
            shutil.copy2(data / file, args.output / file)
        print(f"Imported {PACKAGE} in a separate project and verified scene, prefabs, materials, physics and LODs.")


if __name__ == "__main__":
    main()
