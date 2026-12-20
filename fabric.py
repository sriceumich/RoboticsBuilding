"""Ford Robotics Building envelope, floor plates and atrium.

Anchors are in the AC-01 composite sheet's 1250-pixel drawing frame. The
30 ft structural bays average 83.71 units. Floor heights are estimates.
"""
from math import hypot,atan2,degrees,ceil,cos,sin,radians
import numpy as np
import shapely as sh
from geometry import Kit,rot,BOX,ROOT,Part
import json
from partitions import xy,PX,Z
import commons,lifts,entries,flight_stair,flight_room,garden_wall

# Survey of the south curtain-wall baseline and west recess taken off AC-02.
SOUTH=[(70,774),(153,776),(235,772),(318,762),(402,746),(486,724),
       (569,696),(653,660),(740,613),(823,554),(908,481),(990,400)]
WEST=[(230,220),(272,227),(319,230),(377,225),(402,219),(454,202),
      (498,180),(542,157),(582,124),(621,88)]
def trace(controls,cuts):
    xs,ys=np.array(controls).T
    slopes=np.gradient(ys,xs)
    def fn(x):
        i=min(len(xs)-2,max(0,np.searchsorted(xs,x)-1))
        d=xs[i+1]-xs[i]
        s=(x-xs[i])/d
        return (x,ys[i]*(1-3*s*s+2*s**3)+ys[i+1]*(3*s*s-2*s**3)
                +d*s*(1-s)*((1-s)*slopes[i]-s*slopes[i+1]))
    return [fn(x) for x in cuts]

def divide(points,length):
    """Equal chord count on each feature span, keeping the survey break points."""
    ls=sh.LineString(points)
    n=max(1,round(ls.length/length))
    return [tuple(ls.interpolate(i/n,normalized=True).coords[0]) for i in range(n+1)]

def segments(chain):return zip(chain,chain[1:])
def span(p,q):
    a,b=xy(*p),xy(*q)
    dx,dy=b[0]-a[0],b[1]-a[1]
    return (a[0]+dx/2,a[1]+dy/2),hypot(dx,dy),degrees(atan2(dy,dx))
def chain(points):
    return [p for line in points for p in line[:-1]]+[points[-1][-1]]

def front(a,b,pitch=15.6):
    return divide(trace(SOUTH,np.linspace(a,b,100)),pitch)
def west(a,b):
    return divide([(x,y) for y,x in trace(WEST,np.linspace(a,b,100))],16.2)

def envelope(i):
    # Draw counter-clockwise in authoring space. Exterior is local -Y.
    lower=i==1
    sections=[]
    def run(kind,pts,pitch=None):
        sections.append((kind,divide(pts,pitch) if pitch else pts))
    if lower:
        run('base',[(191,144),(204,175),(220,230)])
        # AC-01 has a single door, a double vestibule and a second
        # pair opening out of the Walk Lab. The high glazing continues over all three openings.
        for start,end,kind in [(230,260,'plinth'),(260,271,'vent'),(271,283,'single'),
                               (283,378,'sill'),(378,396,'double'),(396,499,'sill'),
                               (499,510,'vent'),(510,526,'walk'),(526,542,'plinth')]:
            line=west(start,end)
            run('west_'+kind,[line[0],line[-1]] if kind in ('single','double','walk') else line)
        run('west_plinth',west(542,621))
    else:
        for line in (west(230,542),west(542,621)):
            for a,b in segments(line):
                kind='west_ribbon' if 262<=(a[1]+b[1])/2<=520 else 'west_blank'
                run(kind,[a,b])
    run('podium' if lower else 'clear',[(88,621),(158,705)],16)
    if lower:
        run('base',[(158,705),(166,714),(180,702)])
        run('vestibule',entries.MAIN)
        run('base',[(213,742),(216,758),(225,771),(260,766),(341,754),(357,745)])
        ground=[(x,y-10) for x,y in front(357,740)]
        run('store',[(357,745)]+ground[1:])
        run('store',[ground[-1],(751,598),(751,561)],16)
        run('exit',entries.EAST)
        run('base',[(751,542),(823,542),(823,470)])
        run('service_leaf',[(823,470),(823,458)])
        run('base',[(823,458),(823,396)])
        run('garden_pair',[(823,396),(823,378)])
    else:
        run('clear',[(158,705),(70,774)],16)
        for a,b,kind in [(70,235,'tip'),(235,740,'fins'),(740,823,'portal'),(823,876,'fins'),(876,990,'tip')]:
            run(kind,front(a,b))
        run('clear',[(990,400),(823,400)],16)
    run('high_sill' if lower else 'ribbon',[(823,378 if lower else 400),(823,230)],17)
    if lower:
        run('base',[(823,230),(681,230)],46)
        for a,b in [(681,626),(626,566),(566,508),(508,454),(454,398)]:
            run('garage',[(a,230),(b,230)])
        run('base',[(398,230),(320,230),(320,144),(191,144)])
    else:
        run('ribbon',[(823,230),(220,230)],14)
    return sections

