"""Reconfigurable teaching furniture and static robotics studies in actual metres.
The robot designs are illustrative. See rooms/README.md for evidence by room.
"""
from math import cos,sin,pi
from geometry import rot, BOX
from lab_robots import cover, shaft, lens, joint
from furniture import desk, seat, computer
from seating import proxy, tube, outlet


def block(m,c,p,d,r=0):
    if r and not m.lod:
        cover(m,c,p,d,r)
    else:
        m.box(c,p,d,solid=False)


def pair(m,lab=False):
    # The origin is halfway between the back of the chairs and front of desk.
    desk(m,0,.26,1.34,.61,'oak' if lab else 'white',.753,'steel')
    for x in (-.337,.337):
        seat(m,x,-.235,1,'blue' if lab else 'graphite')
        if not m.lod:
            for s in (-1,1):
                m.rod('black',(x+s*.177,-.39,.029),(x+s*.177,-.36,.029),.029)
    if not m.lod:
        outlet(m,0,.457,.753)
    proxy(m,(0,-.255,.433),(1.18,.562,.866))
    if lab:
        computer(m,-.333,.348,.753)
        block(m,'teal',(.326,.24,.756),(.53,.456,.006))
        # Educational two-wheel robot on the anti-static mat.
        x=.337
        for y in (.133,.338):
            for a in (-1,1):
                m.rod('steel',(x+a*.064,y,.781),(x+a*.064,y,.896),.006,8)
        for h,c in ((.802,'graphite'),(.889,'blue')):
            block(m,c,(x,.233,h),(.17,.242,.012),.024)
        for s in (-1,1):
            m.rod('black',(x+s*.073,.236,.814),(x+s*.103,.236,.814),.055,16)
            m.rod('maize',(x+s*.101,.236,.814),(x+s*.109,.236,.814),.033,16)
        m.rod('dark',(x,.255,.892),(x,.255,.94),.046,16)
        if not m.lod:
            block(m,'anodized',(x,.164,.905),(.114,.058,.023))
            for i in range(5):
                block(m,'aluminium',(x-.042+i*.02,.143,.919),(.008,.019,.012))
            tube(m,'orange',[(x-.044,.16,.918),(x-.033,.18,.96),
                (x+.02,.24,.964),(x+.02,.26,.939)],.003)
            proxy(m,(-.33,.34,1.01),(.55,.12,.51))


def lecture(m):
    # Write-on glass panels, sliding join, projection screen, AV console and mic.
    small=m.name=='lecture_compact'
    for x in ((0,2.45) if small else (-2.45,0,2.45)):
        block(m,'satin',(x,.03,1.57),(2.445,.092,1.64),.022)
        block(m,'white',(x,-.025,1.57),(2.4,.026,1.585))
        block(m,'aluminium',(x,-.1,.774),(2.412,.171,.024))
        if not m.lod:
            for j,c in enumerate(('black','robot_cobalt','cranberry')):
                a=x-.5+j*.168
                m.rod('trim',(a,-.12,.795),(a+.1,-.12,.795),.009)
                m.rod(c,(a+.1,-.12,.795),(a+.127,-.12,.795),.01)
    block(m,'dark',(0,-.145,2.103),(3.196,.058,1.828),.03)
    block(m,'trim',(0,-.182,2.103),(3.125,.025,1.758))
    block(m,'blue',(0,-.198,2.815),(3.125,.008,.335))
    block(m,'maize',(0,-.198,1.293),(3.125,.008,.083))
    for x in (-1.38,1.38):
        m.rod('aluminium',(x,.03,2.372),(x,.03,3.08),.029)
    block(m,'white',(0,-.063,3.097),(3.33,.284,.122),.029)
    proxy(m,(1.04 if small else 0,-.046,1.94),(5.28 if small else 7.345,.3,2.345))
    x=2.64 if small else -2.64
    block(m,'dark',(x,-1.02,.529),(.902,.548,1.058),.062)
    block(m,'oak',(x,-1.312,.561),(.931,.062,.956),.036)
    block(m,'trim',(x,-1.028,1.077),(1.084,.71,.047),.037)
    proxy(m,(x,-1.028,.55),(1.084,.71,1.1))
    if m.lod<2:
        block(m,'black',(x,-1.12,1.282),(.494,.046,.315),.015)
        block(m,'screen',(x,-1.093,1.282),(.458,.012,.28))
        block(m,'steel',(x,-1.137,1.16),(.071,.05,.12))
        tube(m,'black',[(x+.359,-1.25,1.1),(x+.359,-1.25,1.37),
                        (x+.309,-1.208,1.46),(x+.18,-1.1,1.52)],.008)
        m.rod('graphite',(x+.18,-1.1,1.52),(x+.133,-1.06,1.543),.018)


