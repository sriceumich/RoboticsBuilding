"""Static McNeil lab fit-out, metres, +Z up.

The lab description specifies a 10 m gantry and two carriages. Rail section,
parked positions, camera count and workshop fittings are visual estimates.
"""
from math import cos, sin, pi
import numpy as np
from partitions import xy
from rehab import block, line
from seating import proxy, spindle

PICKUP=.131
PARKED=2.16


def runway(m):
    # Two I sections, each with a running flange and end stops.
    for x in (-.52,.52):
        block(m,'steel',(x,0,4.79),(.018,10.,.228))
        for z in (4.68,4.90):
            block(m,'panel',(x,0,z),(.162,10.,.019))
        for s in (-1,1):
            block(m,'maize',(x,s*4.955,4.745),(.147,.042,.117))
        for y in (-4.81,-2.43,0,2.43,4.81):
            block(m,'steel',(x,y,4.924),(.258,.246,.032))
            if not m.lod:
                for s in (-1,1):
                    block(m,'aluminium',(x+s*.041,y,4.79),(.071,.012,.204))
                    for d in (-1,1):
                        m.rod('graphite',(x+.104*s,y+.089*d,4.893),
                              (x+.104*s,y+.089*d,4.913),.011,6)
        if m.lod<2:
            for s in (-1,1):
                block(m,'aluminium',(x+s*.044,0,4.689),(.046,9.79,.004))
    # Gathered pendant cables, attached to sliders on the east rail.
    if m.lod<2:
        block(m,'steel',(.834,0,4.821),(.038,9.91,.035))
        for y in (-4.81,-2.43,0,2.43,4.81):
            block(m,'steel',(.68,y,4.867),(.356,.047,.036))
            block(m,'steel',(.834,y,4.844),(.036,.054,.034))
        block(m,'dark',(.834,PARKED,4.785),(.061,.075,.046))
        for i in range(8):
            y=i*.27
            block(m,'dark',(.834,y,4.785),(.061,.075,.046))
            line(m,'seal',[(.834,y+.135-.135*cos(a),4.778-.391*sin(a))
                 for a in np.linspace(.011,pi-.011,12)],.011,8)
        for y in (0,PARKED):
            line(m,'black',[(.834,y,4.79),(.837,y,4.589),(.814,y,4.51),
                           (.77,y,4.478),(.665,y,4.478),(.62,y,4.537)],.013)


def carriage(m):
    n=(20,10,6)[m.lod]
    block(m,'blue',(0,0,4.602),(1.282,.164,.131),.014)
    for x in (-.52,.52):
        for s in (-1,1):
            block(m,'robot_cobalt',(x+s*.096,0,4.666),(.022,.353,.192),.008)
            for y in (-.112,.112):
                m.rod('dark',(x+s*.024,y,4.731),(x+s*.083,y,4.731),.043,n)
                if m.lod<2:
                    m.rod('steel',(x+s*.057,y,4.731),(x+s*.119,y,4.731),.017,n)
                    m.rod('satin',(x+s*.118,y,4.731),(x+s*.126,y,4.731),.011,6)
                    m.rod('aluminium',(x+s*.108,y,4.619),(x+s*.116,y,4.619),.009,6)
    # Compact hoist, drum shroud, screw heads and cable guide.
    x=PICKUP
    block(m,'maize',(x,0,4.478),(.288,.219,.174),.03)
    block(m,'graphite',(x,0,4.398),(.109,.095,.041),.009)
    m.rod('steel',(x,0,4.354),(x,0,4.389),.022,n)
    m.rod('blue',(x-.273,0,4.486),(x-.124,0,4.486),.076,n)
    if m.lod==2:return
    for s in (-1,1):
        m.rod('dark',(x,s*.104,4.481),(x,s*.118,4.481),.066,n)
        m.rod('panel',(x,s*.117,4.481),(x,s*.128,4.481),.044,n)
        for d in (-1,1):
            for z in (4.429,4.527):
                m.rod('steel',(x+d*.109,s*.106,z),(x+d*.109,s*.116,z),.007,6)
    if not m.lod:
        for j in range(8):
            a=x-.256+j*.013
            m.rod('graphite',(a,0,4.486),(a+.005,0,4.486),.081,22)


def idle_hook(m):
    x=PICKUP
    line(m,'seal',[(x,0,4.371),(x,0,4.135)],.009)
    block(m,'maize',(x,0,4.172),(.092,.048,.095),.013)
    line(m,'steel',[(x+a,0,4.14+b) for a,b in [(0,0),(0,-.035),
        (-.034,-.059),(-.042,-.091),(-.032,-.116),(-.01,-.125),
        (.021,-.12),(.037,-.094),(.039,-.072)]],.011,12)


