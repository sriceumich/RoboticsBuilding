"""Eigen Café, servery 1011. The frame follows the AC-01 counter beside prep 1009.

The market holds packaged food and coolers. Hot drinks and microwaves
are outside the shop. Stock and shelf layouts are illustrative.
"""
from math import cos, sin, pi
import json
import numpy as np
import shapely as sh
from geometry import Part, ROOT, rot
from partitions import xy
from seating import Frame, spindle, round_box

# DejaVu Sans outlines, em units. These are solids, not external font references.
WORDS = json.loads((ROOT/'eigen_lettering.json').read_bytes())


def title(m,word,mat,center,size,east=False,depth=.009):
    if m.lod==2 or (m.lod and word!='Eigen Café'):
        return
    letters=sh.Polygon()
    for loop in WORDS[word]:
        letters=letters.symmetric_difference(sh.Polygon(loop))
    tmp=Part('lettering',0)
    tmp.plate(mat,letters,0,depth/size,False)
    for t in tmp.faces[mat]:
        v=t[:,:,[2,0,1]] if east else t[:,:,[0,2,1]]*[-1,1,1]
        m.add(mat,v*size+center)


def envelope(m):
    """Walk-in kiosk at the eastern return. The entrance opens toward the atrium."""
    b=m.box
    # The column behind the display wall is shared with the building.
    b('white',(4.94,-1.81,3.123),(9.88,3.83,.186))
    b('oak',(4.94,-.037,3.373),(9.88,.26,.67))
    b('oak',(9.777,-1.902,3.373),(.198,3.674,.67))
    b('trim',(4.88,-1.93,3.26),(9.72,3.55,.124),solid=False)
    b('wall',(4.83,-3.665,1.52),(10.03,.125,3.04))
    # Separate the bakery prep area from the self-service shop.
    b('oak',(.095,-.734,1.519),(.168,1.621,3.038))
    b('oak',(6.012,-.997,1.519),(.266,2.148,3.038))
    b('wall',(5.931,-2.837,1.519),(.16,1.532,3.038))
    b('oak',(9.017,-.081,1.519),(1.721,.312,3.038))
    b('oak',(9.704,-3.519,1.519),(.339,.29,3.038))
    b('oak',(9.716,-1.796,2.728),(.294,3.26,.612))
    # Inset late-hours market sign on the side facing the tables.
    title(m,'Eigen Café','dark',(9.864,-1.783,2.736),.372,True,.016)
    b('cranberry',(8.995,.083,1.207),(1.50,.032,2.414),solid=False)
    title(m,'24/7','white',(8.995,.099,1.693),.39)
    title(m,'KIOSK','white',(8.995,.099,1.344),.167)
    if not m.lod:
        b('oak',(8.995,.111,1.13),(.972,.027,.017),solid=False)
        for j in range(14):
            b('oak',(8.365+j*.097,.11,.474),(.036,.027,.927),solid=False)
    b('cranberry',(8.965,-3.56,1.285),(1.64,.046,2.57),solid=False)
    b('glass_clear',(6.188,-.108,1.494),(.101,.064,2.98),solid=False)
    b('satin',(8.1,-.08,1.485),(.117,.116,2.97))
    b('satin',(7.127,-.08,2.954),(2.001,.118,.148),solid=False)
    if m.lod==2:return
    # A slim brass reveal and recessed shutter tracks divide the wood veneer.
    for z in (3.034,3.677):
        b('graphite',(4.94,.097,z),(9.88,.016,.016),solid=False)
        b('graphite',(9.884,-1.80,z),(.014,3.784,.016),solid=False)
    for j in range(1,12):
        b('graphite',(j*9.88/12,.094,3.357),(.004,.004,.636),solid=False)
    for j in range(1,6):
        b('graphite',(9.881,-3.77+j*.645,3.36),(.004,.004,.632),solid=False)
    for x in (.211,5.84,6.172,8.035):
        b('aluminium',(x,.008,1.469),(.038,.072,2.938),solid=False)
    b('aluminium',(2.94,.008,2.923),(5.49,.073,.142),solid=False)
    b('light',(7.13,-.262,3.021),(1.626,.07,.022),solid=False)
    for x in (1.19,2.92,4.6,7.10):
        b('light',(x,-2.594,3.014),(1.127,.452,.034),solid=False)
    # White glass pendants on a continuous soffit, with dark recessed spots.
    for j in range(5):
        x=.696+1.112*j
        m.rod('graphite',(x,-.64,2.68),(x,-.64,3.04),.006,8)
        m.rod('light',(x,-.64,2.438),(x,-.64,2.68),.066,16)
        m.rod('satin',(x,-.64,2.676),(x,-.64,2.711),.067,16)
        if not m.lod:
            m.rod('glass_clear',(x,-.64,2.413),(x,-.64,2.684),.082,20)
            b('oak',(x,-.581,2.994),(.087,1.209,.079),solid=False)
            for y in (-.199,-1.03):
                m.rod('dark',(x,y,2.939),(x,y,2.962),.042,16)
                m.rod('light',(x,y,2.937),(x,y,2.94),.025,12)
    b('limestone',(5.246,-.297,2.129),(.922,.038,.234),solid=False)
    title(m,'PICKUP','dark',(5.247,-.278,2.129),.156)
    for z in (2.046,2.212):
        m.rod('black',(5.61,-.297,z),(5.901,-.297,z),.016,12)
    # Slatted wood and glazed service shutter face east.
    for y in (-.286,-3.345):
        for i in range(4):
            b('oak',(9.869,y+.021*i,1.234),(.024,.015,2.467),solid=False)
    for j in range(3):
        b('oak',(7.973-j*.145,-.076,2.66),(.034,.065,.45),solid=False)