def cart(m):
    """Wheeled multicamera imaging rig with chart, sliding rail and folding tripod."""
    for s in (-1,1):
        for t in (-1,1):
            x,y=s*.478,t*.31
            m.rod('black',(x-.02,y,.06),(x+.02,y,.06),.06,16)
            m.rod('aluminium',(x,y,.06),(x,y,.171),.019)
    block(m,'steel',(0,0,.165),(1.147,.798,.066),.035)
    block(m,'black',(0,.184,.649),(.856,.081,.925),.022)
    for i in range(8):
        for j in range(8):
            if (i+j)%2==0:
                block(m,'white',((i-3.5)*.098,.14,.649+(j-3.5)*.098),(.098,.009,.098))
    for x in (-.436,.436):
        m.rod('aluminium',(x,.179,.172),(x,.179,1.227),.019,12)
    block(m,'dark',(0,.17,1.225),(1.065,.086,.054))
    for x in (-.354,0,.354):
        block(m,'graphite',(x,.128,1.283),(.131,.107,.086),.016)
        lens(m,x,.068,1.285,.039)
        if not m.lod:
            block(m,'anodized',(x,.123,1.331),(.058,.058,.012))
            tube(m,'black',[(x,.177,1.295),(x,.324,1.287),
                 (x,.322,.561),(x,.254,.441),(x,.231,.22)],.006)
    proxy(m,(0,0,.668),(1.147,.798,1.336))


def arm(m):
    """Manipulation table. Two rotary shoulders, cast links and opposing fingers."""
    desk(m,0,0,2.104,1.074,'satin',.831,'graphite')
    block(m,'graphite',(0,0,.855),(1.71,.81,.048),.031)
    if not m.lod:
        for i in range(17):
            for j in range(8):
                x,y=(i-8)*.096,(j-3.5)*.096
                m.rod('steel',(x,y,.878),(x,y,.881),.009,8)
    for s in (-1,1):
        x=s*.667
        m.rod('black',(x,.12,.879),(x,.12,.96),.137,20)
        pts=[(x,.12,.936),(x,.125,1.187),(s*.804,.027,1.619),
             (s*.409,-.102,1.536),(s*.194,-.163,1.335),(s*.194,-.163,1.192)]
        for j,(p,q) in enumerate(zip(pts,pts[1:])):
            a=.097-.011*j
            if m.lod:
                m.rod('white',p,q,a,8)
            else:
                shaft(m,'white',p,q,[(0,a),(.27,a*1.04),(.74,.83*a),(.96,a),(1,.94*a)])
            joint(m,q,s,a*1.09,a*.96,'graphite','aluminium')
        x,y,z=pts[-1]
        block(m,'black',(x,y,z-.068),(.15,.08,.052),.013)
        for dx in (-.052,.052):
            block(m,'aluminium',(x+dx,y,z-.139),(.018,.052,.11))
        if not m.lod:
            tube(m,'black',[(x*.99,-.105,1.234),(s*.399,.045,1.593),
                  (s*.819,.147,1.68),(s*.834,.214,1.58),(s*.695,.268,1.03),(s*.666,.21,.949)],.009)
    for j,c in enumerate(('robot_cobalt','maize','orange','green')):
        block(m,c,((j-1.5)*.113,-.163,.923),(.088,.088,.088),.006)
    proxy(m,(0,0,1.309),(1.9,.691,.947))


def vehicle(m):
    """Low wheeled research platform with tread, outboard hubs and a sensor mast."""
    for s in (-1,1):
        for y in (-.348,.348):
            x=s*.416
            m.rod('black',(x-.076,y,.159),(x+.076,y,.159),.151,24)
            m.rod('steel',(x-.078,y,.159),(x+.078,y,.159),.092,18)
            m.rod('graphite',(x-.083,y,.159),(x+.083,y,.159),.064,18)
            if not m.lod:
                for i in range(24):
                    a=2*pi*i/24
                    q=rot(15*i)
                    m.add('dark',(BOX*[.018,.024,.151])@q.T[:,[2,0,1]]+[x,y+.15*cos(a),.159+.15*sin(a)])
                    if i%4==0:
                        p=(x+s*.083,y+.046*cos(a),.159+.046*sin(a))
                        m.rod('steel',p,(p[0]+s*.008,p[1],p[2]),.008,8)
    block(m,'black',(0,0,.226),(.741,1.163,.139),.054)
    block(m,'maize',(0,0,.352),(.717,1.081,.152),.091)
    block(m,'graphite',(0,0,.438),(.664,.987,.044),.041)
    for x in (-.253,.253):
        block(m,'light',(x,-.542,.358),(.133,.022,.057),.017)
        block(m,'aluminium',(x,.036,.575),(.046,.055,.242))
    block(m,'steel',(0,.036,.691),(.642,.13,.031),.028)
    block(m,'blue',(0,-.015,.74),(.47,.071,.07),.023)
    for x in (-.18,.18):
        lens(m,x,-.057,.741,.028)
    for z,r,h,c in ((.728,.099,.063,'graphite'),(.8,.087,.084,'screen'),(.85,.091,.021,'anodized')):
        m.rod(c,(0,.075,z-h/2),(0,.075,z+h/2),r,24)
    if not m.lod:
        for i in range(9):
            block(m,'black',(-.16+i*.04,-.546,.359),(.017,.022,.092))
        for s in (-1,1):
            m.rod('dark',(s*.221,.405,.46),(s*.221,.405,.843),.009)
            tube(m,'black',[(s*.25,.08,.701),(s*.25,.158,.68),(s*.25,.158,.51),
                 (s*.219,.27,.472),(s*.151,.331,.449)],.007)
    proxy(m,(0,0,.23),(1.,1.16,.46))
    proxy(m,(0,.122,.65),(.636,.6,.426))