def outline(i):
    chains=[p for t,p in envelope(i)]
    return sh.Polygon([xy(*v) for v in chain(chains)])

def slab(i, roof_height=False):
    p=outline(i)
    if i>1:
        # The curtain wall encloses the multistorey atrium and its stair.
        opening=[(235,799),(235,676),(318,609),(400,609),(400,568),(740,568),
                 (740,630),(520,790),(420,810)]
        p=p.difference(sh.Polygon([xy(*a) for a in opening]))
        # Both observation walkways stay on the floor side of the cut.
        p=p.difference(flight_stair.cutout())
        if i>=3:p=p.difference(commons.opening(i))
        if i<=3 or roof_height:
            p=p.difference(flight_room.aperture())
        for shaft in lifts.cutouts():p=p.difference(shaft)
        for x,y,w,d in [(321,320,27,56),(791,455,31,57)]:
            p=p.difference(sh.box(*xy(x,y+d),*xy(x+w,y)))
    return sh.set_precision(p,.001)

def facade_panel(m,kind,w,h):
    if kind.startswith('west_'):
        return garden_wall.panel(m,kind[5:],w,h)
    def b(c,y,z,d,a,length=None,x=0,solid=False):
        m.box(c,(x,y,z), (w if length is None else length,d,a), solid=solid)
    if kind in ('base','ribbon','high_sill'):
        # Precast podium and dark, flush aluminium cassette rainscreen.
        count=max(1,round(w/1.57))
        finish='panel' if kind=='ribbon' else 'limestone'
        def bank(z,H):
            b('charcoal' if kind=='ribbon' else 'concrete',.055,z,.245,H,solid=True)
            if m.lod==2:
                b(finish,-.086,z,.04,H-.01)
                return
            n=max(1,round(H/1.45))
            for j in range(n):
                for l in range(count):
                    b(finish,-.09,z+H*((j+.5)/n-.5),.046,H/n-.014,(w/count)-.012,w*((l+.5)/count-.5))
        if kind=='base':
            bank(h/2,h)
        else:
            if kind=='high_sill':
                bank(1.61,3.22)
                bank(h-.17,.34)
                b('vision',.012,(3.22+h-.34)/2,.039,h-3.56,solid=True)
                for z in (3.24,h-.36):b('dark',-.046,z,.143,.065)
                b('dark',0,(3.22+h-.34)/2,.15,h-3.56,.054,-w/2+.027)
                return
            if m.lod==0:
                for d in range(count*3):
                    b('graphite',-.119,.62,.022,1.233,.013,w*((d+.5)/(count*3)-.5))
                    b('graphite',-.119,(h+2.79)/2,.022,h-2.798,.013,w*((d+.5)/(count*3)-.5))
            bank(.62,1.24)
            bank((h+2.79)/2,h-2.79)
            b('vision',.024,2.015,.028,1.55,solid=True)
            for z in (1.26,2.77):b('dark',-.031,z,.18,.062,solid=True)
            b('dark',0,2.015,.144,1.54,.05,-w/2+.025,True)
            if m.lod==0:b('aluminium',-.081,1.235,.16,.028)
        return
    if kind in ('vestibule','exit','garden_pair','service_leaf'):
        entries.doors(m,w,h,kind)
        return
    if kind=='garage':
        b('concrete',0,h/2,.21,h,solid=True)
        b('graphite',-.135,2.14,.088,4.28,w-.73)
        for j in range(8 if m.lod<2 else 1):
            b('glass' if j in (3,4) else 'steel',-.19,.267+j*.532,.025,.505,w-.86)
        return
    podium=kind in ('podium','store')
    clear=kind in ('clear','portal')
    low=1.05 if kind=='podium' else (.12 if podium else .02)
    # Blue vision glass, insulated spandrels and warm-edge gaskets.
    face='vision' if kind in ('fins','store') else 'frit' if kind=='tip' else 'glass'
    if low>.1:b('limestone',.02,low/2,.22,low,solid=True)
    high=h-(.14 if podium else .38 if clear else .64)
    b(face,-.03,(low+high)*.5,.032,high-low,solid=True)
    b('spandrel',-.019,(high+h)/2,.061,h-high,solid=True)
    b('dark',.021,h/2,.149,h,.047,-w/2+.018)
    b('seal',-.052,high,.027,.038)
    b('aluminium',.028,.052,.153,.104)
    if m.lod<2:
        b('seal',-.048,2.74,.024,.041)
        b('seal',-.05,h-.013,.029,.026)
        b('steel',.065,h/2,.165,h,.064,w/2-.029)
        if not podium:b('seal',-.055,1.265,.023,.026)
        if m.lod==0:
            b('aluminium',.115,2.74,.113,.047)
            b('steel',.16,h/2,.05,h,.075,w/2-.026)
            b('dark',-.062,h/2,.036,h,.023,-w/2+.009)
    if kind=='fins':
        for j in range(4):
            z=.29+j*h/4
            b('fin',-.406,z,.71,.063,w+.022)
            m.hulls.append(BOX*(w+.032,.75,.116)+[0,-.409,z])
            if m.lod<2:
                b('aluminium',-.752,z,.055,.105,w+.028)
                b('steel',-.358,z-.078,.665,.1,.046,-w/2+.022)
                if m.lod==0:
                    b('dark',-.137,z,.21,.196,.1,-w/2+.025)
                    b('fin',-.773,z+.034,.024,.022,w+.032)
    if kind=='tip' and m.lod<2:
        num=21 if m.lod==0 else 9
        for j in range(num):
            b('steel',-.066,(j+.5)*h/num,.026,.043 if m.lod==0 else .065,w-.016)

