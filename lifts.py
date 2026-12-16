"""Two independent lift banks. Dimensions of the cars and their finishes are illustrative."""
import shapely as sh
from partitions import xy, PX, Z, SLAB

# ID, plan extents, entrance centre and floor with an open car
BANKS=[('south',348,377,513,542,361,1),('north',350,374,319,355,362,2)]
CLEAR=1.2
TRAVEL=.62
HEIGHT=2.31

def cutouts():
    for _,x0,x1,y0,y1,_,_ in BANKS:
        yield sh.box(*xy(x0,y1),*xy(x1,y0)).buffer(-.075,join_style='mitre')

def indicator(m,number,x,y,z,scale=1.):
    m.box('black',(x,y,z),(.19*scale,.012,.155*scale),solid=False)
    segments=[(0,1,.051,.008),(1,.5,.008,.044),(1,-.5,.008,.044),(0,-1,.051,.008),
              (-1,-.5,.008,.044),(-1,.5,.008,.044),(0,0,.051,.008)]
    for idx in [[1,2],[0,1,6,4,3],[0,1,2,6,3],[5,6,1,2]][number-1]:
        dx,dz,w,h=segments[idx]
        m.box('display',(x+dx*.028*scale,y-.008,z+dz*.051*scale),(w*scale,.005,h*scale),solid=False)

def leaf(m,sign,cabin):
    """A leaf pivots at the opening centre. Its placement slides along X."""
    w=CLEAR/2
    y=.214 if cabin else .038
    m.box('satin',(sign*(w/2+.001),y,HEIGHT/2),(w-.004,.048,HEIGHT-.009))
    if m.lod<2:
        m.box('seal',(sign*.003,y,HEIGHT/2),(.005,.043,HEIGHT-.016),solid=False)
        face=1 if cabin else -1
        m.box('steel',(sign*w/2,y+face*.027,.055),(w-.008,.007,.099),solid=False)
        # Narrow folded return on the meeting edge.
        m.box('aluminium',(sign*.012,y+face*.026,HEIGHT/2),(.011,.005,HEIGHT-.019),solid=False)


def landing(m,a,b,h,i):
    w=CLEAR/2
    # Recessed reveals and full-width spandrel, with a continuous walkable sill.
    m.box('wall',((a+b)/2,0,(h+HEIGHT)/2),(b-a,.15,h-HEIGHT))
    for s,l,r in [(-1,a,-w),(1,w,b)]:
        m.box('wall',((l+r)/2,0,HEIGHT/2),(r-l,.15,HEIGHT))
        m.box('satin',(s*(w+.061),.014,HEIGHT/2),(.122,.241,HEIGHT),solid=False)
        m.box('graphite',(s*(w+.127),-.083,HEIGHT/2),(.012,.016,HEIGHT),solid=False)
        m.box('satin',(s*(w-.007),.103,HEIGHT/2),(.016,.098,HEIGHT),solid=False)
        if not m.lod:
            L,R=(l,-w-.133) if s<0 else (w+.133,r)
            m.box('graphite',((L+R)/2,-.084,.054),(R-L,.018,.108),solid=False)
            m.box('black',(s*(w+.059),-.109,1.55),(.071,.009,.119),solid=False)
            m.box('light',(s*(w+.059),-.115,1.55),(.029,.005,.074),solid=False)
    m.box('satin',(0,.012,HEIGHT+.073),(CLEAR+.244,.242,.146),solid=False)
    m.box('seal',(0,.025,HEIGHT-.018),(CLEAR,.105,.036),solid=False)
    m.box('satin',(0,.05,-.024),(CLEAR,.255,.048))
    if m.lod<2:
        indicator(m,i,0,-.084,HEIGHT+.32,1.38)
        x=(-1 if abs(a)>b else 1)*.975
        m.box('graphite',(x,-.09,1.10),(.145,.031,.408),solid=False)
        m.box('satin',(x,-.11,1.10),(.135,.013,.394),solid=False)
        for s in (-1,1):
            if (i==4 and s==1) or (i==1 and s==-1):continue
            z=1.1+s*.076
            for material,y,r in [('seal',-.119,.037),('trim',-.123,.029),('satin',-.126,.023)]:
                m.rod(material,(x,y,z),(x,y-.004,z),r,16)
            for d in (-1,1):
                m.beam('black',(x,-.131,z+s*.006),(x+d*.011,-.131,z-s*.006),.003,.003)
        for j in range(5):
            m.box('dark',(0,-.025+.042*j,.0006),(CLEAR,.006,.0012),solid=False)