def submersible(m):
    """Underwater research sled and twin buoyancy packs on a service cradle."""
    for x in (-.764,.764):
        for y in (-.336,.336):
            block(m,'steel',(x,y,.33),(.057,.057,.66))
        block(m,'dark',(x,0,.66),(.087,.804,.089))
    block(m,'aluminium',(0,0,.419),(1.571,.05,.075))
    for s in (-1,1):
        y=s*.271
        block(m,'orange',(0,y,1.31),(1.49,.277,.214),.087)
        for x in (-.57,0,.57):
            block(m,'anodized',(x,y,1.02),(.046,.045,.649))
            block(m,'dark',(x,y,1.309),(.036,.289,.228),.045)
        m.rod('steel',(-.813,y,.858),(.807,y,.858),.127,24)
        for x in (-.71,.09,.71):
            m.rod('black',(x-.017,y,.858),(x+.017,y,.858),.139,24)
        block(m,'anodized',(0,y,.72),(1.692,.047,.055))
        if not m.lod:
            for x in (-.5,.5):
                shaft(m,'black',(x,y,.984),(x,y,1.212),[(0,.093),(.2,.125),(.91,.125),(1,.11)])
                m.rod('steel',(x,y,1.209),(x,y,1.221),.087,16)
            tube(m,'black',[(-.821,y,.86),(-.897,y,.834),(-.91,y,.922),
                 (-.718,y,1.09),(-.465,y,1.05),(-.413,y,.951)],.016)
    block(m,'maize',(0,0,1.212),(.856,.538,.061),.017)
    block(m,'dark',(.641,0,1.003),(.199,.396,.155),.029)
    proxy(m,(0,0,.71),(1.84,.85,1.43))


def build(k):
    for name,draw in [('class_pair',pair),('lab_pair',lambda m:pair(m,True)),('lecture_wall',lecture),('lecture_compact',lecture),
                      ('vision_rig',cart),('manipulation_cell',arm),('research_rover',vehicle),
                      ('field_submersible',submersible)]:
        draw(k.part(name))


def overhead(m,top):
    """Twin suspended LED runs, acoustic baffles and a ceiling cable track."""
    for side in (-1,1):
        x=side*.826
        bottom=top-.73
        for y in (-1.85,1.85):
            m.rod('aluminium',(x,y,bottom),(x,y,top),.008,8)
            block(m,'satin',(x,y,top-.022),(.092,.092,.044))
        block(m,'graphite',(x,0,bottom),( .128,4.32,.1),.014)
        block(m,'light',(x,0,bottom-.056),(.109,4.293,.017))
        if m.lod<2:
            for y in (-1.17,1.17):
                block(m,'trim',(.45*x,y,top-.235),(.672,2.24,.094),.022)
                for t in (-1,1):
                    block(m,'steel',(.45*x,y+t*.858,top-.094),(.109,.039,.188))
            block(m,'steel',(x,0,top-.028),(.077,4.28,.056))


def displays(m):
    # Articulated brackets under the screens, horizontal extrusion between them.
    for x in (-1.518,1.518):
        block(m,'graphite',(x,.121,2.414),(.561,.198,.448))
        block(m,'black',(x,0,2.414),(2.16,.094,1.237),.031)
        block(m,'screen',(x,-.051,2.414),(2.102,.018,1.177))
        block(m,'teal',(x+.93,-.057,1.808),(.043,.012,.009))
    proxy(m,(0,.061,2.414),(5.196,.298,1.237))
