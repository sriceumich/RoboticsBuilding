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
HEIGHTS={'maple':12.8,'birch':10.8,'spruce':4.1,'spruce_small':2.55,
         'lilac':1.85,'boxwood':.81,'hairgrass':.71,'ripe':.63,
         'hairgrass_low':.41,'ripe_low':.36}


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
    for i in range(11):
        plant(k,rng,'spruce_small' if i%3==1 else 'spruce',
              grade(.275+.115*sin(i*4),.046+.052*i))

    # A short return road and a stand of deciduous trees close the end of
    # the garden view. Keep the whole roadside on the optional site mesh.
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
    # Across the road the trees screen the horizon at eye level. Leave
    # the pedestrian approach and the gap for the cross street open.
    pad('yard_grass',-30,-21.1,-26,23,.08)
    pad('yard_grass',-30,-21.1,-44,-36,.08)
    k.place(m.name,(0,0,0),group='plot')
    # The north edge sits beyond the access path at the far end of the course.
    pad('yard_grass',-23,7,41,50,.082)
    for j in range(9):
        p=garden(-21+3.25*j,45+rng.uniform(-2.3,2.32))
        plant(k,rng,'maple' if j%3 else 'birch',(*p,.078))
        for kx in (-1.09,.01,1.1):
            plant(k,rng,'lilac',(*garden(-21+3.25*j+kx,42+rng.uniform(-.2,.77)),.079))
    for j in range(14):
        p=garden(-24+rng.uniform(-1.95,1.75),-24+3.39*j)
        plant(k,rng,'birch' if j%3==1 else 'maple',(*p,.076))
    for j in range(36):
        p=garden(-22+rng.uniform(-1.12,.18),-25+1.32*j)
        plant(k,rng,'lilac' if j%3 else 'boxwood',(*p,.076))
    for j in range(9):
        p=garden(-19.8+j*3.27,rng.uniform(-42.3,-38.34))
        plant(k,rng,'birch' if j%3 else 'maple',(*p,.081))
    for j in range(4):
        p=garden(-8.65-1.04*j,-24.3+.95*j)
        plant(k,rng,'lilac',(*p,.066))


def eastern_grove(k):
    """Illustrative tree line behind Mars Yard, clear of the rover course."""
    rng=Random(7142)
    m=k.part('East_verge')
    band=sh.Polygon([(69,30.46),(80,33.9),(91.7,37.5),(103.5,34.3),
                     (96,17),(99,14.6),(112,35),(100,46),(69,40)])
    m.plate('yard_grass',band,-.715,.028,False)
    k.place(m.name,(0,0,0),group='plot')
    for i in range(10):
        plant(k,rng,'maple' if i%3==1 else 'birch',
              (70.8+3.78*i,38.7+rng.uniform(-.65,1.17),.025))
    for i in range(4):
        plant(k,rng,'birch' if i%2 else 'maple',(99.7+2.28*i,19.5+4.37*i,.024))
    for j in range(120):
        p=(rng.uniform(69.4,107.4),rng.uniform(31.7,40.5),.027)
        if band.buffer(-.56).contains(sh.Point(*p[:2])):
            plant(k,rng,'lilac' if j%4 else 'boxwood',p)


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
    beds=grass.buffer(-.23).difference(reserve)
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
    eastern_grove(k)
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
