"""Office services, receiving, high bay and electronics equipment.

AC-01 through AC-03 locate the rooms. Equipment styles, counts and poses
within them are representative. The copiers use the Office Service rooms
beside the stair, distinct from the waiting alcoves on the north facade.
"""
from math import pi, cos, sin

from partitions import xy, Z, PX
from seating import proxy
from rehab import block, line
from maker import cabinet, button


def copier(m):
    proxy(m,(-.034,-.048,.645),(.796,.825,1.29))
    block(m,'graphite',(0,0,.084),(.641,.676,.084),.019)
    block(m,'trim',(0,.014,.405),(.682,.693,.574),.029)
    block(m,'dark',(0,-.337,.401),(.638,.022,.549))
    for x in (-.27,.27):
        for y in (-.29,.29):
            m.rod('black',(x-.018,y,.033),(x+.018,y,.033),.033,(16,8,8)[m.lod])
    for i in range(4):
        z=.204+.134*i
        block(m,'white',(0,-.355,z),(.629,.031,.128),.012)
        if m.lod<2:
            block(m,'graphite',(-.032,-.372,z+.022),(.196,.012,.051),.005)
            block(m,'trim',(-.032,-.38,z+.038),(.183,.018,.016))
            block(m,'steel',(.217,-.373,z),(.062,.005,.024))
            block(m,'anodized',(.199,-.376,z),(.017,.005,.017))
    # Recessed output bay and cantilevered scanner.
    block(m,'dark',(0,.011,.727),(.666,.666,.075),.022)
    block(m,'dark',(.011,.244,.875),(.649,.201,.269))
    block(m,'trim',(.254,-.068,.878),(.176,.538,.264),.012)
    block(m,'white',(-.072,-.058,.773),(.246,.316,.018))
    block(m,'white',(-.038,0,1.022),(.773,.708,.119),.035)
    block(m,'black',(-.038,0,1.093),(.742,.695,.024),.008)
    block(m,'white',(-.039,.005,1.14),(.742,.692,.072),.031)
    block(m,'trim',(-.27,-.001,1.214),(.267,.594,.148),.055)
    block(m,'graphite',(.035,-.007,1.209),(.37,.426,.022),.009)
    block(m,'white',(.05,-.008,1.225),(.303,.219,.011))
    for s in (-1,1):
        block(m,'robot_cobalt',(-.032,s*.133,1.232),(.081,.017,.044))
    block(m,'dark',(.205,-.382,1.017),(.246,.09,.171),.017)
    block(m,'screen',(.21,-.431,1.021),(.193,.012,.126))
    if m.lod<2:
        for i in range(3):
            block(m,('anodized','green','orange')[i],(.157+.052*i,-.439,1.04),(.043,.005,.044))
        button(m,.269,-.439,.99,.012,'green')
        for i in range(10):
            block(m,'graphite',(.343,.012+i*.017,.558),(.005,.008,.16))


