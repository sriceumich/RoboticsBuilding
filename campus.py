"""Optional presentation base. Paths, planting, benches and lights are illustrative."""
import numpy as np
import shapely as sh
from math import sin,cos,pi
from random import Random
from fabric import outline,front,xy,span,segments,Z
from geometry import Kit,GLB,ROOT,COLORS,rot
from yards import footprints
COLORS.update(turf=('73834e',.85,0,1,'Plaster007'),earth=('534638',.93,0),asphalt=('55575a',.83,0,1,'Plaster007'),
              straw=('b1a459',.77,0),leaves=('687333',.83,0),base=('a4a7a5',.74,0))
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
    for j in range(4):
        m=k.part('Tuft_'+str(j))
        for i in range(56):
            a=rng.random()*2*pi
            v=np.array([cos(a),sin(a),0])
            q=np.array([-sin(a),cos(a),0])
            p=v*rng.uniform(.01,.127)
            top=p+v*rng.uniform(.12,.441)+[0,0,rng.uniform(.22,.621)]
            mid=(top+p)/2+[0,0,.106]
            w=q*rng.uniform(.011,.023)
            side=[[p+w,p-w,mid+w],[mid+w,p-w,mid-w],[mid+w,mid-w,top]]
            m.add(rng.choice(['leaves','leaves','straw']),side+[f[::-1] for f in side])
    for j in range(630):
        u=facade.interpolate(rng.uniform(18,98))
        pos=sh.Point(u.x+rng.uniform(-.66,.66),u.y-rng.uniform(.4,2.78))
        if grass.contains(pos) and not reserve.contains(pos):k.place('Tuft_'+str(j%4),(pos.x,pos.y,.019),j*74,group='plot')
    gl=GLB()
    meshes={name:gl.mesh(name,m.faces) for name,m in k.parts.items() if m.count}
    for i,p in enumerate(k.placements):
        key=p['module']
        gl.node(f'Plot_{i:03d}_{key}',meshes[key],p['xyz'],p['rz'],group='plot')
    gl.save(ROOT/'site.glb')
if __name__=='__main__':
    build()
