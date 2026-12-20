"""Verify the course, glass travel, service equipment and classroom baseline."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json

import numpy as np
import shapely as sh

from check_rooms import load
from driving_course import NAME, SIZE
from fabric import assemble
from flight_room import roof_placements
from geometry import ROOT, dump, rot
from lab_partition import schedule


def digest(value):
    return sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def classrooms(rooms, recipe):
    # 1.3.0 baseline. Placement indices can shift as other labs acquire pieces.
    classes = [dict(r, items=[i['module'] for i in r['items']]) for r in rooms if 'seats' in r]
    assert digest(classes) == '9869fcfa2b60da66cb974ede68a2ae3e781f6a743f10f91fa3575dc25d0a253e'
    placed = [(p, recipe['library'][p['module']]['sha256']) for p in recipe['placements']
              if any('/'+r['id']+'/' in p['group'] for r in classes)]
    assert digest(placed) == '8c00fd8ca067e61e743042c726c37d638edcf4065128aa823c3ba6805fcdccda'
    return dict(seats={r['id']:r['seats'] for r in classes}, unchanged_placements=len(placed))


def points(part):
    return np.concatenate([f for group in part.faces.values() for f in group]).reshape(-1,3)


def footprint(pts, center, yaw):
    return sh.MultiPoint((pts @ rot(yaw).T + center)[:, :2]).convex_hull


def course(kit, room):
    mat, = [p for p in kit.placements if p['module']==NAME]
    assert not kit.parts[NAME].hulls
    xyz = points(kit.parts[NAME])
    assert np.allclose(np.ptp(xyz,axis=0)[:2], SIZE)
    assert xyz[:,2].min() >= 0 and xyz[:,2].max() < .006
    shape = footprint(xyz,mat['xyz'],mat['rz'])
    assert sh.Polygon(room['polygon']).contains(shape)
    fixed = [footprint(points(kit.parts[p['module']]),p['xyz'],p['rz'])
             for p in kit.placements if p['group']=='L1/fly_lab' and p['module']=='research_bench']
    assert fixed
    clear = {}
    for layout in room['layouts']:
        props = [footprint(points(kit.parts[m['module']]),(x,y,z),a)
                 for m,(x,y,z,a) in zip(room['items'], layout['poses'], strict=True)]
        gap = min(shape.distance(prop) for prop in props+fixed)
        assert gap>0, layout['name']
        clear[layout['name']] = round(gap,4)
    return clear


def track(kit, data):
    assert data == schedule(kit, roof_placements(kit.placements))
    assert len(data['panels']) == 4
    opening = data['width']/2
    frame = [sh.MultiPoint(h.reshape(-1,3)[:,:2]).convex_hull
             for h in kit.parts['fly_partition_track'].hulls if h[...,2].min()<2.5]
    full = sh.box(-opening,-.2,opening,.2)
    for t in np.linspace(0,1,101):
        leaves = []
        for panel in data['panels']:
            offset = (np.subtract(panel['closed'], data['center']) +
                      t*np.subtract(panel['open'], panel['closed'])) @ rot(data['yaw'])
            hull, = kit.parts[panel['module']].hulls
            leaf = footprint(hull.reshape(-1,3),offset,0)
            assert all(leaf.disjoint(f) for f in frame)
            if t == 1:
                assert leaf.disjoint(full)
            leaves.append(leaf)
        assert all(a.disjoint(b) for a,b in combinations(leaves,2))
        if t == 0:
            assert sum(a.bounds[2]-a.bounds[0] for a in leaves) > data['width']-.01
    return data['width']


def main():
    plan = load('modules.json')
    rooms = load('rooms/layouts.json')['rooms']
    room, = [r for r in rooms if r['id']=='1010']
    data = load('doors/partition.json')
    report = dict(classrooms=classrooms(rooms,plan), lods=[])
    required = dict(ev_charger=2,mail_copier=2,receiving_shelf=1,maker_lasers=1,maker_lathe=1,
                    smt_bench=1,research_tank=1,fly_driving_course=1,fly_sliding_glass=4)
    for key,recipe,n in [('index',plan,4),('roof_index',load('variants/roof_height.json'),6)]:
        counts = Counter(p['module'] for p in recipe['placements'])
        assert counts['fly_gallery_leaf']==n
        assert all(counts[k]==v for k,v in required.items())
        for panel in data['panels']:
            p=recipe['placements'][panel[key]]
            assert p['module']==panel['module'] and p['xyz']==panel['closed'] and p['rz']==data['yaw']
    for lod in range(3):
        kit = assemble(lod)
        report['lods'].append(dict(course_gap_m=course(kit,room), clear_opening_m=track(kit,data)))
    dump(ROOT/'checks/facilities.json',dict(report,passed=True))
    print(report)


if __name__=='__main__':
    main()
