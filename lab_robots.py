"""Walk Lab instruments, in metres. Static, closed solids for the showcase tier.

The McNeil (120) and Perception (240) audio tour photographs inform the
biped and mobile arm. The quadrupeds follow the visitor's floor photos.
These are visual studies, not manufacturer CAD or kinematic specifications.
"""
from math import sin,cos,pi
import numpy as np
import shapely as sh
from geometry import Part
from seating import Frame, tube, spindle, profile, loft, round_box


def cover(m,c,p,d,r=.018):
    # Leave a measurable flat between opposing fillets for metric importers.
    r=min(r,.4*min(d[:2]))
    round_box(m,c,p,d,r,min(.45*r,.38*min(d)),3)


def shell(m,c,profiles):
    """Horizontal sections specified by height, width, depth, corner, Y offset."""
    rings=[]
    for z,w,d,r,y in profiles:
        xy=profile(w,d,r,5)
        rings.append(np.column_stack((xy,np.full(len(xy),z)))+[0,y,0])
    loft(m,c,rings)


def shaft(m,c,a,b,sections,n=16):
    """Turned profile about the line through a and b."""
    a,b=np.array(a),np.array(b)
    tube(m,c,[a+t*(b-a) for t,r in sections],[r for t,r in sections],n)


def joint(m,p,side,r,depth,case='aluminium',cap='black'):
    """Outboard drive housing, proud bearing race and recessed fasteners."""
    x,y,z=p
    def end(t):return (x+t*side*depth,y,z)
    shaft(m,case,end(-1),end(1),[(0,.87*r),(.14,r),(.83,r),(1,.86*r)],20)
    m.rod('steel',end(.99),end(1.06),.78*r,20)
    shaft(m,cap,end(1.05),end(1.16),[(0,.72*r),(.6,.72*r),(1,.66*r)],18)
    for t in (pi/4,3*pi/4,5*pi/4,7*pi/4):
        ofs=np.array([0,.56*r*sin(t),.56*r*cos(t)])
        m.rod('steel',end(1.15)+ofs,end(1.18)+ofs,r*.055,6)


def lens(m,x,y,z,r):
    for c,a,b,k in [('black',.18,-.12,1),('steel',-.12,-.16,.82),
                                    ('screen',-.16,-.21,.73),('black',-.21,-.24,.42)]:
        m.rod(c,(x,y+a*r,z),(x,y+b*r,z),k*r,16)


def monogram(m,x,y,z,scale):
    """Maize campus letter on the lab's equipment."""
    for s in (-1,1):
        for a,b,w,h in ((.39,0,.26,.68),(.395,.34,.48,.18),(.39,-.34,.47,.18)):
            m.box('maize',(x+s*a*scale,y,z+b*scale),(w*scale,.003,h*scale),solid=False)
        m.beam('maize',(x+s*.306*scale,y-.0003,z+.338*scale),
               (x-s*.069*scale,y-.0003,z-.077*scale),.003,.218*scale)


def lettering(m):
    # Condensed lettering on the flat area of the chest. Work in glyph units
    # until the final transform to keep the stroke outlines well conditioned.
    strokes={
        'R':[[(0,0),(0,8),(2,8),(3,7),(3,5),(2,4),(0,4)],[(1,4),(3,0)]],
        'O':[[(0,1),(0,7),(1,8),(2,8),(3,7),(3,1),(2,0),(1,0),(0,1)]],
        'B':[[(0,0),(0,8),(2,8),(3,7),(3,5),(2,4),(3,3),(3,1),(2,0),(0,0)],[(0,4),(2,4)]],
        'T':[[(0,8),(3,8)],[(1.5,8),(1.5,0)]],
        'I':[[(1.5,8),(1.5,0)]],
        'C':[[(3,6),(3,7),(2,8),(1,8),(0,7),(0,1),(1,0),(2,0),(3,1),(3,2)]],
        'S':[[(3,6),(3,7),(2,8),(1,8),(0,7),(0,5),(1,4),(2,4),(3,3),(3,1),(2,0),(1,0),(0,1),(0,2)]]}
    for i,char in enumerate('ROBOTICS'):
        shape=sh.MultiLineString(strokes[char]).buffer(.38,join_style='mitre',cap_style='flat')
        glyph=Part('letter',0)
        glyph.plate('white',shape,0,1,False)
        for v in glyph.faces['white']:
            m.add('white',v[:,:,[0,2,1]]*[.00325,-.0028,.0044]+[-.024+i*.016,-.122,1.182])


