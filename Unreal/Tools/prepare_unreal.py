"""Convert the supplied modular GLBs to intermediate FBXs in a scratch Unreal project.

Run in Blender background mode. No Blender add-ons or third-party Python packages
are needed. The module names, material slots and convex hulls come from the kit.
"""
import bpy
import hashlib
import json
import math
import sys
import shutil
sys.dont_write_bytecode = True
from pathlib import Path

import numpy as np

kit = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(kit))
from rebuild import read_glb

args = sys.argv[sys.argv.index('--') + 1:]
destination = Path(args[0]).resolve() / 'Intermediate' / 'FRB'
destination.mkdir(parents=True, exist_ok=True)
# The content-only Blueprints are authored kit assets shared by both maps.
runtime = destination.parents[1] / 'Content' / 'FRB' / 'Runtime'
shutil.copytree(kit / 'Unreal' / 'Content' / 'FRB' / 'Runtime', runtime)
recipe = json.loads((kit / 'modules.json').read_text())
collision = read_glb((kit / 'collision.glb').read_bytes())
material_data = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 0.01
hulls = {}
for node in collision[0]['nodes']:
    tags = node['extras']
    hulls.setdefault(tags['module'], {})[tags['hull']] = node['mesh']


def data(gl, index):
    doc, binary = gl
    acc = doc['accessors'][index]
    view = doc['bufferViews'][acc['bufferView']]
    dims = {'SCALAR':1, 'VEC2':2, 'VEC3':3, 'VEC4':4}[acc['type']]
    dtype = {5126:'<f4', 5125:'<u4', 5123:'<u2', 5121:'u1'}[acc['componentType']]
    return np.frombuffer(binary, dtype=dtype, count=dims*acc['count'],
                         offset=view.get('byteOffset',0)+acc.get('byteOffset',0)).reshape((-1, dims))


def cm(vec):
    return vec[:, [0, 2, 1]] * np.array([100, -100, 100], dtype='f')


def texture(gl, ref, kind):
    doc, binary = gl
    img = doc['images'][doc['textures'][ref['index']]['source']]
    bv = doc['bufferViews'][img['bufferView']]
    pos = bv.get('byteOffset',0)
    raw = binary[pos:pos+bv['byteLength']]
    filename = 'T_'+kind+'_'+hashlib.sha256(raw).hexdigest()[:14]+('.png' if img['mimeType']=='image/png' else '.jpg')
    p = destination / filename
    if not p.exists():
        p.write_bytes(raw)
    return filename


def material(gl, index):
    mat = gl[0]['materials'][index]
    name = mat['name']
    pbr = mat['pbrMetallicRoughness']
    row = dict(rgba=pbr.get('baseColorFactor',[1,1,1,1]), rough=pbr.get('roughnessFactor',1),
               metal=pbr.get('metallicFactor',1), emissive=mat.get('emissiveFactor',[0,0,0]))
    for key, ref, kind in [('color',pbr.get('baseColorTexture'),'BC'),
                            ('normal',mat.get('normalTexture'),'N'),
                            ('orm',pbr.get('metallicRoughnessTexture'),'ORM')]:
        if ref:
            row[key] = texture(gl, ref, kind)
    if mat.get('doubleSided'):
        row['double_sided'] = True
    if mat.get('alphaMode') == 'MASK':
        row['cutoff'] = mat.get('alphaCutoff', .5)
    if 'normal' in row:
        row['normal_scale'] = mat['normalTexture'].get('scale', 1.)
    if name in material_data:
        assert row == material_data[name], name
    else:
        material_data[name] = row
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def mesh_object(label, gl, index, visual):
    info = gl[0]['meshes'][index]
    vertices, normals, uvs, indices, mats, slots = [], [], [], [], [], []
    count = 0
    for prim in info['primitives']:
        attrs = prim['attributes']
        v = cm(data(gl, attrs['POSITION']))
        idx = data(gl, prim['indices']).reshape(-1,3).astype('i')
        # Some plant blade tips have coincident points on a UV seam.
        # FBX drops these zero-area triangles. Keep the stage count in sync.
        if visual and label.startswith('SM_Site_'):
            a,b,c = v[idx].transpose(1,0,2)
            idx = idx[np.any(np.cross(b-a,c-a) != 0,axis=1)]
            assert len(idx), (label,'Empty site material')
        if visual:
            uv = data(gl,attrs['TEXCOORD_0'])[idx.flatten()].copy()
            uv[:,1] = 1.0 - uv[:,1]
            uvs.append(uv)
            normals.append(cm(data(gl, attrs['NORMAL']))*.01)
            slots.append(np.full(len(idx),len(mats),dtype='i'))
            mats.append(material(gl, prim['material']))
        vertices.append(v)
        indices.append(idx+count)
        count += len(v)
    mesh = bpy.data.meshes.new(label)
    v = np.concatenate(vertices)
    f = np.concatenate(indices)
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set('co',v.flatten())
    mesh.loops.add(f.size)
    mesh.loops.foreach_set('vertex_index',f.flatten())
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
    mesh.update()
    if visual:
        for mat in mats: mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index',np.concatenate(slots))
        mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(uvs).flatten())
        mesh.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
        mesh.normals_split_custom_set_from_vertices(np.concatenate(normals).tolist())
        mesh.update()
    obj = bpy.data.objects.new(label,mesh)
    scene.collection.objects.link(obj)
    obj.select_set(True)
    return obj


