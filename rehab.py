"""Room 1140, Neurobionics and rehabilitation. Static kit, metres, +Z up.

Reference views: https://locolab.robotics.umich.edu/contact.html#facilities
and https://audio.robotics.umich.edu/130-rehab-lab.html. The AC-01 plan
locates the two test bays. Dimensions, fittings and poses are estimates.
"""
from math import cos, sin, pi
from geometry import BOX
from seating import chair, proxy, round_box, tube, spindle


def block(m, mat, xyz, size, r=0):
    if r and not m.lod:
        round_box(m, mat, xyz, size, r, min(r*.45,.004), n=2)
    else:
        m.box(mat, xyz, size, solid=False)


def line(m, mat, points, r, n=10):
    tube(m, mat, points, r, (n,6,4)[m.lod])


def treadmill(m):
    # Shallow instrument well with separate returns, side channels and a
    # curved silver hand rail above each of the two belt drives.
    proxy(m,(0,0,.06),(2.44,3.26,.12))
    block(m,'graphite',(0,0,.042),(2.42,3.22,.084))
    for s in (-1,1):
        x=s*.314
        block(m,'charcoal',(x,0,.109),(.618,2.76,.042),.007)
        block(m,'trim',(0,1.497*s,.105),(1.49,.266,.058),.014)
        block(m,'aluminium',(.684*s,0,.104),(.107,2.72,.054))
        block(m,'fin',(.985*s,0,.103),(.47,3.26,.055),.01)
        proxy(m,(s*.69,0,.635),(.067,2.42,1.01))
        points=[(s*.694,y,z) for y,z in [(-1.13,.115),(-1.13,.935),(-1.11,1.024),
                (-1.05,1.087),(-.96,1.11),(.96,1.11),(1.05,1.087),(1.11,1.024),(1.13,.935),(1.13,.115)]]
        line(m,'aluminium',points,.026,16)
        if m.lod==2:continue
        for j in (-1,1):
            block(m,'steel',(.694*s,j*1.13,.14),(.106,.224,.021))
            block(m,'seal',(.976*s,j*1.21,.131),(.16,.028,.004))
            if not m.lod:
                m.rod('steel',(x-.306,j*1.38,.104),(x+.306,j*1.38,.104),.026,16)
                for i in range(7):
                    m.rod('graphite',((.041+i*.094)*s,j*1.48,.132),((.041+i*.094)*s,j*1.48,.136),.006,6)
        block(m,'dark',(s*.31,-1.626,.067),(.22,.009,.033))
    if m.lod<2:
        line(m,'steel',[(-.69,1.,1.11),(-.38,1.,1.11),(.69,1.,1.11)],.02)
        block(m,'black',(.512,1.,1.14),(.13,.1,.067),.012)
        m.rod('cranberry',(.512,1.,1.166),(.512,1.,1.204),.032,12)


def force_lane(m):
    # Separate panels allow contact indexing in a simulator. Collision is
    # continuous at the boundaries, level with the height of the treadmill.
    proxy(m,(0,0,.065),(2.44,3.3,.13))
    block(m,'seal',(0,0,.05),(2.429,3.293,.10))
    for i in range(5):
        y=(i-2)*.66
        for j in (-1,0,1):
            mat='fin' if j or i==2 else ('blue' if i==4 else 'robot_cobalt')
            block(m,mat,(j*.778,y,.114),(.878 if j else .668,.656,.032))
            if j and not m.lod:
                for s in (-1,1):block(m,'seal',(j*1.07,y+.218*s,.13),(.116,.019,.003))
            if not j and not m.lod:
                for x in (-.272,.272):
                    for t in (-.265,.265):
                        m.rod('aluminium',(x,y+t,.128),(x,y+t,.1315),.01,8)
    for s in (-1,1):
        m.beam('steel',(s*1.219,0,.087),(s*1.383,0,.011),3.28,.021,True)


