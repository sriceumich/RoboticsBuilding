"""Build /Game/FRB in a clean editor project after prepare_unreal.py."""
import json
from math import cos, radians, sin
from pathlib import Path

import unreal as ue

data = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_intermediate_dir())) / 'FRB'
stage = json.loads((data / 'stage.json').read_bytes())
root = '/Game/FRB'
assets = ue.AssetToolsHelpers.get_asset_tools()
levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
editor = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
mel = ue.MaterialEditingLibrary
mp = ue.MaterialProperty
textures = {}


def props(obj, **values):
    for key, val in values.items():
        obj.set_editor_property(key, val)
    return obj


def import_asset(file, dest, name, factory, options=None):
    task = props(ue.AssetImportTask(), filename=str(data / file), destination_path=dest,
                 destination_name=name, automated=True, save=False, options=options,
                 factory=factory, replace_existing=False)
    assets.import_asset_tasks([task])
    imported = task.get_objects()
    assert len(imported) == 1, (file, imported)
    return imported[0]


def texture(file, kind):
    if file not in textures:
        tex = import_asset(file, root+'/Textures', Path(file).stem, ue.TextureFactory())
        if kind == 'normal':
            # The kit uses glTF's +Y normal convention. Unreal uses -Y.
            props(tex, srgb=False, compression_settings=ue.TextureCompressionSettings.TC_NORMALMAP,
                  flip_green_channel=True)
        elif kind == 'orm':
            props(tex, srgb=False, compression_settings=ue.TextureCompressionSettings.TC_MASKS)
        else:
            props(tex, srgb=True, compression_settings=ue.TextureCompressionSettings.TC_DEFAULT)
        textures[file] = tex
    return textures[file]


def material(name, row):
    mat = assets.create_asset('M_'+name, root+'/Materials', ue.Material, ue.MaterialFactoryNew())
    if row.get('double_sided'):
        props(mat,two_sided=True)
    if 'cutoff' in row:
        props(mat,blend_mode=ue.BlendMode.BLEND_MASKED,opacity_mask_clip_value=row['cutoff'])
    elif row['rgba'][3] < 1:
        props(mat, blend_mode=ue.BlendMode.BLEND_TRANSLUCENT, two_sided=True,
              translucency_lighting_mode=ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)

    def node(typ, x, y, **values):
        obj = mel.create_material_expression(mat, typ, x, y)
        return props(obj, **values)

    def parameter(key, y, val):
        if isinstance(val,list):
            return node(ue.MaterialExpressionVectorParameter, -560, y,
                        parameter_name=key, default_value=ue.LinearColor(*val))
        return node(ue.MaterialExpressionScalarParameter, -560, y,
                    parameter_name=key, default_value=val)

    def sample(key, y, sampler):
        return node(ue.MaterialExpressionTextureSampleParameter2D, -940, y,
                    texture=texture(row[key],key), parameter_name=key.capitalize(),
                    sampler_type=sampler)

    def connect(target, src, y=0, tex=None, channel=''):
        if tex:
            mult = node(ue.MaterialExpressionMultiply, -250, y)
            assert mel.connect_material_expressions(src,'',mult,'A')
            assert mel.connect_material_expressions(tex,channel,mult,'B')
            src = mult
        assert mel.connect_material_property(src,'',target)

    st = ue.MaterialSamplerType
    color = sample('color', -450, st.SAMPLERTYPE_COLOR) if 'color' in row else None
    orm = sample('orm', -80, st.SAMPLERTYPE_MASKS) if 'orm' in row else None
    connect(mp.MP_BASE_COLOR, parameter('Tint',-450,row['rgba']), -350, color)
    connect(mp.MP_METALLIC, parameter('Metallic',-180,row['metal']), -140, orm, 'B')
    connect(mp.MP_ROUGHNESS, parameter('Roughness',0,row['rough']), 40, orm, 'G')
    if orm:
        assert mel.connect_material_property(orm, 'R', mp.MP_AMBIENT_OCCLUSION)
    if 'normal' in row:
        # Mirror glTF's tangent-space XY scale. The Z component is untouched.
        n = row.get('normal_scale',1.)
        connect(mp.MP_NORMAL, parameter('NormalScale',320,[n,n,1.,1.]),
                320, sample('normal',320,st.SAMPLERTYPE_NORMAL))
    if 'cutoff' in row:
        connect(mp.MP_OPACITY_MASK,parameter('Coverage',280,row['rgba'][3]),280,color,'A')
    elif row['rgba'][3] < 1:
        connect(mp.MP_OPACITY, parameter('Opacity',280,row['rgba'][3]))
    if any(row['emissive']):
        connect(mp.MP_EMISSIVE_COLOR, parameter('Emission',490,row['emissive']+[1]))
    mel.recompile_material(mat)
    return mat


