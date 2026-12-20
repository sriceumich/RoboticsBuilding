"""Generate a self-contained Unity package from the FRB GLBs, then import it in a clean project.

Run with Python 3.10+ and Unity 6000.6.10f1. No Python dependencies or glTF runtime plugins.
"""
import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
from pathlib import Path
import json
import math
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
MODULES = ("ai", "physics", "imageconversion", "jsonserialize", "imgui")
INPUTS = ("LOD0.glb", "LOD1.glb", "LOD2.glb", "collision.glb", "site.glb")
ROOF = KIT / "variants/roof_height.json"
NOTICES = {
    "LICENSE": "LICENSE.txt",
    "CITATION.cff": "CITATION.txt",
    "textures/SOURCES.md": "Textures/SOURCES.txt",
    **{f"textures/{name}.txt": f"Textures/{name}.txt" for name in ("Sky", "DejaVu", "Metal024", "Plaster007")},
}
PREVIEWS = ("showcase", "atrium", "portal", "eigen", "walk_lab", "robot_garden", "west_facade",
            "fly_lab", "fly_office", "flight_shaft", "roof_height", "coffee_station", "eigen_market",
            "room_1060_1", "room_1060_2", "room_1060_3", "walk_entry_open", "walk_entry_closed",
            "partition_closed", "partition_open", "marsh", "mcneil", "workshop", "road_course",
            "robot_glass", "blinds", "tracks", "rc_pair", "storage_doors", "commons_stair",
            "mabel", "robots", "window_study_counter", "south_lobby", "elevator_ride")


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


def package_notices():
    """Make the project's usage and attribution notice easy to find beside the full license."""
    files = {dest: (KIT / src).read_bytes() for src, dest in NOTICES.items()}
    terms, separator, _ = files["LICENSE.txt"].partition(b"\nAttribution-NonCommercial 4.0 International")
    require(separator and b"Copyright" in terms and b"Attribution" in terms, "Check the LICENSE preamble")
    files["ATTRIBUTION.txt"] = terms
    return files


def alternate_layout(recipe, models):
    """Reuse the same indexed mesh, LOD and collider library for the taller Fly Lab."""
    lookup = {m['name']: i for i, m in enumerate(models['meshes'])}
    nodes = []
    for i, row in enumerate(recipe['placements']):
        name = row['module']
        x, y, z = row['xyz']
        a = math.radians(row['rz']) / 2
        nodes.append(dict(name=f"FRB_{i:04d}_{name}", mesh=lookup[name], group=row['group'],
                          xyz=[x, z, -y], quat=[0, math.sin(a), 0, math.cos(a)]))
    nodes.append(dict(name="Entrance", mesh=-1, group="", xyz=recipe['entrance'], quat=[0, 0, 0, 1]))
    return nodes


def room_layouts(manifest, models, roof):
    """Convert the shared Z-up room recipe into serializable Unity pose arrays."""
    require(manifest["version"] == 1 and manifest["rooms"], "Unsupported room layout file")
    result = []
    numbers, assigned, assigned_roof = set(), set(), set()
    for room in manifest["rooms"]:
        key = str(room["id"])
        require(key not in numbers and room["items"], f"Invalid room {key}")
        numbers.add(key)
        x, y, z = room["safe"]
        require(abs(z - room["floor"]) < .08 and len(room["polygon"]) >= 3, f"Invalid room floor {key}")
        output = dict(number=key, title=room["title"], safe=dict(x=-x,y=z,z=-y),
                      polygon=[dict(x=-a,y=-b) for a,b in room["polygon"]], plan=[], roof=[], layouts=[])
        for item in room["items"]:
            for table, field, seen, section in ((models["nodes"],"index",assigned,"plan"),
                                                (roof,"roof_index",assigned_roof,"roof")):
                i = item[field]
                require(0 <= i < len(table) and i not in seen, f"Invalid furniture index {i} in {key}")
                seen.add(i)
                require(table[i]["name"] == f"FRB_{i:04d}_{item['module']}", f"Changed furniture in {key}")
                output[section].append(i)
        require(len(room["layouts"]) >= 2, f"Room {key} has no alternate layout")
        for layout in room["layouts"]:
            require(len(layout["poses"]) == len(room["items"]), f"Wrong pose count in room {key}")
            poses = [dict(x=-a, y=c, z=-b, w=-d) for a,b,c,d in layout["poses"]]
            output["layouts"].append(dict(name=layout["name"], poses=poses))
        for i, pose in enumerate(output["layouts"][0]["poses"]):
            for table, section in ((models["nodes"],"plan"),(roof,"roof")):
                source = table[output[section][i]]
                target = (-pose["x"],pose["y"],pose["z"])
                half = math.radians(-pose["w"]) / 2
                rotation = source["quat"]
                require(math.dist(source["xyz"], target) < .001 and
                        abs(rotation[1]*math.sin(half)+rotation[3]*math.cos(half)) > .999999,
                        f"Default layout disagrees with {section} in {key}")
        result.append(output)
    for rows, used in ((models["nodes"], assigned), (roof, assigned_roof)):
        require(all(i in used for i, item in enumerate(rows) if item["group"].endswith("/movable")),
                "Unassigned furniture found in room groups")
    return result


