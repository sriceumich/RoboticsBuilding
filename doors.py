"""Hinge-local glazed entrance sets. All coordinates in kit space, metres."""
from math import dist
from geometry import BOX,rot
from partitions import xy,PAIR,PX

CLEAR=2.164
JAMB=.055
PIN=.046


def leaf(m,w):
    # A 6 mm centre joint and a 12 mm undercut. One hinge-local solid
    # per leaf is also the proxy used by the two native runtimes.
    l=w-.003
    def bar(mat,x,z,b,h,d=.054,y=0):
        m.box(mat,(x,y,z),(b,d,h),solid=False)
    m.hulls.append(BOX*(l,.084,2.146)+[l/2,0,1.085])
    bar('glass_clear',l/2,1.11,l-.119,1.964,.018)
    for x in (.034,l-.034):
        bar('aluminium',x,1.085,.068,2.146)
    bar('aluminium',l/2,.075,l-.136,.126)
    bar('aluminium',l/2,2.12,l-.136,.076)
    bar('seal',l-.002,1.085,.006,2.14,.059)
    if m.lod==2:return
    n=10 if m.lod else 24
    for side in (-1,1):
        y=side*.091
        for z in (.904,1.145):
            m.rod('steel',(l-.048,side*.023,z),(l-.048,y,z),.012,n)
        m.rod('satin',(l-.048,y,.857),(l-.048,y,1.192),.014,n)
        if not m.lod:
            bar('steel',l/2,.069,l-.041,.098,.003,.028*side)
            for x in (.071,l-.071):
                bar('seal',x,1.11,.008,1.945,.008,.013*side)
            for z in (.142,2.078):
                bar('seal',l/2,z,l-.137,.008,.008,.013*side)
            m.rod('steel',(l-.039,.025*side,1.265),(l-.039,.034*side,1.265),.019,n)
    for z in (.204,1.079,1.954):
        m.rod('steel',(0,0,z-.062),(0,0,z+.062),.013,n)
        if not m.lod:
            for d in (-.055,0,.055):
                m.rod('dark',(0,0,z+d-.003),(0,0,z+d+.003),.014,n)
            bar('steel',.026,z,.047,.127,.004,.029)
    bar('steel',.218,2.065,.227,.053,.063,.053)
    if not m.lod:
        m.beam('dark',(.16,.065,2.09),(.052,.084,2.15),.015,.009)
        for j in range(5):
            x=.139+(l-.278)*j/4
            m.rod('white',(x,-.0105,1.062),(x,.0105,1.062),.021,16)


def build(k):
    k.doors=[]
    targets={'walk_atrium':xy(318,560),'walk_storage':xy(305,433),'walk_passage':xy(305,399)}
    for p in list(k.placements):
        if p['module'].startswith('frb_west_walk_'):
            install(k,p,float(p['module'].split('_')[-2])*.001,'walk_garden')
        if p['group']=='L1/portals':
            for name,pt in targets.items():
                if dist(p['xyz'][:2],pt)<.001:install(k,p,PAIR*PX,name)
    assert len(k.doors)==4
    fixed(k)
    robot_storage(k)


def install(k,p,width,name=None,sign=-1,count=2):
    yaw=p['rz']
    clear=round(width-2*(JAMB+PIN),7)
    module='glazed_leaf_%05d'%round(100000*clear/count)
    if module not in k.parts:leaf(k.part(module),clear/count)
    group=p['group'][:2]+('/swing' if name else '/open_doors')
    jamb='hinge_channel'
    if jamb not in k.parts:
        a=k.part(jamb)
        a.box('aluminium',(-.028,0,1.082),(.036,.084,CLEAR),solid=False)
        a.box('seal',(-.009,0,1.082),(.006,.03,CLEAR),solid=False)
    leaves=[]
    for i in range(count):
        hinge=p['xyz']+rot(yaw)[:,0]*clear*(i-.5)
        closed=yaw+i*180
        opened=closed+(1-2*i)*sign*90
        k.place(jamb,hinge,closed,p['group'][:2]+'/hardware')
        index=len(k.placements)
        k.place(module,hinge,opened,group)
        leaves.append(dict(module=module,index=index,xyz=k.placements[-1]['xyz'],closed=closed,open=opened))
    if name:
        k.doors.append(dict(id=name,level=1,center=p['xyz'],yaw=yaw,width=clear,height=CLEAR,leaves=leaves))


