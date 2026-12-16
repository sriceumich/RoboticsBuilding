"""Static ground vehicles for the McNeil and garage labs, in local metres.

Based on the university lab photos. Mechanical layouts and dimensions
are visual estimates. Both modules face -Y with contact at Z zero.
"""
from math import atan2, cos, sin, pi
import numpy as np
from geometry import BOX
from seating import loft, proxy, spindle, tube
from lab_robots import cover, shaft

TAU=2*pi


def case(m,mat,center,size,r=0):
    if r and not m.lod:
        cover(m,mat,center,size,r)
    else:
        m.box(mat,center,size,solid=False)


def spring(m,a,b,r,wire,turns):
    """Suspension link with piston rod, boots and compression spring."""
    a,b=np.asarray(a),np.asarray(b)
    v=b-a
    if m.lod:
        m.rod('steel',a,b,r,6)
        return
    w=v/np.linalg.norm(v)
    u=np.cross(w,[0,1,0])
    u=u/np.linalg.norm(u)
    n=np.cross(w,u)
    m.rod('steel',a,b,r*.39,10)
    shaft(m,'dark',a,b,[(.04,r*1.14),(.14,r*1.14),(.15,r*.61),(.55,r*.61)],12)
    shaft(m,'graphite',a,b,[(.791,r*.78),(.807,r*1.24),(.93,r*1.24)],12)
    cable=[a+(.106+.724*t)*v+r*(cos(TAU*turns*t)*u+sin(TAU*turns*t)*n)
           for t in np.linspace(0,1,turns*10+1)]
    tube(m,'aluminium',cable,wire,6)


def track_outline(lod):
    """Offsets around the four roller centres. Each corner is tangent to both runs."""
    corners=np.array([[-.32,.16],[.32,.16],[.204,.392],[-.204,.392]])
    normals=[]
    for a,b in zip(corners,np.roll(corners,-1,axis=0)):
        dy,dz=b-a
        normals.append(atan2(-dy,dz))
    points=[]
    for i,center in enumerate(corners):
        a=normals[i-1]
        b=normals[i]
        while a>=b:a-=TAU
        for t in np.linspace(a,b,(9,5,3)[lod]):
            points.append((center,np.array((cos(t),sin(t)))))
    return points


def tread(m,center,axes,size):
    # Rounded corners leave an occasional lug slightly proud of the
    # straight contact run. Seat each pad without deforming its profile.
    triangles=BOX*size@axes+center
    triangles[:,:,2]-=min(0.,triangles[:,:,2].min())
    m.add('black',triangles)


def track_belt(m,x,y):
    curve=track_outline(m.lod)
    # Belt and flanges are one closed annular extrusion. Outer and inner
    # radii share the same corner centres so the rubber stays constant.
    shape=[(-.115,.118),(-.112,.132),(.112,.132),(.115,.118),(.115,.102),(-.115,.102)]
    rings=[]
    for offset,r in shape:
        rings.append([(x+offset,dy+y,dz) for dy,dz in (p+r*n for p,n in curve)])
    loft(m,'seal',rings,closed=True)
    if m.lod==2:
        case(m,'seal',(x,y,.022),(.214,.644,.044))
        return
    points=np.array([p+.132*n for p,n in curve])
    ds=np.roll(points,-1,axis=0)-points
    lengths=np.linalg.norm(ds,axis=1)
    cumulative=np.r_[0.,lengths.cumsum()]
    count=34 if m.lod==0 else 24
    for distance in (np.arange(count)+.5)*cumulative[-1]/count:
        idx=np.searchsorted(cumulative,distance)-1
        tangent=ds[idx]/lengths[idx]
        dy,dz=points[idx]+(distance-cumulative[idx])*tangent
        normal=np.array([0,tangent[1],-tangent[0]])
        roll=np.array([0,*tangent])
        center=np.array([x,y+dy,dz])+.011*normal
        if m.lod:
            axes=np.array([[-1,0,0],roll,normal])
            tread(m,center,axes,[.218,.046,.034])
        else:
            # Paired diagonal pads, with a narrow centre drainage gap.
            for s in (-1,1):
                side=np.array([1.,0,0])
                a=s*.284
                axes=np.array([-cos(a)*side+sin(a)*roll,sin(a)*side+cos(a)*roll,normal])
                tread(m,center+s*.059*side,axes,[.109,.032,.034])


