"""Create the 1:600 desktop model from the published envelope, in millimetres.

Run from the repository root. Requires manifold3d 3.3.2, trimesh, Shapely, NumPy,
SciPy and fontTools. The lettering uses DejaVu Sans Bold.
"""

from pathlib import Path
from math import ceil
from importlib.metadata import version
import json
import sys
import numpy as np
import shapely as sh
from shapely.affinity import scale
import manifold3d as md
import trimesh
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from fabric import outline, envelope, segments, span
from partitions import Z, xy

M = md.Manifold
K = 1000 / 600
BASE = 2.56
JOIN = BASE + K * Z[1]
TOP = BASE + K * Z[4]
CX, CY = 32.3 * K, 8.9 * K
PINS = [(-12, 0), (41, 34), (99, 34)]


def union(objects):
    for i, obj in enumerate(objects):
        assert obj.status() == md.Error.NoError and not obj.is_empty(), (
            i,
            obj.status(),
            obj.bounding_box(),
        )
    return M.batch_boolean(objects, md.OpType.Add)


def extrude(poly, z, top):
    rings = [np.array(r.coords)[:-1].copy() for r in (poly.exterior, *poly.interiors)]
    return M.extrude(md.CrossSection(rings, md.FillRule.EvenOdd), top - z).translate((0, 0, z))


def block(x, y, z, w, d, h):
    assert min(w, d, h) > 0, (x, y, z, w, d, h)
    return M.cube((w, d, h), center=True).translate((x, y, z))


def bead(x, y, z, w, d, h):
    # Chamfer an outward-projecting louvre for support-free layer starts.
    profile = [(0.28, 0), (-d + 0.52, 0), (-d, 0.54), (-d, h), (0.28, h)]
    return (
        M.extrude(md.CrossSection([np.array(profile)], md.FillRule.EvenOdd), w)
        .rotate((90, 0, 90))
        .translate((x - w / 2, y, z))
    )


