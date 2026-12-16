"""Check room 1140 and the supplementary lab catalogue without an editor.

Run with the kit's Python environment. Visual meshes are intentionally
split by material for shading, so verify adjacency on welded positions.
"""
from collections import Counter

import numpy as np

import maker
import rehab
from geometry import Kit, rot
from partitions import xy


def check_mesh(part):
    faces=np.concatenate([t for batches in part.faces.values() for t in batches])
    edges=np.roll(faces,-1,axis=1)-faces
    assert np.linalg.norm(edges,axis=2).min()>.00016,part.name
    points,indices=np.unique(faces.reshape(-1,3).round(6),axis=0,return_inverse=True)
    triangles=indices.reshape(-1,3)
    assert len(points)>3 and np.isfinite(points).all(),part.name
    directed=Counter(zip(triangles.flat,np.roll(triangles,-1,axis=1).flat))
    assert all(n==1 and directed[b,a]==1 for (a,b),n in directed.items()),part.name
    # Shared positions across two solids can make a non-manifold contact
    # even if each edge independently has two faces.
    total=sum(len(np.unique(t.reshape(-1,3).round(6),axis=0))
              for batches in part.faces.values() for t in batches)
    assert total==len(points),part.name


def check_room(k):
    low=np.asarray(xy(399,542))
    high=np.asarray(xy(486,399))
    obstacles=[]
    movable=[]
    for row in k.placements:
        name=row['module']
        part=k.parts[name]
        offset=np.array(row['xyz'])
        lo,hi=part.bounds()
        center=offset+rot(row['rz'])@((lo+hi)*.5)
        extent=abs(rot(row['rz']))@((hi-lo)*.5)
        a,b=center-extent,center+extent
        assert a[2]>=-1e-5 and b[2]<=4.9401,name
        assert np.all(a[:2]>=low+.075) and np.all(b[:2]<=high-.075),name
        if a[2]>2:
            assert name=='rehab_capture'
            continue
        if row['group'].endswith('/movable'):
            movable.append(name)
        obstacles.append((name,a[:2],b[:2]))
    assert set(movable)=={'rehab_signal_cart','rehab_fitting_cart'}
    # Main arrangement, from the west opening around the end of the
    # ambulation circuit and platform to the double door at the north.
    route=[xy(399,460), (19.78,8.95686),(19.78,13.65),
           (25.95,13.65),xy(472,399)]
    for start,end in zip(route,route[1:]):
        samples=np.linspace(start,end,101)
        for name,a,b in obstacles:
            sep=np.maximum(np.maximum(a-samples,samples-b),0.)
            assert np.linalg.norm(sep,axis=1).min()>.36,('route',name)
    for i,(name,a,b) in enumerate(obstacles):
        for other,c,d in obstacles[i+1:]:
            assert np.any(np.minimum(b,d)<=np.maximum(a,c)),(name,other)


def main():
    last={}
    for level in range(3):
        k=Kit(level)
        rehab.build(k)
        maker.build(k)
        check_room(k)
        for name,part in k.parts.items():
            check_mesh(part)
            if name.startswith('maker_'):
                lo,hi=part.bounds()
                assert abs(lo[2])<1e-6 and np.all(np.maximum(-lo,hi)[:2]<=[1.1,.65]),name
            if level:
                faces,hulls=last[name]
                assert part.count<=faces,name
                assert np.array_equal(np.array(part.hulls),np.array(hulls)),name
            last[name]=(part.count,part.hulls)
        print(f'LOD {level} passed for {len(k.parts)} modules and {len(k.placements)} room placements')


if __name__=='__main__':
    main()