def receiving(m):
    proxy(m,(0,0,.976),(1.83,.626,1.952))
    for side in (-1,1):
        for end in (-1,1):
            x,y=side*.888,end*.278
            block(m,'steel',(x,y,.976),(.046,.045,1.952))
            if not m.lod:
                for i in range(24):
                    block(m,'dark',(x,y-.023,.09+i*.077),(.013,.004,.026))
        m.beam('steel',(side*.888,-.268,.196),(side*.888,.268,1.884),.031,.024)
    for z in (.19,.78,1.319,1.893):
        block(m,'graphite',(0,0,z-.035),(1.818,.578,.059),.014)
        block(m,'oak',(0,0,z-.007),(1.726,.526,.014))
    # Assorted shipping cartons, paper seals and blank packing slips.
    for x,z,w,d,h,mat in [(-.48,.19,.668,.483,.438,'oak'),(.221,.19,.62,.445,.353,'oak'),
                          (.14,.78,.319,.452,.218,'trim'),(.533,.78,.379,.34,.337,'oak'),
                          (-.481,1.319,.552,.437,.298,'oak'),(.32,1.319,.765,.51,.403,'oak')]:
        block(m,mat,(x,0,z+h/2),(w,d,h),.006)
        if m.lod<2:
            block(m,'limestone',(x,0,z+h),(.053,d+.003,.004))
            block(m,'limestone',(x,-d/2,z+h-.043),(.051,.004,.087))
            block(m,'white',(x+w*.26,-d/2,z+h*.44),(.118,.005,.079))
            if not m.lod:
                for j in range(12):
                    block(m,'dark',(x+w*.26-.044+j*.008,-d/2-.003,z+h*.43),(.002+j%3*.001,.003,.026))
    # Open lost-property tote on the waist-height shelf.
    cx=-.458
    block(m,'blue',(cx,0,.803),(.706,.462,.046),.021)
    for s in (-1,1):
        block(m,'robot_cobalt',(cx,s*.222,.937),(.702,.02,.263))
        block(m,'robot_cobalt',(cx+s*.344,0,.937),(.017,.436,.264))
        block(m,'blue',(cx,s*.224,1.067),(.732,.036,.035),.012)
        block(m,'blue',(cx+s*.352,0,1.067),(.031,.43,.036))
    block(m,'white',(cx,-.234,.952),(.231,.007,.078))
    block(m,'maize',(cx-.094,-.239,.952),(.024,.005,.065))
    m.rod('steel',(cx+.18,0,.819),(cx+.18,0,1.089),.054,16)
    m.rod('black',(cx+.18,0,1.083),(cx+.18,0,1.124),.048,12)
    block(m,'fabric_blue',(cx-.096,-.014,.933),(.319,.338,.229),.062)


