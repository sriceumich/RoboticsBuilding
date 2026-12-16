"""Exercise both recipes, the actual door hulls and the commons stair."""
from collections import Counter
from hashlib import sha256
import json

import numpy as np
import shapely as sh

import commons
from doors import schedule
from fabric import assemble, slab
from flight_room import roof_placements
from geometry import ROOT,rot,dump
from yards import footprints


def plan_hull(h,xyz,yaw):
    p=h.reshape(-1,3)@rot(yaw).T+xyz
    if p[:,2].max()>.08 and p[:,2].min()<2.16:
        return sh.MultiPoint(p[:,:2]).convex_hull


def obstacles(k):
    static=[]
    def include(module,point,yaw):
        for h in k.parts[module].hulls:
            shape=plan_hull(h,point,yaw)
            if shape is not None:static.append(shape)
    for row in k.placements:
        if row['group']!='L1/swing':
            include(row['module'],row['xyz'],row['rz'])
    for r in k.rooms:
        if r['level']==1:
            for layout in r['layouts'][1:]:
                for p,(x,y,z,yaw) in zip(r['items'],layout['poses'],strict=True):
                    include(p['module'],(x,y,z),yaw)
    return sh.STRtree(static)


def check(k,plan):
    alt=roof_placements(k.placements)
    assert schedule(k,alt)==plan
    assert {d['id'] for d in plan['doors']}=={'walk_atrium','walk_passage','walk_storage','walk_garden'}
    world=obstacles(k)
    floor=slab(1).union(footprints()[0]).buffer(.001)
    pairs=[]
    for d in plan['doors']:
        c=np.array(d['center'][:2])
        tangent,normal=rot(d['yaw'])[:2,:2].T
        lane=sh.LineString([c-normal*1.25,c+normal*1.25]).buffer(.32)
        assert floor.covers(lane),d['id']
        assert not len(world.query(lane,predicate='intersects')),d['id']
        assert len(d['leaves'])==2
        for s,l in zip((-1,1),d['leaves']):
            for p in (k.placements[l['index']],alt[l['roof_index']]):
                assert (p['module'],p['xyz'],p['rz'])==(l['module'],l['xyz'],l['open'])
            assert np.allclose(c+s*tangent*d['width']/2,l['xyz'][:2])
            assert abs(l['open']-l['closed'])==90
        minimum=d["width"]
        for degree in range(91):
            pair=[]
            for l in d['leaves']:
                proxy,=k.parts[l['module']].hulls
                yaw=l['closed']+(l['open']-l['closed'])*degree/90
                hull=plan_hull(proxy,l['xyz'],yaw)
                assert not len(world.query(hull,predicate='intersects')),(d['id'],degree)
                pair.append(hull)
            gap=pair[0].distance(pair[1])
            # The outer corners come slightly closer as the two leaves
            # start to swing. Test their separation through the full arc.
            minimum=min(gap,minimum)
            assert gap>.003,(d['id'],degree,gap)
            if not degree:
                assert abs(gap-.006)<.0001
                assert all(lane.intersects(h) for h in pair)
        assert all(lane.disjoint(h) for h in pair)
        pairs.append(dict(id=d['id'],open_clear_m=round(gap,4),closed_joint_mm=6,min_sweep_gap_mm=round(minimum*1000,3),samples=91))
    return pairs


def main():
    files=['doors/doors.json','rooms/layouts.json','modules.json','collision.glb','variants/roof_height.json',
           'variants/roof_height_collision.glb']
    plan=json.loads((ROOT/files[0]).read_bytes())
    reports=[]
    for i in range(3):
        k=assemble(i)
        commons.check(k)
        for recipe,placements in [(files[2],k.placements),(files[4],roof_placements(k.placements))]:
            assert json.loads((ROOT/recipe).read_bytes())['placements']==placements
        reports.append(check(k,plan))
        print('Sweeps, access and commons stair passed at LOD',i)
    assert reports[0]==reports[1]==reports[2]
    shades=Counter(p['module'].split('_')[1] for p in k.placements if p['group'].endswith('/blinds'))
    graphics=[p['module'] for p in k.placements if p['group'].endswith('/graphics')]
    assert set(shades)=={'manual','dual','powered'} and len(graphics)==len(set(graphics))==8
    for p in k.placements:
        if p['group'].endswith(('/blinds','/graphics')):
            assert not k.parts[p['module']].hulls
    dump(ROOT/'checks/doors.json',dict(passed=True,pairs=reports[0],lods=len(reports),
         test='Doorway capsule radius 0.32 m, hinge proxy sweeps checked against fixed furniture and all presets.',
         static_open_leaves=sum(p['group'].endswith('/open_doors') for p in k.placements),
         commons_stair=dict(risers=24,intermediate_landings=1),shade_bays=shades,graphics=graphics,
         sha256={s:sha256((ROOT/s).read_bytes()).hexdigest() for s in files}))


if __name__=='__main__':
    main()
