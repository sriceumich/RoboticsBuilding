"""Make the model downloads from checked OBJ/STL and FBX staging directories."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from shutil import copyfile
import sys
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "models"
LIB = json.loads((ROOT / "modules.json").read_bytes())["library"]
ROBOTS = (
    "mabel_biped",
    "walk_biped",
    "walk_yellow",
    "walk_teal",
    "walk_mobile_arm",
    "walk_rc_pair",
    "garage_tracks",
    "fly_demonstrator",
    "manipulation_cell",
    "research_rover",
    "field_submersible",
    "maker_softbot",
    "lab_pair",
    "rc_target",
    "rc_scanner",
    "quadrotor",
)
CREDIT = """Ford Motor Company Robotics Building Kit
Sean Rice, University of Michigan
https://github.com/sriceumich/RoboticsBuilding

Converted from the version 1.4.0 display meshes. The robot selection includes
separate exports of both cars and the quadrotor. Please retain this credit
and note any changes. See LICENSE for University of Michigan permission and
CC BY-NC 4.0 terms. Third-party notices are in textures/.

OBJ uses metres with Z up. Extract the complete archive before import and
keep Ford.mtl and textures/ together with the meshes. FBX uses scene units,
Y up and embedded images. STL uses millimetres with Z up. These models
include fine detail and overlapping shells. For desktop prints, see
https://github.com/sriceumich/RoboticsBuilding/tree/main/models/print
"""


def archive(job):
    target, names, folder, formats = job
    target.parent.mkdir(parents=True, exist_ok=True)
    base = converted / folder
    files = {f: ROOT / f for f in ["LICENSE", "CITATION.cff"]}
    for txt in ["SOURCES.md", "DejaVu.txt", "Sky.txt", "Metal024.txt", "Plaster007.txt"]:
        files["textures/" + txt] = ROOT / "textures" / txt
    for name in names:
        for fmt in formats:
            key = name + "." + fmt
            if fmt == "fbx":
                group = (
                    "kit"
                    if name in LIB
                    else "robots"
                    if name in ROBOTS
                    else "building"
                    if name.startswith("Ford_")
                    else "levels"
                )
                files[key] = fbx / group / key
            else:
                files[key] = base / key
    if "obj" in formats:
        files["Ford.mtl"] = base / "Ford.mtl"
        files.update({"textures/" + p.name: p for p in (base / "textures").glob("*.jpg")})
    with ZipFile(target, "w") as out:

        def add(path, data):
            item = ZipInfo(target.stem + "/" + path, (2026, 12, 20, 0, 0, 0))
            item.external_attr = 0o100644 << 16
            out.writestr(item, data, compress_type=ZIP_DEFLATED, compresslevel=6)

        add("Read me.txt", CREDIT)
        for f, p in sorted(files.items()):
            add(f, p.read_bytes())
    print(target.name, target.stat().st_size, flush=True)
    assert target.stat().st_size < 100 * 1024**2, target


if __name__ == "__main__":
    converted, fbx = map(Path, sys.argv[1:])
    main = "Ford_Robotics"
    all_formats = ("obj", "stl", "fbx")
    jobs = []
    for folder in ("building", "levels", "kit", "robots"):
        (MODELS / folder).mkdir(exist_ok=True)
    for fmt in all_formats:
        jobs.append((MODELS / "kit" / ("Kit-" + fmt.upper() + ".zip"), sorted(LIB), "kit", [fmt]))
        if fmt != "fbx":
            jobs.append((MODELS / "building" / (main + "-" + fmt.upper() + ".zip"), [main], main, [fmt]))
    copyfile(fbx / "building" / (main + ".fbx"), MODELS / "building" / (main + ".fbx"))
    for name in ("L1", "L2", "L3", "L4", "roof", main + "_LOD1", main + "_LOD2"):
        folder = "building" if name.startswith(main) else "levels"
        jobs.append((MODELS / folder / (name + ".zip"), [name], name, all_formats))
    jobs.append((MODELS / "robots" / "Robots.zip", ROBOTS, "kit", all_formats))
    for name in ROBOTS:
        copyfile(converted / "kit" / (name + ".stl"), MODELS / "robots" / (name + ".stl"))
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(archive, jobs))
