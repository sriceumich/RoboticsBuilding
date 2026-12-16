"""Simulation checks for the original FRB kit. Run with numpy and shapely>=2.1."""
import numpy as np
import shapely as sh
from fabric import assemble, slab, Z
from geometry import ROOT, dump, frame, rot
from rebuild import read_glb

RADIUS = .32


def storey(k, level):
    z = Z[level-1]
    obstacles, portals = [], []
    for row in k.placements:
        if row['group'] == f'L{level}/portals':
            portals.append(sh.Point(*row['xyz'][:2]))
        r = rot(row['rz']).T
        for hull in k.parts[row['module']].hulls:
            points = hull.reshape(-1, 3) @ r + row['xyz']
            if points[:, 2].max() >= z+.1 and points[:, 2].min() <= z+1.9:
                obstacles.append(sh.MultiPoint(points[:, :2]).convex_hull)
    area = slab(level).difference(sh.union_all(obstacles)).buffer(-RADIUS, quad_segs=4)
    main = max(sh.get_parts(area), key=lambda p: p.area)
    count = sum(main.covers(p) for p in portals)
    assert count == len(portals) > 0, (level, count, len(portals))
    return dict(level=level, portals=len(portals), connected=count, component_m2=round(main.area, 2))


def stairs(k):
    # Read the actual exported UCX box vertices and compare with the visual tops.
    doc, data = read_glb((ROOT/'collision.glb').read_bytes())
    nodes = {(n['extras']['piece'], n['extras']['hull']): n for n in doc['nodes']}
    for i, row in enumerate(k.placements):
        if not row['module'].startswith('forum_turn_'):
            continue
        part = k.parts[row['module']]
        level = int(row['group'][1])
        indices = {id(h): j for j, h in enumerate(part.hulls)}
        treads, landings, errors = [], [], []
        for box in part.faces['floor']:
            node = nodes[i, indices[id(box)]]
            assert row['rz'] == 0 and node['rotation'] == [0, 0, 0, 1]
            prim, = doc['meshes'][node['mesh']]['primitives']
            a = doc['accessors'][prim['attributes']['POSITION']]
            v = doc['bufferViews'][a['bufferView']]
            assert a['componentType'] == 5126 and a['count'] == 8
            offset = v.get('byteOffset', 0) + a.get('byteOffset', 0)
            hull = np.frombuffer(data, '<f4', count=24, offset=offset).reshape(-1,3) + node['translation']
            top = hull[hull[:, 1] == hull[:, 1].max()]
            assert len(top) == 4
            corners = np.unique(box.reshape(-1,3), axis=0)
            face = corners[corners[:,2] == corners[:,2].max()]
            point = frame(face.mean(axis=0) + row['xyz'])
            errors.append(float(np.max(np.abs(top.mean(axis=0) - point))))
            # The landing is the single wide platform between the two flights.
            (landings if np.ptp(face[:, 0]) > 3 else treads).append(np.round(point, 6).tolist())
        landing, = landings
        treads.sort(key=lambda p: p[1])
        heights = np.array([p[1] for p in treads])
        assert len(treads) == (30 if level == 1 else 26) and max(errors) < 1e-5
        assert np.allclose(heights, np.linspace(Z[level-1], Z[level], len(treads)+1)[1:], atol=1e-6, rtol=0)
        assert abs(landing[1] - heights[len(treads)//2-1]) < 1e-6
        yield dict(from_level=level, to_level=level+1, max_centre_error_m=max(errors),
                   ascending_treads_xyz=treads, landing_after_tread=len(treads)//2, mid_landing_xyz=landing)


def main():
    kit = assemble(0)
    floors = [storey(kit, i) for i in range(1, 5)]
    runs = list(stairs(kit))
    assert sum(f['connected'] for f in floors) == 238 and len(runs) == 3
    dump(ROOT/'checks/walk.json', dict(passed=True, frame='glTF XYZ metres, Y up',
         scope='Simulation only. Same-storey portal connectivity and stair surface samples. No NavMesh traversal test.',
         radius_m=RADIUS, obstacle_band_m=[.1, 1.9], floors=floors, maize_stairs=runs))
    print('238 portal centres connected within their storeys. 82 treads and 3 landings match UCX.')


if __name__ == '__main__':
    main()