def biped(m):
    # Silver shoulder yoke over the tapered navy fairing and exposed pelvis.
    shell(m,'blue',[(.904,.22,.193,.05,0),(.931,.23,.198,.05,0),
          (1.19,.315,.246,.058,0),(1.298,.34,.246,.054,0),(1.34,.288,.2,.041,0)])
    shell(m,'aluminium',[(1.259,.39,.082,.039,0),(1.31,.417,.221,.04,0),
          (1.345,.37,.248,.038,0),(1.36,.304,.22,.027,0)])
    cover(m,'steel',(0,0,.884),(.20,.163,.128),.045)
    cover(m,'aluminium',(0,0,1.357),(.195,.269,.028))
    spindle(m,'steel',0,0,[(1.36,.079),(1.39,.075),(1.475,.075),(1.482,.07)],32)
    spindle(m,'screen',0,0,[(1.399,.076),(1.451,.076)],32)
    lens(m,0,-.122,1.268,.015)
    monogram(m,-.073,-.1235,1.199,.046)
    lettering(m)
    m.box('white',(-.035,-.124,1.199),(.003,.003,.055),solid=False)
    for j in range(7):
        m.box('graphite',(0,.116,1.129+j*.023),(.143,.018,.008),solid=False)
    for s in (-1,1):
        # Offset knee, rear hock and the outboard carbon pushrod on each leg.
        hip=(s*.135,0,.864)
        knee=(s*.134,-.132+s*.068,.553)
        ankle=(s*.135,.068+s*.15,.232)
        toe=(s*.135,.166*s,.044)
        joint(m,hip,s,.093,.063,'graphite','steel')
        joint(m,knee,s,.064,.046)
        joint(m,ankle,s,.04,.031)
        joint(m,toe,s,.03,.023,'steel')
        shaft(m,'blue',hip,knee,[(0,.049),(.23,.059),(.37,.068),(.81,.044),(1,.034)])
        shaft(m,'aluminium',knee,ankle,[(0,.042),(.18,.043),(.29,.029),(.84,.018),(1,.025)])
        shaft(m,'steel',ankle,toe,[(0,.026),(.2,.02),(.78,.012),(1,.021)])
        for d in (-1,1):
            a,b,c=[np.add(p,(s*.028,d*.017,0)) for p in (knee,ankle,toe)]
            tube(m,'black',[a,b],.006)
            tube(m,'aluminium',[b,c],.006)
        tube(m,'black',[(s*.095,.059,.988),(s*.158,.103,.984),
             (s*.19,.13,.969),(s*.199,.133,.925),(s*.19,.076,.862)],.009)
        cover(m,'seal',(toe[0],toe[1]-.043,.006),(.078,.19,.012))
        cover(m,'aluminium',(toe[0],toe[1]-.043,.019),(.076,.186,.019))
        shoulder=(s*.21,0,1.304)
        elbow=(s*.332,.047+s*.068,1.054)
        wrist=(s*.351,-.145+s*.19,.756)
        joint(m,shoulder,s,.075,.048,'blue','blue')
        joint(m,elbow,s,.04,.033,'dark')
        shaft(m,'blue',shoulder,elbow,[(0,.034),(.21,.051),(.37,.054),(.7,.039),(1,.028)])
        shaft(m,'aluminium',shoulder,elbow,[(.59,.045),(.69,.041)])
        shaft(m,'black',elbow,wrist,[(0,.034),(.14,.029),(.84,.019),(1,.017)])
        tube(m,'seal',[wrist,(wrist[0],wrist[1]-.025,.736),(wrist[0],wrist[1]-.068,.727)],
             [.018,.02,.014])


