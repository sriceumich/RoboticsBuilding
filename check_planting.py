"""Validate campus instances, asset provenance and packed leaf masks."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from rebuild import read_glb

ROOT = Path(__file__).resolve().parent


def main():
    site = (ROOT/'site.glb').read_bytes()
    doc, data = read_glb(site)
    sources = json.loads((ROOT/'planting/sources.json').read_text())
    for key, item in sources.items():
        raw = (ROOT/'planting'/(key+'.glb')).read_bytes()
        assert item['licence']=='own_generated'
        assert item['result_sha256']==sha256(raw).hexdigest(), key

    counts = Counter()
    masks = set()
    heights = {}
    for node in doc['nodes']:
        if node.get('extras',{}).get('group')!='planting':
            continue
        mesh = doc['meshes'][node['mesh']]
        name = mesh['name']
        key = name.split('_')[0]
        counts[name] += 1
        if name in heights:
            continue
        assert key in sources
        triangles = 0
        for prim in mesh['primitives']:
            assert {'POSITION','NORMAL','TEXCOORD_0','TANGENT'} <= prim['attributes'].keys()
            triangles += doc['accessors'][prim['indices']]['count']//3
            position = doc['accessors'][prim['attributes']['POSITION']]
            heights[name] = max(heights.get(name,0),position['max'][1])
            mat = doc['materials'][prim['material']]
            assert 'normalTexture' in mat
            ref = mat['pbrMetallicRoughness']['baseColorTexture']['index']
            if mat['name'].endswith('_Leaf'):
                assert mat['doubleSided'] and mat['alphaMode']=='MASK'
                assert abs(mat['alphaCutoff']-.4)<1.e-5
                img = doc['images'][doc['textures'][ref]['source']]
                # The PNG IHDR must have an alpha channel, not just RGB.
                view = doc['bufferViews'][img['bufferView']]
                assert img['mimeType']=='image/png' and data[view['byteOffset']+25]==6
                masks.add(key)
        assert triangles==sources[key]['triangles']
    assert masks==set(sources)
    report=dict(placements=len(doc['nodes']),plant_count=sum(counts.values()),
                instances=counts,masked_assets=sorted(masks),
                heights_m={k:round(z,3) for k,z in heights.items()},
                sha256=sha256(site).hexdigest(),passed=True)
    (ROOT/'checks/planting.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['plant_count'],'plants match the seven Anchor source meshes.')


if __name__=='__main__':
    main()
