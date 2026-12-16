"""Validate campus instances, asset provenance and packed leaf masks."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from rebuild import read_glb

ROOT = Path(__file__).resolve().parent


def trees(doc, data, heights):
    """Project actual crown outlines onto the access drive, path and building."""
    import numpy as np
    import shapely as sh
    from shapely import affinity
    from fabric import outline
    from yards import garden
    building = outline(1).union(outline(2))
    path = sh.LineString([garden(-12.62,v) for v in (-26,18)])
    # Independent check against the north edge of the driveway in campus.py.
    edge = [(-21,62),(-2,58.4),(20,54.8),(40,51.9),(61,50.8),
            (73,48.4),(82,46.1),(100,43.3),(113,41.7),(117,42.4)]
    woodlot = sh.Polygon(edge+[(117,79),(-21,79)])
    crowns = {}
    gaps = {'garden':[], 'woodlot':[]}
    for node in doc['nodes']:
        if node.get('extras',{}).get('group')!='planting':
            continue
        mesh = doc['meshes'][node['mesh']]
        name = mesh['name']
        if name not in ('maple','birch','spruce','spruce_small'):
            continue
        if name not in crowns:
            points=[]
            for part in mesh['primitives']:
                a=doc['accessors'][part['attributes']['POSITION']]
                v=doc['bufferViews'][a['bufferView']]
                offset=v.get('byteOffset',0)+a.get('byteOffset',0)
                assert v.get('byteStride',12)==12 and a['componentType']==5126
                p=np.frombuffer(data,'<f4',count=a['count']*3,offset=offset).reshape(-1,3)
                points.append(p[:,[0,2]]*[1,-1])
            crowns[name]=sh.MultiPoint(np.concatenate(points)).convex_hull
        x,_,z=node['translation']
        q=node['rotation']
        angle=2*np.arctan2(q[1],q[3])
        poly=affinity.translate(affinity.rotate(crowns[name],angle,(0,0),use_radians=True),x,-z)
        assert not poly.intersects(building)
        if name.startswith('spruce'):
            assert heights[name]<=2.46 and poly.distance(path)>1.
            assert poly.distance(path)<12.
            gaps['garden'].append(poly.distance(path))
        else:
            assert heights[name]<=6.41 and woodlot.contains(poly)
            gaps['woodlot'].append(poly.distance(sh.LineString(edge)))
    return {k:dict(trees=len(v), minimum_margin_m=round(min(v),3)) for k,v in gaps.items()}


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
                instances=counts,canopies=trees(doc,data,heights),masked_assets=sorted(masks),
                heights_m={k:round(z,3) for k,z in heights.items()},
                sha256=sha256(site).hexdigest(),passed=True)
    (ROOT/'checks/planting.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['plant_count'],'plants match the seven Anchor source meshes.')


if __name__=='__main__':
    main()