def export(name, source, idx, lod):
    main = 'SM_'+name
    vis = mesh_object(main, source, idx, True)
    bpy.context.view_layer.objects.active = vis
    placed = [vis]
    if lod == 0:
        for i,h in hulls.get(name,{}).items():
            placed.append(mesh_object(f'UCX_{main}_{i:03}',collision,h,False))
    dest = destination / f'{main}_{lod}.fbx'
    result = bpy.ops.export_scene.fbx(filepath=str(dest), use_selection=True,
              apply_unit_scale=True, use_mesh_modifiers=False, apply_scale_options='FBX_SCALE_NONE',
              object_types={'MESH'}, use_custom_props=False, axis_forward='-Y',axis_up='Z',
              bake_anim=False, mesh_smooth_type='FACE', use_tspace=False)
    assert 'FINISHED' in result
    row = dict(file=dest.name, materials=[m.name for m in vis.data.materials],
               triangles=len(vis.data.polygons),hulls=len(placed)-1,
               bounds=[list(x) for x in vis.bound_box])
    for ob in placed:
        mesh=ob.data
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(mesh)
    return row

names = list(recipe['library'])
if '--test' in args:
    names=[n for n in names if n in ('slab_1','slab_4','roof_deck','frb_fins_1712_4420',
                                     'forum_turn_518','seminar_table','research_tank','faculty_desk','pier_518','commons_stair','commons_guard','garage_tracks')
           or n.startswith(('mabel_','glazed_leaf_','shade_','film_','vinyl_','walk_','lift_','eigen_','cafe_','garden_tread_')) or n in ('garden_scored_ramp','garden_field_hurdle')
           or any(p['module']==n and p['group']=='L4/flight_infill' for p in recipe['placements'])]
layout_bytes = (kit/'rooms'/'layouts.json').read_bytes()
door_bytes = (kit/'doors'/'doors.json').read_bytes()
doors = json.loads(door_bytes)
partition_bytes = (kit/'doors'/'partition.json').read_bytes()
partition = json.loads(partition_bytes)
rooms = json.loads(layout_bytes)['rooms']
if '--test' in args:
    # Subsets do not share the full recipe's placement indices.
    rooms = []
    doors['doors'] = []
    partition['panels'] = []
result = {name:[] for name in names}
for name in names:
    gl = read_glb((kit / recipe['library'][name]['file']).read_bytes())
    result[name].append(export(name,gl,0,0))
for lod in (1,2):
    gl = read_glb((kit/f'LOD{lod}.glb').read_bytes())
    lookup = {m['name']:i for i,m in enumerate(gl[0]['meshes'])}
    for name in names:
        result[name].append(export(name,gl,lookup[name],lod))

items = [p for p in recipe['placements'] if p['module'] in result]
# Both floor plans use the same native mesh library. Keep the recipe order
# independent in each map so the Outliner indices match the source.
variant_path = kit / 'variants' / 'roof_height.json'
variant_bytes = variant_path.read_bytes()
roof_items = json.loads(variant_bytes)['placements']
if '--test' in args:
    roof_items = [p for p in roof_items if p['module'] in result]
assert all(p['module'] in result for p in roof_items)
site = read_glb((kit / 'site.glb').read_bytes())
for idx, m in enumerate(site[0]['meshes']):
    label = 'Site_' + m['name']
    result[label] = [export(label, site, idx, 0)]