def stewart(m):
    # Two triangles of paired universal joints, angularly offset. This is
    # the exposed pose of the tilt platform for inspecting its six struts.
    for z,mat,w,d,h in ((.057,'dark',2.35,2.34,.114),(.823,'aluminium',2.03,2.04,.096),
                        (.891,'charcoal',1.98,1.99,.044)):
        block(m,mat,(0,0,z),(w,d,h),.09)
    # Taper from the base plate to the smaller deck. A full-height
    # rectangular hull obstructs the aisle at shoulder and knee height.
    plinth=BOX*[2.35,2.34,.914]+[0,0,.457]
    plinth[plinth[:,:,2]>0,:2]*=[2.03/2.35,2.04/2.34]
    m.hulls.append(plinth)
    for i in range(3):
        for s in (-1,1):
            a=2*pi*i/3+s*.17
            b=a+s*(pi/3-.36)
            u=(.973*cos(a),.973*sin(a),.195)
            v=(.838*cos(b),.838*sin(b),.704)
            mid=tuple(x+.628*(y-x) for x,y in zip(u,v))
            m.rod('steel',tuple(x+.5*(y-x) for x,y in zip(u,v)),v,.044,(16,8,5)[m.lod])
            m.rod('blue',u,mid,.082,(24,8,5)[m.lod])
            for x,y,z in (u,v):
                block(m,'graphite',(x,y,z),(.186,.18,.172),.026)
                if not m.lod:
                    m.rod('aluminium',(x-.108,y,z),(x+.108,y,z),.051,14)
            if not m.lod:
                q=lambda f:tuple(x+f*(y-x) for x,y in zip(u,v))
                for f in (.145,.525,.616):m.rod('aluminium',q(f-.021),q(f+.018),.087,18)
                line(m,'seal',[q(.45),(u[0]*1.09,u[1]*1.09,.33),(u[0]*1.11,u[1]*1.11,.113)],.009)
    for s in (-1,1):
        line(m,'steel',[(s*.934,y,z) for y,z in ((-.78,.895),(-.78,1.75),(-.75,1.83),
            (-.68,1.86),(.68,1.86),(.75,1.83),(.78,1.75),(.78,.895))],.024)
        proxy(m,(s*.934,0,1.38),(.048,1.58,.96))
        block(m,'maize',(s*.855,0,.914),(.032,1.92,.003))


def circuit(m):
    # +Y climbs a long ramp to the walkway. Five independent stair treads
    # descend at the far end, below a pair of continuous bent handrails.
    m.beam('charcoal',(0,-4.3,.031),(0,-.6,.916),1.06,.06,True)
    m.box('charcoal',(0,.56,.91),(1.06,2.32,.07))
    for i in range(5):
        y=1.88+.32*i
        z=.945-.1575*(i+1)
        m.box('black',(0,y,z-.026),(1.06,.317,.052))
        block(m,'maize',(0,y+.126,z+.001),(.975,.02,.003))
        if not m.lod:
            block(m,'oak',(0,y+.155,z-.03),(1.02,.013,.024))
            block(m,'steel',(0,y,z-.062),(1.068,.095,.035))
    for s in (-1,1):
        x=s*.54
        points=[(-4.22,1.),(-.6,1.864),(1.61,1.864),(3.35,.973)]
        line(m,'black',[(x,y,z) for y,z in points],.022,12)
        for y,z in ((-4.21,1.),(-2.42,1.435),(-.6,1.864),(.55,1.864),(1.61,1.864),(3.27,1.013)):
            m.beam('black',(x,y,0),(x,y,z),.039,.039)
            if m.lod<2:
                block(m,'dark',(x,y,.016),(.153,.115,.032))
                block(m,'steel',(x,y,z-.24),(.043,.043,.05))
        for (y,z),(v,w) in zip(points,points[1:]):
            m.beam('dark',(x,y,max(.041,z-.983)),(x,v,max(.041,w-.983)),.047,.072)
            m.beam('black',(x,y,z-.588),(x,v,w-.588),.028,.024)
            # Plumb ends match the uprights. A tilted box projects the
            # bottom and top corners beyond the ends of the handrail.
            guard=BOX*[.05,v-y,.913]+[x,(y+v)/2,z-.455]
            guard[:,:,2]+=(BOX[:,:,1]+.5)*(w-z)
            m.hulls.append(guard)
        if m.lod<2:
            for y in [-.5,.55,1.53]:
                m.beam('steel',(x,y,.162),(-x*.92,y,.872),.025,.025)