def curtains(k,i):
    # Fixed reusable bay sizes within 4 mm of a fitted chord, compensated by gaskets.
    z,h=Z[i-1],Z[i]-Z[i-1]
    for kind,path in envelope(i):
        for a,b in segments(path):
            pos,length,angle=span(a,b)
            w=round(length/.008)*.008
            key='frb_%s_%04d_%04d'%(kind,round(w*1000),round(h*1000))
            if key not in k.parts:facade_panel(k.part(key),kind,w,h)
            k.place(key,(*pos,z),angle,f'L{i}/facade')
    if i==1:return
    a,b=front(740,823)[0],front(740,823)[-1]
    pos,w,angle=span(a,b)
    key='portal_return' if i!=4 else 'portal_crown'
    if key not in k.parts:
        m=k.part(key)
        for s in (-1,1):
            m.box('white',(s*(w/2-.595),-.49,h/2),(1.19,1.32,h))
            if k.lod<2:
                m.box('trim',(s*(w/2-.595),-1.159,.017),(1.18,.018,.034),solid=False)
                m.box('fin',(s*(w/2-.595),-1.171,h/2),(.017,.02,h),solid=False)
        if i==4:m.box('white',(0,-.48,h-.41),(w-2.37,1.3,.82))
    k.place(key,(*pos,z),angle,f'L{i}/facade')

def railing(m,p,q,level=0):
    (cx,cy),length,yaw=span(p,q)
    x,y=xy(*p)
    def point(d,z):
        return x+d*cos(radians(yaw)),y+d*sin(radians(yaw)),level+z
    m.box('glass_clear',point(length/2,.56),(length,.036,1.09),yaw)
    m.box('white',point(length/2,-.103),(length,.126,.25),yaw,False)
    m.box('steel',point(length/2,.073),(length,.081,.127),yaw,False)
    m.rod('aluminium',point(0,1.118),point(length,1.118),.032,n=10)
    if m.lod==0:
        n=ceil(length/1.56)
        for j in range(n+1):m.box('aluminium',point(j*length/n,.59),(.016,.055,.992),yaw,False)
        m.box('light',point(length/2,-.212),(length,.135,.02),yaw,False)

