"""Prepare the seven campus plant meshes from the standard Anchor flora library.

    blender -b --factory-startup -t 1 --python-exit-code 1 -P prepare_plants.py -- /path/to/library/nature

Run only to replace the included planting/*.glb files from the original library.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from rebuild import read_glb, encode

# Short model name, relative source directory, FBX detail level.
PLANTS = [
    ('spruce', 'trees/OF2_picea_abies_s1_a100_v4', 2),
    ('maple', 'trees/OF2_acer_platanoides_s1_a100', 1),
    ('birch', 'trees/OF2_betula_pendula_s2_a100_v4', 2),
    ('boxwood', 'plants/OF2_buxus_sempervirens_s2_a100_v4', 2),
    ('lilac', 'plants/OF2_syringa_vulgaris_s1_a100_v4', 2),
    ('hairgrass', 'grasses/GR_deschampsia_cespitosa_mature_s1_v2', 2),
    ('ripe', 'grasses/GR_deschampsia_cespitosa_ripe_s2_v2', 2),
]


def array(collection, field, width, dtype=np.float32):
    result = np.empty((len(collection), width), dtype=dtype)
    collection.foreach_get(field, result.ravel())
    return result


def y_up(coordinates):
    return coordinates[:, [0, 2, 1]] * np.array([1, 1, -1], dtype=np.float32)


def corners(mesh):
    """Collect the data on triangle corners, retaining split normals and UVs."""
    uv = mesh.uv_layers['UVMap']
    mesh.calc_tangents(uvmap=uv.name)
    position = array(mesh.vertices, 'co', 3)
    xyz = position[array(mesh.loops, 'vertex_index', 1, np.int32).ravel()]
    normal = array(mesh.corner_normals, 'vector', 3)
    tangent = array(mesh.loops, 'tangent', 3)
    sign = array(mesh.loops, 'bitangent_sign', 1)
    tex = array(uv.data, 'uv', 2)
    tex[:, 1] = 1 - tex[:, 1]
    # A V-axis flip changes the handedness of the tangent basis.
    return np.column_stack((y_up(xyz), y_up(normal), tex, y_up(tangent), -sign))


def texture(tmp, data, max_edge):
    """Keep the original RGBA cutouts. Use a smaller mip for large opaque maps."""
    if data[25] == 6 or len(data) < 480_000:  # 8-bit PNG, IHDR colour type
        return data
    path = tmp / 'source.png'
    path.write_bytes(data)
    image = bpy.data.images.load(str(path), check_existing=False)
    image.colorspace_settings.name = 'Non-Color'
    w, h = image.size
    factor = min(1., max_edge / max(w, h))
    image.scale(round(w * factor), round(h * factor))
    image.file_format = 'PNG'
    output = tmp / 'mip.png'
    image.save(filepath=str(output))
    bpy.data.images.remove(image)
    return output.read_bytes()


def export(name, mesh, standard_glb, tmp):
    """Index one material at a time, dropping the FBX's unused LOD vertices."""
    src, source_bin = read_glb(standard_glb)
    primitives = []
    binary = bytearray()
    doc = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])],
               nodes=[dict(name=name, mesh=0, translation=[0,0,0], rotation=[0,0,0,1])],
               meshes=[dict(name=name, primitives=primitives)], accessors=[], bufferViews=[],
               textures=src['textures'], images=src['images'], samplers=src['samplers'],
               materials=src['materials'])

    def view(payload, **extra):
        index = len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0, byteOffset=len(binary), byteLength=len(payload), **extra))
        binary.extend(payload)
        binary.extend(bytes(-len(binary) % 4))
        return index

    def accessor(values, position=False, indices=False):
        assert np.isfinite(values).all()
        dim = 'SCALAR' if indices else 'VEC' + str(values.shape[1])
        payload = values.astype('<u4' if indices else '<f4', copy=False).tobytes()
        elem = dict(bufferView=view(payload, target=34963 if indices else 34962),
                    componentType=5125 if indices else 5126, count=len(values), type=dim)
        if position:
            elem.update(min=values.min(axis=0).tolist(), max=values.max(axis=0).tolist())
        doc['accessors'].append(elem)
        return len(doc['accessors']) - 1

    max_edge = 256 if name in ('boxwood','lilac') else 512
    for image in doc['images']:
        v = src['bufferViews'][image['bufferView']]
        start = v.get('byteOffset', 0)
        png = bytes(source_bin[start:start+v['byteLength']])
        assert image['mimeType'] == 'image/png' and png[24] == 8
        image.update(name=name+'_'+image['name'], bufferView=view(texture(tmp, png, max_edge)))

    data = corners(mesh)
    triangles = array(mesh.loop_triangles, 'loops', 3, np.int32)
    slots = array(mesh.loop_triangles, 'material_index', 1, np.int32).ravel()
    # Some blade tips collapse to a point. Their extra UV seam triangles have
    # no area and can make the native importers disagree about face counts.
    a,b,c = data[triangles, :3].astype(np.float64).transpose(1,0,2)
    keep = np.any(np.cross(b-a, c-a) != 0, axis=1)
    triangles, slots = triangles[keep], slots[keep]
    for index, mat in enumerate(doc['materials']):
        slot = mesh.materials.find(mat['name'])
        assert slot >= 0, (name, mat['name'])
        mat['name'] = name + '_' + mat['name']
        if mat.get('alphaMode') == 'MASK':
            mat['alphaCutoff'] = .4
        subset = data[triangles[slots == slot].ravel()]
        values, inv = np.unique(subset, axis=0, return_inverse=True)
        attrs = dict(POSITION=accessor(values[:,:3], position=True),
                     NORMAL=accessor(values[:,3:6]), TEXCOORD_0=accessor(values[:,6:8]),
                     TANGENT=accessor(values[:,8:12]))
        primitives.append(dict(attributes=attrs, indices=accessor(inv.ravel(), indices=True),
                               material=index))
    assert sum(doc['accessors'][p['indices']]['count'] for p in primitives) == 3 * len(triangles)
    return encode(doc, binary), len(triangles)