def ev_charger(m):
    # Flush backplate on the bay wall. The coiled lead ends in its holster.
    proxy(m,(.025,-.018,.886),(.546,.407,1.347))
    block(m,'graphite',(0,.118,1.219),(.307,.092,.61),.039)
    block(m,'white',(0,.031,1.231),(.34,.155,.655),.074)
    block(m,'dark',(0,-.046,1.242),(.269,.068,.569),.025)
    block(m,'screen',(0,-.084,1.365),(.191,.013,.129))
    block(m,'green',(0,-.087,1.473),(.163,.011,.012))
    block(m,'blue',(0,-.086,1.172),(.131,.016,.137),.007)
    for i in range(3):
        block(m,'white',(-.036+i*.036,-.098,1.174),(.018,.01,.044))
    m.rod('steel',(0,.05,.981),(0,.05,.879),.035,12)
    m.rod('dark',(0,.02,1.01),(0,-.14,1.01),.059,12)
    block(m,'black',(.179,-.002,1.113),(.101,.151,.161),.03)
    line(m,'graphite',[(.189,.006,1.142),(.189,-.117,1.142),(.208,-.158,1.111),
                         (.221,-.146,1.069),(.211,-.122,.965)],.031)
    # Drop and return the charging lead continuously around the hanger.
    wraps=3 if not m.lod else 2
    n=(44,24,12)[m.lod]
    pts=[(0,.05,.91),(.06,.045,.83),(.153,.025,.804),(.204,.001,.762),(.225,-.014,.714)]
    for i in range(wraps*n-n//2+1):
        t=2*pi*i/n
        pts.append((.225*cos(t),-.029-.029*i/n,.657-.39*sin(t)))
    pts.extend([(-.226,-.144,.818),(-.192,-.171,.986),(-.146,-.176,1.048),
                (-.048,-.175,1.093),(.099,-.176,1.048),(.162,-.176,.961),
                (.191,-.155,.943),(.211,-.122,.974)])
    line(m,'black',pts,.012,10)
    if not m.lod:
        for i in range(5):
            button(m,-.055+i*.027,-.091,1.366,.008,'teal')


def assembly(m):
    """Bench-top SMT workcell with feeder bank, XY head and reflow oven."""
    cabinet(m)
    proxy(m,(0,0,1.245),(1.98,.908,.718))
    block(m,'steel',(-.382,.009,.977),(1.168,.741,.182),.027)
    block(m,'graphite',(-.382,.007,1.069),(1.092,.693,.034))
    block(m,'green',(-.39,.046,1.097),(.421,.282,.021))
    for side in (-1,1):
        x=-.382+side*.487
        block(m,'aluminium',(x,.038,1.144),(.063,.618,.153))
        m.rod('steel',(x,-.23,1.239),(x,.336,1.239),.018,12)
        block(m,'dark',(x,.012,1.242),(.088,.082,.089))
    block(m,'aluminium',(-.382,.012,1.322),(1.097,.079,.081))
    block(m,'blue',(-.459,-.034,1.294),(.13,.098,.174),.013)
    for x in (-.488,-.43):
        m.rod('satin',(x,-.045,1.161),(x,-.045,1.225),.019,10)
        m.rod('steel',(x,-.045,1.116),(x,-.045,1.168),.005,8)
    for i in range(8):
        x=-.718+i*.084
        block(m,'steel',(x,-.234,1.098),(.077,.196,.035))
        block(m,'black',(x,-.255,1.12),(.024,.153,.01))
        if not m.lod:
            for j in range(6):
                block(m,'white',(x,-.292+j*.019,1.127),(.013,.009,.005))
    if m.lod<2:
        for i in range(4):
            for j in range(3):
                block(m,'black',(-.547+i*.092,.115-j*.082,1.114),(.061,.041,.013))
        for side in (-1,1):
            block(m,'glass_clear',(-.382+side*.555,0,1.327),(.009,.718,.491))
        block(m,'glass_clear',(-.382,.35,1.331),(1.113,.009,.495))
        block(m,'glass_clear',(-.382,0,1.577),(1.118,.73,.009))
        line(m,'black',[(-.456,-.031,1.366),(-.459,-.012,1.443),(-.403,.042,1.483),
                        (-.16,.081,1.411),(.091,.065,1.308)],.013)
    block(m,'trim',(.596,.009,1.139),(.716,.741,.506),.034)
    block(m,'dark',(.596,-.357,1.183),(.663,.035,.321),.014)
    block(m,'screen',(.596,-.378,1.161),(.587,.018,.193))
    block(m,'steel',(.596,-.398,1.315),(.539,.057,.034),.012)
    block(m,'black',(.596,-.361,.957),(.622,.02,.082))
    block(m,'anodized',(.482,-.376,.957),(.22,.014,.048))
    for i,c in enumerate(('dark','green','cranberry')):
        button(m,.678+.082*i,-.372,.957,.023,c)
    if not m.lod:
        for i in range(12):
            block(m,'dark',(.39+.037*i,.186,1.392),(.014,.228,.005))


def lathe(m):
    proxy(m,(0,0,.759),(1.876,.858,1.518))
    n=(24,12,6)[m.lod]
    for x in (-.658,.623):
        block(m,'dark',(x,0,.044),(.441,.614,.088),.025)
        block(m,'teal',(x,0,.427),(.426,.602,.697),.021)
        block(m,'trim',(x,-.306,.421),(.363,.022,.598),.011)
        button(m,x+.121,-.322,.631,.023)
    block(m,'steel',(0,0,.807),(1.831,.794,.086),.019)
    block(m,'graphite',(0,.34,1.153),(1.819,.045,.679),.017)
    block(m,'teal',(-.668,0,1.133),(.414,.538,.563),.034)
    for i in range(3):
        button(m,-.79+i*.118,-.265,1.164,.044)
        button(m,-.79+i*.118,-.282,1.164,.021,'steel')
    for y in (-.13,.13):
        block(m,'steel',(.21,y,.926),(1.327,.082,.149))
    m.rod('satin',(-.517,-.213,.927),(.856,-.213,.927),.024,n)
    for x,u,r,c in [(-.489,-.404,.116,'dark'),(-.416,-.302,.142,'steel'),
                     (-.32,-.011,.037,'satin'),(.461,.754,.076,'steel'),(.733,.862,.026,'dark')]:
        m.rod(c,(x,0,1.214),(u,0,1.214),r,n)
    for i in range(3):
        a=i*2*pi/3
        m.beam('graphite',(-.286,.034*cos(a),1.214+.034*sin(a)),
               (-.286,.124*cos(a),1.214+.124*sin(a)),.052,.041)
    block(m,'teal',(.629,0,1.101),(.176,.34,.235),.019)
    block(m,'dark',(.164,-.073,1.02),(.384,.539,.084),.017)
    block(m,'graphite',(.096,-.079,1.113),(.187,.26,.104),.016)
    block(m,'steel',(.072,-.048,1.207),(.113,.116,.107),.008)
    block(m,'dark',(.014,-.059,1.211),(.178,.038,.023))
    block(m,'teal',(.164,-.29,.912),(.362,.091,.168),.019)
    button(m,.12,-.335,.905,.079,'black')
    button(m,.12,-.349,.905,.044,'aluminium')
    m.rod('steel',(.06,-.348,.906),(.06,-.426,.906),.011,n)
    if not m.lod:
        for j in range(23):
            x=.385+j*.019
            m.rod('graphite',(x,-.213,.927),(x+.006,-.213,.927),.026,12)
        for j in range(9):
            block(m,'steel',(-.668,-.271,.938+j*.013),(.246,.012,.006))


def lasers(m):
    proxy(m,(0,0,.616),(1.602,.828,1.232))
    block(m,'graphite',(0,0,.044),(1.499,.695,.088),.027)
    block(m,'steel',(0,0,.397),(1.561,.729,.622),.018)
    for side in (-1,1):
        x=side*.393
        c='blue' if side<0 else 'teal'
        block(m,'white',(x,-.365,.399),(.755,.029,.586),.015)
        block(m,'graphite',(x,-.381,.615),(.22,.025,.054))
        block(m,c,(x,0,.799),(.771,.788,.211),.029)
        block(m,'black',(x,0,.916),(.671,.63,.031))
        for s in (-1,1):
            block(m,'trim',(x+s*.352,0,1.052),(.067,.765,.338),.022)
        block(m,'trim',(x,.334,1.051),(.662,.066,.328))
        block(m,'glass',(x,-.019,1.203),(.648,.675,.022))
        block(m,'glass',(x,-.346,1.04),(.651,.018,.297))
        block(m,c,(x,-.358,1.19),(.666,.063,.046),.012)
        block(m,'screen',(x+.19,-.394,.802),(.195,.015,.093))
        button(m,x-.238,-.394,.802,.036,'cranberry')
        block(m,'steel',(x,.054,1.024),(.67,.042,.057))
        block(m,'dark',(x+.123,.052,1.011),(.081,.097,.104),.01)
        if not m.lod:
            for i in range(21):
                block(m,'aluminium',(x-.298+i*.03,0,.942),(.008,.595,.031))
            for i in range(5):
                block(m,'dark',(x,-.381,.209+.021*i),(.579,.007,.011))


def build(k):
    for name,draw in (('mail_copier',copier),('receiving_shelf',receiving),
                      ('ev_charger',ev_charger),('smt_bench',assembly),
                      ('maker_lathe',lathe),('maker_lasers',lasers)):
        draw(k.part(name))
    for level in (2,3):
        k.place('mail_copier',(*xy(353,300.4),Z[level-1]),0,f'L{level}/office_service')
    k.place('receiving_shelf',(*xy(348.3,246.5),0),90,'L1/receiving')
    for y in (256,280):
        k.place('ev_charger',(*xy(456+.239/PX,y),0),90,'L1/garage')
    k.place('smt_bench',(*xy(509.5,326.7),0),-90,'L1/rooms/1141/fixed')
    k.place('maker_lathe',(*xy(807,311),0),180,'L1/rooms/1180A/fixed')
    k.place('maker_lasers',(*xy(813,370),0),180,'L1/rooms/1180/fixed')