def menu(m):
    """Three digital boards above the red wall, with the pickup panel on the left."""
    b=m.box
    b('cranberry',(2.73,-3.584,1.679),(5.83,.041,2.701),solid=False)
    for x in (1.137,2.588,4.039):
        b('black',(x,-3.489,2.034),(1.438,.151,.78),solid=False)
        b('white',(x,-3.411,2.034),(1.395,.007,.738),solid=False)
        if m.lod:continue
        # Illustrate the photographed layout without publishing invented prices.
        if x>4:
            title(m,'PICKUP','blue',(x-.24,-3.407,2.273),.121)
            for j in range(5):
                width=.48+.046*(j%3)
                b('blue',(x+.109-width/2,-3.402,2.154-j*.071),(width,.012,.015),solid=False)
            for rad,y,mat in [(.259,-3.4,'blue'),(.237,-3.39,'white'),(.095,-3.38,'maize')]:
                m.rod(mat,(x+.386,y,2.023),(x+.386,y+.012,2.023),rad,32)
            for j in range(3):
                a=j*2*pi/3
                cx,cz=x+.386+.149*cos(a),2.023+.149*sin(a)
                m.rod('blue',(cx,-3.38,cz),(cx,-3.36,cz),.069,18)
            continue
        for side in (-1,1):
            a=x+.331*side
            for j in range(10):
                z=2.346-j*.069
                if j in (0,5):
                    b('blue',(a+.104,-3.403,z),(.339,.01,.028),solid=False)
                else:
                    width=.282+.056*((j+int(x)+side)%4)
                    b('charcoal',(a+.27-width/2,-3.403,z),(width,.01,.013),solid=False)
                    b('graphite',(a-.243,-3.403,z),(.061,.01,.015),solid=False)
    if not m.lod:
        region=sh.box(-.13,.356,5.623,3.002)
        for x,z in ((.483,1.32),(4.872,2.28)):
            stars=[]
            for j in range(26):
                angle=j*2*pi/26+.13
                r=.53 if j%2==0 else 1.33
                stars.append((x+r*cos(angle),z+r*sin(angle)))
            poly=sh.Polygon(stars).boundary.buffer(.024).intersection(region)
            stamp=Part('stripe',0)
            stamp.plate('orange',poly,0,.008,False)
            for tri in stamp.faces['orange']:
                m.add('orange',tri[:,:,[0,2,1]]*[1,-1,1]+[0,-3.555,0])


