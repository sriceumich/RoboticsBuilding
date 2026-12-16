"""Optional presentation base. Paths, planting, benches and lights are illustrative."""
import numpy as np
import shapely as sh
from math import sin,cos,pi
from random import Random
from fabric import outline,front,xy,span,segments,Z
from geometry import Kit,GLB,ROOT,COLORS,rot
from yards import footprints, berm
from rebuild import import_piece
COLORS.update(asphalt=('55575a',.83,0,1,'Plaster007'),base=('a4a7a5',.74,0))

# Each size shares its mesh across placements. The source models remain in
# metres in planting/. Bake uniform sizes into the mesh for rigid-only loaders.
HEIGHTS={'maple':6.4,'birch':5.4,'spruce':2.45,'spruce_small':1.85,
         'lilac':1.06,'boxwood':.43,'hairgrass':.63,'ripe':.58,
         'hairgrass_low':.35,'ripe_low':.32}


def load_plant(gl, key, images):
    species=key.split('_')[0]
    source=ROOT/'planting'/(species+'.glb')
    generator=gl.doc['asset']
    import_piece(species,source.read_bytes(),gl.doc,gl.bin,images)
    gl.doc['asset']=generator
    mesh=gl.doc['meshes'][-1]
    mesh['name']=key
    acc=gl.doc['accessors']
    positions={p['attributes']['POSITION'] for p in mesh['primitives']}
    scale=HEIGHTS[key]/max(acc[i]['max'][1] for i in positions)
    for i in positions:
        a=acc[i]
        view=gl.doc['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and a['type']=='VEC3' and 'byteStride' not in view
        pts=np.frombuffer(gl.bin,'<f4',count=3*a['count'],
                          offset=view['byteOffset']+a.get('byteOffset',0)).reshape(-1,3)
        pts*=scale
        a.update(min=pts.min(0).tolist(),max=pts.max(0).tolist())
    return len(gl.doc['meshes'])-1


def plant(k,rng,key,point):
    k.part(key)
    k.place(key,point,rng.uniform(-180,180),group='planting')


def drift(k,rng,point,low=False):
    # Different growth stages share a root zone on slopes. Sink roots slightly
    # into the triangulated landform to accommodate local changes in grade.
    x,y,z=point
    plant(k,rng,('ripe' if rng.random()<.26 else 'hairgrass')+('_low' if low else ''),
          (x,y,z-(.015 if low else .032)))


def garden_verge(k):
    """Illustrative roadside, ground cover and spruce planting outside the course."""
    from yards import garden, rock, hill
    rng=Random(278)
    m=k.part('Garden_road')
    def strip(mat,a,b,lo,hi):
        pts=[garden(u,v) for u,v in [(a,-26),(b,-26),(b,18),(a,18)]]
        m.plate(mat,sh.Polygon(pts),lo,hi,False)
    strip('asphalt',-21.1,-14.15,-.72,.031)
    strip('concrete',-14.15,-13.94,-.72,.159)
    strip('yard_concrete',-13.94,-12.62,-.72,.132)
    strip('yard_grass',-12.62,-6.1,-.72,.084)
    for v in np.arange(-25.6,18,1.93):
        m.beam('base',(*garden(-14.13,v),.157),(*garden(-13.97,v),.157),.009,.007)
        m.beam('base',(*garden(-13.94,v),.13),(*garden(-12.62,v),.13),.009,.007)
    for v in np.arange(-24,18,6.0):
        m.beam('trim',(*garden(-17.61,v),.032),(*garden(-17.61,v+1.95),.032),.085,.005)
    def grade(a,b):
        t=b*28.8-13.8
        x,y=garden(-12.62+6.86*a,t)
        z=.104+(.71*a+.13*sin(4*pi*b)*a+.12*sin(pi*a*3)*sin(9*b))*min(1,12*b,12*(1-b))
        return x,y,z
    hill(m,'yard_grass',grade,(20,65),-.25,None)
    for i in range(54):
        p=grade(rng.uniform(.09,.94),rng.uniform(.04,.95))
        rock(m,'yard_gravel' if i%3==0 else 'stone',p,rng.uniform(.095,.52),825+i)
    k.place(m.name,(0,0,0),group='plot')
    # The roadside has smaller grasses in staggered drifts. The taller
    # tussocks sit on the crest behind the concrete retaining wall.
    for j in range(50):
        for i in range(11):
            u=(i+rng.uniform(.1,.9))/11
            v=(j+rng.uniform(.07,.93))/50
            drift(k,rng,grade(u,v),low=(u<.58 or v>.74))
        for i in range(5):
            drift(k,rng,berm((i+rng.uniform(.19,.9))/5,(j+rng.random())/50))
    # In the Robot Garden photo the little conifers stop opposite the
    # stairs. The northern berm and the approach to the ramp are open.
    # Offsets follow the sloping planting strip, away from its curb.
    for u,v,size in [(-9.7,-17.2,'spruce_small'),(-8.1,-15.6,'spruce')]:
        plant(k,rng,size,(*garden(u,v),.084))
    for across,along,size in [(.32,.112,'spruce'),(.47,.17,'spruce_small'),
                              (.29,.253,'spruce'),(.43,.369,'spruce'),
                              (.34,.441,'spruce_small')]:
        plant(k,rng,size,grade(across,along))

    # The M-Air field across the service drive is open turf.
    m=k.part('Garden_crossing')
    def pad(mat,a,b,v0,v1,z):
        polygon=sh.Polygon([garden(u,v) for u,v in [(a,v0),(b,v0),(b,v1),(a,v1)]])
        m.plate(mat,polygon,-.72,z,False)
    pad('asphalt',-21.1,-14.15,-35,-26,.031)
    pad('asphalt',-14.15,4.1,-35,-29,.031)
    pad('yard_concrete',-14.15,-12.62,-29,-26,.132)
    pad('yard_grass',-12.62,1.65,-29,-26,.084)
    pad('yard_grass',-6.1,-2.32,-26,-14,.067)
    pad('yard_grass',-21.1,8.2,-44,-35,.084)
    pad('yard_concrete',-21.1,4.1,-35.99,-35,.14)
    for i in range(6):
        m.beam('trim',(*garden(-20.4+1.04*i,-27.9),.033),(*garden(-20.4+1.04*i,-26.51),.033),.41,.003)
    for t in (-23.5,-4.5,13):
        p=garden(-13.76,t)
        m.rod('seal',(*p,.14),(*p,6.18),.072,12)
        m.rod('dark',(*p,6.13),(*garden(-15.4,t),6.13),.047,10)
        m.box('dark',(*garden(-15.3,t),6.14),(.61,.245,.12),-15,False)
        m.box('light',(*garden(-15.3,t),6.08),(.52,.195,.024),-15,False)
    pad('yard_grass',-30,-21.1,-26,23,.08)
    pad('yard_grass',-30,-21.1,-44,-36,.08)
    k.place(m.name,(0,0,0),group='plot')


def north_woodlot(k):
    """The visible woodland starts on the far side of the access drive."""
    # Local XY in metres. The breaks in the woodland follow the parking
    # entrance and the opening near the east edge of the building. The
    # photos bound the stands. Individual stems are estimates.
    rng=Random(7142)
    m=k.part('North_verge')
    edge=[(-21,62),(-2,58.4),(20,54.8),(40,51.9),(61,50.8),
          (73,48.4),(82,46.1),(100,43.3),(113,41.7),(117,42.4)]
    drive=sh.LineString(edge)
    bank=sh.Polygon(edge+[(117,53.4),(-21,74)])
    road=sh.Polygon(edge+[(x,y-6.2) for x,y in reversed(edge)])
    m.plate('asphalt',road,-.715,.035,False)
    m.plate('yard_grass',bank,-.715,.072,False)
    # Keep the Mars Yard approach and verge clear up to the drive.
    # Trim the verge back from both the course and the wall.
    verge=sh.Polygon([(69,28.8),(95,33.1),(101.2,30.4),(92.9,15.5),
                      (96.1,14.5),(109.5,36.2),(111.5,36.0),(111.5,39),(69,45)])
    verge=verge.difference(road).difference(footprints()[1].buffer(.15))
    m.plate('yard_grass',verge,-.715,.028,False)
    k.place(m.name,(0,0,0),group='plot')
    stands=[
        ('maple',[(-16,66.8),(-8.6,65.2),(.8,62.7),(6.3,64.2),(16.1,60.2),
                  (28.4,58.6),(42.7,57.7),(49.1,55.9),(69.5,53.8),
                  (86.8,51.4),(96.2,49.3),(100.9,51.5),(110.9,46.4)]),
        ('birch',[(-12.5,69.5),(-4.6,63.8),(11.2,60.0),(24.3,62.1),
                  (33.8,56.9),(47.3,61.3),(64.4,56.4),(73.5,54.8),
                  (92.0,51.7),(105.3,47.6),(113.9,49.6)]),
        ('lilac',[(-12.6,63.8),(-4.0,61.1),(1.6,60.3),(3.1,60.7),
                  (15.6,58.7),(29.5,56.0),(31.7,56.5),(42.6,55.2),
                  (48.7,53.8),(65.7,52.6),(67.5,52.9),(88.5,47.8),
                  (90.3,48.9),(96.8,46.6),(99.7,45.6),(101.6,45.7),
                  (107.3,45.4),(109.6,44.7)])]
    for name,points in stands:
        for x,y in points:
            point=sh.Point(x,y)
            assert bank.contains(point) and drive.distance(point) > HEIGHTS[name]*.65
            plant(k,rng,name,(x,y,.072))
            if name == 'lilac':
                # Low understorey within the same woodland patches.
                for dx,dy in [(-.58,.52),(.43,.61)]:
                    plant(k,rng,name,(x+dx,y+dy,.072))


def build():
    k=Kit()
    m=k.part('Hayward_plaza')
    plot=outline(1).union(outline(2)).buffer(11,quad_segs=9).buffer(-1.45,quad_segs=8)
    courses=sh.union_all(footprints())
    plot=sh.set_precision(plot.union(courses.buffer(2.05,quad_segs=4)).buffer(2.6,quad_segs=3).buffer(-2.6,quad_segs=3),.002)
    m.plate('base',plot,-.72,-.29,False)
    m.plate('yard_concrete',plot,-.288,-.032,False)
    facade=sh.LineString([xy(*p) for p in front(70,990,8)])
    door=np.array(xy(196.5,722))
    angle=-50.477
    def local(x,y):
        return tuple(door+(rot(angle)@[x,y,0])[:2])
    walkway=sh.LineString([local(0,0),local(0,-18)]).buffer(2.61)
    apron=sh.Polygon([local(s,t) for s,t in [(-4.58,-4.52),(4.58,-4.52),(4.58,-12.33),(-4.58,-12.33)]])
    walkway=walkway.union(apron)
    walk2=sh.LineString([xy(762,556),xy(858,690)]).buffer(2.44)
    path=facade.offset_curve(-4.23)
    verge=sh.Polygon([xy(*p) for p in front(70,990,8)]+[xy(1160,600),xy(170,1100)])
    verge=verge.intersection(plot.buffer(-.2))
    grass=plot.buffer(-.21).difference(outline(1).buffer(2.2)).difference(walkway).difference(walk2)
    grass=grass.difference(path.buffer(1.26)).difference(sh.box(9,31,70,67))
    grass=grass.difference(sh.LineString([(-30,8),(-2,2)]).buffer(1.35))
    grass=grass.difference(facade.buffer(.45))
    grass=grass.difference(courses.buffer(.081)).buffer(-.64).buffer(.64)
    reserve=courses.buffer(.55).union(walkway.buffer(.09)).union(walk2.buffer(.1))
    m.plate('paver',apron,-.077,-.018,False)
    for j in range(5):
        t=-4.55-j*1.91
        m.beam('graphite',(*local(-4.56,t),-.018),(*local(4.56,t),-.018),.012,.004)
    for t in [-2.6,2.6]:
        m.beam('graphite',(*local(t,-4.55),-.018),(*local(t,-12.28),-.018),.012,.004)
    m.plate('yard_grass',grass,-.025,.02,False)
    # Slab joints in the front walk and two aprons.
    for j in range(1,int(path.length/1.87)):
        a=path.interpolate(j*1.87)
        b=path.interpolate(j*1.87-.03)
        vx,vy=(b.y-a.y)/.03,(a.x-b.x)/.03
        m.beam('base',(a.x-1.25*vx,a.y-1.25*vy,-.031),(a.x+1.25*vx,a.y+1.25*vy,-.031),.014,.002)
    for poly in sh.get_parts(grass):
        coords=list(poly.simplify(.16).exterior.coords)
        for a,b in segments(coords):m.beam('trim',(*a,-.014),(*b,-.014),.078,.058)
    k.place(m.name,(0,0,0),group='plot')
    m=k.part('Cycle_hoop')
    for q in [-1,1]:
        m.rod('seal',(q*.362,0,-.02),(q*.362,0,.564),.029,14)
        m.rod('graphite',(q*.362,0,-.02),(q*.362,0,.022),.092,14)
        for sign in [-1,1]:
            m.rod('steel',(q*.362,.064*sign,.018),(q*.362,.064*sign,.033),.009,6)
    for i in range(18):
        def arc(t):return (.362*cos(t),0,.56+.362*sin(t))
        m.rod('seal',arc(pi*(i-.035)/18),arc(pi*(i+1.035)/18),.03,12)
    for q in [-1,1]:
        for j in range(7):
            k.place(m.name,(*local(q*3.43,-5.38-j*1.04),-.018),angle,group='plot')
    m=k.part('Campus_lamp')
    m.rod('graphite',(0,0,0),(0,0,.331),.142,16)
    m.rod('dark',(0,0,.3),(0,0,3.82),.062,14)
    m.rod('dark',(0,0,3.79),(0,0,3.93),.177,20)
    m.rod('light',(0,0,3.92),(0,0,4.25),.196,20)
    m.rod('seal',(0,0,4.25),(0,0,4.31),.239,20)
    for j in range(5):
        a=j*pi*.4
        m.rod('dark',(.196*cos(a),.196*sin(a),3.897),(.196*cos(a),.196*sin(a),4.25),.014,6)
    for j in range(7):
        p=path.interpolate(2.51+j*16.9)
        b=path.interpolate(2.48+j*16.9)
        if reserve.contains(sh.Point(p.x-(b.y-p.y)*52,p.y+(b.x-p.x)*52)):continue
        k.place(m.name,(p.x-(b.y-p.y)*52,p.y+(b.x-p.x)*52,-.023),group='plot')
    m=k.part('Campus_seat')
    for j in range(6):
        m.box('oak',(0,-.25+.1*j,.48),(2.2,.088,.063),solid=False)
    for side in [-1,1]:
        m.box('graphite',(side*.81,0,.221),(.141,.512,.46),solid=False)
    for j in range(6):
        a=path.interpolate(6+j*17)
        b=path.interpolate(6+j*17+.024)
        if reserve.distance(a)<2.12:continue
        k.place(m.name,(a.x-(b.y-a.y)*39,a.y+(b.x-a.x)*39,-.022),np.degrees(np.arctan2(b.y-a.y,b.x-a.x)),group='plot')
    rng=Random(42)
    # Plant only on lawn, with open routes to both entrance aprons.
    beds=grass.buffer(-.34).difference(reserve.buffer(.32))
    for j in range(135):
        pos=facade.interpolate(10+.73*j)
        for lane in range(3):
            x=pos.x+rng.uniform(-.22,.22)
            y=pos.y-.83-.57*lane+rng.uniform(-.19,.19)
            if not beds.contains(sh.Point(x,y)):continue
            if j%11 in (3,4,5,6) and lane==1:
                plant(k,rng,'boxwood',(x,y,.018))
            else:
                drift(k,rng,(x,y,.019),low=lane>0)
    garden_verge(k)
    north_woodlot(k)
    gl=GLB()
    meshes={name:gl.mesh(name,m.faces) for name,m in k.parts.items() if m.count}
    images={}
    for key in HEIGHTS:
        meshes[key]=load_plant(gl,key,images)
    for i,p in enumerate(k.placements):
        key=p['module']
        gl.node(f'Plot_{i:04d}_{key}',meshes[key],p['xyz'],p['rz'],group=p['group'])
    print(len(k.placements),'campus placements,',sum(p['group']=='planting' for p in k.placements),'plants')
    gl.save(ROOT/'site.glb')
if __name__=='__main__':
    build()
