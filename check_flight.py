"""Measure the open flight volume in the shipped GLBs, including hull meshes."""
import numpy as np
from check_research import surfaces
from geometry import ROOT, dump

POINTS = [(-7.5, -8), (-7.5, -7), (-6.5, -8), (-6.5, -7)]


def hits(tris, point):
    # Intersect vertical lines with both face orientations to see undersides too.
    a, b, c = tris.transpose(1, 0, 2)
    u, v = b-a, c-a
    def cross(x, y):
        return x[:, 0]*y[:, 1]-x[:, 1]*y[:, 0]
    d = cross(u, v)
    valid = abs(d) > 1e-11
    d[~valid] = 1
    delta = point-a[:, :2]
    s, t = cross(delta, v)/d, cross(u, delta)/d
    inside = valid & (s >= -1e-7) & (t >= -1e-7) & (s+t <= 1.0000001)
    return (a[:, 2]+s*u[:, 2]+t*v[:, 2])[inside]


def check(file, target):
    samples = [set() for point in POINTS]
    for module, tris in surfaces(file, prefixes=None):
        xy = tris[:, :, :2].reshape(-1, 2)
        lo, hi = xy.min(axis=0), xy.max(axis=0)
        for point, result in zip(POINTS, samples):
            if (point >= lo).all() and (point <= hi).all():
                result.update((round(float(z), 5), module) for z in hits(tris, point))
    report = []
    for point, result in zip(POINTS, samples):
        floor, base = max(hit for hit in result if hit[0] <= .0001)
        top, cap = min(hit for hit in result if hit[0] > .0001)
        assert abs(floor) < .0001 and abs(top-target) < .0001, (file, point, sorted(result))
        report.append(dict(plan_xy_m=point, floor_m=floor, ceiling_m=top,
                           floor_module=base, ceiling_module=cap))
    print(file, base, floor, cap, top)
    return report


if __name__ == '__main__':
    plan = ['LOD0.glb', 'LOD1.glb', 'LOD2.glb', 'collision.glb']
    roof = ['variants/roof_height.glb', 'variants/roof_height_collision.glb']
    checks = {file: check(file, 13.78 if file in plan else 18.20) for file in plan+roof}
    dump(ROOT/'checks/flight.json', dict(passed=True, samples=checks))