def mesh(name, lod, row):
    options = props(ue.FbxImportUI(), automated_import_should_detect_type=False,
                    mesh_type_to_import=ue.FBXImportType.FBXIT_STATIC_MESH,
                    import_mesh=True, import_textures=False, import_materials=False,
                    import_as_skeletal=False)
    props(options.get_editor_property('static_mesh_import_data'),
          combine_meshes=True, auto_generate_collision=False,
          one_convex_hull_per_ucx=True, generate_lightmap_u_vs=False,
          normal_import_method=ue.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    dest = root+'/Meshes' if lod == 0 else '/Game/Staging/LOD'+str(lod)
    obj = import_asset(row['file'], dest, 'SM_'+name, ue.FbxFactory(), options)
    slots = obj.static_materials
    assert len(slots) == len(row['materials']), (name, lod, len(slots), row['materials'])
    for index,slot in enumerate(slots):
        obj.set_material(index, materials[str(slot.material_slot_name)])
    for index,slot in enumerate(slots):
        assert obj.get_material(index) == materials[str(slot.material_slot_name)]
    return obj


def build_module(name, rows):
    obj = mesh(name,0,rows[0])
    for i,row in enumerate(rows[1:],1):
        source = mesh(name,i,row)
        assert editor.set_lod_from_static_mesh(obj,i,source,0,True) == i
        for section in range(source.get_num_sections(0)):
            idx = editor.get_lod_material_slot(source,0,section)
            name_ = source.static_materials[idx].material_slot_name
            desired = obj.get_material_index(name_)
            assert desired >= 0, (name,i,section,name_)
            if editor.get_lod_material_slot(obj,i,section) != desired:
                editor.set_lod_material_slot(obj,desired,i,section)
    if len(rows)>1:
        assert editor.set_lod_screen_sizes(obj,[1.0,0.10,0.028])
    hulls = editor.get_convex_collision_count(obj)
    assert hulls == rows[0]['hulls'], (name, hulls,rows[0]['hulls'])
    for lod,row in enumerate(rows):
        slots = [editor.get_lod_material_slot(obj,lod,i) for i in range(obj.get_num_sections(lod))]
        actual = [str(obj.static_materials[j].material_slot_name) for j in slots]
        assert sorted(actual) == sorted(row['materials']), (name,lod,actual,row['materials'])
        assert obj.get_num_triangles(lod) > 0
    ue.log('FRB_MODULE '+str((name,hulls,[obj.get_num_triangles(i) for i in range(len(rows))])))
    return obj


def spawn(cls, label, folder, xyz, rot=ue.Rotator()):
    pos = ue.Vector(*xyz)
    actor = actors.spawn_actor_from_class(cls,pos,rot)
    actor.set_actor_location_and_rotation(pos,rot,False,True)
    actor.set_actor_label(label)
    actor.set_folder_path('FRB/'+folder)
    return actor


def place(i,p):
    x,y,z = p['xyz']
    obj = meshes[p['module']]
    label = f"FRB_{i:04}_{p['module']}"
    pos = ue.Vector(x*100,-y*100,z*100)
    rot = ue.Rotator(yaw=-p['rz'])
    actor = actors.spawn_actor_from_object(obj,pos,rot)
    actor.set_actor_location_and_rotation(pos,rot,False,True)
    actor.set_actor_label(label)
    actor.set_folder_path('FRB/'+p['group'])
    component = actor.static_mesh_component
    # The road markings use the continuous Fly Lab slab below them.
    if p['module'] == 'fly_driving_course':
        # Persist the profile through reloads. An enabled flag alone can be
        # replaced by the default static mesh profile when the map opens.
        component.set_collision_profile_name('NoCollision')
        actor.set_actor_enable_collision(False)
    if p['group'] == 'Site':
        component.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)

    return actor


