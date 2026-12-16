"""Detailed furniture components. Dimensions in metres, Z up.

Contours are lofted in local frames so that a full tabletop or seat skin is a
single closed solid. The lower LOD footprints are retained for collision.
"""
from math import cos, sin, pi
import numpy as np
from geometry import BOX

TAU = 2*pi


def proxy(m, center, size):
    m.hulls.append(BOX * size + center)


class Frame:
    """Orthogonal or mapped frame shared by a chair or upholstered cushion."""
    def __init__(self, m, xyz=(0,0,0), axes=None, warp=None):
        self.m, self.xyz, self.axes, self.warp = m, xyz, axes, warp

    def add(self, mat, t):
        t = np.asarray(t, dtype=float)
        if self.warp is not None:
            t = self.warp(t)
        if self.axes is not None:
            t = t @ self.axes
        self.m.add(mat,t+self.xyz)

    def block(self, mat, xyz, size):
        self.add(mat, BOX*size + xyz)


def loft(m, mat, rings, closed=False):
    """Join CCW rings from back to front, including planar or crowned caps."""
    v = np.array(rings)
    if closed:
        v=np.concatenate([v,v[:1]])
    # Draw the side strips in a consistent winding from lower to upper ring.
    a,b = v[:-1],v[1:]
    c,d = np.roll(b,-1,axis=1),np.roll(a,-1,axis=1)
    low,high = v[0],v[-1]
    t = [np.stack((a,d,c),axis=2).reshape(-1,3,3),np.stack((a,c,b),axis=2).reshape(-1,3,3)]
    for ring in (() if closed else (low[::-1],high)):
        mid = np.broadcast_to(ring.mean(axis=0),ring.shape)
        t.append(np.stack((mid,ring,np.roll(ring,-1,axis=0)),axis=1))
    m.add(mat,np.concatenate(t))


def profile(w,d,r,n=3,extra=0):
    """Rounded rectangular profile with optional samples across long spans."""
    p=[]
    r=min(w*.499,d*.499,r)
    for j,(i,k) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for s in range(n+1):
            t=(j+s/n)*pi/2
            p.append([i*(w*.5-r)+r*cos(t), k*(d*.5-r)+r*sin(t)])
        for l in range(1,extra+1):
            f=1-2*l/(extra+1)
            p.append([i*(w*.5-r)*f,k*d*.5] if j%2==0 else [i*w*.5,k*(d*.5-r)*f])
    return np.array(p)


def round_box(m,mat,xyz,size,r,b,n=3,extra=0,crown=0.,flat_caps=False):
    """Corner radius r in plan and smaller bevel b around both edges."""
    w,d,h=size
    b=min(b,.48*h,.45*w,.45*d)
    p=profile(w,d,r,n,extra)
    # Vary cross-section offsets so the bevel has the same width on a long panel.
    inner=profile(w-2*b,d-2*b,max(.001,r-b),n,extra)
    rings=[]
    for z,inset in [(-h/2,1),(-h/2+.293*b,.293),(-h/2+b,0),
                    (h/2-b,0),(h/2-.293*b,.293),(h/2,1)]:
        rings.append(np.column_stack((p+(inner-p)*inset,np.full(len(p),z)))+xyz)
    if flat_caps:
        # Confine the bevel's interpolated normals to a narrow rim. Otherwise
        # specular reflections run from the curved edge across the entire top.
        assert not crown and b>0
        rim=min(.002,.5*b,.2*(min(w,d)-2*b))
        inset=profile(w-2*(b+rim),d-2*(b+rim),max(.0005,r-b-rim),n,extra)
        rings.insert(0,np.column_stack((inset,np.full(len(p),-h/2)))+xyz)
        rings.append(np.column_stack((inset,np.full(len(p),h/2)))+xyz)
    if crown:
        rings.append(np.column_stack((inner*.72,np.full(len(p),h/2+.7*crown)))+xyz)
        rings.append(np.column_stack((inner*.38,np.full(len(p),h/2+crown)))+xyz)
    loft(m,mat,rings)


def spindle(m, mat, x,y, section, n=20):
    uv=np.array([(cos(i*TAU/n),sin(i*TAU/n),0) for i in range(n)])
    loft(m,mat,[uv*r+[x,y,z] for z,r in section])


