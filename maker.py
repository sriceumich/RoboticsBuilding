"""Ford Robotics makerspace catalogue. All modules face -Y.

Equipment families from https://teamprojects.engin.umich.edu/makerspace-facilities/
and mill reference https://audio.robotics.umich.edu/160-makerspace.html.
These are visual approximations. Dimensions and arrangement are illustrative.
"""
from math import pi, cos, sin
from rehab import block, line
from seating import loft, profile, proxy, spindle


def button(m, x, y, z, r, mat='dark'):
    m.rod(mat,(x,y,z),(x,y-.018,z),r,(16,8,5)[m.lod])


def drawer(m, x, y, z, w, h, mat='trim'):
    block(m,mat,(x,y,z),(w,.025,h),.012)
    if m.lod==2:return
    t=z+h*.29
    line(m,'aluminium',[(x+u*w,y+v,t) for u,v in ((-.18,-.009),(-.18,-.039),
          (-.15,-.047),(.15,-.047),(.18,-.039),(.18,-.009))],.008)


def cabinet(m):
    proxy(m,(0,0,.443),(2.056,.917,.886))
    block(m,'oak',(0,0,.858),(2.056,.917,.056),.014)
    for s in (-1,1):
        for t in (-1,1):
            x,y=.948*s,.369*t
            block(m,'graphite',(x,y,.435),(.069,.066,.81))
            block(m,'black',(x,y,.019),(.082,.078,.038))
        block(m,'dark',(.949*s,0,.171),(.073,.76,.059))
    block(m,'dark',(0,.367,.222),(1.906,.042,.141))
    block(m,'aluminium',(0,-.366,.791),(1.953,.053,.089))
    block(m,'graphite',(-.618,0,.431),(.531,.724,.678))
    for i in range(4):drawer(m,-.618,-.369,.188+i*.162,.499,.153,'dark')


def hood(m):
    proxy(m,(0,0,1.151),(1.943,1.,2.302))
    block(m,'dark',(0,.033,.066),(1.765,.819,.132))
    block(m,'aluminium',(0,.017,.487),(1.886,.882,.741),.017)
    for i in range(4):drawer(m,(i-1.5)*.46,-.433,.495,.45,.681,'white')
    block(m,'graphite',(0,0,.882),(1.945,.995,.069),.024)
    block(m,'trim',(0,.427,1.439),(1.723,.103,1.048))
    for s in (-1,1):
        block(m,'white',(s*.879,.003,1.458),(.169,.947,1.089),.023)
        block(m,'steel',(s*.794,-.427,1.433),(.029,.053,1.024))
        block(m,'steel',(s*.788,-.09,.939),(.016,.649,.052))
        if m.lod<2:
            block(m,'graphite',(.878*s,-.479,1.136),(.098,.033,.32))
            for i,c in enumerate(('steel','teal','maize')):
                button(m,.878*s,-.492,1.049+.088*i,.03,c)
    block(m,'glass_clear',(0,-.421,1.696),(1.565,.012,.62))
    block(m,'aluminium',(0,-.42,1.386),(1.597,.069,.042),.012)
    block(m,'blue',(0,-.458,1.392),(1.469,.011,.017))
    block(m,'white',(0,.004,2.138),(1.939,.965,.329),.027)
    block(m,'light',(0,-.122,1.967),(1.172,.344,.021),.018)
    block(m,'dark',(.813,-.479,2.128),(.201,.039,.194),.012)
    block(m,'screen',(.813,-.503,2.16),(.165,.014,.084))
    if not m.lod:
        for j in range(6):
            z=2.069+.032*j
            block(m,'graphite',(-.126,-.481,z),(1.443,.012,.016))
            block(m,'steel',(-.126,-.488,z+.006),(1.44,.008,.006))
        for i,c in enumerate(('cranberry','green','dark')):
            button(m,.752+i*.061,-.498,2.06,.016,c)
        for j in range(3):block(m,'teal',(.811,-.512,2.14+.022*j),(.116,.003,.009))
    spindle(m,'steel',0,.037,[(2.296,.24),(2.344,.234),(2.356,.168),
        (2.444,.168),(2.444,.181),(2.47,.181)],32 if not m.lod else 10)
    # Counter baffles and inactive spool holders beneath the raised sash.
    for i in range(3):
        block(m,'white',(0,.332,1.096+i*.327),(1.596,.047,.281))
    block(m,'seal',(-.226,-.061,.925),(.823,.478,.018))
    for i in range(3):
        x=-.455+i*.233
        spindle(m,('graphite','teal','steel')[i],x,-.068,[(.934,.078),(.95,.078),
           (.95,.055),(1.024,.055),(1.024,.078),(1.037,.078)],20 if not m.lod else 8)


