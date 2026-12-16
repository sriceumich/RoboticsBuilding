"""Glazed entry assemblies in the AC-01 plan frame. Open paths are static."""
from math import sin,cos,radians,atan2,degrees,dist
from partitions import xy

# The two four-leaf screens follow the diagonal lobby. The smaller eastern
# vestibule turns onto the limestone return under the cantilever.
MAIN=((180,702),(213,742))
EAST=((751,561),(751,542))

def doors(m,w,h,kind):
    main=kind in ('vestibule','inner')
    count=4 if main else (1 if kind=='service_leaf' else 2)
    height=2.46 if main else 2.31
    width=min(1.01,(w-.126)/count)
    bank=width*count
    head=min(h,height+(.91 if main else .62))
    inner=kind in ('inner','inner_pair')
    def box(mat,x,y,z,a,b,c,solid=False):
        m.box(mat,(x,y,z),(a,b,c),solid=solid)
    if h>head+.001:
        box('wall' if inner else 'limestone',0,0,(head+h)/2,w,.203,h-head,True)
    box('fin',0,0,height+.042,w,.164,.084,True)
    box('glass_clear',0,0,(height+head+.084)/2,w,.029,head-height-.084,True)
    box('fin',0,0,head-.038,w,.154,.076)
    for s in (-1,1):
        side=(w-bank)/2
        if side>.125:
            x=s*(w+bank)/4
            box('glass_clear',x,0,height/2,side,.035,height,True)
            box('fin',x,0,.065,side,.145,.13)
            box('fin',s*(w/2-.036),0,head/2,.072,.139,head)
        box('fin',s*(bank/2+.027),0,head/2,.065,.162,head,True)
    for i in range(1,count):
        box('fin',(i-count/2)*width,0,(head+height)/2,.061,.137,head-height)
    for i in range(count):
        side=1 if i>=count/2 else -1
        opened=(count==2 or (count==4 and i in (1,2)))
        x=(i+.5-count/2)*width
        angle=side*88 if opened else 0
        # Each middle leaf swings out around its own outer stile.
        dx,dy=cos(radians(angle)),sin(radians(angle))
        hinge=x+side*width/2
        def point(t,d,z):
            u=t-side*width/2
            return hinge+dx*u-dy*d,dy*u+dx*d,z
        def panel(mat,t,d,z,a,b,c,solid=False):
            m.box(mat,point(t,d,z),(a,b,c),angle,solid)
        panel('glass_clear',0,0,height/2,width-.012,.024,height-.032,True)
        for sign in [-1,1]:
            panel('fin',sign*(width/2-.037),0,height/2,.066,.092,height-.008)
        for z,sz in [(.092,.169),(height-.058,.103)]:
            panel('fin',0,0,z,width-.013,.094,sz)
        if m.lod==2:continue
        panel('aluminium',0,.079,1.02,width-.089,.062,.053)
        panel('seal',0,.109,1.02,width-.13,.015,.032)
        t=-side*(width/2-.109)
        for z in (.92,1.4):
            m.rod('satin',point(t,-.014,z),point(t,-.13,z),.015,10)
        m.rod('satin',point(t,-.13,.92),point(t,-.13,1.4),.019,14)
        panel('satin',side*.21,.066,height-.086,.298,.083,.062)
        if not m.lod:
            m.rod('maize',point(0,-.017,1.39),point(0,-.022,1.39),.068,24)
            panel('dark',0,-.024,1.39,.096,.005,.014)
            for z in (.24,1.15,2.16):
                u=side*(width/2-.029)
                m.rod('steel',point(u,-.053,z-.067),point(u,-.053,z+.067),.011,10)
    box('satin',0,0,.002,w,.189,.004)
    if main:
        for s in [-1,1]:
            box('trim',s*width,.093,height+.194,.296,.079,.146)
            box('cranberry',s*width,.137,height+.194,.253,.016,.11)
    if kind in ('garden_pair','service_leaf'):
        box('graphite',0,-.137,head+.088,.39,.182,.113)
        box('light',0,-.162,head+.031,.353,.106,.017)

def vestibules(k):
    def segment(key,a,b,kind,ht=4.94):
        x,y=xy(*a)
        u,v=xy(*b)
        w=dist((x,y),(u,v))
        m=k.part(key)
        if kind=='wall':
            m.box('limestone',(0,0,ht/2),(w,.167,ht))
        else:
            doors(m,w,ht,kind)
        k.place(key,((x+u)/2,(y+v)/2,0),degrees(atan2(v-y,u-x)),'L1/entries')
    segment('main_inner_leaves',(201,685),(233,724),'inner')
    segment('main_north_reveal',(180,702),(201,685),'wall')
    segment('main_south_reveal',(213,742),(233,724),'wall')
    segment('east_inner_leaves',(722,561),(722,542),'inner_pair')
    segment('east_glass_return',(722,561),(751,561),'wall')
    # Landing mats sit flush with polished concrete.
    for label,p,q in [('main',*MAIN),('east',*EAST)]:
        x,y=xy(*p)
        u,v=xy(*q)
        dist_in=dist((x,y),(u,v))
        angle=atan2(v-y,u-x)
        depth=2.76
        m=k.part('recess_'+label)
        m.box('charcoal',(0,depth/2,.003),(dist_in-.16,depth-.135,.006),solid=False)
        if not m.lod:
            for j in range(46):
                m.box('graphite',(0,.117+j*.055,.006),(dist_in-.174,.013,.002),solid=False)
        m.box('white',(0,depth/2,3.523),(dist_in,depth+.32,.11),solid=False)
        m.box('light',(0,depth/2,3.461),(dist_in-.21,.064,.019),solid=False)
        k.place(m.name,((x+u)/2,(y+v)/2,0),degrees(angle),'L1/entries')
