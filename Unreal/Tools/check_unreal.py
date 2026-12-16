"""Open the saved level and cross-check native data against the staged GLB recipe."""
from pathlib import Path
import json
from math import cos, radians, sin

import unreal as ue

data = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_intermediate_dir())) / 'FRB'
stage = json.loads((data / 'stage.json').read_bytes())
root = '/Game/FRB'
editor = (ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
          or ue.StaticMeshEditorSubsystem.get_default_object())

materials = {}
textures = set()
for key,row in stage['materials'].items():
    mat = ue.load_asset(root+'/Materials/M_'+key)
    assert isinstance(mat,ue.Material)
    materials[key] = mat
    for kind in ('color','normal','orm'):
        if kind not in row: continue
        path = Path(row[kind]).stem
        tex = ue.load_asset(root+'/Textures/'+path)
        assert isinstance(tex,ue.Texture2D)
        assert tex.get_editor_property('srgb') == (kind == 'color')
        if kind == 'normal':
            assert tex.get_editor_property('flip_green_channel')
        textures.add(path)

meshes = {}
hulls = {}
triangles = {}
for name,rows in stage['modules'].items():
    obj = ue.load_asset(root+'/Meshes/SM_'+name)
    assert isinstance(obj,ue.StaticMesh), name
    meshes[name] = obj
    assert obj.get_num_lods() == len(rows), name
    bb = obj.get_bounding_box()
    points = [(x,-y,z) for x,y,z in rows[0]['bounds']]
    for axis,coords in zip('xyz',zip(*points)):
        assert abs(getattr(bb.min,axis)-min(coords)) < .1, (name,bb.min)
        assert abs(getattr(bb.max,axis)-max(coords)) < .1, (name,bb.max)
    hulls[name] = editor.get_convex_collision_count(obj)
    assert hulls[name] == rows[0]['hulls'], (name,hulls[name],rows[0]['hulls'])
    triangles[name] = []
    for lod,row in enumerate(rows):
        tri = obj.get_num_triangles(lod)
        assert tri == row['triangles'], (name, lod, tri, row['triangles'])
        triangles[name].append(tri)
        sections = []
        for i in range(obj.get_num_sections(lod)):
            idx = editor.get_lod_material_slot(obj,lod,i)
            assert idx >= 0
            key = str(obj.static_materials[idx].material_slot_name)
            assert obj.get_material(idx) == materials[key], (name,lod,i,key)
            sections.append(key)
        assert sorted(sections) == sorted(row['materials']), (name,lod,sections,row['materials'])


def trace_z(world, x, y, z, detailed=False):
    # 5.8 gives visibility its own name, while 5.5 numbers the trace channels.
    visibility = (ue.TraceTypeQuery.ECC_VISIBILITY if hasattr(ue.TraceTypeQuery, 'ECC_VISIBILITY')
                  else ue.TraceTypeQuery.TRACE_TYPE_QUERY1)
    hit = ue.SystemLibrary.line_trace_single(
        world, ue.Vector(x,y,200), ue.Vector(x,y,z), visibility, detailed,
        [], ue.DrawDebugTrace.NONE, True)
    assert hit, (x,y,z,'No surface')
    return hit.to_tuple()[5].z  # ImpactPoint


def measure_garden(world, placements):
    parts = {p['module']:p for p in placements if p['module'].startswith('garden_')}

    def sample(name, u, v, height, trim=0):
        # Transform from centimetres in the local plan to the map frame.
        item = parts[name]
        angle = radians(item['rz'])
        tx,ty,tz = item['xyz']
        x = 100*tx + u*cos(angle) - v*sin(angle)
        y = -100*ty - u*sin(angle) - v*cos(angle)
        target = 100*tz + height
        hull, mesh = trace_z(world,x,y,-100), trace_z(world,x,y,-100,True)
        assert max(abs(hull-target),abs(mesh-target-trim)) < .1, (name,hull,mesh,target)
        return dict(module=name, x=round(x,2), y=round(y,2),
                    hull=round(hull,2), mesh=round(mesh,2))

    # One probe on the walking surface between each pair of curved nosings.
    steps = [sample(f'garden_tread_{j+1:02}',199.-35.7*j,-9.,16.+13.1*j) for j in range(7)]
    # Stay clear of the score lines and the overlap with the upper treads.
    ramp = [sample('garden_scored_ramp',-250.,-1200.+932.*t,4.7+89.5*t/.75)
            for t in (.08,.34,.68)]
    # The top cap on the crossbar adds seven millimetres of visual trim.
    hurdle = sample('garden_field_hurdle',0.,0.,156.55,.7)
    return dict(treads=steps, ramp=ramp, hurdle=hurdle)


