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
    # Low planted rows. Group blades in one mesh for editor performance.
    m=k.part('Garden_grasses')
    for j in range(44):
        for i in range(10):
            p=np.asarray(grade((i+rng.uniform(.14,.86))/10,(j+rng.uniform(.07,.93))/44))
            for n in range(8):
                a=2*pi*rng.random()
                v=np.array([cos(a),sin(a),0])
                w=np.array([-v[1],v[0],0])*rng.uniform(.012,.028)
                root=p+rng.uniform(.01,.064)*v-[0,0,.058]
                tip=p+v*rng.uniform(.08,.195)+[0,0,rng.uniform(.095,.275)]
                mid=(tip+root)/2+[0,0,.056]
                faces=[[root-w,root+w,mid+w],[root-w,mid+w,mid-w],[mid-w,mid+w,tip]]
                m.add(rng.choice(('leaves','green','straw','green')),faces+[tri[::-1] for tri in faces])
    k.place(m.name,(0,0,0),group='plot')
    for variant,height in enumerate((2.9,3.7,2.2)):
        m=k.part('Garden_spruce_'+str(variant))
        m.rod('earth',(0,0,-.2),(0,0,height),.057,8)
        for j in range(128):
            angle=j*2.39996+rng.uniform(-.22,.22)
            direction=np.array([cos(angle),sin(angle),0])
            cross=np.array([-direction[1],direction[0],0])
            t=(j+.5)/128
            length=height*(.32-.27*t)*rng.uniform(.67,1.15)
            root=np.array([0,0,.24+t*(height-.24)])
            for q in range(7):
                f=(q+.36)/7
                mid=root+length*f*(direction+[0,0,-.41+.55*f])
                r=length*(1.22-f)*rng.uniform(.18,.36)
                tip=mid+direction*r+[0,0,.21*r]
                low=mid-[0,0,.31*r]
                for sign in (-1,1):
                    branch=tip+sign*r*cross
                    face=[[low,tip,branch],[low,branch,mid],[mid,branch,tip]]
                    m.add(rng.choice(('green','green','leaves','charcoal')),face+[tri[::-1] for tri in face])
    for i in range(10):
        pt=grade(.27+.16*sin(i*4),.055+.063*i)
        k.place('Garden_spruce_'+str(i%3),pt,i*137,group='plot')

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
    k.place(m.name,(0,0,0),group='plot')
    for i,h in enumerate((8.3,11.1,9.6)):
        m=k.part('Garden_canopy_'+str(i))
        m.rod('earth',(0,0,-.12),(0,0,h*.83),.179,9)
        for j in range(27):
            a=j*2.4+rng.uniform(-.24,.24)
            v=np.array([cos(a),sin(a),0])
            root=np.array([0,0,(.21+.022*j)*h])
            tip=root+v*rng.uniform(.19,.30)*h*(1-.024*j)+[0,0,.174*h]
            m.rod('earth',root,tip,.048,6)
            # Short ascending twigs carry irregular, overlapping sprays.
            # Draw both sides for engines that cull backs of leaves.
            for q in range(15):
                b=q*2.4+rng.random()
                radial=np.array([cos(b),sin(b),rng.uniform(-.51,.86)])
                twig=tip+radial*rng.uniform(.27,1.08)
                m.rod('earth',tip,twig,.013,4)
                colour=rng.choice(('green','leaves','leaves','turf','straw' if i==1 else 'green'))
                for leaf in range(24):
                    c=leaf*2.4+rng.uniform(-.4,.4)
                    direction=np.array([cos(c),sin(c),rng.uniform(-.81,.66)])
                    start=tip+(twig-tip)*rng.uniform(.31,1)+direction*rng.uniform(.08,.31)
                    width=np.array([-sin(c),cos(c),rng.uniform(-.46,.46)])*rng.uniform(.055,.142)
                    end=start+direction*rng.uniform(.22,.53)
                    mid=(start+end)/2+[0,0,rng.uniform(.01,.12)]
                    tris=[[start,mid-width,end],[start,end,mid+width]]
                    m.add(colour if leaf%4 else 'green',tris+[tri[::-1] for tri in tris])
    for j in range(13):
        p=garden(-20.2+j*2.22,rng.uniform(-42.7,-37.62))
        k.place('Garden_canopy_'+str(j%3),(*p,.078),j*73,group='plot')
    for j in range(3):
        p=garden(-5.8-2.06*j,-25.6+.65*j)
        k.place('Garden_canopy_'+str(j%3),(*p,.08),j*91,group='plot')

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
    garden_verge(k)
    gl=GLB()
    meshes={name:gl.mesh(name,m.faces) for name,m in k.parts.items() if m.count}
    for i,p in enumerate(k.placements):
        key=p['module']
        gl.node(f'Plot_{i:03d}_{key}',meshes[key],p['xyz'],p['rz'],group='plot')
    gl.save(ROOT/'site.glb')
if __name__=='__main__':
    build()
