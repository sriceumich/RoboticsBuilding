"""Build the 130 mm Walk Lab desk model from the published 1.3.0 kit.

Run at the repository root with an optional output path.
Tested with numpy 2.5.5, trimesh 5.2.5, scipy 1.18.1 and manifold3d 4.0.0.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import manifold3d as md
import numpy as np
import trimesh

SOURCE = Path("pieces/walk_yellow.glb")
DIGEST = "18e56813aeaac7538eacbac769f472c3c7f4d71b6f5fd220303b7a4e8eeb8e3d"
LENGTH = 130.0


def relief(material, part):
    """Give small surface details enough depth to read in a one-color print.

    Positions here are in the full-size robot's millimeters. Keep the inner
    face of each detail embedded while moving its outer surface.
    """
    xyz = part.vertices.copy()
    lo, hi = part.bounds
    x, y, z = (lo + hi) / 2
    if material == "aluminium":
        # The 21 parallel fins finish at 0.56 mm wide with 0.49 mm gaps.
        xyz[:, 0] = x + (xyz[:, 0] - x) * 1.2
    elif material == "black" and hi[1] < -415 and abs(x) < 54:
        # Leave more separation between the 45 grille bosses.
        xyz[:, 0] = x + (xyz[:, 0] - x) * 0.86
        xyz[:, 2] = z + (xyz[:, 2] - z) * 0.86
        xyz[:, 1] = -416 + (xyz[:, 1] + 416) * 1.95
    elif material == "black" and lo[2] > 575 and hi[1] < -398:
        # Register the raised lettering to the original front plate.
        xyz[:, 0] *= 1.54
        xyz[:, 2] = 588 + (xyz[:, 2] - 588) * 1.19
        xyz[:, 1] = -398.8 + (xyz[:, 1] + 398.8) * 3.65
    elif 60 < abs(x) < 110 and hi[1] < -412 and material != "seal":
        # Stereo lens rims and their convex centers.
        xyz[:, 1] = -416.5 + (xyz[:, 1] + 416.5) * 3.15
    elif material == "steel" and len(part.faces) == 24:
        # Project the bolt heads farther above each joint and cover plate.
        axis = 0 if abs(x) > 200 else 2
        inside = hi[0] if axis == 0 and x < 0 else lo[axis]
        xyz[:, axis] = inside + (xyz[:, axis] - inside) * (2.75 if axis == 0 else 1.36)
    return xyz


def make():
    if sha256(SOURCE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Check the relief registration against the new walk_yellow geometry.")
    scene = trimesh.load_scene(SOURCE, process=False)
    parts = []
    for geom in scene.geometry.values():
        # Convert Y-up meters to Z-up millimeters and weld the UV seams.
        vertices = geom.vertices[:, [0, 2, 1]] * [1000, -1000, 1000]
        obj = trimesh.Trimesh(vertices, geom.faces)
        for part in obj.split(only_watertight=False):
            assert part.is_volume
            xyz = relief(geom.visual.material.name, part)
            solid = md.Manifold(md.Mesh64(xyz, part.faces.astype(np.uint64)))
            assert solid.num_tri() > 0
            parts.append(solid)
    assert len(parts) == 225
    solid = md.Manifold.batch_boolean(parts, md.OpType.Add)
    x0, y0, z0, x1, y1, _ = solid.bounding_box()
    solid = solid.translate((-(x0 + x1) / 2, -(y0 + y1) / 2, -z0)).scale(LENGTH / (y1 - y0))
    solid = solid.with_precision(0.0001).remove_degenerates().simplify(0.004)
    # Contact between a handle and its cover can leave tiny trapped air
    # pockets. Fill only enclosed voids and retain every exterior feature.
    shells = solid.decompose()
    assert all(s.volume() > -0.01 for s in shells)
    (exterior,) = [s for s in shells if s.volume() > 0]
    geometry = exterior.to_mesh()
    return trimesh.Trimesh(geometry.vert_properties, geometry.tri_verts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=Path("Walk_Lab_Quadruped.stl"))
    path = parser.parse_args().output
    path.parent.mkdir(parents=True, exist_ok=True)
    make().export(path)
    printed = trimesh.load_mesh(path)
    assert printed.is_volume and printed.body_count == 1
    assert printed.area_faces.min() > 1e-8
    assert abs(printed.extents[1] - LENGTH) < 1e-4 and abs(printed.bounds[0, 2]) < 1e-4
    # All four feet must have a flat contact patch on the build plate.
    bottom = printed.triangles[np.all(printed.triangles[:, :, 2] < 0.0001, axis=1)]
    for x in (-1, 1):
        for y in (-1, 1):
            pad = bottom[(bottom[:, 0, 0] * x > 0) & (bottom[:, 0, 1] * y > 0)]
            assert trimesh.triangles.area(pad).sum() > 18
    print(
        path.name,
        printed.extents.round(3),
        "mm",
        len(printed.faces),
        "triangles",
        round(printed.volume, 2),
        "mm³",
    )


if __name__ == "__main__":
    main()