def pod(m,s,d):
    x,y=s*.681,d*.551
    proxy(m,(x,y,.273),(.257,.957,.546))
    track_belt(m,x,y)
    # Articulated lower bogie, upper axle and diagonal coilovers.
    case(m,'dark',(x,y,.176),(.184,.676,.074))
    m.rod('steel',(s*.337,y,.36),(s*.725,y,.36),.076,(18,8,5)[m.lod])
    for j in (-1,1):
        m.beam('graphite',(x,y+j*.323,.16),(x,y+j*.197,.403),.135,.052)
        m.beam('dark',(x,y+j*.199,.393),(x,y,.18),.11,.056)
        spring(m,(x+s*.069,y+j*.216,.201),(x+s*.072,y+j*.061,.373),.029,.005,6)
    for t,z,r in ((-.32,.16,.103),(-.108,.16,.102),(.108,.16,.102),
                  (.32,.16,.103),(-.204,.392,.103),(.204,.392,.103)):
        w=y+t
        n=(24,10,6)[m.lod]
        m.rod('charcoal',(x-.099,w,z),(x+.099,w,z),r,n)
        m.rod('graphite',(x+s*.094,w,z),(x+s*.106,w,z),r*.79,n)
        if m.lod==2:continue
        m.rod('steel',(x+s*.102,w,z),(x+s*.113,w,z),r*.58,n)
        m.rod('dark',(x+s*.11,w,z),(x+s*.126,w,z),r*.37,n)
        if m.lod:continue
        m.rod('graphite',(x-s*.097,w,z),(x-s*.108,w,z),.074,16)
        m.rod('steel',(x-s*.103,w,z),(x-s*.115,w,z),.037,12)
        m.rod('steel',(x+s*.121,w,z),(x+s*.133,w,z),.014,6)
        for i in range(5):
            a=i*TAU/5
            b=w+.046*cos(a)
            h=z+.046*sin(a)
            m.rod('seal',(x+s*.108,b,h),(x+s*.117,b,h),.006,6)


def crawler(m):
    proxy(m,(0,0,.569),(1.097,1.981,.632))
    case(m,'black',(0,0,.405),(.908,1.566,.342),.072)
    case(m,'dark',(0,0,.587),(1.048,1.841,.166),.046)
    # Chamfered central bonnet, narrowing in two steps at the nose.
    hood=[]
    for z,w,front,back in ((.624,.761,-.995,.929),(.719,.785,-.973,.931),
                           (.792,.733,-.789,.912),(.811,.698,-.681,.826)):
        hood.append([(w*.5,front+.14,z),(w*.5,back-.05,z),(w*.41,back,z),
                     (-w*.41,back,z),(-w*.5,back-.05,z),(-w*.5,front+.14,z),
                     (-w*.363,front,z),(w*.363,front,z)])
    loft(m,'black',hood)
    case(m,'graphite',(0,.098,.814),(.541,1.071,.021),.024)
    case(m,'dark',(0,-.963,.588),(.715,.097,.147),.019)
    case(m,'graphite',(0,.953,.587),(.71,.11,.164),.02)
    for s in (-1,1):
        for d in (-1,1):
            pod(m,s,d)
            # Stepped yellow bodywork above each independent track pod.
            case(m,'maize',(s*.459,d*.472,.681),(.271,.921,.228),.035)
            case(m,'maize',(s*.453,d*.385,.824),(.201,.745,.091),.024)
            case(m,'dark',(s*.459,d*.471,.563),(.292,.922,.038),.012)
            x,y=s*.444,d*.632
            n=(16,8,5)[m.lod]
            spindle(m,'black',x,y,[(.863,.046),(.887,.046),(.899,.024),(.946,.021)],n)
            spindle(m,'white',x,y,[(.944,.014),(1.53,.012),(1.639,.01),(1.646,.007)],n)
            if m.lod<2:
                for j in range(4):
                    a=.144+j*.171
                    m.rod('dark',(s*.578,d*a,.733),(s*.603,d*a,.733),.014,8)
                    m.rod('graphite',(s*.514,d*a,.867),(s*.514,d*a,.877),.009,6)
            if not m.lod:
                m.rod('steel',(x,y,.898),(x,y,.926),.026,16)
                case(m,'graphite',(s*.595,d*.491,.65),(.01,.311,.049),.003)
                for j in range(8):
                    case(m,'seal',(s*.602,d*(.365+j*.036),.651),(.009,.012,.035))
                tube(m,'black',[(s*.445,d*r,z) for r,z in ((.18,.858),(.18,.924),
                     (.193,.937),(.353,.937),(.366,.924),(.366,.858))],.014,12)
        case(m,'graphite',(s*.192,-.994,.675),(.191,.044,.095),.01)
        case(m,'light',(s*.192,-1.017,.675),(.146,.009,.065),.003)
        case(m,'cranberry',(s*.221,1.01,.62),(.109,.016,.051),.005)
        if m.lod:
            for d in (-1,1):
                m.beam('steel',(s*.316,d*.956,.562),(s*.316,d*1.061,.501),.024,.025)
        else:
            for i in range(5):
                case(m,'steel',(s*(.144+i*.024),-1.022,.676),(.003,.003,.058))
            for d in (-1,1):
                tube(m,'steel',[(s*.316,y*d,z) for y,z in ((.95,.526),(1.014,.476),
                    (1.054,.489),(1.061,.528),(1.014,.572),(.968,.574))],.014,10)
            for k in range(3):
                case(m,'dark',(s*.462,-.934,.703-.032*k),(.149,.009,.012))
    if m.lod<2:
        case(m,'dark',(0,.594,.829),(.53,.173,.05),.016)
        for j in range(12):
            case(m,'seal',((j-5.5)*.04,.591,.854),(.023,.126,.005))
        for j in range(6):
            case(m,'black',(0,-1.014,.55+.012*j),(.45,.012,.007))
    if not m.lod:
        for x in (-.209,.209):
            for i in range(6):
                m.rod('steel',(x,i*.126-.367,.82),(x,i*.126-.367,.829),.009,6)