def measure_shaft(world, top_cm):
    # Test simple and complex collision after mesh compilation. The flight volume
    # must be continuous through the upper slabs, with a real floor and ceiling.
    points = [(-750,800),(-650,800),(-750,700),(-650,700)]
    hits = []
    for x,y in points:
        floor, ceiling = trace_z(world,x,y,-100), trace_z(world,x,y,1960)
        assert abs(floor) < .1 and abs(ceiling-top_cm) < .1, (x,y,floor,ceiling,top_cm)
        mesh_floor, mesh_top = trace_z(world,x,y,-100,True), trace_z(world,x,y,1960,True)
        assert abs(mesh_floor-floor) < .1 and abs(mesh_top-ceiling) < .1, (x,y,mesh_floor,mesh_top)
        hits.append(dict(x=x, y=y, floor=round(floor,2), ceiling=round(ceiling,2),
                         mesh_floor=round(mesh_floor,2), mesh_ceiling=round(mesh_top,2)))
    return hits


def check_map(path, placements, top_cm):
    world = ue.EditorLoadingAndSavingUtils.load_map(path)
    assert world is not None
    all_actors = ue.GameplayStatics.get_all_actors_of_class(world,ue.Actor)
    by_label = {a.get_actor_label():a for a in all_actors}
    assert len([a for a in all_actors if isinstance(a,ue.StaticMeshActor)]) == len(placements)
    for key in ['South','Entrance','Atrium','South approach','Southwest sunlight','Sky fill']:
        assert key in by_label, key

    cameras = [a for a in all_actors if isinstance(a,ue.CameraActor)]
    assert len(cameras) == len(stage['cameras']) == len({r[0] for r in stage['cameras']})
    assert 'Robot Garden elevation' in by_label
    for key,pos,aim,fov in stage['cameras']:
        cam = by_label[key]
        assert isinstance(cam,ue.CameraActor) and str(cam.get_folder_path()) == 'FRB/Cameras', key
        location = cam.get_actor_location()
        assert max(abs(getattr(location,k)-v) for k,v in zip('xyz',pos)) < .05, key
        expected = ue.MathLibrary.find_look_at_rotation(ue.Vector(*pos),ue.Vector(*aim))
        actual = cam.get_actor_rotation()
        assert max(abs((getattr(actual,k)-getattr(expected,k)+180)%360-180)
                   for k in ('pitch','yaw','roll')) < .001, key
        component = cam.get_component_by_class(ue.CameraComponent)
        assert abs(component.get_editor_property('field_of_view')-fov) < .001, key
        if key in stage['camera_aspects']:
            assert component.get_editor_property('constrain_aspect_ratio'), key
            ratio = component.get_editor_property('aspect_ratio')
            assert abs(ratio-stage['camera_aspects'][key]) < .00001, key
    for key in ['Walking Lab front','Walking Lab rear','Fly Lab','Fly Lab office','Flight shaft',
                'Eigen counter','Eigen shop']:
        lamp = by_label[key+' fill'].get_component_by_class(ue.PointLightComponent)
        assert lamp.get_editor_property('intensity') > 0 and lamp.get_editor_property('use_temperature')

    building = []
    for i,p in enumerate(placements):
        name = p['module']
        label = f'FRB_{i:04}_{name}'
        a = by_label[label]
        comp = a.static_mesh_component
        assert comp.static_mesh == meshes[name], label
        assert str(a.get_folder_path()) == 'FRB/'+p['group'], label
        t = a.get_actor_location()
        x,y,z = p['xyz']
        assert max(abs(t.x-100*x),abs(t.y+100*y),abs(t.z-100*z)) < .05, (label,t,p)
        r = a.get_actor_rotation()
        assert max(abs((r.yaw+p['rz']+180)%360-180),abs(r.pitch),abs(r.roll)) < .001, (label,r,p)
        if p['group'] != 'Site':
            building.append(name)
            if hulls[name]:
                assert comp.get_collision_enabled() != ue.CollisionEnabled.NO_COLLISION, name

    return dict(map=path, flight_shaft_cm=measure_shaft(world,top_cm),
                robot_garden_cm=measure_garden(world,placements),
                building_placements=len(building), building_meshes=len(set(building)),
                collision_hulls=sum(hulls[k] for k in building),
                building_triangles_by_lod=[sum(triangles[k][i] for k in building) for i in range(3)],
                site_placements=len(placements)-len(building),
                site_meshes=len({p['module'] for p in placements if p['group']=='Site'}),
                materials=len(materials),
                textures=len(textures), cameras=len(cameras),
                passed=True)


result = check_map(root+'/Building', stage['placements'], 1378.)
result.update(engine=ue.SystemLibrary.get_engine_version().split('-')[0],
              module_recipe_sha256=stage['sha256'], source_sha256=stage['source_sha256'])
roof = check_map(root+'/RoofHeight', stage['roof_placements'], 1820.)
roof['module_recipe_sha256'] = stage['roof_sha256']
result['roof_height'] = roof
(data/'check.json').write_text(json.dumps(result,indent=2)+'\n')
ue.log('FRB_VERIFIED '+str(result))
