"""Check the exported MABEL display, nearby standing space and research robots."""
import json
from math import dist
from collections import defaultdict
import numpy as np
import shapely as sh
from check_research import surfaces
from geometry import ROOT, dump
from mabel import DECK, POSE, points

CASE='mabel_vitrine'
BIPED='mabel_biped'
LAB=('walk_mobile_arm','walk_biped','walk_teal','walk_yellow','fly_demonstrator')


def bounds(vertices):
    return np.stack([vertices.min(axis=0),vertices.max(axis=0)])


def robots(model):
    pieces=defaultdict(list)
    for module,tris in surfaces(model, (CASE,BIPED)+LAB):
        pieces[module].append(tris.reshape(-1,3))
    assert set(pieces)==set((CASE,BIPED)+LAB)
    pieces={key:np.concatenate(parts) for key,parts in pieces.items()}
    base,top=bounds(pieces[CASE])
    low,high=bounds(pieces[BIPED])
    assert abs(base[2])<1e-5 and abs(top[2]-2.192)<1e-4
    assert np.all(low[:2]>base[:2]+.10) and np.all(high[:2]<top[:2]-.10)
    assert abs(low[2]-DECK)<1e-5 and high[2]<top[2]-.10
    assert all(np.isfinite(obj).all() for obj in pieces.values())
    return dict(triangles={key:len(obj)//3 for key,obj in pieces.items()},
                foot_gap_mm=round(float(low[2]-DECK)*1000,3)+0.,
                robot_above_deck_m=round(float(high[2]-DECK),4),
                headroom_m=round(float(top[2]-high[2]),4))


def aisle(model,goal):
    rows=list(surfaces(model, (CASE,)))
    assert len(rows)==1
    coords=rows[0][1].reshape(-1,3)
    lo,hi=bounds(coords)
    assert np.allclose(hi-lo,[1.012,1.70,2.192],atol=1.e-4)
    box=sh.box(*lo[:2],*hi[:2])
    point=sh.Point(goal[0],-goal[2])
    # Project obstacles over the height of a standing visitor. Verify enough
    # room to circle the case and a direct approach from the named target.
    separation=100
    approach=sh.LineString([point,(hi[0]+.34,(lo[1]+hi[1])/2)])
    for key,tri in surfaces(model,()):
        xyz=tri.reshape(-1,3)
        if key==CASE or xyz[:,2].max()<.05 or xyz[:,2].min()>2.19:continue
        other=sh.MultiPoint(xyz[:,:2]).convex_hull
        separation=min(separation,box.distance(other))
        assert approach.distance(other)>.32,key
    assert separation>.64 and .65<point.distance(box)<1.5
    return dict(case_height_m=round(float(hi[2]),3),min_gap_m=round(separation,4),
                target_to_glass_m=round(point.distance(box),4))


def main():
    for pose in POSE:
        a,b,c=points(*pose)
        assert max(abs(dist(a,b)-.5),abs(dist(b,c)-.5))<1e-8
    walk=json.loads((ROOT/'engine_check.json').read_bytes())['plans'][0]['walk']
    goal=walk['targets'][walk['target_rooms'].index('mabel')]
    result={}
    for recipe,files,hulls in [('modules.json',['LOD0.glb','LOD1.glb','LOD2.glb'],'collision.glb'),
                                ('variants/roof_height.json',['variants/roof_height.glb'],
                                 'variants/roof_height_collision.glb')]:
        kit=json.loads((ROOT/recipe).read_bytes())
        rows=[p for p in kit['placements'] if p['group']=='L1/exhibits']
        assert len(rows)==2 and {p['module'] for p in rows}=={BIPED,CASE}
        assert len({(*p['xyz'],p['rz']) for p in rows})==1
        views={f:robots(f) for f in files}
        for key,count in views[files[0]]['triangles'].items():
            instances=sum(p['module']==key for p in kit['placements'])
            assert instances>0 and kit['library'][key]['triangles']*instances==count
        result[recipe]=dict(**aisle(hulls,goal),models=views)
    dump(ROOT/'checks/exhibits.json',dict(passed=True,layouts=result))
    print('Case, contact, approach and five lab robots checked in both layouts.')


if __name__=='__main__':
    main()
