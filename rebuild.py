"""Reassemble the Ford Robotics Building from modules.json and its GLB pieces.

    python3 rebuild.py --out rebuilt.glb --collision-out hulls.glb --verify
    python3 rebuild.py --out lobby.glb --hide roof L2/ L3/ L4/ L1/ceiling
    python3 rebuild.py --layout "1060=Team pods" --layout 1140=Platform --out demo.glb
    python3 rebuild.py --modules variant.json --out variant.glb --collision-out variant_hulls.glb

Each placement uses metres, Z up, -Y front and rz in degrees. Add --collision-out
to place the corresponding convex hulls from collision.glb. Walk targets and
floor boundaries are separate metadata and stay on the original floor plan.
Only --verify opens the reference building. No external packages are required.
"""
import argparse
from hashlib import sha256
import json
from math import cos, radians, sin
from pathlib import Path
import struct


ROOT = Path(__file__).resolve().parent


def read_glb(data):
    magic, version, length, size, tag = struct.unpack_from('<4sIII4s', data)
    if (magic, version, length, tag) != (b'glTF', 2, len(data), b'JSON'):
        raise ValueError('Invalid glTF binary header')
    doc = json.loads(data[20:20 + size])
    if len(data) == 20 + size and 'buffers' not in doc:
        return doc, memoryview(b'')
    count, chunk = struct.unpack_from('<I4s', data, 20 + size)
    if chunk != b'BIN\0' or len(data) != 28 + size + count:
        raise ValueError('Missing or incomplete embedded binary data')
    return doc, memoryview(data)[28 + size:]


def encode(doc, binary):
    if binary:
        doc['buffers'] = [dict(byteLength=len(binary))]
    header = json.dumps(doc, separators=(',', ':'), allow_nan=False).encode()
    header += b' ' * (-len(header) % 4)
    chunk = struct.pack('<I4s', len(binary), b'BIN\0') + binary if binary else b''
    size = 20 + len(header) + len(chunk)
    return struct.pack('<4sIII4s', b'glTF', 2, size, len(header), b'JSON') + header + chunk


def intern(doc, key, item):
    values = doc.setdefault(key, [])
    if item not in values:
        values.append(item)
    return values.index(item)


def import_piece(name, raw, doc, binary, image_views):
    """Copy one local mesh, remapping all references to the combined tables."""
    piece, data = read_glb(raw)
    mesh, = piece['meshes']
    node, = piece['nodes']
    if (mesh['name'] != name or node['mesh'] != 0 or node.get('translation') != [0, 0, 0]
            or node.get('rotation') != [0, 0, 0, 1] or 'matrix' in node or 'scale' in node):
        raise ValueError(f'{name} must be a single kit mesh at its local origin')
    doc['asset'] = piece['asset']
    image_ids = {im['bufferView'] for im in piece.get('images', [])}
    views = []
    for i, view in enumerate(piece['bufferViews']):
        start = view.get('byteOffset', 0)
        payload = data[start:start + view['byteLength']]
        if view['buffer'] != 0 or len(payload) != view['byteLength']:
            raise ValueError(f'{name} has an invalid buffer view')
        if i in image_ids:
            digest = sha256(payload).digest()
            if digest in image_views:
                views.append(image_views[digest])
                continue
            image_views[digest] = len(doc['bufferViews'])
        views.append(len(doc['bufferViews']))
        doc['bufferViews'].append(dict(view, byteOffset=len(binary)))
        binary.extend(payload)
        binary.extend(b'\0' * (-len(binary) % 4))

    images = [intern(doc, 'images', dict(im, bufferView=views[im['bufferView']]))
              for im in piece.get('images', [])]
    samplers = [intern(doc, 'samplers', sampler) for sampler in piece.get('samplers', [])]
    textures = []
    for tex in piece.get('textures', []):
        tex['source'] = images[tex['source']]
        if 'sampler' in tex:
            tex['sampler'] = samplers[tex['sampler']]
        textures.append(intern(doc, 'textures', tex))
    materials = []
    for material in piece['materials']:
        for block in (material, material.get('pbrMetallicRoughness', {})):
            for key, prop in block.items():
                if key.endswith('Texture'):
                    prop['index'] = textures[prop['index']]
        materials.append(intern(doc, 'materials', material))
    offset = len(doc['accessors'])
    for acc in piece['accessors']:
        doc['accessors'].append(dict(acc, bufferView=views[acc['bufferView']]))
    triangles = 0
    for prim in mesh['primitives']:
        count = piece['accessors'][prim['indices']]['count']
        if prim.get('mode', 4) != 4 or count % 3:
            raise ValueError(f'{name} must contain indexed triangles')
        triangles += count // 3
        prim['indices'] += offset
        prim['attributes'] = {key: idx + offset for key, idx in prim['attributes'].items()}
        prim['material'] = materials[prim['material']]
    doc['meshes'].append(mesh)
    return triangles