def swing_doors(manifest, models, roof, hull_sets):
    """Verify the exported open poses before binding closed yaw to each hinge."""
    require(manifest["version"] == 1 and manifest["doors"], "Missing swing door definitions")
    settings = dict(openRadius=manifest["open_radius"], holdRadius=manifest["hold_radius"],
                    travelSeconds=manifest["travel_seconds"], holdSeconds=manifest["hold_seconds"], pairs=[])
    require(0 < settings["openRadius"] <= settings["holdRadius"] and
            min(settings["travelSeconds"], settings["holdSeconds"]) > 0, "Invalid door timings or range")
    names, used, used_roof = set(), set(), set()
    for pair in manifest["doors"]:
        label = pair["id"]
        require(label not in names and len(pair["leaves"]) == 2 and pair["width"] > 0, f"Invalid pair {label}")
        names.add(label)
        x, y, z = pair["center"]
        start, end = (leaf["xyz"] for leaf in pair["leaves"])
        midpoint = [(a + b) / 2 for a, b in zip(start, end)]
        require(math.dist(midpoint, pair["center"]) < .001 and
                abs(math.dist(start,end) - pair["width"]) < .001, f"Hinge span mismatch in {label}")
        data = dict(label=label, width=pair["width"], center=dict(x=-x, y=z, z=-y), leaves=[])
        for leaf in pair["leaves"]:
            a, b, c = leaf["xyz"]
            half = math.radians(leaf["open"]) / 2
            require(abs(abs(math.remainder(leaf["open"] - leaf["closed"], 360)) - 90) < .01,
                    f"Check hinge travel for {label}")
            for table, field, seen in ((models["nodes"], "index", used), (roof, "roof_index", used_roof)):
                i = leaf[field]
                require(0 <= i < len(table) and i not in seen, f"Invalid hinge {i} in {label}")
                seen.add(i)
                row = table[i]
                q = row["quat"]
                require(row["name"] == f"FRB_{i:04d}_{leaf['module']}" and hull_sets[row["mesh"]] and
                        math.dist(row["xyz"], (a,c,-b)) < .001 and
                        abs(q[1]*math.sin(half) + q[3]*math.cos(half)) > .999999, f"Wrong open pose in {label}")
            data["leaves"].append(dict(plan=leaf["index"], roof=leaf["roof_index"], closedYaw=-leaf["closed"]))
        settings["pairs"].append(data)
    return settings