def stair(k,i,main,side='west'):
    # Local +Y faces north toward the lobby. The two flights share one landing.
    H=Z[i]-Z[i-1]
    if main:
        X,Y=374,609
        w,run,flight,gap=5.58,4.25,1.89,.69
    elif side=='west':
        X,Y=334.5,376
        w,run,flight,gap=2.94,4.4,1.29,.095
    else:
        X,Y=806.5,512
        w,run,flight,gap=3.36,4.31,1.38,.12
    key=('forum' if main else side)+'_turn_'+str(round(H*100))+('_top' if i==3 else '')
    m=k.part(key)
    k.place(key,(*xy(X,Y),Z[i-1]),0 if main else 180,f'L{i}/stairs')
    if m.count:return
    n=15 if i==1 else 13
    landing=1.84 if main else 1.55
    rise=H/2/n
    step=run/n
    soffit='maize' if main else 'white'
    mat='floor' if main else 'concrete'
    m.box(soffit,(0,-run-landing*.5,H*.5-.18),(w,landing,.32))
    m.box(mat,(0,-run-landing*.5,H*.5-.02),(w,landing,.04))
    # The flights finish inside the slab width. Join the centre lines, including
    # at the gallery, rather than extending a rail to the bare slab corner.
    outer=gap/2+flight-.028
    inner=gap/2+.028
    rear=-run-landing+.034
    radius=.031
    def tube(a,b):
        m.rod('steel',a,b,radius,n=16 if not k.lod else 10)
    def joint(x,y,z,base):
        # Socket is long enough to envelop both mitres. The post lands on the slab.
        m.rod('steel',(x,y,base-.026),(x,y,z+.026),.034,16 if not k.lod else 8)
        if k.lod==0:
            m.rod('satin',(x,y,base),(x,y,base+.026),.069,18)
            m.rod('satin',(x,y,z-.065),(x,y,z+.032),.039,18)
    def cross(lo,hi,y,z,panel=False):
        tube((lo,y,z+1.118),(hi,y,z+1.118))
        if panel:
            m.box('glass_clear' if main else 'steel',((lo+hi)/2,y,z+.55),(hi-lo,.048,1.1))
            if not k.lod:
                m.box('steel',((lo+hi)/2,y,z+.053),(hi-lo,.069,.098),solid=False)
    cross(-outer,outer,rear,H/2,True)
    cross(-inner,inner,-run,H/2,True)
    if main:
        joint(0,rear,H/2+1.118,H/2)
    for direction in (-1,1):
        joint(direction*outer,rear,H/2+1.118,H/2)
        for dx in [inner,outer]:
            joint(direction*dx,-run,H/2+1.118,H/2)
            floor=0 if direction<0 else H
            joint(direction*dx,0,floor+1.118,floor)
        boundary=26*PX if main else w/2
        cross(*sorted([direction*outer,direction*boundary]),0,floor,True)
    # In between floors connect the arriving flight to the next departure.
    cross(-inner,inner,0,H,True)
    if i==1:
        cross(-inner,inner,0,0,True)
        joint(inner,0,1.118,0)
    if i==3 and main:joint(-inner,0,H+1.118,H)
    if i==3 and not main:
        cross(-outer,-inner,0,H,True)
        joint(-inner,0,H+1.118,H)
        joint(-outer,0,H+1.118,H)
    if main:
        m.box('light',(0,-run-landing+.225,H*.5-.345),(w-.43,.062,.028),solid=False)
        m.box('white',(0,-run-landing-.007,H*.5+.039),(w,.074,.172),solid=False)
        for s in [-1,1]:
            m.box('white',(s*(w/2-.015),-run-landing/2,H*.5+.039),(.067,landing,.172),solid=False)
            m.box('light',(s*(w/2-.215),-run-landing/2+.106,H*.5-.345),(.064,landing-.194,.028),solid=False)
    for j in (0,1):
        sign=2*j-1
        x=sign*(gap+flight)*.5
        base=j*H*.5
        start=0 if j==0 else -run
        for idx in range(n):
            y=start+sign*step*(idx+.5)
            z=base+(idx+1)*rise
            m.box(mat,(x,y,z-rise*.55),(flight,step,rise*1.10))
            if not m.lod:
                m.box('steel',(x,y-sign*(step/2-.012),z+.002),(flight,.024,.005),solid=False)
        a=(x,start,base-.097)
        b=(x,start+sign*run,base+H/2-.097)
        m.beam(soffit,a,b,flight+.084,.207)
        if main:
            for s in (-1,1):
                x0=x+s*(flight/2-.159)
                m.beam('light',(x0,start,base-.237),(x0,b[1],b[2]-.14),.063,.033)
                x1=x+s*(flight/2+.025)
                m.beam('white',(x1,start,base+.105),(x1,b[1],b[2]+.202),.052,.155)
            if not k.lod:
                m.box('light',(x,-run-.08,H/2-.345),(flight-.29,.06,.026),solid=False)
        for s in (-1,1):
            cx=x+s*(flight/2-.028)
            m.beam(soffit,(cx,start,base-.059),(cx,b[1],base+H/2-.059),.095,.275)
            tube((cx,start,base+1.118),(cx,b[1],base+H/2+1.118))
            for t in range(5):
                y=start+sign*(t+.5)*run/5
                z=base+(t+.5)*H/10
                panel=BOX*(.046,run/5-.009,1.103)
                panel[:,:,2]+=panel[:,:,1]*sign*H/(2*run)
                m.add('glass_clear' if main else 'trim',panel+[cx,y,z+.571],True)
                if m.lod==0:m.rod('steel',(cx,y,z-.039),(cx,y,z+1.085),.018,n=8)
            if s==sign:
                m.box('glass_clear',(cx,-run-landing/2,H/2+.55),(.048,landing,1.1))
                tube((cx,-run,H/2+1.118),(cx,rear,H/2+1.118))
    if main:
        for y in (-.4,-3.93):
            m.box('aluminium',(0,y,H/2),(.43,.43,H))
        # Polished piers with open slots between them carry the landings.
        for t in range(1,7):
            y=-.406-t*.498
            m.box('mirror',(0,y,H*.5),(.329,.228,H))
            if m.lod==0:
                for s in (-1,1):
                    m.box('aluminium',(s*.163,y-.112,H/2),(.018,.021,H-.007),solid=False)
        if i==1:
            m.box('dark',(-2.46,-2.19,1.37),(.125,3.39,2.32))
            m.box('screen',(-2.527,-2.19,1.4),(.024,3.24,1.91),solid=False)
            m.box('maize',(-2.55,-2.19,2.15),(.02,3.23,.06),solid=False)
            m.box('graphite',(2.46,-2.19,.128),(.331,3.48,.256))
            m.box('dark',(2.46,-2.19,1.37),(.125,3.39,2.32))
            m.box('black',(2.528,-2.19,1.38),(.024,3.28,2.18),solid=False)
            # An original campus title for the digital display beside the maize stair.
            m.box('graphite',(-2.46,-2.19,.118),(.331,3.48,.236))
            m.box('blue',(-2.549,-2.19,1.33),(.009,3.21,1.59),solid=False)
            if m.lod<2:
                data=json.loads((ROOT/'display.json').read_text())
                for text,z0,colour in [('MICHIGAN',1.443,'white'),('ROBOTICS',1.039,'display')]:
                    letters=sh.Polygon()
                    for ring in data[text]:
                        letters=letters.symmetric_difference(sh.Polygon(ring))
                    temp=Part('title',0)
                    temp.plate(colour,letters,0,.007,False)
                    # Extrude to the west. The right direction on this face is south.
                    for v in temp.faces[colour]:
                        m.add(colour,v[:,:,[2,0,1]]*[-1,-1,1]+[-2.557,-1.23,z0])
                for i in range(10):
                    y=-3.43+i*.276
                    m.box('steel',(-2.558,y,.812),(.006,.235,.012),solid=False)


