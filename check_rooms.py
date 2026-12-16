"""Check published presets in both recipes, against actual meshes, hulls and routes."""
import json
import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate
from check_walk import RADIUS, storey
from fabric import assemble, Z, slab
from geometry import ROOT, rot, dump
from rebuild import arrange
from room_layouts import schedule
from flight_room import roof_placements


def load(name):
    return json.loads((ROOT/name).read_bytes())


def main():
    kit=assemble(0)
    plan=load('rooms/layouts.json')
    rooms=plan['rooms']
    assert plan==schedule(kit,roof_placements(kit.placements))
    assert len({r['id'] for r in rooms})==len(rooms)
    assigned={item['index'] for r in rooms for item in r['items']}
    assert len(assigned)==sum(len(r['items']) for r in rooms)
    assert all(i in assigned for i,p in enumerate(kit.placements) if p['group'].endswith('/movable'))
    assert {r['id']:r.get('seats') for r in rooms if 'seats' in r}==dict(
        zip(('1050','1060','2010','2020'),(70,128,32,32)))
    for roof,path in enumerate(('modules.json','variants/roof_height.json')):
        recipe=load(path)
        expected=roof_placements(kit.placements) if roof else kit.placements
        assert recipe['placements']==expected
        for r in rooms:
            assert len(r['layouts'])==len({str(v['poses']) for v in r['layouts']})==3
            key='roof_index' if roof else 'index'
            for v in r['layouts'][::-1]:
                arrange(recipe,plan,[r['id']+'='+v['name']],roof)
                for item,pose in zip(r['items'],v['poses'],strict=True):
                    p=recipe['placements'][item[key]]
                    assert [*p['xyz'],p['rz']]==pose
            assert recipe['placements']==expected

    # Convex projections of *visible* movable models are more conservative
    # than their walk hulls. Include rotated seat backs, cables and wheels.
    shapes={}
    for i in assigned:
        key=kit.placements[i]['module']
        if key not in shapes:
            pts=np.concatenate([f for group in kit.parts[key].faces.values() for f in group])
            shapes[key]=sh.MultiPoint(pts.reshape(-1,3)[:,:2]).convex_hull
    report=[]
    for floor,z in enumerate(Z[:-1],1):
        fixed=[]
        for i,p in enumerate(kit.placements):
            if i in assigned:continue
            for h in kit.parts[p['module']].hulls:
                q=h.reshape(-1,3)@rot(p['rz']).T+p['xyz']
                if q[:,2].max()>=z+.1 and q[:,2].min()<=z+2.1:
                    fixed.append(sh.MultiPoint(q[:,:2]).convex_hull)
        tree=sh.STRtree(fixed)
        regions={r['id']:sh.Polygon(r['polygon']) for r in rooms if r['level']==floor}
        for room in rooms:
            if room['level']!=floor:continue
            number=room['id']
            pt=sh.Point(room['safe'][:2])
            area=regions[number]
            assert area.is_valid and area.contains(pt)
            assert not any(other.intersection(area).area>1e-5 for n,other in regions.items() if n!=number),number
            gap=pt.distance(fixed[tree.nearest(pt)])
            for v in room['layouts']:
                occupied=[]
                for item,(x,y,h,yaw) in zip(room['items'],v['poses'],strict=True):
                    assert h==z
                    shape=translate(rotate(shapes[item['module']],yaw,origin=(0,0)),x,y)
                    assert area.covers(shape) and slab(floor).covers(shape),(number,v['name'],item)
                    assert not len(tree.query(shape,predicate='intersects')),(number,item)
                    assert all(not other.intersects(shape) for other in occupied),(number,item)
                    gap=min(gap,shape.distance(pt))
                    occupied.append(shape)
            assert gap>.5,(number,gap)
            report.append(dict(room=number,items=len(room['items']),safe_radius_m=round(gap,4)))
    # Disjoint regions keep independently selected room presets from colliding.
    checks=[]
    for j in range(3):
        arrange({'placements':kit.placements},plan,[r['id']+'='+r['layouts'][j]['name'] for r in rooms])
        checks.append([storey(kit,i) for i in range(1,5)])
    dump(ROOT/'checks/rooms.json',dict(passed=True,rooms=report,layouts=sum(len(r['layouts']) for r in rooms),
         movable=len(assigned),radius_m=RADIUS,storey_checks=checks))
    print(f'{len(rooms)} rooms, {len(assigned)} movable parts. All layouts passed.')


if __name__=='__main__':
    main()