def sliding_partition(manifest, models, roof, hull_sets):
    """Bind the same closed module instances in both buildings, preserving each track."""
    require(manifest["version"] == 1 and manifest["panels"], "Missing partition panels")

    def unity(point):
        x, y, z = point
        return dict(x=-x, y=z, z=-y)

    angle = math.radians(manifest["yaw"])
    wall = dict(center=unity(manifest["center"]), yaw=-manifest["yaw"], width=manifest["width"],
                height=manifest["height"], radius=manifest["radius"],
                travelSeconds=manifest["travel_seconds"], panels=[])
    require(min(wall[k] for k in ("radius", "width", "height", "travelSeconds")) > 0,
            "Invalid partition size, reach or duration")
    plan_ids, roof_ids = set(), set()
    for panel in manifest["panels"]:
        x, y, z = panel["closed"]
        u, v, w = panel["open"]
        require(abs(w - z) < .001 and abs((u-x)*math.sin(angle) - (v-y)*math.cos(angle)) < .001,
                "A glass panel leaves its track")
        for rows, field, used in ((models["nodes"], "index", plan_ids), (roof, "roof_index", roof_ids)):
            i = panel[field]
            require(0 <= i < len(rows) and i not in used, "Invalid panel placement")
            used.add(i)
            row = rows[i]
            require(row["name"] == f"FRB_{i:04d}_{panel['module']}" and hull_sets[row["mesh"]] and
                    math.dist(row["xyz"],(x,z,-y)) < .001, "Check closed panel and collision")
        wall["panels"].append(dict(plan=panel["index"], roof=panel["roof_index"],
                                   closed=unity(panel["closed"]), open=unity(panel["open"])))
    return wall