def capture(m):
    # Cabled perimeter camera bar, overhead travelling tether and task lights.
    for s in (-1,1):
        block(m,'steel',(0,s*6.87,3.31),(8.94,.041,.04))
        block(m,'steel',(s*4.444,0,3.31),(.044,13.712,.04))
        for y in (-6.87,0,6.87):
            block(m,'steel',(s*4.444,y,4.12),(.03,.03,1.64))
        for i in range(6):
            x,y=s*4.444,(i-2.5)*2.57
            block(m,'black',(x,y,3.22),(.078,.066,.182))
            a=(x, y, 3.138)
            b=(x-s*.139,y*.975,3.05)
            m.rod('dark',a,b,.087,(12,7,4)[m.lod])
            if m.lod<2:
                m.rod('black',(x-s*.097,y*.983,3.09),(x-s*.155,y*.972,3.04),.06,12)
                m.rod('screen',(x-s*.144,y*.974,3.046),(x-s*.158,y*.971,3.038),.033,12)
                line(m,'black',[(x-s*.023,y,3.126),(x+.076*s,y,3.16),(x+.091*s,y,3.254),(x,y+.094,3.314)],.008)
        for y in (-5.62,-2.81,0,2.81,5.62):
            x=s*2.055
            for d in (-1.47,1.47):block(m,'steel',(x+d,y,4.66),(.012,.012,.56))
            block(m,'graphite',(x,y,4.369),(3.58,.092,.067))
            block(m,'light',(x,y,4.334),(3.539,.077,.018))
    block(m,'dark',(1,0,4.039),(.119,9.46,.123))
    for y in (-4.6,0,4.6):
        block(m,'steel',(1,y,4.517),(.059,.058,.846))
    block(m,'black',(1,-2.75,3.965),(.148,.237,.164))
    m.rod('maize',(.898,-2.75,3.811),(1.102,-2.75,3.811),.113,16)
    block(m,'seal',(1,-2.75,3.316),(.017,.017,.821))
    line(m,'robot_cobalt',[(1,-2.75,2.922),(1,-2.75,2.75),(1.01,-2.75,2.53),
        (1.051,-2.75,2.494),(1.092,-2.75,2.53),(1.03,-2.75,2.782)],.013)


def monitor(m,x,y,z,w):
    block(m,'black',(x,y,z),(w,.048,w*.605),.012)
    block(m,'screen',(x,y-.024,z+.004),(w-.022,.006,w*.605-.026))
    if m.lod:return
    for j,mat in enumerate(('anodized','maize')):
        points=[]
        for i in range(26):
            t=i/25
            f=sin(4*pi*t+j)
            points.append((x+w*(t-.5)*.875,y-.03,z+w*(.1-j*.19+.051*f+.019*sin(18*t))))
        line(m,mat,points,.002,5)
        block(m,'trim',(x-w*.355,y-.03,z+w*(.172-j*.19)),(w*.16,.002,.006))


def leg(m,x,y,z):
    # Open-source leg on a bench clamp, with a cable loop, actuator drums
    # and a curved leaf foot. Coordinates are relative to the work surface.
    block(m,'black',(x,y,z+.019),(.391,.26,.038),.014)
    block(m,'steel',(x,y+.105,z+.393),(.035,.038,.756))
    block(m,'graphite',(x,y,z+.725),(.065,.215,.041))
    spindle(m,'dark',x,y-.068,[(z+.562,.036),(z+.594,.051),(z+.736,.078),(z+.759,.076)],12 if m.lod else 28)
    m.rod('steel',(x,y-.068,z+.133),(x,y-.068,z+.587),.024,12)
    for h in (.179,.501):
        u=y-.07
        zc=z+h
        n=24 if not m.lod else 8
        block(m,'black',(x,u,zc),(.194,.098,.121),.035)
        m.rod('dark',(x,u-.057,zc),(x,u+.061,zc),.083,n)
        m.rod('aluminium',(x,u-.064,zc),(x,u-.055,zc),.071,n)
        m.rod('blue',(x,u-.071,zc),(x,u-.063,zc),.059,n)
        if not m.lod:
            m.rod('steel',(x,u-.079,zc),(x,u-.066,zc),.021,16)
            for j in range(8):
                a=x+.047*cos(j*pi*.25)
                b=zc+.047*sin(j*pi*.25)
                m.rod('aluminium',(a,u-.074,b),(a,u-.069,b),.004,6)
    block(m,'trim',(x,y-.068,z+.293),(.059,.056,.138),.012)
    for i in range(2):
        line(m,'seal',[(x+.065,y-.095+i*.025,z+.529),(x+.115,y-.095+i*.025,z+.444),
             (x+.11,y-.095+i*.025,z+.348),(x+.058,y-.095+i*.025,z+.239)],.006)
    for (a,b),(c,d) in zip([(-.103,.046),(-.036,.054),(.116,.057)], [(-.036,.054),(.116,.057),(.179,.04)]):
        m.beam('black',(x+a,y-.069,z+b),(x+c,y-.069,z+d),.075,.011)
    m.beam('dark',(x-.052,y-.069,z+.05),(x+.01,y-.069,z+.138),.055,.027)


