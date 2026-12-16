"""Verify rails, elevators, Bay 1 and furniture at all three detail levels."""
from collections import Counter
import numpy as np
import shapely as sh
from fabric import assemble,slab
from partitions import Z,xy
from lifts import BANKS,TRAVEL,cutouts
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

def commons_rails(m):
    # Straight runs have a small joint over each post at the intermediate
    # landing. Check the strip on both sides at each detail level.
    rails=0
    for material in ('steel','aluminium'):
        runs=[]
        for t in m.faces[material]:
            if len(t)<24 or len(t)%4:continue
            a,b=t[2,0],t[3,0]
            if abs(a[0]-b[0])>1 and np.allclose(t[2::4,0],a) and np.allclose(t[3::4,0],b):
                runs.append((a,b))
        for side in (-1,1):
            rods=sorted([p for p in runs if p[0][1]*side>0],key=lambda p:p[0][0])
            if material=='aluminium' and m.lod:
                assert not rods
                continue
            assert len(rods)==3,(material,m.lod)
            for (a,b),(c,d) in zip(rods,rods[1:]):
                assert np.allclose(c-b,[.004,0.,0.])
            assert abs(rods[1][0][2]-rods[1][1][2])<1e-6
            assert rods[0][0][2]-rods[0][1][2]>2 and rods[2][0][2]-rods[2][1][2]>2
            rails+=len(rods)
    return rails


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
        if row['module']=='commons_stair':
            segments=commons_rails(kit.parts[row['module']])
        elif row['group'].endswith('/stairs'):
            z=row['xyz'][2]
            rises=[pair for pair in ends if abs(pair[0][2]-pair[1][2])>1]
            assert len(rises)==4
            # Each of the four inclined rails must continue at both ends.
            for a,b in rises:
                assert joins[a] and joins[b]
            stair.append((row['module'],z,ends,rises))
    assert len(stair)==12
    for name,z,ends,rises in stair:
        for pair in rises:
            for p in pair:assert joins[p]>=2,(name,p)
        # Check the rear landing corners and inner return in addition to the flights.
        landing=(rises[0][0][2]+rises[-1][-1][2])/2
        for a,b in ends:
            for p in [a,b]:
                if abs(p[2]-landing)<.001:assert joins[p]>=2,(name,p)
                if name.startswith('forum') and p[2]>1.12:assert joins[p]>=2,(name,p)
    return dict(commons_rail_segments=segments,flights=2*len(stair),sloped_rail_ends=8*len(stair),turns=len(stair))

def lift_check(kit):
    """Check each opening with the actual sliding panels in both end positions."""
    placements={p['module']:p for p in kit.placements}
    panels=[p for p in kit.placements if p['module'].startswith(('lift_door_','lift_cab_door_'))]
    assert len(panels)==20
    passage=sh.box(-.32,-.3,.32,1.45)

    def blocked(key,offset=0):
        for hull in kit.parts[key].hulls:
            pts=hull.reshape(-1,3)
            if pts[:,2].max()<.06 or pts[:,2].min()>1.95:continue
            if passage.intersects(sh.MultiPoint(pts[:,:2]+[offset,0]).convex_hull):
                return True
        return False

    for bank,hole in zip(BANKS,cutouts()):
        name,x0,x1,y0,y1,x,stop=bank
        prefix='lift_'+name
        centre=xy(x,y1)
        car=prefix+'_car'
        assert np.allclose(placements[car]['xyz'],(*centre,Z[stop-1]))
        assert not blocked(car)
        # The swept car body and its closed doors must fit between the slab edges.
        for key in (car,'lift_cab_door_left','lift_cab_door_right'):
            low,high=kit.parts[key].bounds()
            assert hole.contains(sh.box(*(low[:2]+centre),*(high[:2]+centre)))
        for level in range(1,5):
            void=hole.buffer(-.002)
            if level==1:assert slab(level).covers(void)
            else:
                assert slab(level).disjoint(void)
                for hull in kit.parts['slab_'+str(level)].hulls:
                    assert sh.MultiPoint(hull.reshape(-1,3)[:,:2]).convex_hull.disjoint(void)
            landing=prefix+f'_landing_{level}'
            position=np.array([*centre,Z[level-1]])
            assert np.allclose(placements[landing]['xyz'],position)
            assert not blocked(landing)
            doors=[p for p in panels if np.linalg.norm(position-p['xyz'])<=TRAVEL+.001]
            expected=['lift_door_']
            if level==stop:expected.append('lift_cab_door_')
            assert len(doors)==len(expected)*2
            for kind in expected:
                for side,sign in [('left',-1),('right',1)]:
                    key=kind+side
                    row,=(p for p in doors if p['module']==key)
                    offset=sign*TRAVEL if level==stop else 0
                    assert np.allclose(row['xyz'],position+[offset,0,0]) and row['rz']==0
                    assert blocked(key) and not blocked(key,sign*TRAVEL)
                    assert blocked(key,offset)==(level!=stop)
    return dict(shafts=2,slab_voids=6,closed_landings=6,accessible_cars=2,
                sliding_panels=len(panels),travel_m=TRAVEL,car_sweeps=2)

def bay_1_check(kit):
    """Bay 1 is the single garage between the west end wall and Garage 1250."""
    tank, = (p for p in kit.placements if p['module']=='research_tank')
    assert tank['group']=='L1/furniture'
    part=kit.parts['research_tank']
    # AC-01 wall lines from ground_labs, with a margin for wall thickness.
    room=sh.box(*xy(399,315),*xy(456,232)).buffer(-.15)
    for shapes in (part.hulls, [face for faces in part.faces.values() for face in faces]):
        pts=np.concatenate([f.reshape(-1,3) for f in shapes]) @ rot(tank['rz']).T + tank['xyz']
        assert room.covers(sh.MultiPoint(pts[:,:2]).convex_hull), 'Tank outside Bay 1'
        assert abs(pts[:,2].min()-Z[0])<.001 and pts[:,2].max()<Z[1]
    return dict(room='Garage 1230',module=tank['module'],group=tank['group'],
                xyz_m=tank['xyz'],hulls=len(part.hulls))

def main():
    results=[]
    for lod in range(3):
        kit=assemble(lod)
        gl,_=read_glb((ROOT/f'LOD{lod}.glb').read_bytes())
        materials=[m for m in gl['materials'] if 'normalTexture' in m]
        assert all('metallicRoughnessTexture' in m['pbrMetallicRoughness'] for m in materials)
        assert all('TANGENT' in p['attributes'] for m in gl['meshes'] for p in m['primitives'])
        furniture=[row for row in kit.placements if row['group'].endswith('/furniture') or '/rooms/' in row['group']]
        assert len(furniture)>252 and all(kit.parts[p["module"]].count for p in furniture)
        results.append(dict(lod=lod,rails=rail_check(kit),elevators=lift_check(kit),bay_1=bay_1_check(kit),
           pbr_materials=[m['name'] for m in materials],furniture_placements=len(furniture),
           furniture_triangles=sum(kit.parts[row['module']].count for row in furniture)))
    dump(ROOT/'checks/details.json',dict(passed=True,levels_of_detail=results))
    print('All three detail levels passed the rail, shaft, cab, Bay 1 and furniture checks.')

if __name__=='__main__':main()
