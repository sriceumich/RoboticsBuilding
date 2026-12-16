"""Index the kit and bundle the visitor gift files after export."""

import csv
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
models = ROOT / "models"
with (
    ZipFile(models / "kit/Kit-STL.zip") as parts,
    (models / "kit/parts.csv").open("w", newline="") as csvfile,
):
    recipe = json.loads((ROOT / "modules.json").read_bytes())
    rows = csv.writer(csvfile, lineterminator="\n")
    rows.writerow(["module", "placements", "triangles", "size_x_m", "size_y_m", "size_z_m", "groups"])
    for name in sorted(recipe["library"]):
        groups = [p["group"] for p in recipe["placements"] if p["module"] == name]
        data = parts.read("Kit-STL/" + name + ".stl")
        vertices = np.ndarray(
            ((len(data) - 84) // 50, 3, 3), dtype="<f4", buffer=data, offset=96, strides=(50, 12, 4)
        )
        count = recipe["library"][name]["triangles"]
        assert count == len(vertices)
        extents = np.ptp(vertices.astype(float), axis=(0, 1)) * 0.001
        rows.writerow(
            [name, len(groups), count, *["%.5f" % s for s in extents], " | ".join(sorted(set(groups)))]
        )

folder = models / "print"
with ZipFile(folder / "Visitor_Gifts.zip", "w") as pack:

    def add(name, data):
        info = ZipInfo("Visitor_Gifts/" + name, (2026, 12, 16, 0, 0, 0))
        info.external_attr = 0o100644 << 16
        pack.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=6)

    for path in sorted(folder.iterdir()):
        if path.suffix in (".stl", ".pdf", ".png"):
            add(path.name, path.read_bytes())
    repo = "https://github.com/sriceumich/RoboticsBuilding/tree/main/models"
    guide = (
        (folder / "README.md").read_text().replace("../README.md", repo).replace("../../LICENSE", "LICENSE")
    )
    guide = guide.replace("../../textures/DejaVu.txt", "DejaVu.txt")
    add("README.md", guide.encode())
    for item in ("LICENSE", "CITATION.cff", "textures/DejaVu.txt"):
        add(Path(item).name, (ROOT / item).read_bytes())