def cart(m, fitting):
    proxy(m,(0,0,.517),(.83,.534,1.034))
    proxy(m,(0,0,1.396),(.569,.31,.756))
    for x in (-.363,.363):
        for y in (-.219,.219):
            m.rod('seal',(x-.021,y,.051),(x+.021,y,.051),.051,(16,8,4)[m.lod])
            if m.lod<2:
                m.rod('steel',(x-.025,y,.051),(x+.025,y,.051),.024,10)
                block(m,'steel',(x,y,.107),(.024,.029,.076))
            block(m,'aluminium',(x,y,.558),(.034,.032,.927))
    for i,z in enumerate((.165,.561,1.003)):
        block(m,'dark',(0,0,z),(.816,.53,.04),.014)
        if i<2:
            block(m,'trim',(0,0,z+.116),(.638,.428,.194),.02)
            block(m,'graphite',(0,-.218,z+.138),(.603,.018,.138))
            for x in (-.188,0,.188):
                block(m,'black',(x,-.229,z+.138),(.135,.008,.055))
                block(m,'display',(x,-.234,z+.138),(.088,.004,.029))
                if not m.lod:
                    for j in (-1,0,1):
                        a=x+j*.041
                        m.rod('steel',(a,-.252,z+.079),(a,-.22,z+.079),.012,10)
    line(m,'steel',[(.357,y,z) for y,z in ((-.217,1.02),(-.217,1.13),(-.19,1.16),
          (.19,1.16),(.217,1.13),(.217,1.02))],.015)
    if fitting:leg(m,0,.04,1.023)
    else:
        monitor(m,0,.094,1.393,.552)
        block(m,'steel',(0,.124,1.22),(.046,.033,.46))
        block(m,'black',(0,-.113,1.038),(.395,.146,.03),.017)
        if not m.lod:
            for i in range(4):
                for j in range(12):
                    block(m,'graphite',((j-5.5)*.03,-.113+(i-1.5)*.031,1.057),(.026,.026,.009))
            line(m,'seal',[(0,.113,1.372),(.28,.26,1.255),(.371,.31,.45),(.23,.195,.36)],.007)


