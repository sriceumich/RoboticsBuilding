"""Verify rail continuity, elevator entrances, floor voids and furniture in the three builds."""
from collections import Counter
import numpy as np
import shapely as sh
from fabric import assemble,slab
from partitions import Z,xy
from lifts import BANKS,cutouts
from geometry import ROOT,dump,rot
from rebuild import read_glb

def coord(p):
    return tuple(float(v) for v in np.round(p,5))

def rail_segments(mesh):
    # Rod cap centres are explicit vertices for every quadrant of every cylinder.
    for material in ('steel','aluminium'):
        for t in mesh.faces.get(material,[]):
            if len(t)<32 or len(t)%4: continue
            a,b=t[2,0],t[3,0]
            if abs(a[2]-b[2])>.00001 and np.linalg.norm(a[:2]-b[:2])<1e-6:
                continue
            if not np.allclose(t[2::4,0],a) or not np.allclose(t[3::4,0],b):continue
            yield a,b

def rail_check(kit):
    joins=Counter()
    stair=[]
    for row in kit.placements:
        if not row['group'].endswith(('/stairs','/rails')):continue
        ends=[]
        for a,b in rail_segments(kit.parts[row['module']]):
            pair=[coord(rot(row['rz'])@pt+row['xyz']) for pt in (a,b)]
            joins.update(pair)
            ends.append(pair)
        if row['group'].endswith('/stairs'):
            z=row['xyz'][2]
            rises=[pair for pair in ends if abs(pair[0][2]-pair[1][2])>1]
            assert len(rises)==4
            # Each of the four inclined rails must continue at both ends.
            for a,b in rises:
                assert joins[a] and joins[b]
            stair.append((row['module'],z,ends,rises))
    assert len(stair)==9
    for name,z,ends,rises in stair:
        for pair in rises:
            for p in pair:assert joins[p]>=2,(name,p)
        # Check the rear landing corners and inner return in addition to the flights.
        landing=(rises[0][0][2]+rises[-1][-1][2])/2
        for a,b in ends:
            for p in [a,b]:
                if abs(p[2]-landing)<.001:assert joins[p]>=2,(name,p)
                if name.startswith('forum') and p[2]>1.12:assert joins[p]>=2,(name,p)
    return dict(flights=2*len(stair),sloped_rail_ends=8*len(stair),turns=len(stair))

def lift_check(kit):
    placements={p['module']:p for p in kit.placements}
    for bank,hole in zip(BANKS,cutouts()):
        name,x0,x1,y0,y1,x,stop=bank
        prefix='lift_'+name
        cab=placements[prefix+'_car']
        assert np.allclose(cab['xyz'],(*xy(x,y1),Z[stop-1]))
        for level in range(1,5):
            # Cutout and collision use the same shaft perimeter with 1 mm snap.
            void=hole.buffer(-.002)
            if level==1:assert slab(level).covers(void)
            else:
                assert slab(level).disjoint(void)
                for hull in kit.parts['slab_'+str(level)].hulls:
                    assert sh.MultiPoint(hull.reshape(-1,3)[:,:2]).convex_hull.disjoint(void)
            landing=prefix+f'_landing_{level}'
            assert np.allclose(placements[landing]['xyz'],(*xy(x,y1),Z[level-1]))
            # Test a 64 cm wide corridor through the doorway and into the car.
            passage=sh.box(-.32,-.3,.32,1.45)
            blocked=False
            for key in [landing]+([prefix+'_car'] if stop==level else []):
                for hull in kit.parts[key].hulls:
                    pts=hull.reshape(-1,3)
                    if max(pts[:,2])<.06 or min(pts[:,2])>1.95:continue
                    blocked|=bool(passage.intersects(sh.MultiPoint(pts[:,:2]).convex_hull))
            assert blocked==(level!=stop),(bank,level)
    return dict(shafts=2,slab_voids=6,closed_landings=6,accessible_cars=2)

def main():
    results=[]
    for lod in range(3):
        kit=assemble(lod)
        gl,_=read_glb((ROOT/f'LOD{lod}.glb').read_bytes())
        materials=[m for m in gl['materials'] if 'normalTexture' in m]
        assert all('metallicRoughnessTexture' in m['pbrMetallicRoughness'] for m in materials)
        assert all('TANGENT' in p['attributes'] for m in gl['meshes'] for p in m['primitives'])
        furniture=[row for row in kit.placements if row['group'].endswith('/furniture')]
        assert len(furniture)==252
        results.append(dict(lod=lod,rails=rail_check(kit),elevators=lift_check(kit),
           pbr_materials=[m['name'] for m in materials],furniture_placements=len(furniture),
           furniture_triangles=sum(kit.parts[row['module']].count for row in furniture)))
    dump(ROOT/'checks/details.json',dict(passed=True,levels_of_detail=results))
    print('All three detail levels passed the rail, shaft, cab and furniture checks.')

if __name__=='__main__':main()