def bakery_case(m):
    """Curved-front refrigerated display. Profiles sweep from right to left."""
    from seating import loft, proxy
    b=m.box
    b('black',(2.29,-1.721,.236),(1.351,.865,.412))
    proxy(m,(2.29,-1.721,.856),(1.353,.886,.842))
    for x in (1.71,2.87):
        for y in (-1.388,-2.041):
            m.rod('steel',(x,y,0),(x,y,.035),.041,10)
    b('black',(2.29,-1.918,1.277),(1.353,.474,.037),solid=False)
    b('glass_clear',(2.29,-2.133,.851),(1.267,.015,.821),solid=False)
    def extrude(x,w,path,mat):
        loft(m,mat,[[(u,y,z) for y,z in path] for u in (x-w/2,x+w/2)])
    steps=(16,7,3)[m.lod]
    path=[(-1.28,.44),(-1.28,.847)]
    for j in range(1,steps+1):
        a=j*pi/2/steps
        path.append((-1.688+.408*cos(a),.847+.447*sin(a)))
    for x in (1.643,2.937):
        extrude(x,.055,[(-2.15,.44),*path,(-2.15,1.294)],'black')
    # Each strip is convex, has a constant thickness and ends on the trim.
    for (ya,za),(yb,zb) in zip(path,path[1:]):
        m.beam('glass_clear',(2.29,ya,za),(2.29,yb,zb),1.242,.009)
    for n,z in enumerate((.46,.686,.912,1.138)):
        front=(-1.324,-1.324,-1.334,-1.466)[n]
        y=(front-2.103)/2
        depth=front+2.103
        b('steel',(2.29,y,z),(1.243,depth,.017),solid=False)
        b('dark',(2.29,front,z+.009),(1.244,.022,.038),solid=False)
        if m.lod==2:continue
        b('light',(2.29,front-.073,z-.015),(1.198,.03,.011),solid=False)
        for i in range(5):
            x=1.806+.242*i
            if m.lod:
                b('oak',(x,y,z+.052),(.207,.339,.086),solid=False)
                continue
            b('white',(x,front+.015,z+.012),(.116,.01,.051),solid=False)
            b('blue',(x+.014,front+.021,z+.016),(.071,.004,.008),solid=False)
            b('cranberry',(x-.04,front+.021,z+.016),(.013,.004,.008),solid=False)
            round_box(m,'oak',(x,y,z+.017),(.223,depth-.13,.017),.022,.005,2)
            for row in (-1,0,1):
                v=y+row*.151
                if (i+n)%2:
                    round_box(m,'orange',(x,v,z+.062),(.174,.109,.072),.052,.034,3,crown=.013)
                    for j in (-1,0,1):
                        round_box(m,'oak',(x+j*.04,v,z+.108),(.018,.044,.007),.008,.003,2)
                else:
                    for s in (-1,1):
                        spindle(m,'oak' if i%3 else 'orange',x+s*.048,v,
                                [(z+.026,.029),(z+.054,.039),(z+.071,.044),
                                 (z+.089,.039),(z+.102,.024),(z+.106,.012)],12)
    if m.lod:return
    for j in range(8):
        b('charcoal',(2.29,-1.285,.106+.018*j),(1.22,.011,.006),solid=False)
    for x in (1.861,2.29,2.719):
        b('black',(x,-1.856,1.305),(.22,.135,.02),solid=False)
        b('black',(x,-1.865,1.401),(.208,.022,.183),solid=False)
        b('trim',(x,-1.852,1.401),(.183,.005,.157),solid=False)
        b('cranberry',(x,-1.847,1.449),(.118,.006,.014),solid=False)
        for j in range(3):
            b('blue',(x,-1.847,1.414-.021*j),(.145-.017*j,.006,.006),solid=False)