def bench(m, kind):
    # Maple-topped frames. The back rails support parts bins along the
    # opaque walls only, leaving the view to the atrium unobstructed.
    back = kind in ('analysis','stock')
    block(m,'oak',(0,0,.878),(2.08,.852,.049),.016)
    proxy(m,(0,0,.449),(2.08,.852,.898))
    for x in (-.945,.945):
        for y in (-.343,.343):
            block(m,'trim',(x,y,.435),(.065,.065,.87))
            block(m,'black',(x,y,.016),(.077,.077,.032))
        block(m,'steel',(x,0,.202),(.073,.737,.06))
        if back:
            block(m,'aluminium',(x,.39,1.79),(.039,.046,1.84))
    block(m,'trim',(0,.343,.435),(1.94,.045,.079))
    block(m,'steel',(0,-.327,.826),(2.,.04,.072))
    if back:
        proxy(m,(0,.226,1.795),(2.04,.355,1.815))
        for j in (0,1):
            z=2.047+j*.312
            block(m,'trim',(0,.203,z),(2.063,.374,.03))
            for i in range(6):
                x=(i-2.5)*.326
                block(m,'graphite' if (i+j)%4 else 'blue',(x,.2,z+.102),(.302,.311,.177))
                if m.lod<2:
                    block(m,'aluminium',(x,.2,z+.196),(.316,.328,.027))
                    block(m,'white',(x,.044,z+.114),(.124,.008,.073))
                    block(m,'teal',(x,.039,z+.111),(.081,.004,.018))
    else:
        proxy(m,(0,0,1.27),(2.04,.691,.758))
    # Rack power supply and a set of pull-out drawers.
    block(m,'graphite',(-.64,0,.462),(.494,.698,.763),.014)
    for i in range(5):
        z=.166+.144*i
        block(m,'aluminium',(-.64,-.359,z),(.469,.027,.137))
        if m.lod<2:block(m,'dark',(-.64,-.382,z+.032),(.329,.03,.02))
    block(m,'trim',(-.734,.02,1.04),(.431,.395,.276),.023)
    block(m,'dark',(-.743,-.18,1.041),(.349,.014,.209))
    block(m,'screen',(-.79,-.189,1.038),(.212,.008,.149))
    if not m.lod:
        for a in (-.645,-.598):
            for j,c in enumerate(('dark','cranberry','aluminium','aluminium')):
                z=.971+j*.045
                m.rod(c,(a,-.184,z),(a,-.208,z),.016,10)
        for j,c in enumerate(('teal','display','white')):
            block(m,c,(-.795,-.194,1.079-j*.04),(.123-.027*j,.005,.012))
    if not m.lod:
        # Stacked instrument trays and patch leads tucked behind the supply.
        for i,col in enumerate(('robot_cobalt','dark','teal')):
            block(m,col,(-.746,.051,1.189+.022*i),(.293,.16,.021),.014)
            block(m,'white',(-.823,-.029,1.191+.022*i),(.084,.003,.009))
        for i,col in enumerate(('black','cranberry')):
            line(m,col,[(-.645+.047*i,-.199,.97),(-.645+.047*i,-.234,.948),
                (-.585+.085*i,-.274,.909),(-.464+.067*i,-.239,.91),
                (-.406+.059*i,-.019,.911),(-.33+.074*i,.159,.91),(-.167+i*.018,.222,.922)],.0045)
        for i in range(3):
            block(m,'trim',(-.333,-.195,.913+.015*i),(.157,.214,.014),.01)
            block(m,'graphite',(-.333,-.194,.92+.015*i),(.159,.218,.003))
    if kind=='stock':
        leg(m,.1,0,.902)
        for i,c in enumerate(('dark','steel','blue')):
            x=.52+.18*i
            m.rod(c,(x,.121,.977),(x,-.12,.977),.075,16)
            m.rod('aluminium',(x,-.169,.977),(x,-.078,.977),.021,12)
    elif kind=='dyno':
        block(m,'black',(.204,0,.926),(1.237,.649,.048),.023)
        for i,x in enumerate((-.292,-.036,.218,.448,.679)):
            block(m,'steel',(x,0,1.071),(.043,.231,.247))
            block(m,'aluminium',(x,0,.966),(.149,.346,.035))
            m.rod(('graphite','steel','orange','blue','graphite')[i],(x-.065,0,1.136),
                  (x+.065,0,1.136),.083,24 if not m.lod else 8)
            if not m.lod:
                for s in (-1,1):
                    m.rod('trim',(x+.061*s,0,1.136),(x+.08*s,0,1.136),.053,16)
                    m.rod('seal',(x+.069*s,0,1.136),(x+.083*s,0,1.136),.044,16)
                line(m,'cranberry' if i%2 else 'black',[(x,.066,1.157),(x+.073,.165,1.19),
                    (x+.116,.218,1.046),(x+.021,.241,.956),(x-.127,.24,.957)],.006)
        m.rod('aluminium',(-.36,0,1.136),(.785,0,1.136),.029,16)
    else:
        monitor(m,.25,.142,1.316,.689)
        block(m,'seal',(.25,.176,1.096),(.048,.048,.384))
        block(m,'black',(.25,.148,.917),(.349,.226,.029),.021)
        block(m,'dark',(.215,-.21,.916),(.454,.166,.029),.017)
        block(m,'graphite',(.603,-.208,.923),(.067,.12,.045),.023)
        if not m.lod:
            for j in range(4):
                block(m,'black',(.212,-.269+.039*j,.931),(.406,.027,.008))
            line(m,'seal',[(.593,-.165,.928),(.679,.001,.916),(.669,.204,.92),(.236,.271,.915),(.236,.163,1.284)],.005)