def schedule(k,roof):
    indices={id(p):i for i,p in enumerate(roof)}
    doors=[dict(d,leaves=[dict(l,roof_index=indices[id(k.placements[l['index']])]) for l in d['leaves']])
           for d in k.doors]
    return dict(version=1,open_radius=2.25,hold_radius=2.65,travel_seconds=.85,
                hold_seconds=1.3,doors=doors)


def fixed(k):
    # Open positions on the office side of the hallway, and in teaching
    # rooms. Leave stair approaches and unconfirmed cross-passages clear.
    for p in list(k.placements):
        if not p['group'].endswith('/portals'):continue
        x,y,z=p['xyz']
        u,v=round(x/PX+234.4,1),round(542-y/PX,1)
        width=int(p['module'].split('_')[1])*.001
        if z and v in (274.5,272) and p['rz']==0:
            install(k,p,width,sign=1,count=1)
        elif z and v==399 and 410<u<730 and width>1.9:
            install(k,p,width)
        elif z and v==542 and 410<u<730 and width<1.2:
            install(k,p,width,sign=1,count=1)
        elif not z and p["rz"]<-130:
            install(k,p,width,sign=1,count=2)
        elif not z and -52<p['rz']<-50:
            install(k,p,width,count=1)
        elif not z and (u,v)==(399,460):
            install(k,p,width,sign=1,count=1)
        elif not z and (u,v) in ((258,387.5),(499,399),(472,399),(613,399),(504,376),(526,376),(750,319),(750,376)):
            install(k,p,width,sign=-1 if v in (399,319) or u==258 else 1)


def robot_storage(k):
    """Shelves of transit cases and parts bins in the 1100 control room."""
    m=k.part('robot_parts_rack')
    m.hulls.append(BOX*(1.81,.6,2.02)+[0,0,1.01])
    def part(c,pt,d):m.box(c,pt,d,solid=False)
    for side in (-1,1):
        for edge in (-1,1):
            part('steel',(.875*side,.27*edge,1.025),(.048,.046,2.05))
        if not m.lod:
            m.beam('graphite',(.869*side,.253,.092),(-.869*side,.253,1.949),.018,.021)
    for z in (.086,.562,1.042,1.514,1.977):
        part('steel',(0,0,z),(1.799,.578,.039))
    for i,z in enumerate((.11,.586,1.066,1.538)):
        n=(3,2,4,3)[i]
        for j in range(n):
            w=1.61/n-.018
            x=(j+.5-n/2)*1.61/n
            h=.307 if i<2 else .204
            body=('black','graphite','robot_cobalt','trim')[i]
            part(body,(x,0,z+h/2),(w,.47,h))
            if m.lod==2:continue
            part(body,(x,0,z+h+.009),(w+.009,.493,.027))
            part('white',(x,-.237,z+h*.32),(.137,.006,.048))
            if not m.lod:
                part('black',(x,-.241,z+h*.32),(.101,.003,.009))
                for s in (-1,1):
                    part('steel',(x+s*w*.36,-.244,z+h-.011),(.034,.019,.069))
                part('dark',(x,-.245,z+h*.78),(.116,.036,.031))
    for gx in (234,252,270,287):
        k.place(m.name,(*xy(gx,403),0),0,'L1/storage')
    for gx in (237,259,280):
        k.place('faculty_desk',(*xy(gx,426),0),180,'L1/storage')