for node in site[0]['nodes']:
    if 'mesh' not in node: continue
    x, y, z = node['translation']
    a, b, c, d = node['rotation']
    assert abs(a)+abs(c) < 1e-6 and node.get('scale',[1,1,1]) == [1,1,1]
    row = dict(module='Site_'+site[0]['meshes'][node['mesh']]['name'],
               group='Site', xyz=[x,-z,y], rz=math.degrees(2*math.atan2(b,d)))
    items.append(row)
    roof_items.append(row)
# Keep the source poses for both maps in the verification data. Native
# positions are in centimetres with mirrored Y and FOV is horizontal.
cameras = [
    ('MABEL',(3104,454,140),(2800,600,108.3),math.degrees(2*math.atan(18/27))),
    ('Walk Lab robots',(104,122,102),(100,-127,56),math.degrees(2*math.atan(18/19))),
    ('Walking Lab',(456,184,121),(58,-320,93),78.6),
    ('Robot treadmill',(-240,-400,147),(-6,-654,85),61.9),
    ('Fly Lab',(-346,871,154),(-970,663,141),90.),
    ('Fly Lab office',(-1014,1400,157),(-1103,756,132),84.),
    ('Flight shaft',(-500,808,156),(-842,787,960),104.3),
    ('Flight bench',(-641,564,142),(-793,503,98.5),55.8),
    ('Eigen Cafe',(836,1292,161),(811,1978,161),math.degrees(2*math.atan(18/21))),
    ('Cafe store',(1648,1603,157),(1220,1957,164),math.degrees(2*math.atan(18/26))),
    ('Eigen market',(953,1832,146),(1141,2083,121),math.degrees(2*math.atan(18/18.5))),
    ('Window study counter',(2668,1710,149),(1927,2034,107),math.degrees(2*math.atan(18/25))),
    ('Robot Garden',(-600,-1090,170),(-1295,-1250,67),86.9),
    ('Robot Garden elevation',(-1501,-4796,1165),(-376,-1200,407),
     math.degrees(2*math.atan(18/24.48))),
    ('Mars Yard',(10900,-1200,260),(8950,-2450,168),60.3),
    ('Hayward approach',(-1600,3100,173),(-200,1900,376),71.5),
    ('East doors',(8100,1000,175),(6000,-148,389),67.4),
    ('Forum',(3330,842,157),(1460,1087,568),73.7),
    ('Atrium',(156,1834,160),(1674,1002,435),87.),
    ('Entrance',(-5100,7700,650),(1300,400,780),57.),
    ('South',(10300,15300,6500),(3800,-600,500),50.7)
]
# Additional perspectives shared with the Blender photography.
lab_views = [
    ('Quanser course', (-4.359, -9.504, 4.71), (-5.026, -8.68, 0.001), 28, 1.39),
    ('Sliding glass wall', (-7.934, -7.6, 1.44), (-4.413, -4.861, 1.51), 19, 1.73),
    ('MARSH tank', (18.37, 25.28, 3.12), (21.07, 29.56, 1.22), 19, 1.49),
    ('McNeil rig', (3.85, 1.32, 1.36), (0.13, 6.4, 2.55), 20, 1.48),
    ('Electronics workshop', (0.46, 12.91, 1.58), (-1.4, 13.6, 1.204), 26, 1.59),
    ('Walk Lab doors', (12.97, -3.34, 1.53), (9.13, -1.94, 1.34), 29, 1.57),
    ('Robot glass', (6.07, -8.66, 1.42), (5.22, -6.94, 1.25), 43, 1.59),
    ('Window blinds', (25.39, 30.99, 6.7), (25.91, 33.92, 6.8), 25, 1.5),
    ('Tracked robot', (31.65, 25.13, 1.62), (29.12, 26.87, 0.77), 29, 1.47),
    ('RC pair', (-2.234, -1.197, 0.775), (-2.556, 0.218, 0.138), 47, 1.787),
    ('Storage doors', (8.03, 8.26, 1.6), (7.15, 12.71, 1.33), 25, 1.62),
    ('Commons stair', (34.57, 26.31, 6.68), (30.4, 23.55, 7.41), 19, 1.42),
    ('Rehabilitation',(26.1, 1.31, 2.27),(22.26, 7.27, 1.15),18,1.78),
    ('Gait platform',(26.9, 13.95, 2.72),(22.69, 8.01, 1.05),20,1.76),
    ('Classroom 1060',(37.91, 1.35, 3.1),(47.6, 8.2, 1.08),21,1.73),
    ('Classroom 1050',(28.15, 1.22, 2.46),(31.71, 9.61, 1.23),21,1.72),
    ('Instruction',(7.1, -0.5, 7.28),(2.2, 6.5, 6.01),22,1.74),
    ('Electronics',(29.42, 18.75, 1.78),(24.5, 23.6, 1.07),22,1.76),
    ('Fabrication',(56.41, 18.92, 1.73),(60.91, 23.47, 1.13),23,1.72),
    ('ROAHM',(66.23, 7.36, 11.52),(71.33, 11.65, 10.28),21,1.74),
    ('Manipulation',(22.61, 5.12, 6.78),(21.18, 7.63, 6.32),32,1.75),
    ('Underwater',(43.89, 5.53, 6.9),(41.11, 7.71, 6.14),31,1.74),
    ('Zoetic',(49.9206, 5.9053, 11.27),(50.4206, 7.7553, 10.843),32,1.92),
    ('Insect scale',(49.9056, 7.3163, 10.71),(49.8196, 7.6633, 10.578),46,1.68),
]
for label,eye,aim,mm,ratio in lab_views:
    x,y,z = eye
    tx,ty,tz = aim
    cameras.append((label,(x*100,-y*100,z*100),(tx*100,-ty*100,tz*100),
                    math.degrees(2*math.atan(18/mm))))
