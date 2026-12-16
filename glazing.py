"""AC-01 through AC-04 shade types and interior glass graphics.

The schedule follows the curtain wall chords. Window dressing stays outside
the navigation solids. The drops are example positions, in metres.
"""
from math import atan2, degrees, dist, ceil
import json
import shapely as sh
import numpy as np
from geometry import ROOT, rot
from partitions import xy,Z
from mabel import cut


def blind(m,w,drop,drive):
    twin=drive=='dual'
    manual=drive!='powered'
    depth=.184 if twin else .108
    def box(mat,x,y,z,b,d,h):
        m.box(mat,(x,y,z),(b,d,h),solid=False)
    box('fin',0,depth/2,.009,w,depth,.107)
    if m.lod<2:
        box('seal',0,depth-.004,-.043,w-.018,.015,.014)
        for s in (-1,1):
            box('aluminium',s*(w/2-.015),depth/2,-.011,.019,depth+.002,.152)
    for j,d in enumerate([drop,.124] if twin else [drop]):
        y=.043+j*.079
        box('trim' if j==0 else 'graphite',0,y,-d/2,w-.052,.005,d)
        box('aluminium',0,y,-d,w-.047,.024,.032)
        if m.lod==0:
            m.rod('satin',(-w/2+.02,y,-.039),(w/2-.02,y,-.039),.033,14)
            box('white',0,y+.004,-d+.024,w-.064,.004,.016)
            box('seal',0,y,-d-.018,w-.071,.012,.005)
            for side in (-1,1):
                box('fin',side*(w/2-.03),y,-d/2,.007,.009,d-.016)
            if manual:
                x=(1-2*j)*(w/2-.016)
                for t in (-.016,.016):
                    m.rod('steel',(x,y+t,0),(x,y+t,-1.21),.0022,6)
                box('white',x,y,-1.206,.012,.041,.036)