def connect_lifts(placements, instances):
    """Bind one controller per shaft to the moving actors from this recipe."""
    controller = ue.load_asset(root+'/Runtime/BP_FRBLift')
    assert controller
    for bank in ('south','north'):
        key = 'lift_'+bank+'_car'
        row,car = next((p,a) for p,a in zip(placements,instances) if p['module']==key)
        x,y,z = row['xyz']
        origin = ue.Vector(x*100,-y*100,0)
        controller_actor = actors.spawn_actor_from_object(controller,origin,ue.Rotator())
        controller_actor.set_actor_location_and_rotation(origin,ue.Rotator(),False,True)
        controller_actor.set_actor_label(bank.title()+' lift')
        controller_actor.set_folder_path('FRB/Elevators')
        moving = {'Car':car}
        for p,a in zip(placements,instances):
            name = p['module']
            if not name.startswith(('lift_cab_door_','lift_door_')):
                continue
            if abs(p['xyz'][1]-y) > .01:
                continue
            side = name.rsplit('_',1)[-1].title()
            key = 'Cab'+side if name.startswith('lift_cab') else side+p['group'][1]
            assert key not in moving and abs(p['xyz'][0]-x) < .63
            moving[key] = a
        assert len(moving)==11
        for name,a in moving.items():
            comp = a.static_mesh_component
            comp.set_mobility(ue.ComponentMobility.MOVABLE)
            comp.set_collision_enabled(ue.CollisionEnabled.QUERY_AND_PHYSICS)
            controller_actor.set_editor_property(name,a)
        props(controller_actor,Height=z*100,Destination=z*100,Opening=62.,
              Depth=278. if bank=='south' else 354.)


def connect_doors(placements, instances, roof_height):
    """Keep the imported leaf pivots and supply paired motion to BP_FRBDoor."""
    bp = ue.load_asset(root+'/Runtime/BP_FRBDoor')
    assert bp
    data = stage['doors']
    claimed = set()
    for pair in data['doors']:
        x,y,z = pair['center']
        center = ue.Vector(100*x,-100*y,100*z+90)
        controller = actors.spawn_actor_from_object(bp,center,ue.Rotator())
        controller.set_actor_location_and_rotation(center,ue.Rotator(),False,True)
        controller.set_actor_label('Walk Lab - '+pair['id'])
        controller.set_folder_path('FRB/Doors/L'+str(pair['level']))
        props(controller,DoorID=pair['id'],TriggerRadius=100*data['open_radius'],
              ReleaseRadius=100*data['hold_radius'],HoldTime=data['hold_seconds'],
              TravelRate=1./data['travel_seconds'])
        assert len(pair['leaves']) == 2
        for side,leaf in zip(('Left','Right'),pair['leaves']):
            i = leaf['roof_index' if roof_height else 'index']
            assert i not in claimed and placements[i]['module']==leaf['module']
            claimed.add(i)
            assert max(abs(a-b) for a,b in zip(placements[i]['xyz'],leaf['xyz'])) < .0002
            assert abs((placements[i]['rz']-leaf['open']+180)%360-180) < .001
            actor = instances[i]
            mesh = actor.static_mesh_component
            mesh.set_mobility(ue.ComponentMobility.MOVABLE)
            mesh.set_collision_enabled(ue.CollisionEnabled.QUERY_AND_PHYSICS)
            controller.set_editor_property(side+'Leaf',actor)
            controller.set_editor_property(side+'Yaw',-leaf['closed'])
            controller.set_editor_property(side+'Turn',leaf['closed']-leaf['open'])
        # Match the source layout in editor. At Play doors respond to visitors.
        controller.call_method('OpenDoors')


def connect_partition(placements, instances, roof_height):
    """Wire the four panes to a single slider with exact absolute end stops."""
    spec = stage['partition']
    if not spec['panels']:
        return
    def xyz(point):
        x,y,z = point
        return ue.Vector(x*100,-y*100,z*100)
    bp = ue.load_asset(root+'/Runtime/BP_FRBPartition')
    assert bp
    center = xyz(spec['center']) + ue.Vector(0,0,90)
    theta = radians(-spec['yaw'])
    axis = ue.Vector(cos(theta),sin(theta),0) * (50*spec['width'])
    controller = actors.spawn_actor_from_object(bp,center,ue.Rotator())
    controller.set_actor_location_and_rotation(center,ue.Rotator(),False,True)
    controller.set_actor_label('Glass wall - 1020 and 1010')
    controller.set_folder_path('FRB/Doors/L1')
    panes, shut, stacked = [], [], []
    for panel in spec['panels']:
        i = panel['roof_index' if roof_height else 'index']
        assert placements[i]['module']==panel['module'] and instances[i] not in panes
        assert max(abs(a-b) for a,b in zip(placements[i]['xyz'],panel['closed'])) < .0002
        assert abs((placements[i]['rz']-spec['yaw']+180)%360-180) < .001
        actor = instances[i]
        mesh = actor.static_mesh_component
        mesh.set_mobility(ue.ComponentMobility.MOVABLE)
        mesh.set_collision_enabled(ue.CollisionEnabled.QUERY_AND_PHYSICS)
        panes.append(actor)
        shut.append(xyz(panel['closed']))
        stacked.append(xyz(panel['open']))
    assert len(panes)==4
    # Box sweeps include the frame plus a small margin around each panel.
    props(controller,Panels=panes,Shut=shut,Stacked=stacked,Count=len(panes),
          EdgeA=center-axis,EdgeB=center+axis,Orientation=ue.Rotator(yaw=-spec["yaw"]),
          HalfSize=ue.Vector(50*spec['width']/len(panes)+1.,4.,50*spec['height']),
          TravelRate=1./spec['travel_seconds'],Radius=100*spec['radius'])
    controller.call_method('ClosePartition')