def arrange(recipe, schedule, selections, roof=False):
    """Resolve room selections against the full recipe before filtering groups."""
    rooms = {r['id'].upper():r for r in schedule['rooms']}
    if schedule['version'] != 1:
        raise ValueError('Unexpected layout format')
    chosen = {}
    for value in selections:
        code, _, name = value.partition('=')
        code = code.strip().upper()
        if code not in rooms or code in chosen:
            raise ValueError(f'Unknown or repeated room {code}')
        room = rooms[code]
        choices = {option['name'].casefold():option for option in room['layouts']}
        if name.strip().casefold() not in choices:
            raise ValueError(f'Choose a layout for {code} from {list(choices)}')
        variant = choices[name.strip().casefold()]
        for item,pose in zip(room['items'],variant['poses'],strict=True):
            index = item['roof_index' if roof else 'index']
            if not 0 <= index < len(recipe['placements']):
                raise ValueError(f'Invalid placement index for room {code}')
            row = recipe['placements'][index]
            if row['module'] != item['module']:
                raise ValueError(f'Layout and recipe disagree at placement {index}')
            x,y,z,yaw = pose
            row.update(xyz=[x,y,z],rz=yaw)
        chosen[code] = variant['name']
    return chosen


def placements(source, hide):
    recipe = json.loads(source.read_bytes())
    rows = [row for row in recipe['placements'] if not row['group'].startswith(tuple(hide))]
    if not rows:
        raise ValueError('No placements selected')
    used = {row['module'] for row in rows}
    missing = used - recipe['library'].keys()
    if missing:
        raise ValueError(f'Unknown modules: {sorted(missing)}')
    return recipe, rows


def instance(name, mesh, row, **extras):
    x, y, z = row['xyz']
    a = radians(row['rz']) / 2
    return dict(name=name, translation=[float(x), float(z), float(-y)],
                rotation=[0, sin(a), 0, cos(a)], mesh=mesh, extras=extras)


def visual(recipe, rows, root):
    used = {row['module'] for row in rows}
    doc = dict(asset={}, scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[],
               materials=[], accessors=[], bufferViews=[])
    binary = bytearray()
    image_views, meshes, counts = {}, {}, {}
    for name, item in recipe['library'].items():
        if name not in used:
            continue
        raw = (root / item['file']).read_bytes()
        if 'sha256' in item and sha256(raw).hexdigest() != item['sha256']:
            raise ValueError(f'{name} does not match the recorded SHA-256')
        meshes[name] = len(doc['meshes'])
        counts[name] = import_piece(name, raw, doc, binary, image_views)
        if counts[name] != item['triangles']:
            raise ValueError(f'{name} has an unexpected triangle count')
    for i, row in enumerate(rows):
        name = row['module']
        doc['nodes'].append(instance(f'FRB_{i:04d}_{name}', meshes[name], row,
                                     module=name, group=row['group']))
    entrance = recipe.get('entrance')
    if entrance is None and (root / 'placement.json').exists():
        entrance = json.loads((root / 'placement.json').read_bytes())['entrance']
    if entrance is not None:
        doc['nodes'].append(dict(name='Entrance', translation=entrance, rotation=[0, 0.0, 0, 1.0]))
    doc['scenes'][0]['nodes'] = list(range(len(doc['nodes'])))
    totals = dict(placements=len(rows), meshes=len(meshes), materials=len(doc['materials']),
                  images=len(doc.get('images', [])), triangles=sum(counts[r['module']] for r in rows))
    return encode(doc, binary), totals


def assemble(source, hide=(), root=None):
    return visual(*placements(source, hide), root or source.parent)


def collision(recipe, rows, root):
    """Index original hull meshes by module and local hull number, independent of placement order."""
    src, data = read_glb((root / 'collision.glb').read_bytes())
    library = {}
    for node in src['nodes']:
        info = node['extras']
        name, hull, mesh = info['module'], info['hull'], node['mesh']
        indices = library.setdefault(name, {})
        if indices.setdefault(hull, mesh) != mesh or src['meshes'][mesh]['name'] != f'UCX_{name}_{hull:03d}':
            raise ValueError(f'Inconsistent collision mesh for {name}, hull {hull}')
    used = {row['module'] for row in rows}
    for name in used:
        expected = recipe['library'][name]['hulls']
        if set(library.get(name, {})) != set(range(expected)):
            raise ValueError(f'Expected {expected} hulls for {name} in collision.glb')
    selected = sorted({m for name in used for m in library.get(name, {}).values()})
    if not selected:
        # A layout containing only decorative pieces has a valid, empty scene.
        return encode(dict(asset=src['asset'], scene=0, scenes=[{}]), b''), 0

    # Keep only the active convex meshes. Each source hull has its own position
    # and index streams, reused across arbitrarily many placed nodes.
    doc = dict(asset=src['asset'], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[],
               materials=src['materials'], accessors=[], bufferViews=[])
    binary = bytearray()
    meshes = {}

    def copy_accessor(index):
        acc = src['accessors'][index]
        view = src['bufferViews'][acc['bufferView']]
        start = view.get('byteOffset', 0)
        doc['accessors'].append(dict(acc, bufferView=len(doc['bufferViews'])))
        doc['bufferViews'].append(dict(view, byteOffset=len(binary)))
        binary.extend(data[start:start + view['byteLength']])
        binary.extend(b'\0' * (-len(binary) % 4))
        return len(doc['accessors']) - 1

    for index in selected:
        mesh = src['meshes'][index]
        for prim in mesh['primitives']:
            prim['attributes'] = {k: copy_accessor(v) for k, v in prim['attributes'].items()}
            prim['indices'] = copy_accessor(prim['indices'])
        meshes[index] = len(doc['meshes'])
        doc['meshes'].append(mesh)
    for i, row in enumerate(rows):
        name = row['module']
        for j in range(recipe['library'][name]['hulls']):
            doc['nodes'].append(instance(f'UCX_{i:04d}_{j:03d}', meshes[library[name][j]], row,
                                         piece=i, hull=j, module=name))
    doc['scenes'][0]['nodes'] = list(range(len(doc['nodes'])))
    return encode(doc, binary), len(doc['nodes'])