def stage(out):
    """Make a temporary flat table of offsets for Unity's built-in JsonUtility."""
    out.mkdir(parents=True, exist_ok=True)
    for destination, content in package_notices().items():
        path = out / "notices" / destination
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    materials = {}
    table = []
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
                        cutout=mat.get("alphaMode") == "MASK", cutoff=mat.get("alphaCutoff", .5),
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
                two_sided = bool(doc["materials"][prim["material"]].get("doubleSided", False)) if index == 4 else False
                prims.append(dict(positions=stream(attrs["POSITION"], "VEC3"), twoSided=two_sided,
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
        if index in (1, 2):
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
    recipe = ROOF.read_bytes()
    roof = alternate_layout(json.loads(recipe), models)
    room_bytes = (KIT / "rooms/layouts.json").read_bytes()
    rooms = room_layouts(json.loads(room_bytes),models,roof)
    (out / "room_layouts.sha256").write_text(sha256(room_bytes).hexdigest(),encoding="ascii")
    door_bytes = (KIT / "doors/doors.json").read_bytes()
    doors = swing_doors(json.loads(door_bytes),models,roof,hull_sets)
    (out / "doors.sha256").write_text(sha256(door_bytes).hexdigest(),encoding="ascii")
    partition_bytes = (KIT / "doors/partition.json").read_bytes()
    partition = sliding_partition(json.loads(partition_bytes),models,roof,hull_sets)
    (out / "partition.sha256").write_text(sha256(partition_bytes).hexdigest(),encoding="ascii")
    source = dict(partition=partition, doors=doors, rooms=rooms, scenes=table, materials=list(materials.values()), hulls=[dict(parts=hull_sets[i]) for i in range(len(hull_sets))],
                  roof=roof)
    save(out / "table.json", source)
    plan = json.loads((KIT / 'engine_check.json').read_bytes())['plans'][0]
    walk = plan['walk']
    require(len(walk['targets']) == len(set(walk['target_rooms'])) == len(walk['target_rooms']),
            "Navigation targets need distinct names and matching positions")
    require({"eigen_market", "window_counter", "mabel"}.issubset(walk['target_rooms']), "Missing atrium destinations")

    def expected(nodes):
        placed = [r for r in nodes if r['mesh'] >= 0]
        indices = [r['mesh'] for r in placed]
        counts = [sum(p['indices']['count']//3 for i in indices for p in scene['meshes'][i]['prims'])
                  for scene in table[:3]]
        palette = {p['material'] for scene in table[:3] for i in set(indices)
                   for p in scene['meshes'][i]['prims']}
        palette.update(p['material'] for mesh in table[4]['meshes'] for p in mesh['prims'])
        site = table[4]
        site_tris = sum(p["indices"]["count"] // 3 * (2 if p["twoSided"] else 1)
                        for node in site["nodes"] if node["mesh"] >= 0
                        for p in site["meshes"][node["mesh"]]["prims"])
        layout = [dict(name=r['name'], group=r['group'], module=models['meshes'][r['mesh']]['name'],
                       xyz=r['xyz'], quat=r['quat']) for r in placed]
        return dict(slidingPanels=len(partition["panels"]), doorPairs=len(doors["pairs"]), roomCount=len(rooms), layoutCount=sum(len(r["layouts"]) for r in rooms),
                    movablePieces=sum(len(r["plan"]) for r in rooms), triangles=counts, pieces=len(models['meshes']), instances=len(indices), layout=layout,
                    sitePlacements=len(site["nodes"]), siteTriangles=site_tris,
                    cutouts=[dict(name=k, cutoff=materials[k]["cutoff"]) for k in sorted(palette)
                             if materials[k]["cutout"]],
                    colliders=sum(bool(hull_sets[i]) for i in indices), hulls=sum(len(hull_sets[i]) for i in indices),
                    start=walk['start'], targets=[dict(name=n, xyz=p) for n,p in zip(walk['target_rooms'],walk['targets'])],
                    materials=len(palette), albedos=sum(bool(materials[k]['albedo']) for k in palette),
                    normalMaps=sum(bool(materials[k]['normal']) for k in palette),
                    metallicSmoothnessMaps=sum(bool(materials[k]['orm']) for k in palette))

    save(out / "expected.json", expected(models['nodes']))
    save(out / "expected_roof.json", expected(roof))
    (out / "roof_recipe.sha256").write_text(sha256(recipe).hexdigest(), encoding="ascii")
    return hashes


def run_editor(editor, project, method, stage_dir):
    project.mkdir()
    for folder in ("ProjectSettings", "Packages", "Assets/Editor"):
        (project / folder).mkdir(parents=True)
    (project / "ProjectSettings/ProjectVersion.txt").write_text(f"m_EditorVersion: {UNITY_VERSION}\n")
    save(project / "Packages/manifest.json", {"dependencies": {"com.unity.modules." + m: "1.0.0" for m in MODULES}})
    script = "ExportFord" if method == "Build" else "CheckFord"
    if method == "Build":
        for folder in ("Runtime", "Editor"):
            shutil.copytree(SOURCE / folder, project / "Assets/FordRobotics" / folder)
        shutil.copy2(SOURCE / "ExportFord.cs", project / "Assets/Editor")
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
        for src in (SOURCE / "Runtime").glob("*.cs"):
            require(src.read_bytes() == (project / "Assets/FordRobotics/Runtime" / src.name).read_bytes(),
                    f"Missing or changed runtime script {src.name}")
        for src in (SOURCE / "Editor").glob("*.cs"):
            require(src.read_bytes() == (project / "Assets/FordRobotics/Editor" / src.name).read_bytes(),
                    f"Missing or changed editor script {src.name}")
        shutil.copy2(SOURCE / "CheckFord.cs", project / "Assets/Editor")
        shutil.copy2(SOURCE / "RideFord.cs", project / "Assets/Editor")
    args += ["-executeMethod", f"{script}.Run", "-logFile", str(log)]
    print(method, "editor log", log, flush=True)
    subprocess.run(args, env=env, check=True, cwd=project)
    if method == "Check":
        # RideFord enters Play Mode, exercises both scenes and exits asynchronously.
        ride_log = project.parent / "Ride.log"
        print("Play Mode editor log", ride_log, flush=True)
        subprocess.run([str(editor), "-batchmode", "-projectPath", str(project.resolve()),
                        "-executeMethod", "RideFord.Run", "-logFile", str(ride_log)],
                       env=env, check=True, cwd=project, timeout=300)


def compact(package):
    """Recompress just the outer gzip stream, before Unity tests the package."""
    tool = shutil.which("7zz") or shutil.which("7z")
    require(tool, "Install 7-Zip for --compact or omit that option")
    raw = gzip.decompress(package.read_bytes())
    packed = subprocess.run([tool, "a", "-tgzip", "-mx=7", "-si", "-so", "data.gz"],
                            input=raw, stdout=subprocess.PIPE, check=True).stdout
    require(gzip.decompress(packed) == raw, "Recompression changed the Unity archive")
    if len(packed) < package.stat().st_size:
        print(f"Unity package reduced from {package.stat().st_size:,} to {len(packed):,} bytes", flush=True)
        package.write_bytes(packed)


def collect(data, hashes, output):
    report = json.loads((data / "verification.json").read_bytes())
    alternate = json.loads((data / "verification_roof.json").read_bytes())
    require(report['passed'] and alternate['passed'], 'Unity checks failed')
    for scene in (report, alternate):
        name = Path(scene["scene"]).stem
        rides = json.loads((data / f"{name}.rides.json").read_bytes())
        require(rides["passed"] and rides["scene"] == name and rides["occupiedTrips"] == 8
                and rides["walkingExits"] == 8 and rides["reopened"] == 2 and rides["emptyCalls"] == 1,
                "Incomplete Play Mode checks for " + name)
        require(rides["layoutChanges"] == scene["layoutCount"] and rides["roomsChecked"] == scene["roomCount"],
                "Incomplete furniture checks for " + name)
        require(rides["doorPairs"] == scene["doorPairs"] and
                rides["walkThroughs"] == rides["doorReversals"] == 2 * scene["doorPairs"] and
                rides["blockedSwings"] == scene["doorPairs"] and
                rides["thresholdChecks"] == 5 * scene["doorPairs"],
                "Incomplete swing door tests for " + name)
        require(rides["partitionCrossings"] == 2 and rides["partitionReversals"] >= 1 and
                rides["partitionChecks"] >= 4 and rides["partitionPauses"] >= 1, "Incomplete partition checks for " + name)
        scene["playMode"] = rides
    report["partition_sha256"] = (data / "partition.sha256").read_text(encoding="ascii")
    require(sha256((KIT / "doors/partition.json").read_bytes()).hexdigest() == report["partition_sha256"],
            "Partition changed during export")
    report["doors_sha256"] = (data / "doors.sha256").read_text(encoding="ascii")
    require(sha256((KIT / "doors/doors.json").read_bytes()).hexdigest() == report["doors_sha256"],
            "Door definitions changed during export")
    report["room_layouts_sha256"] = (data / "room_layouts.sha256").read_text(encoding="ascii")
    require(sha256((KIT / "rooms/layouts.json").read_bytes()).hexdigest() == report["room_layouts_sha256"],
            "Room layouts changed during export")
    alternate['recipe_sha256'] = (data / 'roof_recipe.sha256').read_text(encoding='ascii')
    require(sha256(ROOF.read_bytes()).hexdigest() == alternate['recipe_sha256'], 'Roof recipe changed during export')
    for filename, digest in hashes.items():
        require(sha256((KIT / filename).read_bytes()).hexdigest() == digest, filename + ' changed during export')
    report["packaged_notices_sha256"] = {}
    for destination, content in package_notices().items():
        require((data / "notices" / destination).read_bytes() == content, destination + " changed during export")
        report["packaged_notices_sha256"][destination] = sha256(content).hexdigest()
    report['roof_height'] = alternate
    report['sha256'] = {**hashes, PACKAGE: sha256((data / PACKAGE).read_bytes()).hexdigest()}
    output.mkdir(parents=True, exist_ok=True)
    save(output / 'verification.json', report)
    for file in [PACKAGE, *(name + '.png' for name in PREVIEWS)]:
        shutil.copy2(data / file, output / file)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--editor", required=True, type=Path)
    cli.add_argument("--compact", action="store_true", help="Use 7-Zip to recompress the package before import")
    cli.add_argument("--work", type=Path, help="Parent of the isolated test projects")
    cli.add_argument("--output", type=Path, default=SOURCE.parent)
    args = cli.parse_args()
    with tempfile.TemporaryDirectory(prefix='frb-unity-', dir=args.work) as d:
        directory = Path(d)
        data = directory / 'input'
        hashes = stage(data)
        try:
            run_editor(args.editor.resolve(), directory / 'producer', 'Build', data)
            if args.compact:
                compact(data / PACKAGE)
            run_editor(args.editor.resolve(), directory / 'consumer', 'Check', data)
        except Exception:
            for log in directory.glob('*.log'):
                print(log.read_text(errors='replace')[-4000:])
            raise
        collect(data, hashes, args.output)
        print(f"Imported {PACKAGE} in a separate project and verified scene, prefabs, materials, physics and LODs.")


if __name__ == "__main__":
    main()