def connect_rooms(placements, instances, roof_height):
    """Embed three preset transforms per furnishing and the exact floor boundary."""
    asset = ue.load_asset(root+'/Runtime/BP_FRBRoom')
    assert asset
    bound = set()
    for room in stage['rooms']:
        points = [(100*x,-100*y) for x,y in room['polygon']]
        x,y = zip(*points)
        origin = ue.Vector((min(x)+max(x))/2,(min(y)+max(y))/2,room['floor']*100+100)
        limits = ue.Vector((max(x)-min(x))/2,(max(y)-min(y))/2,112.)
        # Each edge stores the half-open Y range and the slope and intercept
        # of X(Y). Horizontal edges cannot cross the ray used by BP_FRBRoom.
        boundary = []
        for (ax,ay),(bx,by) in zip(points,points[1:]+points[:1]):
            if abs(by-ay) < .00001:
                continue
            slope = (bx-ax)/(by-ay)
            boundary.append(ue.Vector4(min(ay,by),max(ay,by),slope,ax-slope*ay))
        x,y,z = room['safe']
        stand = ue.Vector(x*100,-y*100,z*100+92)
        controller = actors.spawn_actor_from_object(asset,origin,ue.Rotator())
        controller.set_actor_location_and_rotation(origin,ue.Rotator(),False,True)
        controller.set_actor_label('Room '+room['id']+' - '+room['title'])
        controller.set_folder_path('FRB/Layouts/L'+str(room['level']))
        props_ = []
        for item in room['items']:
            i = item['roof_index' if roof_height else 'index']
            assert i not in bound and placements[i]['module']==item['module'], item
            bound.add(i)
            inst = instances[i]
            inst.static_mesh_component.set_mobility(ue.ComponentMobility.MOVABLE)
            props_.append(inst)
        names, targets = [], []
        for layout in room['layouts']:
            names.append(room['id']+'   /   '+room['title']+'   /   '+layout['name'])
            assert len(layout['poses']) == len(props_)
            for x,y,z,yaw in layout['poses']:
                targets.append(ue.Transform(
                    ue.Vector(x*100,-y*100,z*100),ue.Rotator(yaw=-yaw),ue.Vector(1,1,1)))
        assert names and boundary and props_
        props(controller, RoomNumber=room['id'], Labels=names, Furnishings=props_,
              Destinations=targets, Boundary=boundary, Origin=origin, Limits=limits, StandPoint=stand,
              LayoutCount=len(names), ItemCount=len(props_), EdgeCount=len(boundary))


