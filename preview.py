"""Blender batch import and daylight photography of the exported kit."""
import bpy, sys, os, json
from mathutils import Vector
from pathlib import Path
from math import radians
ROOT=Path(__file__).resolve().parent
OUT=Path(os.getenv('FRB_PHOTOS',ROOT/'views'))
OUT.mkdir(parents=True,exist_ok=True)
fast=bool(os.getenv('FAST'))
targets=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['south','atrium','portal','level_1']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=7 if fast else 36
sc.cycles.use_denoising=True
sc.cycles.max_bounces=7
sc.cycles.transparent_max_bounces=192
sc.cycles.diffuse_bounces=3
sc.cycles.sample_clamp_indirect=5
sc.cycles.adaptive_threshold=.035
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.filepath='//views/south.png'
prefs=bpy.context.preferences.addons['cycles'].preferences
for backend in ('OPTIX','CUDA','HIP','METAL'):
    try:
        prefs.compute_device_type=backend
        prefs.refresh_devices()
        if not any(d.type==backend for d in prefs.devices):continue
        for d in prefs.devices:d.use=d.type==backend
        sc.cycles.device='GPU'
        break
    except (TypeError,RuntimeError):pass
def collection(name,parent):
    c=bpy.data.collections.new(name)
    parent.children.link(c)
    return c
site=collection('Context • optional',sc.collection)
lights=collection('Daylight and lighting',sc.collection)
cameras=collection('Views',sc.collection)
structure=collection('Ford Robotics Building',sc.collection)
groups={'':structure}
def group(label):
    if label not in groups:
        prefix,_,child=label.rpartition('/')
        groups[label]=collection(label,group(prefix))
    return groups[label]
def move(obj,col):
    if col not in list(obj.users_collection):col.objects.link(obj)
    for old in list(obj.users_collection):
        if old!=col:old.objects.unlink(obj)
def import_file(file):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT/file),merge_vertices=False,import_pack_images=True)
    return sorted(set(bpy.data.objects)-before,key=lambda o:o.name)
objects=import_file('LOD0.glb')
slots={item[field]:(room['id'],slot) for room in json.loads((ROOT/'rooms/layouts.json').read_text())['rooms']
       for slot,item in enumerate(room['items']) for field in ['index']}
for o in objects:
    if o.get('module'):
        index=int(o.name.split('_')[1])
        if index in slots:o['room_id'],o['room_slot']=slots[index]
    move(o,group(o.get('group','anchors')))
for o in import_file('site.glb'):move(o,site)
for c in list(bpy.data.collections):
    if c not in (lights,cameras) and not len(c.objects) and not len(c.children):bpy.data.collections.remove(c)
def plane():
    bpy.ops.mesh.primitive_plane_add(size=8500,location=(0,0,-.73))
    o=bpy.context.object
    move(o,site)
    o.name='Presentation • ground'
    m=bpy.data.materials.new('Stone background')
    m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.68,.681,.665,1)
    o.data.materials.append(m)