def electronics(m):
    cabinet(m)
    proxy(m,(0,0,1.291),(2.,.81,.81))
    block(m,'teal',(-.061,-.118,.889),(1.218,.59,.006))
    for x in (-.922,.922):
        block(m,'aluminium',(x,.381,1.277),(.053,.049,.836))
    block(m,'trim',(0,.229,1.531),(1.96,.341,.036),.013)
    block(m,'light',(0,.134,1.504),(1.682,.071,.024))
    block(m,'dark',(0,.366,1.036),(1.857,.052,.102))
    if not m.lod:
        for i in range(12):
            block(m,'white',(-.82+.148*i,.339,1.036),(.075,.011,.068))
    # Digital storage scope, benchtop supply and two channels of test leads.
    for x in (-.414,.116):
        block(m,'trim',(x,.198,1.059),(.501,.27,.336),.028)
        block(m,'graphite',(x-.072,.058,1.063),(.317,.021,.247),.006)
        block(m,'screen',(x-.072,.047,1.063),(.284,.008,.209))
        if m.lod<2:
            for i in range(2):
                for j,mat in enumerate(('steel','graphite','robot_cobalt')):
                    button(m,x+.129+.069*i,.072,1.012+.074*j,.026,mat)
            for i in range(2):
                y=.039
                if x>0:
                    block(m,'display',(x-.094,y,1.118-i*.084),(.159,.006,.028))
                else:
                    line(m,('maize','teal')[i],[(x-.206+.008*j,y,1.107-.092*i+
                        .036*sin(j*.47+i)) for j in range(34)],.0025,6)
    # A jointed inspection lamp with optical ring.
    points=[(-.838,.217,.887),(-.838,.217,1.264),(-.702,-.038,1.527),(-.362,-.143,1.352)]
    for a,b in zip(points,points[1:]):
        m.beam('aluminium',a,b,.021,.028)
        if m.lod<2:button(m,b[0],b[1],b[2],.024)
    x,y=-.255,-.143
    line(m,'trim',[(x+.111*cos(i*.2),y+.111*sin(i*.2),1.352) for i in range(32)],.019)
    m.rod('glass_clear',(x,y,1.344),(x,y,1.356),.099,24)
    block(m,'blue',(.733,-.055,.975),(.272,.248,.18),.024)
    block(m,'black',(.733,-.181,.975),(.226,.023,.127))
    block(m,'display',(.691,-.197,.98),(.087,.01,.036))
    button(m,.797,-.192,.973,.033,'trim')
    for i,col in enumerate(('blue','green')):
        x=-.252+.374*i
        block(m,col,(x,-.181,.897),(.286,.199,.009))
        block(m,'dark',(x,-.181,.911),(.079,.079,.022))
        if m.lod<2:
            for s in (-1,1):
                block(m,'black',(x,-.181+s*.082,.906),(.246,.019,.015))
                for j in range(12):
                    block(m,'steel',(x-.106+.019*j,-.181+s*.082,.918),(.005,.005,.028))
            for j in range(3):
                spindle(m,'aluminium',x+.097,-.22+j*.04,[(.9,.013),(.936,.013)],10)
            line(m,('cranberry','black')[i],[(x+.068,.071,1.018),(x+.062,-.022,1.059),
                (x+.147,-.118,.966),(x+.166,-.294,.91),(x+.086,-.322,.906),(x,-.269,.932)],.005)
    for i in range(6):
        x=(i-2.5)*.312
        block(m,'graphite' if i%2 else 'blue',(x,.222,1.627),(.288,.322,.157))
        block(m,'trim',(x,.062,1.634),(.127,.009,.061))