def mobile(m):
    # Low drive drum, rubber bumper, partly shrouded drive tyres and lift.
    spindle(m,'dark',0,0,[(.016,.222),(.055,.288),(.074,.302),(.243,.303),(.261,.29)],48)
    spindle(m,'seal',0,0,[(.048,.281),(.067,.309),(.089,.309),(.099,.304)],48)
    spindle(m,'white',0,0,[(.252,.303),(.266,.307),(.301,.295),(.324,.268),(.33,.249)],48)
    spindle(m,'aluminium',0,0,[(.33,.245),(.347,.228)],40)
    cover(m,'graphite',(0,-.289,.177),(.227,.038,.149))
    monogram(m,0,-.309,.178,.144)
    cover(m,'white',(0,.124,.693),(.229,.202,.739),.048)
    cover(m,'aluminium',(0,.216,.73),(.137,.035,.646))
    for s in (-1,1):
        joint(m,(s*.259,0,.104),s,.104,.045,'seal','graphite')
        m.rod('steel',(s*.084,.22,.358),(s*.084,.22,.996),.012)
        for j in range(6):
            y=.06+j*.019
            m.box('graphite',(s*.114,y,.538),(.005,.009,.127),solid=False)
    spindle(m,'white',0,.097,[(1.02,.109),(1.065,.096),(1.09,.067),(1.157,.067)])
    spindle(m,'dark',0,.097,[(1.081,.083),(1.102,.083)])
    cover(m,'dark',(0,.097,1.202),(.338,.18,.158),.057)
    cover(m,'robot_cobalt',(0,.018,1.201),(.265,.047,.131),.018)
    cover(m,'steel',(0,.066,1.28),(.25,.088,.006),.007)
    for s in (-1,1):
        cover(m,'black',(s*.061,-.008,1.214),(.073,.008,.034),.004)
        lens(m,s*.052,-.013,1.214,.013)
        lens(m,s*.106,-.006,1.214,.005)
        for j in range(5):
            m.box('black',(s*(.022+j*.018),.066,1.283),(.005,.056,.002),solid=False)
    # Front service hatch, opaque bumper strips and mast fasteners.
    for s in (-1,1):
        for j in range(4):
            theta=(.56+j*.48)*s
            m.box('black',(.302*sin(theta),-.302*cos(theta),.204),(.062,.009,.031),theta*180/pi,False)
        for z in (.645,.689,.75,.793):
            m.rod('dark',(s*.039,.024,z),(s*.039,.021,z),.004,6)
    cover(m,'trim',(0,.023,.728),(.061,.008,.205),.004)
    # Folded arm with nested roll and pitch drives, blue collars and parallel fingers.
    shoulder=(.132,-.026,.954)
    elbow=(.193,-.118,.562)
    wrist=(-.062,-.206,.554)
    cover(m,'white',(.068,.008,.942),(.211,.175,.182),.054)
    joint(m,shoulder,1,.095,.087,'white')
    joint(m,elbow,1,.076,.067,'white')
    for a,b,r in ((shoulder,elbow,.073),(elbow,wrist,.062)):
        shaft(m,'white',a,b,[(0,r),(.23,r),(.42,.86*r),(.79,.83*r),(1,.84*r)],24)
        shaft(m,'steel',a,b,[(.301,.96*r),(.319,.96*r)])
        shaft(m,'robot_cobalt',a,b,[(.344,.941*r),(.463,.903*r)],24)
    joint(m,wrist,-1,.054,.044,'white')
    cover(m,'white',(-.131,-.206,.554),(.09,.099,.171))
    for d in (-1,1):
        for dx in (-.156,-.107):
            m.rod('dark',(dx,-.255,.554+d*.05),(dx,-.257,.554+d*.05),.004,6)
        cover(m,'graphite',(-.217,-.206,.554+d*.05),(.134,.039,.026),.006)
        for j in range(7):
            m.box('seal',(-.275+j*.011,-.206,.554+d*.036),(.006,.035,.005),solid=False)