def tyre(m,x,y,s):
    n=(24,12,8)[m.lod]
    z=.067
    if m.lod:
        m.rod('black',(x-.026,y,z),(x+.026,y,z),z,n)
    else:
        shaft(m,'seal',(x-.026,y,z),(x+.026,y,z),[(0,.05),(.075,.058),
              (.19,.061),(.81,.061),(.925,.058),(1,.05)],n)
        for j in range(18):
            for i in range(-1,2):
                a=(j+.34*abs(i))*TAU/18
                axes=np.array([[1.,0,0],[0,cos(a),sin(a)],[0,-sin(a),cos(a)]])
                center=(x+i*.017,y-.063*sin(a),z+.063*cos(a))
                tread(m,center,axes,[.014,.013,.008])
    m.rod('cranberry',(x+s*.022,y,z),(x+s*.029,y,z),.041,n)
    if m.lod==2:return
    m.rod('black',(x+s*.028,y,z),(x+s*.031,y,z),.035,n)
    m.rod('cranberry',(x+s*.03,y,z),(x+s*.034,y,z),.015,n)
    if m.lod:return
    for j in range(7):
        a=j*TAU/7
        m.beam('cranberry',(x+s*.032,y+.009*cos(a),z+.009*sin(a)),
               (x+s*.029,y+.038*cos(a),z+.038*sin(a)),.008,.007)
    m.rod('aluminium',(x+s*.033,y,z),(x+s*.037,y,z),.007,6)