def printers(m):
    cabinet(m)
    proxy(m,(0,0,1.307),(1.93,.809,.846))
    # Two open-gantry filament machines and a separate amber resin cover.
    for x,tint in ((-.652,'maize'),(-.022,'anodized')):
        block(m,'graphite',(x,0,.928),(.57,.55,.085),.018)
        block(m,'black',(x,-.033,1.014),(.398,.433,.036))
        block(m,'steel',(x,-.033,1.033),(.357,.382,.009))
        for s in (-1,1):
            block(m,'dark',(x+.253*s,0,1.203),(.042,.042,.53))
            block(m,'black',(x+s*.159,0,.979),(.046,.501,.039))
            block(m,tint,(x+s*.251,0,1.172),(.071,.095,.096),.007)
            if m.lod<2:
                m.rod('steel',(x+s*.216,0,.968),(x+s*.216,0,1.457),.009,10)
                block(m,'aluminium',(x+s*.253,-.022,1.213),(.006,.003,.426))
        block(m,'graphite',(x,0,1.461),(.566,.055,.044))
        block(m,'black',(x,-.059,1.164),(.513,.033,.043))
        block(m,'graphite',(x+.068,-.083,1.164),(.117,.102,.104),.019)
        button(m,x+.068,-.128,1.164,.039,'seal')
        block(m,'dark',(x+.116,-.296,.974),(.229,.07,.101),.013)
        block(m,'screen',(x+.093,-.335,.979),(.136,.012,.065))
        button(m,x+.195,-.331,.978,.024,'steel')
        # Rear spool bracket and removable reel.
        block(m,'dark',(x-.086,.025,1.537),(.036,.067,.167))
        m.rod('steel',(x-.11,.024,1.599),(x+.069,.024,1.599),.017,10)
        m.rod(tint,(x-.052,.024,1.599),(x+.052,.024,1.599),.091,28 if not m.lod else 8)
        for s in (-1,1):
            m.rod('black',(x+s*.049,.024,1.599),(x+s*.058,.024,1.599),.106,24 if not m.lod else 8)
        if not m.lod:
            line(m,tint,[(x,.111,1.597),(x+.081,.198,1.526),(x+.139,.194,1.387),
                  (x+.144,.102,1.273),(x+.066,-.074,1.208)],.003)
            for i in range(4):block(m,'teal',(x+.088,-.343,.96+.012*i),(.076,.003,.005))
            m.rod('steel',(x+.068,-.086,1.111),(x+.068,-.086,1.082),.012,8)
            spindle(m,tint,x-.079,-.073,[(1.037,.061),(1.046,.061),(1.075,.042),
                    (1.146,.037),(1.174,.053),(1.183,.053)],28)
    block(m,'trim',(.636,0,.993),(.472,.522,.213),.035)
    block(m,'dark',(.636,0,1.107),(.465,.501,.047),.019)
    block(m,'orange',(.636,0,1.347),(.463,.499,.453),.035)
    block(m,'black',(.64,-.264,1.014),(.183,.016,.109),.005)
    block(m,'screen',(.64,-.274,1.014),(.159,.008,.089))
    if not m.lod:
        for j in range(6):block(m,'graphite',(.872,.053,.961+j*.014),(.005,.234,.004))
        block(m,'white',(.64,-.28,1.012),(.085,.005,.008))