def yellow(m):
    # Continuous belly fairing, separate end caps and raised heat sink.
    shell(m,'black',[(.385,.165,.599,.05,0),(.403,.241,.688,.06,0),
          (.46,.275,.762,.061,0),(.536,.281,.778,.053,0),(.579,.228,.722,.057,0)])
    shell(m,'maize',[(.47,.253,.72,.05,0),(.512,.29,.793,.065,0),
          (.564,.296,.8,.066,0),(.606,.255,.752,.069,0),(.612,.226,.716,.046,0)])
    cover(m,'graphite',(0,-.018,.61),(.156,.367,.012),.01)
    for j in range(-10,11):
        m.box('aluminium',(j*.0068,-.018,.62),(.003,.33,.013),solid=False)
    cover(m,'black',(0,-.398,.528),(.232,.033,.083),.014)
    cover(m,'dark',(0,.392,.535),(.197,.032,.069),.01)
    for s in (-1,1):
        lens(m,s*.067,-.414,.535,.02)
        lens(m,s*.024,-.414,.535,.009)
        cover(m,'orange',(s*.071,.409,.538),(.038,.004,.009),.002)
        cover(m,'black',(s*.138,0,.497),(.024,.12,.069),.012)
        m.rod('screen',(s*.148,0,.498),(s*.153,0,.498),.018)
        for d in (-1,1):
            for j in range(5):
                m.box('graphite',(s*.137,d*(.078+j*.017),.45),(.008,.01,.045),solid=False)
            hip=(s*.171,d*.269,.499)
            knee=(s*.195,d*.269+.107,.271)
            foot=(s*.203,d*.269-.006,.042)
            # Yellow outer thigh shells wrap round the hip, the black shin
            # returns forwards from behind the knee drive to a rubber pad.
            joint(m,hip,s,.076,.051,'black')
            joint(m,knee,s,.043,.034,'dark','graphite')
            shaft(m,'black',hip,knee,[(0,.046),(.55,.039),(.9,.03)])
            a=np.add(hip,[-s*.003,0,0])
            b=np.add(knee,[s*.001,0,0])
            shaft(m,'maize',a,b,[(0,.038),(.29,.048),(.51,.044),(.82,.032),(.91,.026)])
            shaft(m,'black',knee,foot,[(0,.031),(.22,.03),(.6,.02),(.9,.015),(1,.019)])
            spindle(m,'seal',*foot[:2],[(0,.017),(.005,.024),(.019,.027),(.04,.023),(.053,.017)],12)
            tube(m,'black',[(s*.141,d*.244,.575),(s*.164,d*.239,.591),
                 (s*.173,d*.241,.571),(s*.179,d*.261,.558)],.007)
            cover(m,'dark',(s*.073,d*.287,.612),(.042,.108,.018),.006)
            for y in (.248,.321):
                m.rod('steel',(s*.073,d*y,.619),(s*.073,d*y,.623),.006,6)