def channel(m,x,y,z,along,length):
    # Slotted support channel with turned-in lower lips. At distance
    # retain the dark open seam in a single profile.
    def bar(c,offset,h,w,t):
        pos=(x,y+offset,z+h) if along else (x+offset,y,z+h)
        block(m,c,pos,(length,w,t) if along else (w,length,t))
    if m.lod:
        bar('steel',0,0,.043,.043)
        if m.lod==1:bar('dark',0,-.021,.023,.002)
        return
    bar('steel',0,.02,.041,.004)
    for s in (-1,1):
        bar('steel',s*.0196,-.001,.004,.041)
        bar('aluminium',s*.016,-.0198,.011,.0046)
        bar('graphite',s*.011,-.016,.003,.009)


def camera(m,x,y):
    # A ball mount under the grid. Optical axis aimed at the test deck.
    n=(20,10,6)[m.lod]
    block(m,'steel',(x,y,3.779),(.124,.118,.044))
    m.rod('black',(x,y,3.771),(x,y,3.579),.022,n)
    a=np.array([x,y,3.515])
    front=np.array([-x,-y,1.18-a[2]])
    front/=np.linalg.norm(front)
    right=np.cross([0,0,1],front)
    right/=np.linalg.norm(right)
    up=np.cross(front,right)
    def p(d):return a+d*front
    m.beam('dark',p(-.092),p(.047),.161,.16)
    m.rod('black',p(.042),p(.069),.079,n)
    m.rod('screen',p(.067),p(.074),.068,n)
    m.rod('graphite',p(.072),p(.099),.042,n)
    m.rod('spandrel',p(.097),p(.104),.034,n)
    if m.lod==2:return
    line(m,'seal',[p(-.086),p(-.16),p(-.199)+up*.058,
         [x+.071,y,3.732],[x+.046,y,3.78]],.006)
    block(m,'display',(x,y,3.68),(.047,.047,.009))
    if not m.lod:
        for t in np.linspace(0,2*pi,12,endpoint=False):
            pt=.056*(cos(t)*right+sin(t)*up)
            m.rod('satin',p(.073)+pt,p(.077)+pt,.005,8)
        m.rod('screen',p(.103),p(.106),.022,18)


def capture(m):
    # Cable ladders pass over this array. The centre bays leave the two
    # vertical pickup lines clear.
    xs=(-1.86,-.8,.51,1.73,2.95,4.17,5.39)
    ys=(-4.72,-3.54,-2.36,-1.18,-.36,1.18,2.36,3.54,4.72)
    for x in xs:
        channel(m,x,0,3.862,False,9.63)
        if x in (xs[0],xs[3],xs[-1]):
            for y in ys[::4]:
                m.rod('steel',(x,y,3.866),(x,y,4.939),.009,8)
                block(m,'steel',(x,y,4.929),(.091,.104,.022))
    for y in ys:
        channel(m,1.765,y,3.819,True,7.44)
        if not m.lod:
            for x in xs:
                block(m,'steel',(x,y,3.841),(.073,.075,.012))
    for x in (xs[0],xs[4]):
        for y in (ys[0],ys[2],ys[4],ys[6],ys[-1]):
            camera(m,x,y)


def extractor(m,x):
    # Separate filter head for each station, with a flexible ribbed duct
    # and flared intake angled down at the anti-static mat.
    block(m,'graphite',(x-.29,.207,1.099),(.227,.244,.365),.021)
    block(m,'blue',(x-.29,.085,1.141),(.209,.016,.224))
    block(m,'display',(x-.263,.076,1.212),(.053,.006,.013))
    n=(20,10,6)[m.lod]
    m.rod('black',(x-.333,.081,1.217),(x-.333,.061,1.217),.022,n)
    if m.lod<2:
        for j in range(8):
            block(m,'seal',(x-.29,.075,1.05+j*.015),(.162,.008,.007))
    points=np.array([[-.291,.213,1.268],[-.291,.213,1.51],[-.251,.195,1.575],
                     [-.185,.151,1.596],[-.112,.087,1.571],[-.067,.029,1.503],
                     [-.026,-.004,1.336]])+[x,0,0]
    line(m,'graphite',points,.045,n)
    if not m.lod:
        for a,b in zip(points,points[1:]):
            delta=b-a
            d=np.linalg.norm(delta)
            for t in np.linspace(.055,.94,max(2,round(d/.019))):
                q=a+t*delta
                m.rod('black',q-.003*delta/d,q+.003*delta/d,.047,12)
    a=points[-1]
    v=np.array([.32,-.35,-.88])
    line(m,'teal',[a-.018*v,a+.041*v,a+.106*v,a+.117*v],[.048,.049,.098,.101],n)
    m.rod('seal',a+.115*v,a+.119*v,.091,n)