def car(m,x,scanner):
    proxy(m,(x,0,.073),(.357,.491,.146))
    proxy(m,(x,.06,.188),(.194,.262,.147))
    # Tapered chassis plate and a broad curved foam nose.
    case(m,'dark',(x,0,.063),(.176,.389,.019),.019)
    case(m,'graphite',(x,.21,.079),(.209,.058,.05),.012)
    layers=[]
    for z in (.041,.073):
        layers.append([(x+a,b,z) for a,b in ((-.108,-.174),(-.139,-.217),(-.132,-.226),(-.079,-.239),
            (.079,-.239),(.132,-.226),(.139,-.217),(.108,-.174))])
    loft(m,'seal',layers)
    for j in (-1,1):
        y=j*.148
        case(m,'graphite',(x,y,.103),(.124,.051,.073),.014)
        case(m,'anodized',(x,y,.144),(.21,.019,.018),.005)
        for s in (-1,1):
            if not m.lod:
                m.beam('graphite',(x+s*.068,y+j*.022,.069),(x+s*.075,y-j*.006,.14),.016,.021)
                m.rod('steel',(x+s*.073,y+j*.014,.117),(x+s*.073,y+j*.028,.117),.006,8)
            cx=x+s*.143
            tyre(m,cx,y,s)
            m.rod('steel',(x+s*.057,y,.067),(cx,y,.067),.009,8)
            for d in (-1,1):
                m.beam('black',(x+s*.041,y+d*.047,.063),(cx-s*.022,y+d*.008,.057),.015,.012)
            spring(m,(x+s*.111,y-j*.011,.065),(x+s*.071,y-j*.009,.151),.009,.0017,5)
            u=x+s*.079
            v=j*.109
            m.rod('anodized',(u,v,.067),(u,v,.168),.006,10)
            if not m.lod:m.rod('aluminium',(u,v,.166),(u,v,.174),.004,6)
        case(m,'graphite',(x,j*.106,.165),(.182,.023,.011))
        m.beam('dark',(x+j*.081,-.109,.165),(x-j*.081,.109,.165),.017,.008)
        case(m,'black',(x+j*.08,.004,.167),(.015,.205,.012))
    if not m.lod:
        case(m,'dark',(x,-.175,.101),(.091,.011,.051),.004)
        for i in range(6):
            case(m,'seal',(x+(i-2.5)*.012,-.181,.101),(.006,.006,.034))
        for s in (-1,1):
            tube(m,'black',[(x+s*.064,-.134,.119),(x+s*.053,-.107,.169),
                (x+s*.043,-.07,.184),(x+s*.031,-.042,.18),(x+s*.025,-.021,.138)],.003,6)
            m.rod('anodized',(x+s*.051,-.152,.131),(x+s*.051,-.152,.159),.007,8)
            for j in (-1,1):
                u,v=x+s*.071,.011+j*.062
                m.rod('steel',(u,v,.069),(u,v,.121),.004,6)
    # Controller on stand-offs, header pins, Ethernet jack and leads.
    case(m,'blue',(x,.012,.111),(.163,.154,.011),.006)
    case(m,'green',(x,-.011,.124),(.119,.089,.008))
    case(m,'black',(x+.016,-.011,.139),(.069,.056,.028),.005)
    if m.lod<2:
        for i in range(5):case(m,'steel',(x+.002+i*.009,-.011,.154),(.003,.053,.009))
        for i in range(3):
            case(m,'aluminium',(x-.055,-.04+i*.029,.136),(.034,.022,.016))
            case(m,'seal',(x-.073,-.04+i*.029,.137),(.005,.017,.01))
        for i,c in enumerate(('orange','cranberry','black')):
            y=-.057-.011*i
            tube(m,c,[(x+.044,y,.116),(x+.067,y,.14),(x+.081,y,.161),
                 (x+.098,y,.139),(x+.096,y-.013,.097),(x+.058,y-.035,.072)],.0026,6)
    # Two different rear sensor racks, the second with a simple registration
    # target. The checker corners are illustrative and encode no identifiers.
    case(m,'dark',(x,.141,.168),(.117,.089,.032),.009)
    if scanner:
        n=(28,12,8)[m.lod]
        spindle(m,'black',x,.139,[(.183,.044),(.194,.047),(.202,.046),(.248,.046)],n)
        spindle(m,'screen',x,.139,[(.205,.047),(.236,.047)],n)
        spindle(m,'aluminium',x,.139,[(.246,.047),(.253,.046),(.257,.041)],n)
    else:
        case(m,'black',(x,.14,.228),(.105,.094,.095),.008)
        for s in (-1,1):
            case(m,'white',(x,.14+s*.047,.228),(.077,.004,.077))
            for i in (-1,1):
                case(m,'black',(x+i*.017,.14+s*.049,.228+i*.017),(.033,.003,.033))
    spindle(m,'graphite',x-.079,.098,[(.161,.012),(.185,.012),(.198,.008)],8)
    tube(m,'black',[(x-.079,.098,.193),(x-.079,.103,.28),(x-.078,.11,.357)],.0027,8)
    if not m.lod:
        for d in (-1,1):
            for s in (-1,1):
                m.rod('aluminium',(x+s*.074,d*.182,.068),(x+s*.074,d*.182,.084),.006,6)
        for i in range(9):
            case(m,'maize',(x-.028+i*.006,-.052,.13),(.0025,.004,.006))


def build(k):
    crawler(k.part('garage_tracks'))
    p=k.part('walk_rc_pair')
    car(p,-.247,True)
    car(p,.247,False)