class Letters(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.rings = []

    def _moveTo(self, p):
        self.points = [p]

    def _lineTo(self, p):
        self.points.append(p)

    def _qCurveToOne(self, u, v):
        a, b, c = map(np.array, (self.points[-1], u, v))
        for t in (0.25, 0.5, 0.75, 1.0):
            self.points.append((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c)

    def _closePath(self):
        self.rings.append(np.asarray(self.points))


def type_line(font, text, right, y, width):
    glyphs = font.getGlyphSet()
    x = 0
    rings = []
    for c in text:
        g = glyphs[font.getBestCmap()[ord(c)]]
        pen = Letters(glyphs)
        g.draw(pen)
        rings.extend(p + (x, 0) for p in pen.rings)
        x += g.width + 75
    factor = width / x
    return M.extrude(
        md.CrossSection([ring * factor for ring in rings], md.FillRule.EvenOdd), 0.75
    ).translate((right - width, y, BASE - 0.11))


def ground(font):
    # Raised two-line title on the open corner of the presentation plinth.
    base = sh.box(CX - 86, CY - 59, CX + 86, CY + 59).buffer(3.6, quad_segs=10)
    core = scale(outline(1), K, K, origin=(0, 0)).simplify(0.028)
    # Close the narrow joint where the garage return meets the projecting bay.
    bx, by = np.asarray(xy(320, 230)) * K
    shapes = [
        extrude(base, 0, BASE - 0.42),
        extrude(base.buffer(-0.51), BASE - 0.6, BASE),
        extrude(core, BASE - 0.2, JOIN),
        block(bx, by, (BASE + JOIN) / 2, 0.79, 0.79, JOIN - BASE),
        type_line(font, "FORD ROBOTICS BUILDING", CX + 83, CY - 50.5, 74),
        type_line(font, "UNIVERSITY OF MICHIGAN", CX + 83, CY - 56.6, 58),
        block(CX + 16.8, CY - 54.9, BASE + 0.26, 15.0, 0.82, 0.76),
    ]
    for kind, path in envelope(1):
        for a, b in segments(path):
            (x, y), length, yaw = span(a, b)
            w = length * K

            def add(t, z, dx, d, h, offset=-0.12):
                obj = block(t, offset, BASE + z, dx, d, h)
                shapes.append(obj.rotate((0, 0, yaw)).translate((x * K, y * K, 0)))

            if kind == "garage":
                for t in (-1, 1):
                    add(t * (w / 2 - 0.55), 3.68, 0.76, 1.1, 7.4)
                for j in range(8):
                    add(0, 0.65 + j * 0.90, w - 1.34, 0.8, 0.49)
            elif kind in ("store", "podium", "west_sill", "high_sill"):
                low = {"store": 0.26, "podium": 1.7, "west_sill": 1.3, "high_sill": 5.35}[kind]
                add(0, low, w + 0.04, 1.0, 0.69)
                add(-w / 2 + 0.26, (low + 8) / 2, 0.62, 1.18, 8.3 - low)
                add(0, 8.08, w + 0.05, 0.97, 0.49)
            elif kind in (
                "west_single",
                "west_double",
                "west_walk",
                "vestibule",
                "exit",
                "garden_pair",
                "service_leaf",
            ):
                count = 4 if kind == "vestibule" else 2 if w > 2.5 else 1
                for t in np.linspace(-w / 2 + 0.19, w / 2 - 0.19, count + 1):
                    add(t, 2.21, 0.55, 1.0, 4.52)
                add(0, 4.41, w + 0.14, 1.08, 0.52)
                add(0, 5.95, w + 0.14, 1.0, 0.52)
            elif kind == "base" and w > 5:
                count = ceil(w / 5)
                for j in range(count):
                    add(w * ((j + 0.5) / count - 0.5), 4.23, w / count - 0.43, 0.48, 8.26, -0.03)
    return union(shapes)


def upper():
    poly = scale(outline(2), K, K, origin=(0, 0)).simplify(0.005)
    shapes = [extrude(poly, JOIN, TOP)]
    for kind, path in envelope(2):
        for a, b in segments(path):
            (x, y), length, yaw = span(a, b)
            w = length * K

            def add(s):
                shapes.append(s.rotate((0, 0, yaw)).translate((x * K, y * K, 0)))

            def rib(offset, start, width, depth, height):
                add(block(offset, -depth * 0.33, start + height / 2, width, depth, height))

            is_front = kind in ("tip", "portal", "fins")
            top = TOP + (2.44 if is_front else 0.79)
            add(block(0, 0, top - 0.32, w + 0.22, 1.12, 0.64))
            add(block(0, 0, (top + TOP - 0.25) / 2, w + 0.14, 0.88, top - TOP + 0.25))
            if kind in ("west_blank", "ribbon", "west_ribbon"):
                for z in Z[1:4]:
                    floor = BASE + K * z
                    # Long ribbon windows recessed between upper and lower panels.
                    rib(0, floor, w - 0.18, 0.73, 2.12)
                    rib(0, floor + 4.54, w - 0.18, 0.73, 2.79)
                    if kind == "west_blank":
                        rib(0, floor + 2.0, w - 0.18, 0.72, 2.59)
                    else:
                        rib(-w / 2, floor + 1.9, 0.51, 0.68, 2.92)
            else:
                rib(-w / 2, JOIN, 0.59, 0.55, top - JOIN - 0.12)
                for z in Z[1:4]:
                    floor = BASE + K * z
                    if kind == "fins":
                        for j in range(4):
                            add(bead(0, 0, floor + 0.36 + 1.84 * j, w + 0.11, 1.16, 0.86))
                    else:
                        for h in (0.12, 2.55, 4.96):
                            rib(0, floor + h, w + 0.07, 0.49, 0.48)
                if kind == "portal" and (a == path[0] or b == path[-1]):
                    rib(0, JOIN, w - 0.05, 1.49, top - JOIN)
    # Read all nine penthouse bays and eight cowls directly from the recipe.
    for p in json.loads((ROOT / "modules.json").read_bytes())["placements"]:
        x, y, z = [v * K for v in p["xyz"]]
        if p["module"] == "penthouse_bay":
            shapes.append(block(x, y, TOP + 2.87, 7.65, 11.92, 6.04))
            shapes.append(block(x, y, TOP + 5.96, 7.51, 12.36, 0.54))
            for sign in (-1, 1):
                for j in range(5):
                    shapes.append(block(x, y + sign * 6.0, TOP + 0.94 + j * 0.94, 7.07, 0.79, 0.47))
                shapes.append(block(x - 3.57, y + sign * 6.03, TOP + 2.86, 0.52, 1.05, 5.89))
        elif p["module"] == "exhaust_cowl":
            shapes.extend(
                [
                    block(x, y, TOP + 0.27, 2.32, 2.32, 0.78),
                    M.cylinder(1.63, 0.91, circular_segments=24).translate((x, y, TOP + 0.44)),
                    M.cylinder(0.58, 1.22, circular_segments=24).translate((x, y, TOP + 1.78)),
                ]
            )
    return union(shapes)


def write(path, shape):
    print("Checking", path.name, shape.num_tri(), shape.status(), shape.genus(), flush=True)
    shape = shape.simplify(0.012)
    assert shape.status() == md.Error.NoError and len(shape.decompose()) == 1
    data = shape.to_mesh()
    mesh = trimesh.Trimesh(data.vert_properties[:, :3], data.tri_verts, process=False)
    mesh.apply_translation([-CX, -CY, -mesh.bounds[0, 2]])
    mesh.export(path)
    check = trimesh.load_mesh(path)
    print(
        path.name,
        check.extents.round(3),
        len(check.faces),
        check.is_volume,
        check.euler_number,
        check.body_count,
        flush=True,
    )
    assert check.is_volume and check.body_count == 1 and check.euler_number == 2


if __name__ == "__main__":
    if version("manifold3d") != "3.3.2":
        raise SystemExit("Use manifold3d 3.3.2 for the building. See models/tools/README.md.")
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True, parents=True)
    font = TTFont(
        sys.argv[2] if len(sys.argv) > 2 else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    )
    base, head = ground(font), upper()
    write(out / "Ford_Robotics_600.stl", base + head)
    # Allow 0.30 mm radial play and 0.40 mm above the locating pins.
    pins = union([M.cylinder(2.6, 2.05, 1.85, 32).translate((x, y, JOIN - 0.2)) for x, y in PINS])
    sockets = union(
        [M.cylinder(3.1, 2.35, circular_segments=32).translate((x, y, JOIN - 0.3)) for x, y in PINS]
    )
    assert ((base + pins) ^ (head - sockets)).volume() < 1e-6
    write(out / "Ford_Robotics_600_base.stl", base + pins)
    write(out / "Ford_Robotics_600_upper.stl", head - sockets)