def solder(m,x,tint):
    n=(20,10,6)[m.lod]
    block(m,'teal',(x,-.137,.921),(.857,.483,.006),.011)
    # Heat station, temperature readout and ferrule on the cable socket.
    block(m,'black',(x+.258,.196,.978),(.259,.203,.12),.018)
    block(m,tint,(x+.258,.098,.978),(.251,.024,.107),.009)
    block(m,'screen',(x+.215,.083,.993),(.123,.011,.052))
    m.rod('graphite',(x+.343,.089,.98),(x+.343,.064,.98),.034,n)
    m.rod('steel',(x+.343,.065,.98),(x+.343,.059,.98),.025,n)
    if m.lod<2:
        for i in range(4):
            block(m,'display',(x+.181+.022*i,.077,.994),(.014,.004,.024))
    # Iron rests in a rake-angle holder beside the wire spool.
    block(m,'dark',(x+.286,-.123,.943),(.176,.297,.043),.016)
    block(m,'steel',(x+.286,-.198,.967),(.149,.095,.012))
    block(m,'maize',(x+.286,-.198,.979),(.127,.079,.017),.007)
    start=np.array([x+.286,-.001,.964])
    along=np.array([0,-.854,.52])
    def sleeve(mat,a,b,r):
        m.rod(mat,start+a*along,start+b*along,r,n)
    block(m,'graphite',(x+.286,-.06,.983),(.063,.041,.053))
    sleeve('steel',0,.128,.027)
    sleeve('black',.122,.23,.016)
    sleeve(tint,.167,.227,.017)
    sleeve('black',.228,.256,.009)
    if m.lod<2:
        cord=[start+.25*along,start+.271*along,[x+.34,-.292,1.102],
              [x+.399,-.284,1.052],[x+.436,-.172,.934],[x+.427,.028,.932],
              [x+.298,.055,.93],[x+.214,.041,.933],[x+.213,.088,.951]]
        line(m,'black',cord,.004)
        if not m.lod:
            for i in range(6):sleeve('steel',.141+.004*i,.143+.004*i,.0168)
        for j in range(3):
            spindle(m,'steel',x-.314,-.166,[(.924+j*.02,.057),(.941+j*.02,.057)],n)
        for z in (.926,.982):m.rod(tint,(x-.314,-.166,z-.003),(x-.314,-.166,z+.004),.066,n)
        m.rod('black',(x-.314,-.166,.985),(x-.314,-.166,.989),.017,n)
    block(m,'green',(x-.046,-.163,.929),(.239,.187,.009))
    block(m,'black',(x-.064,-.144,.94),(.065,.052,.016))
    if m.lod:return
    for s in (-1,1):
        for i in range(12):
            px=x-.145+.018*i
            block(m,'satin',(px,-.163+s*.081,.941),(.005,.006,.019))
        for i in range(7):
            block(m,'steel',(x-.091+.009*i,-.144+s*.029,.936),(.004,.011,.006))
    for j in range(4):
        spindle(m,'aluminium',x+.038,-.208+j*.031,[(.933,.011),(.961,.011)],12)
    line(m,'cranberry',[(x-.152,-.122,.941),(x-.212,-.077,.985),
        (x-.247,-.114,.958),(x-.24,-.208,.936),(x-.149,-.226,.945)],.003)


def workshop(m):
    proxy(m,(0,0,.458),(2.14,.844,.916))
    proxy(m,(0,.008,1.399),(2.14,.819,.97))
    block(m,'oak',(0,0,.891),(2.14,.844,.054),.024)
    for s in (-1,1):
        x=s*.988
        block(m,'steel',(x,.337,.931),(.057,.055,1.84))
        block(m,'steel',(x,-.337,.453),(.057,.055,.873))
        block(m,'steel',(x,0,.061),(.062,.754,.042))
        for y in (-.337,.337):
            m.rod('seal',(x,y,0),(x,y,.04),.039,10)
        block(m,'dark',(s*.525,0,.783),(.856,.685,.152),.012)
        block(m,'aluminium',(s*.525,-.349,.783),(.405,.03,.028))
        block(m,'aluminium',(x,.093,1.849),(.059,.547,.048))
        extractor(m,s*.49)
        solder(m,s*.49,'robot_cobalt' if s<0 else 'orange')
    block(m,'steel',(0,.332,.523),(1.971,.049,.098))
    block(m,'trim',(0,-.127,1.846),(2.115,.158,.062),.013)
    block(m,'light',(0,-.127,1.811),(2.021,.121,.013))
    if m.lod<2:
        for i in range(3):
            block(m,'aluminium',(0,.354,1.191+.185*i),(1.968,.024,.044))
        for j in range(2):
            for i in range(6):
                x=-.058+.146*i+(-.85 if j==0 else .172)
                block(m,'blue' if i%2 else 'robot_cobalt',(x,.305,1.105),
                      (.138,.077,.086))
                block(m,'white',(x,.265,1.116),(.07,.005,.022))


def build(k):
    x0,y0=xy(234,484)
    for name,draw,offsets in (('walk_runway',runway,(0,)),
                              ('walk_carriage',carriage,(0,PARKED)),
                              ('walk_hook',idle_hook,(PARKED,)),
                              ('walk_mocap',capture,(0,))):
        draw(k.part(name))
        for y in offsets:
            k.place(name,(x0,y0+y,0),group='L1/walk_lab')
    workshop(k.part('control_soldering'))
    k.place('control_soldering',(*xy(221.7,417.5),0),74,'L1/storage')
