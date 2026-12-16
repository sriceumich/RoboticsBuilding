"""Robot Garden elevation, following the curved AC-01 wall from north to south.

The three entries are on the ground floor only. Cladding modules follow the
same chord endpoints as the glass, so the floor plates need no extra offsets.
"""
import entries


def panel(m, kind, w, h):
    def box(mat, y, z, depth, height, width=w, x=0, solid=False):
        m.box(mat, (x,y,z), (width,depth,height), solid=solid)

    def bank(bottom, top, metal):
        height = top-bottom
        centre = (top+bottom)/2
        back, skin = ('graphite','garden_metal') if metal else ('concrete','limestone')
        box(back, .058, centre, .245, height, solid=True)
        count = 1 if m.lod==2 else max(1, round(w/(.58 if metal else 1.08)))
        rows = 1 if metal or m.lod else max(1,round(height/1.52))
        step = w/count
        for j in range(count):
            x = (j+.5)*step-w/2
            for r in range(rows):
                box(skin,-.091,bottom+(r+.5)*height/rows,.049,height/rows-.012,step-.013,x)
            if metal and not m.lod:
                # Folded aluminium seam with a catch light on the outer edge.
                box('graphite',-.12,centre,.027,height-.022,.016,x-step/2+.009)
                box('garden_metal',-.129,centre,.017,height-.025,.008,x-step/2+.019)
        if metal and m.lod<2:
            box('dark',-.107,top-.008,.023,.014)
            box('garden_metal',-.126,bottom+.013,.038,.02)

    def windows(lo,hi,vent=False):
        mid=(lo+hi)/2
        box('vision',.012,mid,.04,hi-lo,solid=True)
        for z in (lo+.029,hi-.029):
            box('seal',-.031,z,.155,.058)
        box('dark',-.018,mid,.156,hi-lo,.045,-w/2+.023)
        box('steel',-.097,lo-.009,.115,.033)
        if m.lod==2:
            return
        box('seal',-.025,mid,.096,hi-lo,.021)
        if vent:
            box('charcoal',-.035,mid,.047,hi-lo-.09,.36,-w/2+.206)
            for j in range(12):
                box('steel',-.095,lo+.101+j*(hi-lo-.17)/12,.084,.028,.354,-w/2+.206)
        if not m.lod:
            box('satin',-.121,hi-.017,.028,.029)
            box('vision',.076,mid,.012,hi-lo-.08)

    if kind=='blank':
        bank(0,h,True)
    elif kind=='ribbon':
        bank(0,1.13,True)
        windows(1.13,2.62)
        bank(2.62,h,True)
    elif kind=='plinth':
        bank(0,h,False)
    else:
        sill=3.19
        if kind=='walk':
            # Clear paired door below the continuous clerestory.
            for side in (-1,1):
                box('aluminium',0,1.082,.18,2.164,.055,side*(w-.055)/2,True)
            box('aluminium',0,2.192,.18,.056,solid=True)
            box('glass_clear',0,2.705,.021,.97,solid=True)
            box('aluminium',0,2.705,.11,.97,.046)
            for side in (-1,1):
                box('aluminium',0,2.705,.18,.97,.055,side*(w-.055)/2)
            box('steel',0,.003,.17,.006)
        elif kind in ('double','single'):
            entries.doors(m,w,sill,'garden_pair' if kind=='double' else 'service_leaf')
        else:
            bank(0,sill,False)
        windows(sill,h-.39,kind=='vent')
        bank(h-.39,h,False)