def turquoise(m):
    # Open-frame research platform with a suspended controller, four exposed
    # hip motors and opposing knees. Unlike the long yellow machine, the
    # front and rear upper links fold towards each other.
    cover(m,'graphite',(0,0,.467),(.22,.545,.14))
    cover(m,'teal',(0,0,.537),(.246,.55,.091),.042)
    cover(m,'dark',(0,0,.586),(.174,.311,.029))
    for j in range(-7,8):
        m.box('steel',(0,.018*j,.602),(.15,.006,.01),solid=False)
    cover(m,'steel',(0,-.301,.517),(.193,.104,.093))
    cover(m,'black',(0,-.361,.517),(.161,.043,.079))
    lens(m,0,-.385,.518,.032)
    for s in (-1,1):
        lens(m,s*.056,-.383,.518,.012)
        tube(m,'dark',[(s*.086,-.244,.54),(s*.108,-.293,.562),(s*.112,-.359,.558),
              (s*.104,-.389,.523),(s*.101,-.358,.452),(s*.08,-.246,.441)],.011)
        for d in (-1,1):
            hip=(s*.152,d*.223,.476)
            knee=(s*.187,d*.072,.261)
            foot=(s*.208,d*.256,.032)
            tube(m,'aluminium',[(s*.119,d*.159,.476),(s*.119,d*.305,.476)],.067,16)
            joint(m,hip,s,.067,.062,'aluminium','dark')
            joint(m,knee,s,.049,.036,'aluminium','steel')
            shaft(m,'teal',hip,knee,[(0,.046),(.22,.052),(.75,.038),(1,.034)])
            shaft(m,'steel',hip,knee,[(.23,.054),(.29,.053)])
            shaft(m,'teal',knee,foot,[(0,.033),(.35,.028),(.72,.019),(.94,.016)])
            tube(m,'steel',[np.add(knee,[s*.025,d*.014,0]),np.add(foot,[s*.012,d*.007,0])],.006)
            spindle(m,'seal',*foot[:2],[(0,.016),(.018,.026),(.043,.023),(.052,.015)],12)
            tube(m,'black',[(s*.119,d*.115,.539),(s*.182,d*.123,.553),
                 (s*.209,d*.154,.56),(s*.204,d*.209,.523)],.008)


def airframe(m):
    # The suspended camera pod is attached directly to the belly.
    cover(m,'dark',(0,-.054,.959),(.114,.103,.044),.011)
    cover(m,'graphite',(0,-.089,.929),(.078,.078,.07),.012)
    lens(m,0,-.129,.93,.025)
    cover(m,'graphite',(0,0,1.1),(.11,.125,.009),.004)
    for i in range(-4,5):
        m.box('black',(.009*i,0,1.105),(.005,.089,.003),solid=False)
    for s in (-1,1):
        for d in (-1,1):
            m.rod('steel',(s*.045,d*.052,1.104),(s*.045,d*.052,1.108),.004,6)
            tube(m,'graphite',[(s*.049,d*.067,1.021),(s*.077,d*.087,1.059),
                 (s*.122,d*.117,1.046),(s*.175,d*.17,1.024)],.004)


def propeller(m,x,y,side):
    """Counter-rotating curved blades, motor bell and locknut."""
    # Closed curved guard; the thinner spokes pass under the swept blades.
    rings=[[(x+(.156+.006*cos(a))*cos(b),y+(.156+.006*cos(a))*sin(b),1.064-.006*sin(a))
            for a in np.arange(8)*pi/4] for b in np.arange(36)*pi/18]
    loft(m,'maize' if x>0 else 'blue',rings,closed=True)
    spindle(m,'steel',x,y,[(1.025,.03),(1.041,.032),(1.05,.025),(1.063,.012)],16)
    spindle(m,'dark',x,y,[(1.057,.014),(1.076,.014),(1.079,.011)],6)
    for s in (-1,1):
        t=.84*side
        frame=Frame(m,(x,y,1.061),np.array([[-s*sin(t),s*cos(t),0],[0,0,1],[s*cos(t),s*sin(t),0]]))
        rings=[]
        for a,w,rise,offset in ((0,.008,.004,0),(.04,.016,.006,.002),(.087,.019,.004,-.004),
                                 (.121,.014,.003,-.011),(.137,.005,.002,-.018)):
            rings.append([(w*cos(b)+offset*side,w*cos(b)*side*.22+rise*sin(b),a)
                          for b in np.arange(10)*pi/5])
        loft(frame,'black',rings)