def mill(m):
    # Cast column, saddle, cross-slide, slotted table and articulated readout
    # following the silver vertical machine photographed on the FRB tour.
    proxy(m,(0,.153,.447),(.733,.868,.894))
    proxy(m,(0,0,1.049),(1.828,.939,.311))
    proxy(m,(0,.15,1.555),(.549,.762,1.097))
    proxy(m,(.593,.092,1.716),(.649,.289,.452))
    n=(28,12,6)[m.lod]
    block(m,'graphite',(0,.137,.06),(.781,.962,.12),.067)
    block(m,'steel',(0,.361,.797),(.451,.411,1.41),.049)
    block(m,'graphite',(0,.193,.553),(.569,.266,.889),.017)
    spindle(m,'aluminium',0,-.133,[(.12,.106),(.146,.139),(.227,.139),(.254,.079),
            (.641,.079),(.646,.124),(.719,.124)],n)
    block(m,'steel',(0,-.084,.809),(.491,.557,.252),.026)
    block(m,'graphite',(0,-.078,.934),(.54,.604,.053))
    block(m,'aluminium',(0,-.131,1.016),(1.436,.38,.126),.019)
    for j in range(5):
        block(m,'steel',(0,-.131+(j-2)*.075,1.087),(1.429,.063,.022))
    m.rod('steel',(-.884,-.144,.989),(.884,-.144,.989),.031,n)
    for s in (-1,1):
        block(m,'dark',(.724*s,-.131,1.014),(.067,.357,.125),.016)
        x=s*.824
        m.rod('graphite',(x-s*.056,-.144,.989),(x+s*.043,-.144,.989),.059,n)
        # Cast handwheels, spokes and cranks.
        line(m,'steel',[(x,-.144+.116*cos(i*.26),.989+.116*sin(i*.26)) for i in range(25)],.014)
        for i in range(3):
            y=-.144+.116*cos(i*2*pi/3)
            z=.989+.116*sin(i*2*pi/3)
            m.rod('aluminium',(x+.004*i,-.144,.994),(x-.004,y,z),.011,8)
        m.rod('dark',(x+.008,-.028,.989),(s*.951,-.028,.989),.017,12)
    block(m,'steel',(0,.126,1.594),(.353,.823,.241),.05)
    spindle(m,'steel',0,-.226,[(1.268,.045),(1.281,.067),(1.371,.067),(1.383,.116),
         (1.47,.118),(1.477,.151),(1.711,.151),(1.731,.121),(1.812,.121)],n)
    block(m,'aluminium',(0,-.099,1.831),(.35,.572,.193),.102)
    spindle(m,'graphite',0,.071,[(1.905,.122),(1.95,.132),(2.094,.132),(2.116,.118)],n)
    button(m,0,-.372,1.604,.077,'dark')
    button(m,0,-.385,1.604,.051,'trim')
    m.beam('dark',(.127,.373,1.59),(.657,.219,1.829),.063,.061)
    block(m,'trim',(.674,.106,1.791),(.476,.246,.298),.036)
    block(m,'screen',(.601,-.024,1.799),(.267,.024,.199))
    if not m.lod:
        for j in range(3):
            block(m,'teal',(.591,-.038,1.849-.049*j),(.162,.007,.021))
            for i in range(4):
                block(m,'robot_cobalt',(.764+.033*i,-.023,1.818-.043*j),(.026,.018,.031))
        for j in range(3):
            angle=j*2*pi/3
            y,z=-.224+.176*cos(angle),1.574+.176*sin(angle)
            m.rod('steel',(.153,-.208+.005*j,1.545),(.204,y,z),.012,10)
            button(m,.205,y+.006,z,.028)
        for i in range(7):
            block(m,'black',(0,-.388,1.797+i*.014),(.189,.012,.007))
        line(m,'black',[(.071,.191,1.992),(.286,.317,1.781),(.33,.462,1.079),
             (.294,.48,.506),(.076,.427,.246)],.013)
        for s in (-1,1):
            for i in range(5):
                button(m,(.292+.093*i)*s,-.31,1.019,.009,'graphite')


def beetle(m,x,y,z):
    """Original mechanical demonstrator on six flexures and flared feet."""
    n=(16,8,5)[m.lod]
    spindle(m,'graphite',x,y,[(z+.037,.018),(z+.043,.025),(z+.056,.026),(z+.068,.013)],n)
    block(m,'dark',(x,y+.003,z+.048),(.042,.114,.017),.016)
    block(m,'teal',(x,y+.036,z+.057),(.043,.05,.006),.003)
    if m.lod<2:
        block(m,'black',(x,y+.036,z+.062),(.017,.022,.006),.002)
        for i in range(6):
            for sign in (-1,1):
                block(m,'aluminium',(x+.01*sign,y+.027+i*.0035,z+.062),(.004,.0018,.002))
    for s in (-1,1):
        for j in (-1,0,1):
            cx=x+s*(.093-abs(j)*.022)
            cy=y+.073*j
            ax=x+s*.017
            ay=y+.04*j
            bx=x+s*(.065-abs(j)*.01)
            by=y+j*.058
            spindle(m,'seal',cx,cy,[(z,.011),(z+.002,.012),(z+.005,.009),(z+.009,.003)],n)
            line(m,'black',[(ax,ay,z+.049),(bx,by,z+.065),(cx,cy,z+.006)],(.004,.003,.0024))
            spindle(m,'steel',bx,by,[(z+.059,.003),(z+.061,.006),(z+.068,.006),(z+.07,.003)],n)
            if not m.lod:
                m.rod('maize',(ax,ay,z+.051),(ax+s*.011,ay,z+.052),.006,12)
                line(m,'steel',[(ax,ay,z+.052),(bx,by,z+.068),(cx+.0009*s,cy,z+.007)],.00081,6)
        # Paired camera barrels with a contrasting aperture and whisker wire.
        a=x+s*.011
        m.rod('steel',(a,y-.042,z+.049),(a,y-.061,z+.049),.008,n)
        m.rod('screen',(a,y-.06,z+.049),(a,y-.064,z+.049),.006,n)
        if m.lod<2:
            line(m,'black',[(a,y-.044,z+.054),(a+s*.002,y-.053,z+.073),
                (a+s*.024,y-.081,z+.089),(a+s*.031,y-.107,z+.087)],.00093,6)
            line(m,'white',[(a,y+.057,z+.06),(a,y+.081,z+.085),(a+s*.005,y+.103,z+.093),
                (a+s*.016,y+.121,z+.077),(a+s*.027,y+.133,z+.006),
                (a+s*.033,y+.153,z+.002),(x+s*.008,y+.199,z+.004)],.0014,7)
    spindle(m,'anodized',x,y,[(z+.061,.022),(z+.064,.022),(z+.071,.016),(z+.074,.01)],n)
    if m.lod<2:
        spindle(m,'dark',x,y,[(z+.073,.007),(z+.076,.007)],n)
        spindle(m,'aluminium',x,y,[(z+.075,.005),(z+.077,.004)],n)