def car(m,depth):
    w=.952
    h=2.61
    front=.176
    rear=depth-.39
    y=(front+rear)/2
    span=rear-front
    m.box('stone',(0,y,-.055),(2*w,span,.11))
    m.box('satin',(0,y,h),(2*w,span,.088))
    m.box('satin',(0,rear,h/2),(2*w,.078,h))
    for s in (-1,1):
        m.box('satin',(s*w,y,h/2),(.078,span,h))
        m.box('satin',(s*(w+.60)/2,front+.035,h/2),(w-.60,.07,h))
        m.box('satin',(s*(w+.60)/2,front-.008,h/2),(w-.60,.016,h),solid=False)
    m.box('steel',(0,front+.035,(h+HEIGHT)/2),(CLEAR,.07,h-HEIGHT))
    if m.lod==2:return
    for s in (-1,1):
        m.box('light',(s*.559,y,h-.049),(.32,span-.29,.012),solid=False)
        m.box('dark',(s*.904,y,1.28),(.02,span-.18,2.41),solid=False)
        for j in range(4):
            size=(span-.22)/4
            m.box('oak',(s*.889,y+(j-1.5)*size,1.313),(.015,size-.011,2.28),solid=False)
        m.rod('satin',(s*.805,front+.37,.92),(s*.805,rear-.32,.92),.027,18)
        for dy in [front+.41,rear-.36]:
            m.rod('steel',(s*.81,dy,.92),(s*.89,dy,.92),.018)
    m.box('graphite',(0,rear-.048,1.28),(1.79,.019,2.41),solid=False)
    for z,ht,mat in [(.58,.807,'oak'),(1.72,1.434,'satin')]:
        for j in range(3):
            m.box(mat,((j-1)*.583,rear-.065,z),(.574,.018,ht),solid=False)
    m.rod('satin',(-.782,rear-.156,.92),(.782,rear-.156,.92),.027,18)
    for x in [-.72,.72]:
        m.rod('steel',(x,rear-.16,.92),(x,rear-.059,.92),.018)
    m.box('graphite',(.874,front+.46,1.33),(.023,.266,.82),solid=False)
    for j in range(4):
        m.rod('satin',(.849,front+.46,1.046+j*.102),(.865,front+.46,1.046+j*.102),.03,16)

def build(k):
    # The same rest poses are used for both the still model and the live scenes.
    for cabin,prefix in [(False,'lift_door_'),(True,'lift_cab_door_')]:
        for sign,side in [(-1,'left'),(1,'right')]:
            leaf(k.part(prefix+side),sign,cabin)

    for name,x0,x1,y0,y1,x,stop in BANKS:
        a,b,d=(x0-x)*PX,(x1-x)*PX,(y1-y0)*PX
        for i,z in enumerate(Z[:-1],1):
            h=Z[i]-z-SLAB
            pos=(*xy(x,y1),z)
            prefix='lift_'+name
            group=f'L{i}/lifts'
            m=k.part(prefix+f'_landing_{i}')
            landing(m,a,b,h,i)
            k.place(m.name,pos,group=group)
            m=k.part(prefix+('_base' if i==1 else '_shaft'))
            if not m.count:
                for side in [a+.14,b-.14]:
                    m.box('steel',(side,d*.53,(h-SLAB)/2),(.068,.079,h+SLAB),solid=False)
                    if not m.lod:
                        for j in range(3):
                            pad=a+.088 if side<0 else b-.088
                            m.box('dark',(pad,d*.53,h*(j+.5)/3),(.096,.23,.095),solid=False)
                if not m.lod:
                    for j in range(4):
                        m.rod('graphite',(-.16+.1*j,d-.226,-SLAB),(-.16+.1*j,d-.226,h),.012,10)
            k.place(m.name,pos,group=group)
            if i==stop:
                m=k.part(prefix+'_car')
                car(m,d)
                k.place(m.name,pos,group=group)

            for sign,side in [(-1,'left'),(1,'right')]:
                pos_leaf=(pos[0]+(sign*TRAVEL if i==stop else 0),pos[1],z)
                k.place('lift_door_'+side,pos_leaf,group=group)
                if i==stop:
                    k.place('lift_cab_door_'+side,pos_leaf,group=group)