def shades(k):
    # Separate fittings let the room be redressed without editing the skin.
    for j,p in enumerate(list(k.placements)):
        if not p['module'].startswith('frb_') or not p['group'].endswith('/facade'):continue
        prefix,width,height=p['module'].rsplit('_',2)
        kind=prefix[4:]
        x,y,z=p['xyz']
        level=int(p['group'][1])
        drive='powered'
        # Raise the south-facing shades over the atrium. Its perimeter
        # louvres are integral to the exterior and stay independent.
        if kind=='ribbon':
            top=2.78
            drive='dual' if x>64 and p['rz']>-30 else 'manual'
            choices=(.21,.53,1.06,.33)
        elif kind=='west_ribbon':
            top=2.6
            choices=(.36,.67,1.13,.49)
        elif kind in ('west_sill','west_walk','west_double','west_single','high_sill'):
            top=4.75
            choices=(.21,.53,.93,.71)
        elif kind in ('clear','tip','store','podium','fins','portal'):
            top=int(height)*.001-(.17 if level==1 else .43 if kind in ('clear','portal') else .68)
            choices=(.16,.16,.16,.16) if kind in ('fins','portal','store') else (.24,.68,1.38,.51)
        else:continue
        drop=choices[(j//3+2*level)%4]
        width=round(int(width)/20)*.02-.026
        key='shade_%s_%04d_%04d'%(drive,round(width*1000),round(drop*1000))
        if key not in k.parts:blind(k.part(key),width,drop,drive)
        pos=np.add(p['xyz'],rot(p['rz'])@[0,.19,top])
        k.place(key,pos,p['rz'],f'L{level}/blinds')


LETTERS=json.loads((ROOT/'glass_lettering.json').read_text())


def word(m,text,x,y,z,size,mat='black'):
    shape=sh.Polygon()
    for contour in LETTERS[text]:
        ring=sh.Polygon(np.asarray(contour)*size+[x,z]).simplify(.00045)
        shape=shape.symmetric_difference(ring)
    cut(m,mat,sh.set_precision(shape,.00035),y,.002)


def rosie(detailed):
    # Side elevation traced as an original cut vinyl outline. Units mm.
    parts=[]
    def line(r,*pts):parts.append(sh.LineString(pts).buffer(r,quad_segs=4))
    def poly(*pts):parts.append(sh.Polygon(pts))
    def disc(x,z,r):return sh.Point(x,z).buffer(r,quad_segs=6)
    for x,z,r in [(296,80,54),(384,67,65),(581,74,59),(779,75,52),(905,87,51),(682,71,65)]:
        tire=disc(x,z,r)
        if detailed:
            for theta in np.arange(0,6.27,np.pi/10):
                tire=tire.difference(disc(x+(r+2)*np.cos(theta),z+(r+2)*np.sin(theta),5))
            tire=tire.difference(disc(x,z,23)).union(disc(x,z,12))
        parts.append(tire)
        line(8,(x,z),(x+12,z+32),(540,162) if x<650 else (695,208))
    poly((465,139),(510,232),(568,243),(576,295),(879,300),(875,218),(789,216),
         (747,185),(681,210),(620,210),(550,140))
    line(12,(537,154),(659,222),(777,126))
    line(7,(796,221),(724,186),(740,225))
    line(10,(645,287),(670,500),(677,599))
    poly((629,492),(696,497),(708,532),(653,530))
    poly((642,562),(631,613),(657,636),(699,626),(715,572),(693,559))
    line(4,(694,614),(731,612),(725,516),(688,513))
    # Shoulder, hydraulic link, elbow, wrist and sampling scoop.
    line(18,(523,198),(236,341),(200,396))
    line(6,(513,264),(290,320))
    line(4,(560,236),(509,294),(483,302))
    line(21,(196,396),(255,156),(142,140))
    parts.extend([disc(200,396,25),disc(255,156,28)])
    line(4,(252,155),(200,128),(217,93),(238,101),(248,141))
    line(4,(242,167),(192,206),(174,321),(160,393),(175,423),(196,418))
    poly((149,168),(172,154),(163,111),(142,104),(152,40),(103,34),(81,93),(99,129),(141,129))
    profile=sh.union_all(parts)
    if detailed:
        window=sh.box(713,228,878,290).difference(sh.box(728,244,775,278))
        profile=profile.difference(window).difference(disc(750,260,11))
        profile=profile.difference(disc(256,157,10)).difference(disc(200,396,9))
    return profile


def robot_print(m,which):
    # Film between the mullions. Black relief remains legible at oblique
    # angles in the engine without alpha-cutoff or a font at runtime.
    m.box('trim',(0,-.016,1.257),(1.322,.004,.774),solid=False)
    if m.lod==2:return
    if which=='Rosie':
        outline=sh.set_precision(rosie(not m.lod),.7).simplify(.7)
        cut(m,'black',sh.transform(outline,lambda v:(v-[480,320])*.001075+[.059,1.253]),-.021,.003)
        word(m,'Rosie',-.416,-.021,1.398,.038)
        if not m.lod:
            for j,line in enumerate(['The Michigan Mars Rover Team’s','2022 planetary exploration',
                                     'vehicle, which won first place in','global competition.']):
                word(m,line,-.456,-.021,1.349-.027*j,.017)
    else:
        # Companion prints use profiles of two of the actual kit meshes.
        from shapely import polygons, union_all
        model,angle,key=which
        tri=np.concatenate([t for ts in model.faces.values() for t in ts])@rot(angle).T
        pts=tri[:,:,(0,2)]
        flat=pts.reshape(-1,2)
        extent=np.ptp(flat,axis=0)
        pts=(pts-(flat.min(axis=0)+extent/2))*min(.72/extent[0],.58/extent[1])+[.211,1.25]
        polys=polygons(pts)
        outline=union_all(polys[sh.area(polys)>1e-9],grid_size=.001)
        outline=outline.buffer(.0018,quad_segs=2).simplify(.0018)
        cut(m,'black',outline,-.021,.003)
        word(m,key,-.372,-.021,1.374,.048)
        word(m,'QUADRUPED' if key=='Spot' else 'PLANAR BIPED',-.372,-.021,1.298,.022)


def graphics(k):
    a,b=np.array(xy(236,641)),np.array(xy(318,578))
    angle=degrees(atan2(*(b-a)[::-1]))
    panels=ceil(dist(a,b)/1.6)
    for j,name in [(2,'MABEL'),(4,'Rosie'),(6,'Spot')]:
        m=k.part('vinyl_'+name.lower())
        robot_print(m,'Rosie' if name=='Rosie' else (k.parts['walk_yellow'],68,'Spot') if name=='Spot' else (k.parts['mabel_biped'],17,'MABEL'))
        k.place(m.name,(*(a+(b-a)*(j+.5)/panels),0),angle,'L1/graphics')
    # Room ID applied to adjacent glazing. Local -Y faces the reader.
    for num,title,x,y,angle in [('1020','ROBOT WALK LAB',318,546.35,90),
                                ('1100','ROBOT STORAGE',289.6,433,0),
                                ('1140','REHAB ROBOTICS',455.1,399,180),
                                ('1050','CLASSROOM',515,399,180),
                                ('1060','CLASSROOM',596.8,399,180)]:
        m=k.part('film_'+num)
        m.box('blue',(0,-.016,1.51),(.662,.005,.25),solid=False)
        m.box('maize',(-.305,-.02,1.51),(.012,.002,.2),solid=False)
        if m.lod!=2:
            word(m,num,0,-.021,1.553,.092,'white')
            word(m,title,0,-.021,1.444,.032,'white')
        k.place(m.name,(*xy(x,y),0),angle,'L1/graphics')


def build(k):
    shades(k)
    graphics(k)