def scope(m,x,y,z):
    """Cantilevered observation camera and annular lamp above a ruled stage."""
    n=(36,16,8)[m.lod]
    block(m,'graphite',(x,y+.035,z+.021),(.546,.599,.042),.021)
    block(m,'trim',(x,y,z+.045),(.453,.41,.014),.008)
    if not m.lod:
        for i in range(-10,11):
            length=.015 if not i%5 else .027
            block(m,'black',(x+.019*i,y-.183,z+.052),(.001,length,.001))
            block(m,'black',(x-.199,y+.017*i,z+.052),(length,.001,.001))
    beetle(m,x,y,z+.052)
    spindle(m,'steel',x,y+.269,[(z+.039,.053),(z+.063,.053),(z+.067,.023),
            (z+.581,.023),(z+.586,.021)],n)
    block(m,'graphite',(x,y+.134,z+.482),(.097,.374,.053),.02)
    button(m,x,y+.243,z+.481,.03)
    spindle(m,'graphite',x,y,[(z+.302,.041),(z+.322,.047),(z+.379,.047),
        (z+.391,.056),(z+.546,.056),(z+.551,.049)],n)
    spindle(m,'aluminium',x,y,[(z+.331,.05),(z+.334,.053),(z+.359,.053),(z+.362,.05)],n)
    block(m,'robot_cobalt',(x,y,z+.597),(.123,.107,.103),.013)
    # Closed annular section keeps the lens axis clear.
    for col,offset,outer,inner in (('black',.318,.105,.039),('light',.299,.096,.052)):
        rings=[]
        for dz,r in ((-.012,outer),(.012,outer),(.012,inner),(-.012,inner)):
            rings.append([(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z+offset+dz) for i in range(n)])
        loft(m,col,rings,closed=True)
    if not m.lod:
        line(m,'black',[(x,y+.024,z+.64),(x+.013,y+.052,z+.711),(x+.033,y+.143,z+.737),
            (x+.047,y+.25,z+.69),(x+.044,y+.297,z+.581),(x+.038,y+.313,z+.154),
            (x+.137,y+.315,z+.037)],.006)
        for i in range(14):
            a=i*2*pi/14
            u=x+.076*cos(a)
            v=y+.076*sin(a)
            m.rod('display',(u,v,z+.291),(u,v,z+.285),.006,8)


def flexure(m,x,y,z,a):
    """Curved soft finger with an uninterrupted inner pad and outer ribs."""
    rings=[]
    if m.lod:
        samples=[(i/6,0) for i in range(7)]
    else:
        samples=[((i+t)/8,b) for i in range(8) for t,b in ((0,0),(.13,.002),(.27,.011),(.68,.011),(.83,.003))]+[(1,0)]
    for t,bump in samples:
        r=.061+.031*sin(t*pi)
        w=.024+.008*t+bump
        dx=cos(a)
        dy=sin(a)
        points=[]
        for dr,side in profile(w,.036+.015*t,.008,n=1 if m.lod else 3):
            d=r+dr+.5*bump
            points.append((x+dx*d-dy*side,y+dy*d+dx*side,z+.208*t))
        rings.append(points)
    loft(m,'teal',rings)
    if m.lod<2:
        # Smooth soft contact layer, distinct from the accordion ribs.
        line(m,'trim',[(x+cos(a)*(.051+.031*sin(i*pi/10)-i*.0004),
             y+sin(a)*(.051+.031*sin(i*pi/10)-i*.0004),z+.002+.0204*i) for i in range(11)],.006)