def counter(m):
    """Staffed counter beside the separate self-service market, AC-01 room 1011."""
    b=m.box
    # Leave the east end open for staff to reach the prep room behind the desk.
    for l,r in ((.183,1.612),(2.969,5.09)):
        x=(l+r)/2
        b('satin',(x,-1.741,.048),(r-l-.036,.773,.096))
        b('charcoal',(x,-1.73,.487),(r-l,.803,.782))
        b('dark',(x,-1.73,.891),(r-l,.823,.026),solid=False)
    b('graphite',(4.023,-1.693,.95),(2.108,.876,.092))
    b('charcoal',(4.023,-1.26,.622),(2.108,.137,.738))
    title(m,'Eigen Café','limestone',(4.023,-1.192,.622),.311,False,.016)
    if m.lod:
        b('white',(4.023,-1.691,1.019),(2.115,.906,.046),solid=False)
        b('satin',(4.135,-1.729,1.213),(.98,.55,.342),solid=False)
    else:
        round_box(m,'white',(4.023,-1.691,1.019),(2.115,.906,.046),.015,.005,flat_caps=True)
        # Brushed metal housing and low translucent dividers at pickup.
        round_box(m,'satin',(4.122,-1.728,1.214),(.987,.597,.344),.066,.041,flat_caps=True)
        round_box(m,'steel',(4.122,-1.734,1.396),(.952,.533,.026),.047,.009)
        for x in (3.359,4.883):
            b('glass_clear',(x,-1.7,1.181),(.012,.741,.279),solid=False)
        for j in range(3):
            b('black',(4.006,-1.429,1.223+j*.024),(.52,.009,.008),solid=False)
        b('black',(3.801,-1.928,1.484),(.176,.087,.167),solid=False)
        b('trim',(3.801,-1.88,1.484),(.153,.011,.142),solid=False)
    for x in (.465,1.184):
        b('black',(x,-1.715,.959),(.325,.357,.11),solid=False)
        b('dark',(x,-1.752,1.105),(.079,.082,.203),solid=False)
        b('black',(x,-1.697,1.203),(.357,.093,.214),solid=False)
        if not m.lod:
            b('screen',(x,-1.649,1.203),(.332,.009,.187),solid=False)
            b('teal',(x,-1.641,1.246),(.18,.009,.028),solid=False)
            for j in range(4):
                b('trim',(x,-1.641,1.204-j*.018),(.192-.012*j,.008,.005),solid=False)
            m.rod('dark',(x-.216,-1.48,.904),(x-.216,-1.48,1.037),.017)
            round_box(m,'black',(x-.216,-1.48,1.061),(.117,.172,.049),.017,.013)
            b('screen',(x-.216,-1.519,1.088),(.086,.069,.006),solid=False)
            for i in (-1,0,1):
                for j in (-1,0,1):
                    b('trim',(x-.216+.026*i,-1.439+.023*j,1.088),(.019,.012,.006),solid=False)
    bakery_case(m)
    menu(m)