def recovery(m):
    # Storage for training aids, a graduated rack and blue folding mats,
    # seen at the stair end of the published ambulation circuit photo.
    proxy(m,(0,0,1.006),(2.2,.63,2.012))
    block(m,'black',(-.55,0,1.013),(1.054,.536,2.025),.026)
    for x in (-.793,-.307):
        block(m,'dark',(x,-.27,1.027),(.479,.031,1.899),.005)
        for z in (.202,.272,1.774,1.844):
            block(m,'seal',(x,-.29,z),(.283,.012,.015))
        block(m,'aluminium',(-.55+(x+.55)*.21,-.319,1.06),(.022,.075,.128))
    for i in range(2):
        x=.736+i*.166
        block(m,'fabric_blue' if i else 'robot_cobalt',(x,.005,.801),(.164,.6,1.602),.049)
        for z in (.277,.904,1.384):
            block(m,'blue',(x,-.296,z),(.126,.017,.056))
    block(m,'trim',(.291,0,.044),(.531,.58,.087),.02)
    block(m,'graphite',(.29,.169,.721),(.246,.08,1.31))
    for i,mat in enumerate(('blue','teal','green','orange','maize','cranberry','graphite')):
        z=.177+i*.177
        d=.063-.004*i
        m.rod('steel',(.29,.177,z),(.29,-.15,z),.024,8)
        for j in (-1,1):
            x=.29+j*.132
            m.rod(mat,(x-.048,-.149,z),(x+.048,-.149,z),d,12)
        m.rod(mat,(.18,-.149,z),(.40,-.149,z),.026,8)


def stool(m):
    proxy(m,(0,0,.506),(.538,.561,1.012))
    if not m.lod:
        chair(m,0,0,1,'graphite',True)
        return
    block(m,'graphite',(0,0,.431),(.451,.415,.071))
    block(m,'fabric',(0,-.195,.759),(.414,.055,.455))
    block(m,'black',(0,-.167,.47),(.045,.072,.35))
    m.rod('dark',(0,0,.078),(0,0,.429),.054,6)
    for i in range(5):
        a=2*pi*i/5
        m.beam('graphite',(0,0,.118),(.277*cos(a),.277*sin(a),.031),.047,.061)


def build(k):
    root='L1/rooms/1140/'
    for name,fn,x,y in (
        ('split_tread',treadmill,23.76,5.02),
        ('force_lane',force_lane,23.76,8.32),
        ('stewart',stewart,23.76,11.48),
        ('gait_circuit',circuit,21.08,7.86),
        ('capture',capture,22.73,7.77)
    ):
        m=k.part('rehab_'+name)
        fn(m)
        k.place(m.name,(x,y,0),0,root+'fixed')
    for kind,poses in (
        ('stock',((18.63,4.1,90),(18.63,11.72,90))),
        ('analysis',((18.63,6.24,90),(26.84,3.52,-90),(26.84,5.66,-90),(26.84,7.8,-90))),
        ('dyno',((20.48,.69,180),)),
        ('controls',((22.62,.69,180),(24.76,.69,180)))
    ):
        m=k.part('rehab_'+kind)
        bench(m,kind)
        for x,y,angle in poses:k.place(m.name,(x,y,0),angle,root+'fixed')
    recovery(k.part('rehab_recovery'))
    k.place('rehab_recovery',(26.87,12.03,0),-90,root+'fixed')
    stool(k.part('rehab_task_chair'))
    for x,y,angle in ((19.59,6.24,88),(25.89,3.45,-92),(25.89,6.25,-98),
                      (20.47,1.68,174),(22.3,1.74,169),(24.47,1.67,192)):
        k.place('rehab_task_chair',(x,y,0),angle,root+'fixed')
    for fitting,x,y,angle in ((True,19.35,2.05,0),(False,25.5,8.5,90)):
        m=k.part('rehab_'+('fitting_cart' if fitting else 'signal_cart'))
        cart(m,fitting)
        k.place(m.name,(x,y,0),angle,root+'movable')