def gripper(m,x,y,z):
    """Static gripper rig with a round target and three folded fingers."""
    n=(32,14,8)[m.lod]
    block(m,'aluminium',(x,y+.054,z+.021),(.517,.623,.042),.032)
    spindle(m,'dark',x,y,[(z+.04,.118),(z+.052,.118),(z+.06,.087),(z+.09,.08)],n)
    spindle(m,'orange',x,y,[(z+.146+.059*sin(i*pi/16),.059*cos(i*pi/16))
             for i in range(-7,8,1 if not m.lod else 2)],n)
    for s in (-1,1):
        u=x+s*.174
        block(m,'graphite',(u,y+.263,z+.376),(.049,.052,.704))
        block(m,'steel',(u,y+.236,z+.376),(.019,.007,.651))
        block(m,'dark',(u,y+.267,z+.061),(.093,.113,.04),.009)
        if not m.lod:
            for j in range(9):
                block(m,'dark',(u,y+.232,z+.132+.059*j),(.014,.003,.003))
    block(m,'dark',(x,y+.256,z+.651),(.449,.082,.104),.012)
    block(m,'aluminium',(x,y+.113,z+.652),(.086,.337,.078),.015)
    spindle(m,'steel',x,y,[(z+.374,.054),(z+.394,.054),(z+.394,.03),
       (z+.567,.03),(z+.578,.049),(z+.686,.049)],n)
    spindle(m,'blue',x,y,[(z+.329,.077),(z+.335,.084),(z+.371,.084),(z+.38,.069)],n)
    block(m,'dark',(x,y,z+.719),(.104,.116,.089),.013)
    for i in range(3):
        a=i*2*pi/3+pi/2
        flexure(m,x,y,z+.127,a)
        if m.lod<2:
            line(m,'anodized',[(x+.07*cos(a),y+.07*sin(a),z+.359),
                (x+.095*cos(a),y+.095*sin(a),z+.397),(x+.105*cos(a),y+.105*sin(a),z+.468),
                (x+.078*cos(a),y+.078*sin(a),z+.535),(x+.032*cos(a),y+.032*sin(a),z+.604)],.005)
            for j in (-1,1):
                q=a+j*.33
                u=x+.062*cos(q)
                v=y+.062*sin(q)
                m.rod('aluminium',(u,v,z+.371),(u,v,z+.382),.006,8)


def softbot(m):
    """Original mechanical teaching models inspired by Zoetic research.
    https://www.zoeticrobotics.com/research describes the themes. These
    concepts and their display scale are artistic interpretations.
    """
    cabinet(m)
    proxy(m,(0,0,1.278),(1.897,.743,.789))
    scope(m,-.599,-.092,.886)
    gripper(m,.587,-.083,.886)
    # Inspection monitor and the two-channel controller.
    block(m,'steel',(0,.286,1.153),(.046,.051,.553))
    block(m,'black',(0,.251,1.376),(.523,.056,.316),.014)
    block(m,'screen',(0,.221,1.376),(.492,.01,.281))
    block(m,'graphite',(0,.012,.969),(.464,.296,.169),.016)
    for i,c in enumerate(('maize','anodized')):
        x=(i-.5)*.222
        block(m,'black',(x,-.14,.967),(.194,.019,.138))
        block(m,'screen',(x,-.151,.993),(.153,.006,.056))
        block(m,c,(x,-.155,.994),(.078,.003,.014))
        button(m,x-.054,-.144,.933,.019,'steel')
        button(m,x+.054,-.144,.933,.019,c)
        if not m.lod:
            line(m,c,[(j*.012-.21,.214,1.437-.119*i+.034*sin(j*.47+i)+
                 .009*cos(j*1.934)) for j in range(36)],.0024,7)
            block(m,'trim',(-.177,.214,1.489-.119*i),(.079,.003,.008))
    if not m.lod:
        for i in range(3):
            block(m,'dark',(-.16+.079*i,-.236,.901),(.047,.108,.029),.009)
            block(m,'aluminium',(-.16+.079*i,-.234,.918),(.025,.05,.008))
        line(m,'black',[(.203,.097,.961),(.258,.084,.95),(.278,-.005,.894),
                        (.275,-.197,.893),(.319,-.311,.894),(.405,-.321,.902)],.005)


def build(k):
    for key,fn in (('hood',hood),('electronics',electronics),('printers',printers),('mill',mill),('softbot',softbot)):
        fn(k.part('maker_'+key))