plane()
def look(o,pos,at):
    o.location=pos
    o.rotation_euler=(Vector(at)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def lamp(name,kind,pos,at,power,colour,size,indoor=False):
    data=bpy.data.lights.new(name,kind)
    data.energy=power
    data.color=colour
    if kind=='SUN':data.angle=radians(size)
    elif kind=='AREA':data.shape='DISK';data.size=size
    else:data.shadow_soft_size=size
    o=bpy.data.objects.new(name,data)
    lights.objects.link(o)
    look(o,pos,at)
    o['interior']=indoor
    if indoor:o.visible_glossy=False
    return o
sky=bpy.data.worlds.new('Partly cloudy')
sc.world=sky
sky.use_nodes=True
n=sky.node_tree.nodes.new
connect=sky.node_tree.links.new
bg=sky.node_tree.nodes.get('Background')
path=Path(os.getenv('FRB_SKY',ROOT/'textures/kloofendal_48d_partly_cloudy_puresky_4k.hdr'))
if path.is_file():
    env=n('ShaderNodeTexEnvironment')
    env.image=bpy.data.images.load(str(path))
    clip=n('ShaderNodeVectorMath')
    clip.operation='MINIMUM'
    clip.inputs[1].default_value=(7,7,7)
    connect(env.outputs[0],clip.inputs[0])
    connect(clip.outputs[0],bg.inputs[0])
else:bg.inputs[0].default_value=(.66,.773,.93,1)
bg.inputs[1].default_value=.68
sun=lamp('Afternoon','SUN',(-27,-53,38),(0,0,0),3.45,(1,.88,.72),3.8)
for x,y,h,size in [(3,-18,10,9),(14,-16,11,10),(27,-11,11,10),(40,-8,13,7),(-5,-3,7,6)]:
    lamp('Atrium bounce','AREA',(x,y,h),(x,y,0),1050,(1,.895,.74),size,True)
for x,y in [(3,-9),(14,-3),(24,-3),(31,-3),(39,-3),(49,-3)]:
    for z in [0,5.18,9.6,14.02]:lamp('Gallery','AREA',(x,y,z+3.84),(x,y,z),210,(1,.887,.752),3.1,True)
for x,y,z in [(13.83,.0,0),(14.16,20.425,5.18)]:
    lamp('Cab diffuser','AREA',(x,y+1.14,z+2.48),(x,y+.58,z),84,(1,.91,.83),1.35,True)
    lamp('Lobby downlight','AREA',(x,y-1.35,z+2.94),(x,y,z+1.25),88,(1,.96,.92),1.58,True)
lamp('Exhibit fill','AREA',(28.36,-6.,2.114),(28,-6,1.04),26,(1.,.967,.887),1.25,True)
lamp('Office softbox','AREA',(50.0,19.53,3.09),(50.3,20.86,.75),170,(.95,.97,1.),2.48,True)
# Approximate coated glass in Cycles, with daylight transmission through the two glass faces.
for mat in bpy.data.materials:
    if not mat.node_tree:continue
    base=mat.name.partition('.')[0]
    p=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not p:continue
    node=mat.node_tree.nodes.new
    wire=mat.node_tree.links.new
    if base in ('vision','glass','glass_clear','frit'):
        values={'vision':(.27,(.78,.895,.982,1)), 'glass':(.14,(.91,.97,.985,1)),
                'glass_clear':(.043,(.978,.994,1,1)), 'frit':(.34,(.754,.865,.946,1))}
        ratio,col=values[base]
        p.inputs['Metallic'].default_value=.87
        p.inputs['Roughness'].default_value=.105 if base!='frit' else .22
        p.inputs['Alpha'].default_value=1
        p.inputs['Base Color'].default_value=(.36,.565,.752,1)
        trans=node('ShaderNodeBsdfTransparent')
        trans.inputs[0].default_value=col
        out=next(nn for nn in mat.node_tree.nodes if nn.type=='OUTPUT_MATERIAL')
        mix=node('ShaderNodeMixShader')
        mix.inputs[0].default_value=ratio
        wire(trans.outputs[0],mix.inputs[1]);wire(p.outputs[0],mix.inputs[2]);wire(mix.outputs[0],out.inputs[0])
    elif base=='light':
        p.inputs['Emission Strength'].default_value=6
    elif base in ('floor','polished','fin','steel','aluminium','white','maize','panel','oak') and not fast:
        bev=node('ShaderNodeBevel')
        bev.samples=3
        bev.inputs['Radius'].default_value=.004
        if p.inputs['Normal'].is_linked:
            wire(p.inputs['Normal'].links[0].from_socket,bev.inputs['Normal'])
        wire(bev.outputs[0],p.inputs['Normal'])
lamp('Walk diffuse','AREA',(1.6,3,4),(.78,4.63,0),449,(.94,.97,1.),6.1,True)
lamp('Walk fill','AREA',(-2.3,8,4),(.78,4.63,0),205,(.94,.97,1.),3.1,True)
lamp('Flight overhead','AREA',(-8.1,-7.4,13.28),(-7,-7.88,0),1350,(1,.975,.95),6.5,True)
lamp('Control desks','AREA',(-10.55,-9.92,3.38),(-10.6,-10.27,0),295,(1,.96,.90),4.7,True)
lamp('Fly diffuse','AREA',(-8.6,-8.12,5),(-9.22,-7.27,0),402,(.94,.97,1.),4.1,True)
lamp('Counter','AREA',(6.06,-21.04,2.73),(6.36,-21.75,1.67),70,(1,.945,.84),2.46,True)
lamp('Market fill','AREA',(10.23,-19.73,2.8),(11.36,-20.33,1.1),65,(1,.93,.85),1.62,True)
lamp('Coffee counter','AREA',(13.31,-20.03,2.41),(12.58,-20.04,1.18),51,(1,.919,.81),1.85,True)
lamp('Merchandise','AREA',(11.34,-19.48,2.82),(12.11,-20.9,1.38),69,(1,.965,.92),2.15,True)
for x,y,z in [(21,5,0),(24,11,0),(31.7,4,0),(31.7,11,0),(42,4,0),(44,11,0),
              (51,4,0),(53,11,0),(25,21,0),(59,21,0),(24,22,0),(2,6,5.18),
              (4.3,7.7,5.18),(21,5,5.18),(21,11,5.18),(41,6,5.18),(42,11,5.18),
              (68,10,9.60),(74,12,9.60),(50,8,9.60),(51,12,9.60)]:
    lamp('Laboratory','AREA',(x,y,z+(4.1 if not z else 3.7)),(x,y,z),450,(.94,.975,1.),4,True)
lamp('Walk entry','AREA',(11.75,-3.02,3.47),(8.93,-1.96,1.3),156,(1,.96,.92),3.4,True)
lamp('Robot storage','AREA',(6.45,13.7,3.88),(6.2,12.36,.78),263,(1,.975,.96),3.7,True)
lamp('Garage skylight','AREA',(29.7,26.9,4.26),(28.83,26.75,.73),510,(.96,.98,1),4.2,True)
lamp('Office paper','AREA',(25.73,31.43,8.49),(25.74,33.4,6.5),206,(1,.967,.91),2.8,True)
lamp('West lab','AREA',(-3.6,.94,3.95),(-2.65,.21,.05),169,(.96,.98,1),3,True)
lamp('Commons stair','AREA',(32.2,25.5,9.17),(31.34,23.19,6.3),486,(1,.96,.9),3.1,True)
lamp('Commons wash','AREA',(29.73,20.3,12.7),(31.1,23.41,7.6),930,(1,.98,.93),5.,True)
swings={l['index']:l for d in json.loads((ROOT/'doors/doors.json').read_text())['doors'] for l in d['leaves']}
sliders={p['index']:p for p in json.loads((ROOT/'doors/partition.json').read_text())['panels']}
lamp('Workshop task','AREA',(-1.0,13.7,3.25),(-1.4,13.6,1.14),178,(1,.965,.885),2.6,True)
lamp('Tank fill','AREA',(19.42,26.84,4.55),(21.4,29.1,1.3),287,(.914,.968,1.),3.95,True)
lamp('Flight threshold','AREA',(-3.05,-3.47,4.2),(-5.2,-6.55,1.2),231,(.965,.97,1.),3.5,True)
views={
 'road_course':((-4.359,-9.504,4.71),(-5.026,-8.68,.001),28,0,1.39),
 'partition_closed':((-7.934,-7.60,1.44),(-4.413,-4.861,1.51),19,0,1.73),
 'partition_open':((-7.934,-7.60,1.44),(-4.413,-4.861,1.51),19,0,1.73),
 'marsh':((18.37,25.28,3.12),(21.07,29.56,1.22),19,0,1.49),
 'mcneil':((3.85,1.32,1.36),(.13,6.4,2.55),20,0,1.48),
 'workshop':((.46,12.91,1.58),(-1.4,13.6,1.204),26,0,1.59),
 'walk_doors':((12.97,-3.34,1.53),(9.13,-1.94,1.34),29,0,1.57),
 'robot_glass':((6.07,-8.66,1.42),(5.22,-6.94,1.25),43,0,1.59),
 'blinds':((25.39,30.99,6.7),(25.91,33.92,6.8),25,0,1.5),
 'tracks':((31.65,25.13,1.62),(29.12,26.87,.77),29,0,1.47),
 'rc_pair':((-2.234,-1.197,.775),(-2.556,.218,.138),47,0,1.787),
 'storage_doors':((8.03,8.26,1.6),(7.15,12.71,1.33),25,0,1.62),
 'commons_stair':((34.57,26.31,6.68),(30.4,23.55,7.41),19,0,1.42),
 'rehab':((26.1,1.31,2.27),(22.26,7.27,1.15),18,0,1.78),
 'gait':((26.9,13.95,2.72),(22.69,8.01,1.05),20,0,1.76),
 'classroom':((37.91,1.35,3.1),(47.6,8.2,1.08),21,0,1.73),
 'seminar':((28.15,1.22,2.46),(31.71,9.61,1.23),21,0,1.72),
 'instruction':((7.10,-.5,7.28),(2.2,6.5,6.01),22,0,1.74),
 'electronics':((29.42,18.75,1.78),(24.5,23.6,1.07),22,0,1.76),
 'fabrication':((56.41,18.92,1.73),(60.91,23.47,1.13),23,0,1.72),
 'roahm':((66.23,7.36,11.52),(71.33,11.65,10.28),21,0,1.74),
 'manipulation':((22.61,5.12,6.78),(21.18,7.63,6.32),32,0,1.75),
 'underwater':((43.89,5.53,6.9),(41.11,7.71,6.14),31,0,1.74),
 'zoetic':((49.9206,5.9053,11.27),(50.4206,7.7553,10.843),32,0,1.92),
 'insect':((49.9056,7.3163,10.71),(49.8196,7.6633,10.578),46,0,1.68),
 'garden_elevation':((-15.01,47.96,11.65),(-3.76,12,4.07),24.48,0,1.905),
 'verge':((-16.5,17.1,1.52),(-19.2,11.5,1.26),35,0,1.81),
 'garden_axis':((-12.6,.25,1.55),(-11.37,12.6,.88),21,0,1.72),
 'mars_course':((90.3,14.23,1.34),(93.23,25.16,.61),24,0,1.77),
 'concrete':((23.52,-15.27,.575),(23.92,-15.83,0),38,0,1.6),
 'mabel':((31.04,-4.54,1.4),(28,-6,1.083),27,0,1.45),
 'robots':((1.04,-1.22,1.02),(1.,1.27,.56),19,0,1.75),
 'quadruped':((2.167,.576,.811),(.72,.854,.282),34,0,1.43),
 'manipulator':((.022,-.111,1.188),(-.918,1.403,.699),34,0,1.08),
 'biped':((-1.176,4.389,1.04),(-.044,6.363,.742),44,0,1.03),
 'walk_view':((4.2,-6.92,1.46),(.07,3.16,1.32),30,0,1.66),
 'atrium_wide':((37,-7.67,1.55),(13.76,-10.4,6.65),23,0,1.63),
 'walk_lab':((4.56,-1.84,1.21),(.58,3.2,.93),22,0,1.62),
 'treadmill':((-3.44,4.45,1.79),(-.06,6.54,.55),26,0,1.62),
 'fly_lab':((-3.46,-8.71,1.54),(-9.70,-6.63,1.41),18,0,1.62),
 'fly_office':((-10.14,-14.,1.57),(-11.03,-7.56,1.32),20,0,1.62),
 'fly_shaft':((-5.,-8.08,1.56),(-8.42,-7.87,9.60),14,0,1.02),
 'fly_gallery':((-11.36,-12.80,6.74),(-8.15,-6.92,4.31),18,0,1.62),
 'fly_plan':((-8.52,-8.95,44),(-8.52,-8.95,0),30,19.6,1.0),
 'airframe':((-6.41,-5.64,1.42),(-7.93,-5.03,.985),34,0,1.62),
 'mars':((109,12,2.6),(89.5,24.5,1.68),31,0,1.6),
 'garden':((-6.0,10.9,1.7),(-12.95,12.50,.67),19,0,1.6),
 'eigen':((8.36,-12.92,1.61),(8.11,-19.78,1.61),21,0,1.80),
 'coolers':((16.48,-16.03,1.57),(12.2,-19.57,1.64),26,0,1.64),
 'eigen_market':((9.53,-18.32,1.46),(11.41,-20.83,1.21),18.5,0,1.65),
 'window_counter':((26.68,-17.1,1.49),(19.27,-20.34,1.07),25,0,1.75),
 'approach':((-15.3,-30.4,1.73),(-2,-19,3.76),25,0,1.67),
 'east_doors':((81,-10,1.75),(60,1.48,3.89),27,0,1.65),
 'forum':((30.1,-10.87,1.61),(14.9,-11.5,3.51),24,0,1.66),
 'office':((51.52,18.99,1.12),(50.06,20.61,.64),28,0,1.53),
 'cafe':((17.62,-14.93,1.29),(21.2,-17.25,.63),32,0,1.59),
 'lounge':((7.31,-11.73,1.34),(4.84,-9.58,.77),35,0,1.6),
 'elevator':((15.18,-4.13,1.52),(13.62,.58,1.43),34,0,1.47),
 'stair':((19.78,-10.69,6.68),(15.02,-12.49,3.52),23,0,1.55),
 'south':((103,-153,65),(38,6,5),38,0,1.74),
 'atrium':((1.56,-18.34,1.6),(16.74,-10.02,4.35),19,0,1.60),
 'portal':((108,-50,4.3),(47,-2,8.3),28,0,1.89),
 'entrance':((-51,-77,6.5),(13,-4,7.8),33,0,1.9),
 'level_1':((39,-46,105),(39,9,0),40,154,1.46),
 'aerial':((-54,-139,63),(34,5,5),38,0,1.77),
}
for i in (2,3,4):views[f'level_{i}']=views['level_1']
cams={}
for name,(pos,at,mm,scale,aspect) in views.items():
    data=bpy.data.cameras.new(name)
    data.lens=mm
    if name in ('quadruped','manipulator','biped'):
        data.dof.use_dof=True
        data.dof.focus_distance=(Vector(pos)-Vector(at)).length-.095
        data.dof.aperture_fstop=5.6
    data.clip_end=1500
    data.clip_start=.045
    if scale:data.type='ORTHO';data.ortho_scale=scale
    o=bpy.data.objects.new(name,data)
    cameras.objects.link(o)
    look(o,pos,at);cams[name]=o
def compose(name):
    sc.camera=cams[name]
    w=980 if fast else 2160
    sc.render.resolution_x=w;sc.render.resolution_y=round(w/views[name][-1])
    inside=name in ('road_course','partition_closed','partition_open','marsh','mcneil','workshop','walk_doors','robot_glass','blinds','tracks','rc_pair','storage_doors','commons_stair','rehab','gait','classroom','seminar','instruction','electronics','fabrication','roahm','manipulation','underwater','zoetic','insect','quadruped','manipulator','biped','robots','mabel','atrium','stair','elevator','cafe','lounge','office','forum','walk_lab','fly_lab','fly_office','fly_shaft','fly_gallery','airframe','eigen','coolers','eigen_market','window_counter','treadmill','concrete','walk_view','atrium_wide')
    cut=name.startswith('level_') or name=='fly_plan'
    for o in objects:
        label=o.get('group','')
        if label=='L1/partition':
            panel=sliders[int(o.name.split('_')[1])]
            o.location=panel['open' if name=='partition_open' else 'closed']
        if label=='L1/swing':
            leaf=swings[int(o.name.split('_')[1])]
            o.rotation_mode='XYZ'
            o.rotation_euler=(0,0,radians(leaf['closed' if name=='walk_doors' else 'open']))
        o.hide_render=cut and (not label.startswith('L'+('1' if name=='fly_plan' else name[-1])+'/') or label.endswith('ceiling'))
    for o in lights.objects:
        if o.get('interior'):o.hide_render=cut
    sc.view_settings.exposure=.42 if inside else .13
    sc.render.filepath=str(OUT/(name+'.png'))
    bg.inputs[1].default_value=.97 if inside else .86
    sun.data.energy=2.6 if inside else 3.15
    direction=(43,-45,45) if name in ('atrium','portal') else (-31,-55,45)
    if name in ('verge','garden','garden_axis'):
        direction=(-11,-39,68)
        sun.data.energy=4.
        sc.view_settings.exposure=.53
    if name=='garden_elevation':
        direction=(-32,9,47)
        sun.data.energy=4.2
        sc.view_settings.exposure=.35
    look(sun,direction,(0,0,0))
def add_roof_scene():
    # Each placement shares its original mesh. Read the same alternate recipe
    # as the native editors so changes to the assembly never need hand copying.
    sc.name='Plan'
    roof=sc.copy()
    roof.name='Roof height'
    roof.use_fake_user=True
    roof.camera=cams['fly_shaft']
    roof.render.filepath='//variants/roof_height.png'
    roof.render.resolution_y=round(roof.render.resolution_x/views['fly_shaft'][-1])
    roof.view_settings.exposure=.42
    for child in list(roof.collection.children):
        roof.collection.children.unlink(child)
    for child in (lights,cameras,site):
        roof.collection.children.link(child)
    assembly=collection('Ford Robotics Building • Roof height',roof.collection)
    by_group={}
    prototypes={o['module']:o for o in objects if o.get('module')}
    for o in objects:
        if not o.get('module'):assembly.objects.link(o)
    roof_slots={item['roof_index']:(room['id'],slot)
                for room in json.loads((ROOT/'rooms/layouts.json').read_text())['rooms']
                for slot,item in enumerate(room['items'])}
    for i,item in enumerate(json.loads((ROOT/'variants/roof_height.json').read_bytes())['placements']):
        key=item['group']
        if key not in by_group:by_group[key]=collection('Roof • '+key,assembly)
        obj=prototypes[item['module']].copy()
        obj['group']=key
        for field in ('room_id','room_slot'):
            if field in obj:del obj[field]
        if i in roof_slots:obj['room_id'],obj['room_slot']=roof_slots[i]
        obj.location=item['xyz']
        obj.rotation_mode='XYZ'
        obj.rotation_euler=(0,0,radians(item['rz']))
        by_group[key].objects.link(obj)
    bpy.context.window.scene=roof
    bpy.context.view_layer.update()
    bpy.context.window.scene=sc
    return roof

if targets==['all']:targets=list(views)
for name in targets:
    compose(name)
    bpy.ops.render.render(write_still=True)
if not fast:
    compose('fly_shaft')
    roof=add_roof_scene()
    if 'fly_shaft' in targets:
        roof.render.filepath=str(OUT.parent/'variants/roof_height.png')
        bpy.ops.render.render(scene=roof.name,write_still=True)
    roof.cycles.device='CPU'
    roof.render.filepath='//variants/roof_height.png'
    compose('south')
    sc.render.filepath='//views/south.png'
    sc.cycles.device='CPU'
    bpy.ops.object.select_all(action='DESELECT')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.clip_end=2000
                v.region_3d.view_distance=97
                v.region_3d.view_location=(30,7,7)
                v.region_3d.view_rotation=cams['south'].rotation_euler.to_quaternion()
                v.shading.color_type='MATERIAL'
                v.overlay.show_extras=False
                v.overlay.show_floor=False
    # Internal text blocks survive sending the blend file on its own.
    for filename in ['LICENSE','CITATION.cff','textures/SOURCES.md',
                     'textures/Sky.txt','textures/DejaVu.txt','textures/Metal024.txt',
                     'textures/Plaster007.txt','rooms/arrange.py','rooms/layouts.json','doors/doors.json','doors/partition.json']:
        notice=bpy.data.texts.new(Path(filename).name)
        notice.use_fake_user=True
        notice.write((ROOT/filename).read_text(encoding='utf-8'))
    for scene in (sc,roof):
        scene['Credit']='Sean Rice, University of Michigan'
        scene['Terms']='See LICENSE and CITATION.cff in the Text Editor'
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Ford_Robotics.blend'),compress=True)