def presentation(roof_height):
    sun = spawn(ue.DirectionalLight,'Southwest sunlight','Light',(0,0,4700),
                ue.Rotator(pitch=-39,yaw=-59))
    key = sun.get_component_by_class(ue.DirectionalLightComponent)
    key.set_mobility(ue.ComponentMobility.MOVABLE)
    props(key, atmosphere_sun_light=True, intensity=8.0, light_source_angle=1.25)
    spawn(ue.SkyAtmosphere,'Clear daylight','Light',(0,0,0))
    sky = spawn(ue.SkyLight,'Sky fill','Light',(0,0,4500))
    fill = sky.get_component_by_class(ue.SkyLightComponent)
    fill.set_mobility(ue.ComponentMobility.MOVABLE)
    props(fill, real_time_capture=True, intensity=1.0)
    for i,pos in enumerate(((355,1640,390),(1210,1120,730),(1950,650,1050))):
        lamp = spawn(ue.PointLight,'Atrium fill '+str(i+1),'Light',pos)
        light = lamp.get_component_by_class(ue.PointLightComponent)
        light.set_mobility(ue.ComponentMobility.MOVABLE)
        props(light, intensity=1700., attenuation_radius=1480., source_radius=48.,
              cast_shadows=False, use_temperature=True, temperature=4350.)
    for label,pos,intensity,radius,kelvin in [
        ('Walking Lab front',(187,-169,367),1480.,692.,4780.),
        ('Walking Lab rear',(-180,-730,378),1190.,573.,4810.),
        ('Fly Lab',(-795,777,429),1440.,661.,4870.),
        ('Fly Lab office',(-1080,1320,287),810.,405.,4210.),
        ('Flight shaft',(-790,787,1480 if roof_height else 1115),1890.,947.,4920.),
        ('MABEL',(2836,600,210),99.,226.,4400.),
        ('Eigen counter',(680,1929,277),820.,456.,3530.),
        ('Eigen shop',(1060,2018,260),613.,310.,3700.),
        ('Eigen appliances',(1382,1988,251),449.,275.,4100.)]:
        lamp = spawn(ue.PointLight,label+' fill','Light',pos)
        light = lamp.get_component_by_class(ue.PointLightComponent)
        light.set_mobility(ue.ComponentMobility.MOVABLE)
        props(light, intensity=intensity, attenuation_radius=radius, source_radius=31.,
              cast_shadows=False, use_temperature=True, temperature=kelvin)
    # Cover work areas with downward panels. Seed at furnished spots so
    # irregular labs keep their lights inside the footprint. The two robot
    # labs already have dedicated lights above.
    for room in stage['rooms']:
        if room['id'] in ('1010','1020'):
            continue
        points = [tuple(p[:2]) for p in room['layouts'][0]['poses']]
        center = tuple(sum(p[i] for p in points)/len(points) for i in (0,1))
        def distance(a,b):
            return (a[0]-b[0])**2+(a[1]-b[1])**2
        spots = [min(points,key=lambda p:distance(p,center))]
        while True:
            far = max(points,key=lambda p:min(distance(p,s) for s in spots))
            if min(distance(far,s) for s in spots) <= 4.5**2:
                break
            spots.append(far)
        for i,(x,y) in enumerate(spots):
            label = 'Room '+room['id']+' panel '+str(i+1)
            pos = (100*x,-100*y,100*room['floor']+341)
            lamp = spawn(ue.RectLight,label,'Light/Rooms',pos,ue.Rotator(pitch=-90.))
            light = lamp.get_component_by_class(ue.RectLightComponent)
            light.set_mobility(ue.ComponentMobility.MOVABLE)
            props(light, intensity_units=ue.LightUnits.LUMENS, intensity=4600.,
                  attenuation_radius=620., source_width=120., source_height=51.,
                  cast_shadows=False, use_temperature=True, temperature=4300.)
    for label,pos,aim,fov in stage['cameras']:
        rot = ue.MathLibrary.find_look_at_rotation(ue.Vector(*pos),ue.Vector(*aim))
        cam = spawn(ue.CameraActor,label,'Cameras',pos,rot)
        lens = cam.get_component_by_class(ue.CameraComponent)
        props(lens, field_of_view=fov)
        if label in stage['camera_aspects']:
            props(lens, constrain_aspect_ratio=True, aspect_ratio=stage['camera_aspects'][label])
        if label == 'South':
            start, facing = pos, rot
    spawn(ue.PlayerStart,'South lift lobby','Cameras',(1382.8518,195.,92.),ue.Rotator(yaw=-90.))
    viewport = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
    viewport.set_level_viewport_camera_info(ue.Vector(*start),facing)


if not editor:
    raise RuntimeError('Launch the full editor with -ExecutePythonScript.')
if ue.EditorAssetLibrary.does_directory_exist(root+'/Meshes'):
    raise RuntimeError('Use a fresh scratch project. /Game/FRB already exists.')
assert levels.new_level(root+'/Building')
materials = {name:material(name,row) for name,row in stage['materials'].items()}
assert ue.EditorAssetLibrary.save_loaded_assets(list(textures.values())+list(materials.values()),False)
meshes = {name:build_module(name,rows) for name,rows in stage['modules'].items()}
assert ue.EditorAssetLibrary.save_loaded_assets(list(meshes.values()),False)


def populate(placements, roof_height):
    instances = [place(i,p) for i,p in enumerate(placements)]
    connect_lifts(placements,instances)
    connect_rooms(placements,instances,roof_height)
    connect_doors(placements,instances,roof_height)
    connect_partition(placements,instances,roof_height)
    presentation(roof_height)
    actors.clear_actor_selection_set()
    assert levels.save_current_level()


populate(stage['placements'],False)
assert levels.new_level(root+'/RoofHeight')
populate(stage['roof_placements'],True)
ue.log('FRB_SAVED '+str((len(meshes),len(stage['placements']))))