def tube(m,mat,points,r,n=8):
    """Parallel-transport a cross-section through bends with soft mitres."""
    points=np.asarray(points,dtype=float)
    radii=[r]*len(points) if np.isscalar(r) else r
    tangent=np.diff(points,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    tangent=np.vstack((tangent[0],tangent[1:]+tangent[:-1],tangent[-1]))
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    u=np.eye(3)[np.argmin(np.abs(tangent[0]))]
    rings=[]
    t=np.arange(n)*TAU/n
    for center,v,rad in zip(points,tangent,radii):
        u=u-v*np.dot(u,v)
        u/=np.linalg.norm(u)
        rings.append(center+rad*(np.outer(np.cos(t),u)+np.outer(np.sin(t),np.cross(v,u))))
    loft(m,mat,rings)


def shell(m,mat,xyz,w,d,thick,warp,n=2,extra=2):
    """A curved, rolled-edge molded shell including the interior of the cup."""
    p=profile(w,d,.056,n,extra)
    rings=[]
    for f,z in ((.978,-.5),(1,-.26),(1,.29),(.98,.5),(.65,.5),(.33,.5)):
        x,y=p.T*f
        a,b,c=warp(x,y,z*thick)
        rings.append(np.stack((a,b,c),axis=1)+xyz)
    # Rear of the shell follows the same curve as its face.
    for f in (.65,.33):
        x,y=p.T*f
        a,b,c=warp(x,y,-.5*thick)
        rings.insert(0,np.stack((a,b,c),axis=1)+xyz)
    loft(m,mat,rings)


def chair(m,x,y,direction,colour,swivel=False):
    c=Frame(m,(x,y,0),np.diag([direction,direction,1]))
    if swivel:
        task_chair(c)
        return
    cafe=colour in ('white','trim')
    finish='oak' if cafe else 'graphite'
    def scoop(a,b,z):
        return a*(1+.16*b),b,z+.017*(a/.22)**2-.023*(b/.218)**3
    def back(a,b,z):
        return a*(1+.18*b),.14*b+.046*(a/.219)**2-.009*(b/.155)**2+z,-b
    shell(c,colour,(0,0,.454),.456,.431,.022,scoop,3 if cafe else 2)
    shell(c,colour,(0,-.246,.704),.436,.309,.022,back,3 if cafe else 2)
    for s in (-1,1):
        # Twin stiles sit behind the molded back panel. The steel shoe
        # wraps below the seat and meets the round-section seat rail.
        tube(c,'graphite',[(s*.126,.114,.438),(s*.133,-.174,.454),
                          (s*.147,-.207,.49),(s*.153,-.226,.604),
                          (s*.153,-.243,.751)],.012,8)
        for z in (.596,.726):
            y0=-.246-.14*(z-.704)+.046*(.153/.219)**2-.009*((z-.704)/.155)**2
            tube(c,'steel',[(s*.153,y0-.024,z),(s*.153,y0+.013,z)],.006,6)
        if cafe:
            for f in (-1,1):
                tube(c,'oak',[(s*.211,f*.204,.008),(s*.212,f*.202,.024),
                              (s*.154,f*.132,.351),(s*.145,f*.127,.427)],
                     (.012,.014,.024,.022),10)
                spindle(c,'black',s*.211,f*.204,[(0,.011),(.013,.013)],8)
            tube(c,'oak',[(s*.147,-.141,.391),(s*.147,.139,.391)],.026)
        else:
            # One continuous U-shaped powder-coated steel sled per side.
            tube(c,finish,[(s*.152,-.154,.447),(s*.19,-.188,.055),
                           (s*.189,-.181,.021),(s*.189,-.151,.014),
                           (s*.189,.154,.014),(s*.189,.18,.023),
                           (s*.189,.187,.053),(s*.152,.132,.431)],.011,7)
            for f in (-1,1):
                c.block('black',(s*.189,f*.121,.009),(.028,.038,.018))
    for f in (-1,1):
        tube(c,'dark',[(-.168,f*.129,.427-f*.004),(.168,f*.129,.427-f*.004)],.014)


def task_chair(c):
    """Five-arm cast base with paired wheels, padded pan and lumbar flexure."""
    for j in range(5):
        t=TAU*j/5+pi/2
        u,v=cos(t),sin(t)
        foot=Frame(c,axes=np.array([[u,v,0],[-v,u,0],[0,0,1]]))
        tube(foot,'graphite',[(.027,0,.146),(.095,0,.138),(.235,0,.093),(.264,0,.087)],
             (.026,.023,.018,.018),8)
        spindle(foot,'dark',.259,0,[(.035,.015),(.089,.016)],8)
        for s in (-1,1):
            tube(foot,'black',[(.271,s*.006,.031),(.271,s*.022,.031)],.031,16)
            tube(foot,'graphite',[(.271,s*.021,.031),(.271,s*.024,.031)],.016,8)
    spindle(c,'graphite',0,0,[(.082,.039),(.121,.049),(.163,.046),(.181,.032),(.26,.032)],14)
    spindle(c,'aluminium',0,0,[(.257,.022),(.373,.022)],14)
    round_box(c,'dark',(0,0,.383),(.316,.316,.048),.048,.012,2)
    round_box(c,'graphite',(0,-.004,.406),(.447,.436,.046),.071,.016,3)
    round_box(c,'fabric',(0,.006,.451),(.459,.446,.075),.075,.031,4,crown=.011)
    # Backrest splay, lumbar bow and secondary upholstered membrane.
    def lumbar(a,b,z):
        return a*(.925-.46*b+.85*b*b),z+.047*(a/.224)**2+.035*np.cos(b*12)+.142*b,-b
    shell(c,'graphite',(0,-.247,.777),.451,.471,.033,lumbar,4,4)
    shell(c,'fabric',(0,-.226,.777),.392,.431,.017,lumbar,4,4)
    tube(c,'graphite',[(0,-.103,.375),(0,-.208,.392),(0,-.247,.436),(0,-.279,.523),
                        (0,-.286,.582),(0,-.234,.638)],.027,10)
    tube(c,'aluminium',[(-.141,-.227,.643),(0,-.237,.641),(.141,-.227,.643)],.013)
    for s in (-1,1):
        tube(c,'graphite',[(s*.134,0,.385),(s*.222,0,.385),(s*.249,-.012,.419),
                           (s*.252,-.04,.486),(s*.252,-.041,.642)],.014)
        round_box(c,'black',(s*.252,-.026,.645),(.062,.242,.031),.028,.012,2)
    tube(c,'aluminium',[(.138,.077,.386),(.212,.077,.349)],.006)
    tube(c,'graphite',[(.202,.077,.353),(.233,.077,.349)],.011)


def desk(m,x,y,w,d,top,height,legs):
    """Laminated work surface, post collars, steel frame and screw-in feet."""
    c=Frame(m,(x,y,0))
    proxy(m,(x,y,height-.023),(w,d,.046))
    round_box(c,top,(0,0,height-.020),(w,d,.04),.026,.004,4)
    round_box(c,'graphite',(0,0,height-.043),(w-.027,d-.027,.006),.018,.002,2)
    ax,ay=w/2-.078,d/2-.088
    for s in (-1,1):
        c.block(legs,(s*ax,0,height-.073),(.068,2*ay+.057,.054))
        c.block('graphite',(0,s*ay*.63,height-.074),(2*ax,.035,.053))
        for f in (-1,1):
            a,b=s*ax,f*ay
            spindle(c,'black',a,b,[(0,.025),(.005,.029),(.017,.029),(.019,.019)],8)
            spindle(c,'steel',a,b,[(.018,.014),(.031,.014)],8)
            spindle(c,legs,a,b,[(.028,.024),(.031,.026),(height-.108,.026),
                                (height-.106,.03),(height-.093,.03)],12)
            tube(c,'steel',[(a+.031*s,b,height-.073),(a+.037*s,b,height-.073)],.008,6)


def outlet(m,x,y,z):
    """Recessed power strip with a pair of circular sockets."""
    round_box(m,'graphite',(x,y,z+.004),(.237,.075,.009),.015,.003,2)
    for s in (-1,1):
        a=x+s*.071
        spindle(m,'aluminium',a,y,[(z+.008,.026),(z+.011,.024)],12)
        spindle(m,'dark',a,y,[(z+.010,.019),(z+.012,.019)],12)
    for i in (-1,1):
        m.box('black',(x,y+i*.011,z+.009),(.021,.008,.003),solid=False)


def workstation(m,x,y,z):
    """Tilt stand, rounded display housing, peripherals and desktop."""
    c=Frame(m,(x,y,z))
    # Screen front toward the user at -Y. The tabletop axis is local +Z.
    monitor=Frame(c,(0,0,.31),np.array([[1,0,0],[0,.084,.99647],[0,-.99647,.084]]))
    round_box(c,'black',(0,.015,.008),(.233,.154,.016),.03,.006)
    round_box(c,'aluminium',(0,.046,.139),(.067,.028,.254),.01,.003,2)
    round_box(monitor,'graphite',(0,0,-.018),(.341,.185,.046),.036,.017,2)
    round_box(monitor,'dark',(0,0,.011),(.556,.339,.029),.014,.005,3)
    monitor.block('screen',(0,.004,.026),(.536,.31,.003))
    monitor.block('teal',(.245,-.157,.026),(.009,.002,.003))
    # A small abstract plot on the screen with a side panel of status rows.
    for i,w in enumerate((.119,.072,.092,.085,.057)):
        monitor.block('teal' if i else 'white',(-.246+w/2,.125-.023*i,.028),(w,.006,.002))
    for i,h in enumerate((2,5,6,2,3,4,6,5,4,3,6,9,10,9,8,9)):
        monitor.block('teal',(-.081+i*.02,.005*h-.106,.028),(.012,.01*h,.002))
    round_box(c,'graphite',(0,-.276,.008),(.407,.137,.016),.011,.004,2)
    for row in range(5):
        for j in range(14):
            if row==0 and 3<=j<8:
                continue
            space=row==0 and j==8
            width=.151 if space else .021
            center=-.18+.026*j-(.065 if space else 0)
            c.block('black',(center,-.324+.024*row,.019),(width,.02,.008))
    round_box(c,'dark',(.275,-.261,.013),(.064,.102,.026),.03,.011,4,crown=.011)
    c.block('graphite',(.275,-.235,.034),(.006,.017,.008))


def hardcover(m,x,y,z,colour,angle=0,w=.14,d=.196,h=.032):
    t=angle*pi/180
    c=Frame(m,(x,y,z),np.array([[cos(t),sin(t),0],[-sin(t),cos(t),0],[0,0,1]]))
    c.block('white',(0,0,h/2),(w-.007,d-.01,h-.005))
    c.block(colour,(-w/2+.002,0,h/2),(.005,d,h))
    for k in (.0015,h-.0015):
        c.block(colour,(0,0,k),(w,d,.003))
    c.block('trim',(0,.27*d,h),(.63*w,.007,.002))


def pedestal(m,x,y,top,r,pair=True):
    spindle(m,'steel',x,y,[(0,.251),(.004,.262),(.022,.262),(.029,.25),
                             (.036,.087),(.045,.064),(.052,.053)],32)
    spindle(m,'aluminium',x,y,[(.033,.049),(.061,.046),(.074,.041),
                               (top-.077,.041),(top-.054,.099),(top-.036,.114)],24)
    mat='white' if top>.7 else 'oak'
    if pair:
        spindle(m,mat,x,y,[(top-.039,r-.018),(top-.029,r-.003),
                            (top-.024,r),(top-.005,r),(top-.001,r-.002),(top,r-.006)],56)
    else:
        round_box(m,mat,(x,y,top-.0195),(1.094,.885,.039),.094,.006,7)


def cafe_table(m,pair):
    proxy(m,(0,0,.369),(.078,.078,.738))
    pedestal(m,0,0,.752,.46,pair)
    for s in (-1,1):
        for i in ((0,) if pair else (-1,1)):
            chair(m,i*.273,-s*.642,s,'white' if pair else 'trim')
    # Tapered travel cup with lid and sleeve.
    spindle(m,'white',.101,.11,[(.752,.032),(.756,.034),(.86,.046)],24)
    spindle(m,'oak',.101,.11,[(.78,.039),(.831,.045)],24)
    spindle(m,'dark',.101,.11,[(.858,.048),(.863,.048),(.865,.044),(.873,.042),
                              (.874,.039),(.871,.036)],24)
    hardcover(m,-.109,-.061,.752,'blue',12)


def cushion(m,xyz,size,mat,bulge=.018):
    """Crowned upholstery with a matching welt cord above the side seam."""
    w,d,h=size
    c=Frame(m,xyz)
    r=min(.064,w*.22,d*.22)
    round_box(c,mat,(0,0,0),size,r,.39*h,5,3,crown=bulge)
    path=profile(w-.002,d-.002,r,6)
    # A continuous closed cord. Orient each radial section outward in XY.
    tangent=np.roll(path,-1,axis=0)-np.roll(path,1,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    outward=tangent[:,::-1]*[1,-1]
    theta=np.arange(6)*TAU/6
    xy=path[:,None,:]+outward[:,None,:]*(.0026*np.cos(theta))[None,:,None]
    z=np.broadcast_to(.183*h-.0026*np.sin(theta),xy.shape[:2])
    loft(c,mat,np.dstack((xy,z)),closed=True)


def lounge(m):
    """Twin low-profile sofas with sprung pads, welt seams and throw cushions."""
    for side in (-1,1):
        proxy(m,(0,side*.981,.234),(1.725,.682,.412))
        c=Frame(m,(0,.981*side,0),np.diag([-side,-side,1]))
        round_box(c,'fabric',(0,0,.234),(1.725,.69,.219),.065,.037,5)
        for s in (-1,1):
            for f in (-1,1):
                tube(c,'oak',[(s*.792,f*.286,.006),(s*.792,f*.286,.021),
                              (s*.759,f*.259,.145)],(.018,.021,.036),12)
                spindle(c,'graphite',s*.792,f*.286,[(0,.017),(.009,.017)],12)
            round_box(c,'fabric',(s*.808,.026,.441),(.146,.613,.372),.057,.043,
                      5,2,crown=.008)
            cushion(c,(s*.367,.068,.397),(.724,.571,.114),'fabric_teal')
            # The rotated frame puts the crown toward the sitter.
            back=Frame(c,(s*.364,-.261,.603),
                       np.array([[1,0,0],[0,.187,-.98236],[0,.98236,.187]]))
            cushion(back,(0,0,0),(.728,.54,.166),'fabric',.023)
            throw=Frame(c,(s*.547,-.088,.608),
                        np.array([[1,0,0],[0,.31,-.95074],[0,.95074,.31]]))
            def pinch(p):
                a,b,z=p.transpose(2,0,1)
                return np.stack([a*(1+.12*(b/.16)**2),b*(1+.11*(a/.15)**2),
                                 z*(1-.23*(a/.15)**2-.18*(b/.16)**2)],axis=-1)
            cushion(Frame(throw,warp=pinch),(0,0,0),(.277,.299,.118),
                    'fabric_maize' if s<0 else 'fabric_blue',.034)
    round_box(m,'oak',(0,0,.389),(1.059,.537,.048),.152,.011,8)
    round_box(m,'graphite',(0,0,.02),(.72,.324,.04),.133,.011,7)
    round_box(m,'graphite',(0,0,.191),(.643,.216,.361),.098,.011,6)
    hardcover(m,-.171,0,.413,'teal',-8,w=.25,d=.314,h=.021)


def crescent(m):
    for j in range(5):
        t=(j-2)*.174
        def bend(p):
            angle=t+p[...,0]/3.48
            r=3.48-p[...,1]
            return np.stack([r*np.sin(angle),3.48-r*np.cos(angle),p[...,2]],axis=-1)
        c=Frame(m,warp=bend)
        m.box('graphite',(3.48*sin(t),3.48-3.48*cos(t),.066),(.578,.597,.132),yaw=t*180/pi)
        round_box(c,'fabric',(0,-.012,.238),(.599,.733,.277),.046,.021,4,4)
        cushion(c,(0,.083,.412),(.595,.591,.088),'fabric',.012)
        back=Frame(c,(0,-.298,.60),np.array([[1,0,0],[0,.164,-.98646],[0,.98646,.164]]))
        cushion(back,(0,0,0),(.594,.492,.171),'fabric')
    pedestal(m,.17,1.048,.445,.415)


def oak_slab(m,xyz,size):
    proxy(m,xyz,size)
    round_box(m,'oak',xyz,size,.027,.005,4)


def mobile_file(m):
    """Slim lacquered drawer pedestal, file drawer, two shallow trays and lock."""
    c=Frame(m,(.526,0,0))
    c.block('graphite',(0,0,.029),(.311,.514,.058))
    round_box(c,'trim',(0,0,.347),(.337,.562,.592),.013,.004,2)
    c.block('graphite',(0,-.281,.351),(.319,.005,.569))
    for lower,upper in ((.069,.329),(.334,.481),(.486,.631)):
        c.block('white',(0,-.29,(upper+lower)/2),(.314,.017,upper-lower))
        tube(c,'aluminium',[(x,y,upper-.046) for x,y in
             ((-.071,-.297),(-.071,-.323),(-.064,-.331),
              (.064,-.331),(.071,-.323),(.071,-.297))],.006)
    tube(c,'steel',[(.132,-.296,.6),(.132,-.302,.6)],.011,10)
    c.block('dark',(.132,-.302,.6),(.002,.001,.011))


def laptop(m):
    """Thin laptop with offset hinge, recessed touchpad and sculpted bezel."""
    # Local -Y points toward the user.
    c=Frame(m,(.59,.169,.759),np.diag([-1,-1,1]))
    round_box(c,'aluminium',(0,0,.008),(.337,.247,.016),.014,.004,3)
    c.block('trim',(0,-.066,.016),(.134,.085,.001))
    for j in range(5):
        for i in range(14):
            c.block('black',(-.13975+i*.0215,-.006+.022*j,.017),(.019,.019,.003))
    tube(c,'graphite',[(-.139,.116,.014),(.139,.116,.014)],.009,12)
    lid=Frame(c,(0,.137,.116),np.array([[1,0,0],[0,.196,.98060],[0,-.98060,.196]]))
    round_box(lid,'aluminium',(0,0,0),(.337,.214,.01),.014,.003,3)
    lid.block('black',(0,0,.005),(.332,.208,.003))
    lid.block('screen',(0,0,.007),(.318,.191,.002))
    for j,w in enumerate((.12,.16,.091,.073,.112)):
        lid.block('teal' if j else 'white',(-.136+w/2,.069-.012*j,.008),(w,.003,.001))


def espresso(m):
    """Countertop machine in brushed steel with two brewing heads and cup rail."""
    c=Frame(m,(-1.653,-.021,1.042))
    round_box(c,'steel',(0,0,.034),(1.065,.528,.068),.031,.009)
    round_box(c,'black',(0,-.084,.248),(1.028,.32,.407),.032,.012)
    round_box(c,'steel',(0,0,.417),(1.065,.532,.189),.048,.016,5)
    c.block('dark',(0,.266,.423),(.945,.006,.117))
    for i in range(28):
        c.block('black',(-.459+i*.034,.17,.068),(.014,.139,.002))
    for s in (-1,1):
        a=.206*s
        spindle(c,'steel',a,.184,[(.244,.027),(.264,.029),(.282,.059),(.324,.059)],20)
        tube(c,'graphite',[(a,.196,.292),(a+s*.104,.259,.292),
                           (a+s*.198,.316,.292)],(.012,.019,.016),10)
        for j in (-1,0,1):
            x=a+.064*j
            tube(c,'aluminium',[(x,.267,.42),(x,.279,.42)],.018,14)
            tube(c,'teal',[(x,.278,.42),(x,.28,.42)],.011,14)
    for j in range(3):
        for i in range(3):
            z=.511+.077*j
            colour='orange' if j==1 else 'white'
            x=-.28+i*.135
            spindle(c,colour,x,.049,[(z,.047),(z+.005,.047),(z+.075,.034),(z+.08,.031)],18)
            tube(c,colour,[(x+.038,.049,z+.017),(x+.065,.049,z+.022),
                           (x+.065,.049,z+.05),(x+.03,.049,z+.057)],.006,8)


def pastries(m):
    """Two shelves of wood trays with a row of baked rolls and buns."""
    for i in range(6):
        for j,z in enumerate((1.047,1.361)):
            x=.701+i*.329
            round_box(m,'oak',(x,0,z+.008),(.282,.356,.016),.032,.005,2)
            colour='maize' if i%3==0 else 'oak'
            for y in (-.077,.077):
                if (i+j)%2:
                    round_box(m,colour,(x,y,z+.053),(.197,.103,.076),.047,.036,3,crown=.017)
                else:
                    for s in (-1,1):
                        spindle(m,colour,x+s*.061,y,[(z+.014,.039),(z+.036,.057),
                                (z+.062,.056),(z+.079,.034),(z+.084,.02)],12)