def make_structure(k):
    for i in range(1,5):
        z=Z[i-1]
        h=Z[i]-z
        plate=slab(i,roof_height=True)
        if i==4:
            # The removable patch and office furniture share a group in the plan.
            cap=k.part('fly_office_4020_deck')
            cap.plate('floor',slab(4).difference(plate),-.24,0)
            k.place(cap.name,(0,0,z),group='L4/flight_infill')
        m=k.part('slab_'+str(i))
        m.plate('polished' if i==1 else 'floor',plate,-.24,0)
        k.place(m.name,(0,0,z),group=f'L{i}/plate')
        curtains(k,i)
        if i>1:
            m=k.part('gallery_guard')
            if not m.count:
                for a,b in segments([(235,772),(235,676),(318,609),(348,609)]):railing(m,a,b)
                for a,b in segments([(400,609),(400,568),(740,568),(740,613)]):railing(m,a,b)
            k.place(m.name,(0,0,z),group=f'L{i}/rails')
        if i<4:
            stair(k,i,True)
            stair(k,i,False)
            stair(k,i,False,'east')
        if i==4:
            m=k.part('upper_guard')
            railing(m,(348,609),(374-.373/PX,609))
            k.place(m.name,(0,0,z),group='L4/rails')
        # Steel piers stand independently of the suspended glass wall.
        name='pier_'+str(round(h*100))
        if name not in k.parts:
            m=k.part(name)
            m.box('white',(0,0,h*.5),(.39,.477,h))
            m.box('steel',(0,0,.113),(.405,.5,.226),solid=False)
            if m.lod<2:
                for x in [-.20,.20]:m.box('trim',(x,0,h/2),(.025,.509,h-.02),solid=False)
        for x,y in [(235,736),(318,727),(402,713),(486,690),(570,658),(653,619),(736,567)]:
            k.place(name,(*xy(x,y),z),group=f'L{i}/piers')
        for x,y in [(318,319),(399,399),(486,400),(569,400),(653,400),(737,400),
                    (399,542),(486,542),(569,542),(653,542),(737,542)]:
            k.place(name,(*xy(x,y),z),group=f'L{i}/piers')
    # Returning soffit above ground glass where the facade rakes out.
    rim=outline(2).difference(outline(2).buffer(-1.77)).difference(slab(2))
    rim=rim.intersection(sh.box(*xy(232,790),*xy(747,584)))
    m=k.part('cantilever_soffit')
    m.plate('fin',sh.set_precision(rim,.003),-.24,0)
    k.place(m.name,(0,0,Z[1]),group='L2/plate')
    roof(k)