def prepare(library, name, relative, lod):
    source = library / relative
    meta = json.loads((source/'meta.json').read_bytes())
    item = json.loads((source/'item.json').read_bytes())
    assert meta['asset_id'] == source.name and meta['licence'] == 'own_generated'
    fbx = (source/(source.name+'.fbx')).read_bytes()
    glb = (source/(source.name+'.glb')).read_bytes()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Blender may unpack embedded images next to the FBX. Leave the library untouched.
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/'plant.fbx'
        path.write_bytes(fbx)
        bpy.ops.import_scene.fbx(filepath=str(path), use_image_search=False)
        obj = bpy.data.objects[f'Body_LOD{lod}']
        assert np.allclose(obj.matrix_world, np.eye(4), atol=1e-6)
        count = len(obj.data.loop_triangles)
        assert count == item['triangles'][lod]
        raw, count = export(name, obj.data, glb, Path(tmp))
    record = dict(asset=relative, species=meta['species'], common=meta['common'],
                  licence=meta['licence'], credit=meta['credit'], lod=lod, triangles=count,
                  fbx_sha256=sha256(fbx).hexdigest(), glb_sha256=sha256(glb).hexdigest(),
                  result_sha256=sha256(raw).hexdigest())
    print(f'{name}: {count:,} triangles and {len(raw):,} bytes', flush=True)
    return raw, record


def main():
    library = Path(sys.argv[sys.argv.index('--')+1]).resolve()
    plants = {n:prepare(library,n,s,lod) for n,s,lod in PLANTS}
    out = ROOT/'planting'
    out.mkdir(exist_ok=True)
    for name, (data, _) in plants.items():
        (out/(name+'.glb')).write_bytes(data)
    sources = {key:record for key, (_,record) in plants.items()}
    (out/'sources.json').write_text(json.dumps(sources, indent=2, ensure_ascii=False)+'\n')


if __name__ == '__main__':
    main()
