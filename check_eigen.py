"""Check café orientation, window seating and walking space in the shipped meshes."""
from collections import Counter
import json
import numpy as np
import shapely as sh
from geometry import ROOT, dump, rot
from rebuild import read_glb
from check_research import surfaces, intersection


def place(row):
    return np.array(row['xyz'][:2])


def check_layout(recipe, files):
    rows = [p for p in json.loads((ROOT/recipe).read_bytes())['placements']
            if p['group'] in ('L1/eigen', 'L1/eigen_windows')]

    def find(name):
        return [row for row in rows if row['module']=='eigen_'+name]

    # Both appliances and display cases open on their local positive Y face.
    shop, = find('storefront')
    kiosk, = find('kiosk')
    coffee, = find('coffee_station')
    bays, island = find('snack_bay'),find('snack_island')
    assert len(bays)==5 and len(island)==2
    assert np.dot(rot(island[0]['rz'])[:2,1],rot(island[1]['rz'])[:2,1])<-.999
    assert np.dot(place(coffee)-place(shop),rot(shop['rz'])[:2,0])>9
    assert all(np.dot(place(row)-place(shop),rot(shop['rz'])[:2,0])<6
               for row in bays+island)
    cases = find('merchandiser')
    assert len(cases)==2
    outward = rot(shop['rz'])[:2,0]
    assert np.dot(rot(coffee['rz'])[:2,1],outward)>.999
    for case in cases:
        front = rot(case['rz'])[:2,1]
        assert np.dot(front,outward)<-.999
        assert np.dot(front,place(kiosk)-place(case))>1
        assert np.dot(outward,place(coffee)-place(case))>.5

    tops, seats = find('window_worktop'), find('window_chair')
    assert len(tops)==20 and len(seats)==40
    pairs = Counter()
    for seat in seats:
        i = min(range(len(tops)), key=lambda i:np.linalg.norm(place(tops[i])-place(seat)))
        frame = rot(tops[i]['rz'])[:2,:2].T
        x,y = frame@(place(seat)-place(tops[i]))
        assert .35<abs(x)<.48 and 1<y<1.18
        # A seated person looks along the chair's negative Y axis to the window.
        assert (frame@rot(seat['rz'])[:2,1])[1]>.99
        pairs[i,x>0]+=1
    assert len(pairs)==40

    for file in files:
        doc,_ = read_glb((ROOT/file).read_bytes())
        nodes = [n for n in doc['nodes'] if n.get('extras',{}).get('group') in
                 ('L1/eigen','L1/eigen_windows')]
        assert len(nodes)==len(rows)
        for row,node in zip(rows,nodes):
            assert row['module']==node['extras']['module']
            x,y,z=row['xyz']
            assert np.allclose(node['translation'],[x,z,-y],rtol=0,atol=1e-6)
            t=np.deg2rad(.5*row['rz'])
            assert np.allclose(node['rotation'],[0,np.sin(t),0,np.cos(t)])
    # Sample the centre of every writing surface away from the power outlet.
    samples=[place(row)+rot(row['rz'])[:2,1]*.52 for row in tops]
    return samples, dict(files=files, inward_cases=len(cases), outward_appliance_station=True,
                interior_snack_bays=len(bays), island_faces=len(island),
                window_worktops=len(tops), window_facing_seats=len(seats))


def clearances(file, targets):
    # Project physical hulls above floor trim over standing height.
    points={key:sh.Point(x,-z) for key,(x,_,z) in targets.items()}
    minima = dict.fromkeys(points, float('inf'))
    for _,hull in surfaces(file, prefixes=()):
        v=hull.reshape(-1,3)
        if v[:,2].min()>=1.9 or v[:,2].max()<=.05:continue
        footprint=sh.MultiPoint(v[:,:2]).convex_hull
        for key,p in points.items():
            minima[key]=min(minima[key],p.distance(footprint))
    assert all(.32<d<2 for d in minima.values()), (file,minima)
    return {name:round(d,4) for name,d in minima.items()}


def main():
    walk=json.loads((ROOT/'engine_check.json').read_bytes())['plans'][0]['walk']
    lookup=dict(zip(walk['target_rooms'],walk['targets']))
    goals={k:lookup[k] for k in ('eigen_market','window_counter')}
    results={}
    for recipe,models,hulls in [('modules.json',['LOD0.glb','LOD1.glb','LOD2.glb'],'collision.glb'),
                               ('variants/roof_height.json',['variants/roof_height.glb'],
                                'variants/roof_height_collision.glb')]:
        samples,result=check_layout(recipe,models)
        result['clear_radius_m']=clearances(hulls,goals)
        for file in models+[hulls]:
            tops=list(surfaces(file, ('eigen_window_worktop',)))
            for point in samples:
                z=max((intersection(tri,point) or 0) for _,tri in tops)
                assert abs(z-.759)<.0001,(file,z)
        result['worktop_m']=.759
        results[recipe]=result
        print(recipe,result)
    dump(ROOT/'checks/eigen.json',results)


if __name__=='__main__':
    main()