def roof(k):
    h=Z[-1]
    m=k.part('roof_deck')
    m.plate('roof',outline(2),-.24,0)
    k.place(m.name,(0,0,h),group='roof')
    m=k.part('service_roof')
    m.plate('roof',outline(1).difference(outline(2).buffer(.015)),Z[1]-.24,Z[1])
    k.place(m.name,(0,0,0),group='roof')
    m=k.part('aluminium_coping')
    for kind,path in envelope(2):
        for a,b in segments(path):
            (x,y),w,yaw=span(a,b)
            raised=kind in ('tip','portal','fins')
            ht=1.48 if raised else .46
            m.box('frit' if raised else 'panel',(x,y,ht/2),(w+.005,.155,ht),yaw)
            m.box('fin',(x,y,ht),(w+.018,.24,.104),yaw,True)
            if raised:
                m.box('dark',(*xy(*a),ht/2),(.049,.179,ht),yaw,False)
                if k.lod<2:
                    for j in range(6):m.box('steel',(x,y,.151+j*.219),(w,.174,.034),yaw,False)
    k.place(m.name,(0,0,h),group='roof')
    m=k.part('penthouse_bay')
    m.box('panel',(0,0,1.79),(4.57,7.15,3.58))
    m.box('roof',(0,0,3.61),(4.57,7.29,.095))
    for s in [-1,1]:
        m.box('charcoal',(0,3.599*s,1.86),(4.49,.068,3.201),solid=False)
        m.hulls.append(BOX*(4.49,.221,3.201)+[0,s*3.665,1.86])
        if m.lod!=2:
            for j in range(27):
                m.box('steel',(0,s*3.666,.343+j*.116),(4.47,.117,.042),solid=False)
            for j in (-1,0,1):
                m.box('aluminium',(j*1.52,3.742*s,1.86),(.055,.067,3.201),solid=False)
    for t in range(9):k.place(m.name,(*xy(382+41.838*t,294),h),group='roof')
    m=k.part('exhaust_cowl')
    m.box('roof',(0,0,.19),(1.38,1.38,.38))
    m.rod('steel',(0,0,.38),(0,0,1.14),.52,20,True)
    m.rod('aluminium',(0,0,1.11),(0,0,1.29),.72,20,True)
    m.rod('dark',(0,0,1.293),(0,0,1.313),.61,20,False)
    for x,y in ((284,695),(433,652),(578,590),(706,529),(818,464),(340,265),(578,372),(737,280)):
        k.place(m.name,(*xy(x,y),h),group='roof')

def assemble(lod=0):
    import partitions,furniture
    k=Kit(lod)
    make_structure(k)
    entries.vestibules(k)
    partitions.build(k)
    flight_stair.build(k)
    flight_room.boundaries(k)
    lifts.build(k)
    furniture.build(k)
    import atrium,yards,mabel
    atrium.build(k)
    mabel.build(k)
    yards.build(k)
    import field_robots,doors,glazing
    field_robots.build(k)
    k.place('garage_tracks',(*xy(501,296),0),20,'L1/garage')
    k.place('walk_rc_pair',(*xy(211,540),0),28,'L1/walk_lab')
    commons.build(k)
    doors.build(k)
    glazing.build(k)
    import driving_course
    driving_course.build(k)
    import support_equipment
    support_equipment.build(k)
    return k