# Each room gets a pilotable camera at the same clear floor point used
# after a layout change. Aim across the default group of movable pieces.
for room in rooms:
    x,y,z = room['safe']
    poses = room['layouts'][0]['poses']
    tx = sum(p[0] for p in poses)/len(poses)
    ty = sum(p[1] for p in poses)/len(poses)
    if math.hypot(tx-x,ty-y)<1.5:
        tx,ty,*_ = max(poses,key=lambda p:math.hypot(p[0]-x,p[1]-y))
    cameras.append(('Room '+room['id']+' view',(x*100,-y*100,z*100+156),
                    (tx*100,-ty*100,z*100+103),math.degrees(2*math.atan(18/18.5))))
doc = dict(modules=result,materials=material_data,placements=items,roof_placements=roof_items,
           partition=partition, partition_sha256=hashlib.sha256(partition_bytes).hexdigest(),
           doors=doors, door_sha256=hashlib.sha256(door_bytes).hexdigest(),
           rooms=rooms, room_sha256=hashlib.sha256(layout_bytes).hexdigest(),
           cameras=cameras, camera_aspects={'Robot Garden elevation':1.905,
                                            'MABEL':1.45, 'Walk Lab robots':1.75,
                                            'Eigen Cafe':1.8,
                                            'Cafe store':1.64,
                                            'Eigen market':1.65,
                                            'Window study counter':1.75},
           roof_sha256=hashlib.sha256(variant_bytes).hexdigest(),
           source_sha256={name:hashlib.sha256((kit/name).read_bytes()).hexdigest()
                          for name in ['LOD0.glb','LOD1.glb','LOD2.glb','site.glb','collision.glb']},
           entrance=recipe['entrance'],sha256=hashlib.sha256((kit/'modules.json').read_bytes()).hexdigest())
doc['camera_aspects'].update({view[0]:view[-1] for view in lab_views})
# The first 23 hulls are the 22 treads and the centre landing. Collect
# sample points directly from the collision data in Unreal centimetres.
stair = next(p for p in recipe['placements'] if p['module']=='commons_stair')
assert stair['rz']==0
treads = []
for i in range(23):
    mesh = collision[0]['meshes'][hulls['commons_stair'][i]]
    vertices = cm(data(collision,mesh['primitives'][0]['attributes']['POSITION']))
    x,y,_ = (vertices.min(axis=0)+vertices.max(axis=0))*.5
    treads.append([100*stair['xyz'][0]+float(x),-100*stair['xyz'][1]-float(y),
                   100*stair['xyz'][2]+float(vertices[:,2].max())])
doc['commons_treads_cm'] = treads
(destination/'stage.json').write_text(json.dumps(doc,indent=1)+'\n')
print('FRB_EXPORT',len(items),len(names),len(material_data))