def verify(data, reference):
    original = reference.read_bytes()
    if data != original:
        actual, payload = read_glb(data)
        expected, other = read_glb(original)
        delta = [key for key in actual.keys() | expected.keys() if actual.get(key) != expected.get(key)]
        if payload != other:
            delta.append('mesh or image bytes')
        raise ValueError(f'{reference.name} differs in ' + ', '.join(sorted(delta) or ['serialization']))


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--out', '-o', type=Path, default=Path('rebuilt.glb'))
    cli.add_argument('--collision-out', type=Path, help='Write matching convex hulls using collision.glb')
    cli.add_argument('--modules', type=Path, default=ROOT / 'modules.json')
    cli.add_argument('--root', type=Path, help='Resolve piece paths here instead of beside the recipe')
    cli.add_argument('--hide', nargs='+', default=[], metavar='PREFIX', help='Omit placement group prefixes')
    cli.add_argument('--layout', action='append', default=[], metavar='ROOM=NAME',
                     help='Choose a preset for one room. Repeat for other rooms.')
    cli.add_argument('--layouts', type=Path, default=ROOT/'rooms/layouts.json',
                     help='Use an edited room schedule')
    cli.add_argument('--verify', action='store_true', help='Compare each output byte for byte with its original')
    args = cli.parse_args()
    is_roof = args.modules.resolve() == (ROOT / 'variants/roof_height.json').resolve()
    root = (args.root or (ROOT if is_roof else args.modules.parent)).resolve()
    output = args.out.resolve()
    hulls = args.collision_out.resolve() if args.collision_out else None
    if hulls == output:
        cli.error('Visual and collision outputs require separate paths')
    recipe, rows = placements(args.modules, args.hide)
    chosen = {}
    if args.layout:
        if args.verify:
            cli.error('--verify compares to the unchanged building. Omit it for custom layouts.')
        try:
            chosen = arrange(recipe, json.loads(args.layouts.read_bytes()), args.layout, is_roof)
        except (OSError, ValueError, KeyError) as exc:
            cli.error(str(exc))
    protected = {(root / item['file']).resolve() for item in recipe['library'].values()}
    for base in (ROOT, root):
        protected.update((base / name).resolve() for name in
                         ('LOD0.glb', 'LOD1.glb', 'LOD2.glb', 'collision.glb', 'site.glb',
                          'variants/roof_height.glb', 'variants/roof_height_collision.glb'))
    for path in (output, hulls):
        if path is None:
            continue
        if (path.suffix.lower() != '.glb' or path in protected or root / 'pieces' in path.parents
                or (path.exists() and path.stat().st_nlink > 1)):
            cli.error('Choose a separate output GLB outside the source pieces')
    data, totals = visual(recipe, rows, root)
    if chosen:
        totals.update(room_layouts=chosen)
    if hulls:
        proxies, count = collision(recipe, rows, root)
        totals.update(collision=str(hulls), collision_hulls=count, collision_sha256=sha256(proxies).hexdigest())
    if args.verify:
        verify(data, root / ('variants/roof_height.glb' if is_roof else 'LOD0.glb'))
        if hulls:
            verify(proxies, root / ('variants/roof_height_collision.glb' if is_roof else 'collision.glb'))
        totals['verified_byte_identical'] = True
    output.parent.mkdir(parents=True, exist_ok=True)
    if hulls:
        hulls.parent.mkdir(parents=True, exist_ok=True)
        hulls.write_bytes(proxies)
    output.write_bytes(data)
    print(json.dumps(dict(output=str(output), sha256=sha256(data).hexdigest(), **totals), indent=2))


if __name__ == '__main__':
    main()