def rack(m):
    """Open shelving with pouch rows, paper cartons and shallow bar trays."""
    b=m.box
    rows=6
    h=.196+.306*rows
    b('charcoal',(0,0,.07),(1.30,.41,.14))
    b('oak',(0,-.206,h/2),(1.35,.045,h))
    for sign in (-1,1):
        b('oak',(sign*.66,0,h/2),(.035,.423,h))
    b('oak',(0,0,h),(1.357,.446,.056))
    if not m.lod:
        b('light',(0,.174,h-.033),(1.256,.031,.012),solid=False)
    colours=('maize','cranberry','teal','green','orange','blue','white')
    for row in range(rows):
        z=.161+row*.306
        b('graphite',(0,0,z),(1.284,.415,.029))
        if m.lod==2:continue
        b('steel',(0,.21,z+.017),(1.283,.013,.041),solid=False)
        b('dark',(0,.218,z+.017),(1.278,.005,.03),solid=False)
        for i in range(10):
            x=(i-4.5)*.123
            colour=colours[(row*2+i//2)%len(colours)]
            base=z+.0145
            if not m.lod:
                b('white',(x,.222,z+.016),(.065,.006,.022),solid=False)
            if m.lod:
                b(colour,(x,.028,base+.11),(.108,.288,.22),solid=False)
            elif row in (1,3,5):
                snack(m,x,base,colour,y=.14)
                for y in (-.108,.013):
                    b(colour,(x,y,base+.094),(.094,.092,.188),solid=False)
            elif row==2:
                b('oak',(x,.022,base+.038),(.112,.327,.076),solid=False)
                for j in range(5):
                    b(colour,(x,-.092+j*.059,base+.126),(.091,.046,.156),solid=False)
                    b('white',(x,-.068+j*.059,base+.126),(.055,.004,.034),solid=False)
            else:
                b(colour,(x,.004,base+.119),(.107,.318,.238),solid=False)
                b('white',(x,.164,base+.127),(.09,.004,.077),solid=False)
                b('oak',(x,.167,base+.132),(.058,.004,.021),solid=False)
                b('satin',(x,.163,base+.025),(.097,.004,.012),solid=False)


def market_return(m):
    """Finish the east side of the inward-facing cases behind the drink counter."""
    b=m.box
    # Slim wall shared by the two fixtures. Keep the machines in the opening.
    b('cranberry',(9.122,-1.813,1.205),(.044,3.118,2.41))
    b('oak',(8.62,-1.811,2.338),(1.0,3.106,.16))
    for y in (-.314,-3.319):
        b('oak',(9.022,y,1.21),(1.69,.158,2.42))
    if m.lod==2:return
    b('light',(9.554,-1.814,2.413),(.071,2.78,.022),solid=False)
    b('light',(8.097,-1.814,2.367),(.04,2.82,.026),solid=False)
    b('satin',(9.158,-1.814,1.004),(.028,2.851,.156),solid=False)
    for y in (-.447,-3.156):
        b('trim',(9.154,y,1.287),(.018,.086,.134),solid=False)
    if m.lod:return
    # The service alcove repeats the orange rays on the display wall.
    for cy,cz in [(-1.008,2.28),(-2.933,1.525)]:
        for i in range(19):
            a=i*2*pi/19
            ray=sh.LineString([(cy+r*cos(a),cz+r*sin(a)) for r in (.196,1.33)])
            seg=ray.intersection(sh.box(-3.237,1.089,-.393,2.409))
            if seg.length>.025:
                a,c=seg.coords
                m.beam('orange',(9.146,*a),(9.146,*c),.031,.003)
    for y in (-.417,-3.21):
        b('steel',(9.535,y,.932),(.656,.013,.035),solid=False)


def snack(m,x,z,color,y=.562):
    """Puffed foil pouch with crimped seams and a small paper label."""
    from seating import loft
    rings=[]
    for level,half,depth in [(0,.047,.009),(.014,.048,.011),(.044,.049,.036),
                              (.126,.051,.043),(.19,.049,.012),(.204,.048,.007)]:
        rings.append([(x+half*cos(j*pi/6),y+depth*sin(j*pi/6)+.018*level,z+level)
                      for j in range(12)])
    loft(m,color,rings)
    for h in (.007,.2):
        m.box('satin',(x,y,z+h),(.099,.016,.009),solid=False)
    m.box('white',(x,y+.046,z+.124),(.065,.006,.038),solid=False)
    m.box('oak',(x,y+.045,z+.086),(.037,.007,.012),solid=False)
    m.box('dark',(x,y+.05,z+.125),(.041,.003,.007),solid=False)


def cooler(m):
    """Two merchandising bays. Local +Y is the customer side."""
    b=m.box
    b('black',(0,0,1.121),(1.357,.704,2.242))
    b('cranberry',(0,.373,2.077),(1.359,.071,.311),solid=False)
    title(m,'SNACKS','white',(0,.409,2.076),.206)
    b('graphite',(0,.529,.16),(1.357,.378,.32))
    for s in (-1,1):
        b('dark',(s*.651,.514,1.112),(.055,.351,1.618),solid=False)
    for j in range(5):
        z=.336+.308*j
        b('steel',(0,.515,z),(1.256,.324,.027),solid=False)
        if m.lod==2:continue
        b('light',(0,.611,z+.282),(1.238,.037,.02),solid=False)
        for i in range(10):
            x=-.554+i*.123
            color=('white','teal','cranberry','blue','maize','orange','green')[(j*3+i//2)%7]
            if not m.lod and j>=3:
                snack(m,x,z+.014,color)
            elif m.lod:
                b(color,(x,.547,z+.117),(.108,.191,.206),solid=False)
            else:
                bottle=Frame(m,(x,.593,z+.014))
                spindle(bottle,'trim',0,0,[(0,.038),(.008,.042),(.163,.042),(.201,.021),(.216,.021)],10)
                m.rod(color,(x,.593,z+.054),(x,.593,z+.158),.044,10)
                m.rod(color,(x,.593,z+.229),(x,.593,z+.253),.023,10)
            if not m.lod:b('white',(x,.682,z+.006),(.069,.012,.034),solid=False)
    if m.lod<2:
        b('glass_clear',(0,.712,1.122),(1.279,.018,1.593),solid=False)
        for s in (-1,1):
            x=s*.074
            m.rod('aluminium',(x,.788,.662),(x,.788,1.687),.014,12)
            for z in (.678,1.674):
                m.rod('aluminium',(x,.719,z),(x,.788,z),.015,12)
        b('dark',(0,.726,1.122),(.03,.021,1.61),solid=False)
        for i in range(9):
            b('seal',(0,.721,.066+.023*i),(1.167,.007,.009),solid=False)


def checkout(m):
    """Kiosk with scan bed, touchscreen, reader and a second chilled display."""
    b=m.box
    b('oak',(0,0,.456),(1.76,.681,.912))
    b('white',(0,0,.934),(1.82,.741,.044),solid=False)
    b('dark',(.433,-.073,1.265),(.234,.156,.625),solid=False)
    b('black',(.433,.03,1.532),(.433,.11,.626),solid=False)
    b('screen',(.433,.088,1.532),(.401,.008,.594),solid=False)
    b('glass_clear',(-.375,.301,1.263),(.899,.014,.607),solid=False)
    b('steel',(-.375,0,1.562),(.925,.626,.022),solid=False)
    for x in (-.831,.081):
        b('graphite',(x,0,1.263),(.025,.62,.607),solid=False)
    if m.lod==2:return
    for z in (.962,1.25):
        b('steel',(-.375,0,z),(.899,.613,.013),solid=False)
        for j in range(4):
            x=-.696+j*.21
            round_box(m,'white',(x,.047,z+.034),(.185,.262,.055),.022,.009)
            round_box(m,('blue','cranberry','teal','orange')[j],(x,.047,z+.071),(.058,.267,.021),.009,.006)
    b('teal',(.433,.095,1.614),(.299,.011,.171),solid=False)
    b('white',(.433,.098,1.355),(.244,.011,.059),solid=False)
    b('black',(.446,.185,.979),(.256,.224,.046),solid=False)
    b('screen',(.446,.185,1.005),(.166,.128,.009),solid=False)
    if not m.lod:
        # Self-checkout display and illuminated scanning bed.
        b('light',(.446,.185,1.011),(.123,.009,.005),solid=False)
        b('white',(.433,.103,1.701),(.298,.006,.012),solid=False)
        for j in range(3):
            b('trim',(.433,.102,1.503-j*.029),(.261-.044*j,.004,.009),solid=False)
        b('blue',(.433,.106,1.355),(.137,.006,.014),solid=False)
        for i in range(19):
            dx=i*.009
            b('white',(.352+dx,.104,1.61),(.002+.002*(i%3),.005,.083),solid=False)
        for j in range(19):
            x=-.812+j*.09
            b('oak',(x,.352,.449),(.028,.032,.851),solid=False)


def build(k):
    # The long counter spans grid x=262..318 and rotates with the glazing.
    origin=np.array((*xy(262,722),0.))
    def put(key,x=0.,y=0.,yaw=0.):
        group='L1/furniture' if key=='cafe_servery' else 'L1/eigen'
        k.place(key,origin+rot(8.5)@[x,y,0.],8.5+yaw,group=group)
    counter(k.part('cafe_servery'))
    envelope(k.part('eigen_storefront'))
    bay=k.part('eigen_snack_bay')
    rack(bay)
    # This aisle has a shallow rack against the column. The solid triangles
    # are also its collision hulls, so scale the shared arrays once.
    for group in bay.faces.values():
        for triangles in group:
            triangles[:,:,1]*=.72
    cooler(k.part('eigen_merchandiser'))
    checkout(k.part('eigen_kiosk'))
    put('cafe_servery')
    # Six shelves of snacks face the cooler doors from the opposite jamb.
    put('eigen_snack_bay',6.37,-1.127,-90)
    put('eigen_storefront')
    import eigen_appliances, eigen_window
    market_return(k.part('eigen_market_return'))
    eigen_appliances.station(k.part('eigen_coffee_station'))
    put('eigen_market_return')
    # Both coolers open west into the market. The appliance counter
    # faces the opposite way under the sign, toward the atrium tables.
    put('eigen_merchandiser',8.739,-1.089,90)
    put('eigen_merchandiser',8.739,-2.501,90)
    put('eigen_coffee_station',9.51,-1.813,-90)
    put('eigen_kiosk',6.928,-3.193)
    eigen_window.build(k)
