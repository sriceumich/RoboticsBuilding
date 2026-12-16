"""Convert two reference pins and sample ground under them in the exported meshes.

Input is WGS84 latitude, longitude in degrees. Output uses the local plan
coordinate system. The fit is approximate and applies only near the building.
"""
from pathlib import Path
import json
import numpy as np
from geometry import ROOT, dump
from rebuild import read_glb

REFERENCE = (42.29473, -83.70937)
OFFSET = (38.306249, 19.904307)
XY_PER_DEGREE = ((18476.514742,110691.975641), (78832.431548,-16461.222148))
PINS = {
    'robot_garden': (42.29455594738946, -83.70999507951902),
    'mars_yard': (42.29488591577935, -83.70869983751903),
}

def locate(lat,lon):
    return (np.array([lat,lon])-REFERENCE)@XY_PER_DEGREE+OFFSET

def surfaces(file, prefixes=('garden_', 'mars_')):
    """Triangles for the selected modules, from the actual GLB and its transforms."""
    doc,data=read_glb((ROOT/file).read_bytes())
    def read(index,dimension):
        a=doc['accessors'][index]
        view=doc['bufferViews'][a['bufferView']]
        assert 'byteStride' not in view and a['componentType']==(5125 if dimension==1 else 5126)
        return np.frombuffer(data,'<u4' if dimension==1 else '<f4',
            count=a['count']*dimension,offset=view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,dimension)
    for node in doc['nodes']:
        module=node.get('extras',{}).get('module','')
        if 'mesh' not in node or (prefixes and not module.startswith(prefixes)):continue
        ax,ay,az,aw=node['rotation']
        assert abs(ax)+abs(az)<1e-6
        c,s=1-2*ay*ay,2*aw*ay
        trans=np.array(node['translation'])
        for p in doc['meshes'][node['mesh']]['primitives']:
            pts=read(p['attributes']['POSITION'],3)
            xyz=pts@np.array([[c,0,-s],[0,1,0],[s,0,c]])+trans
            triangles=xyz[read(p['indices'],1).reshape(-1,3)]
            yield module, triangles[:,:,[0,2,1]]*[1,-1,1]

def intersection(tris,point):
    a,b,c=tris.transpose(1,0,2)
    u,v=b-a,c-a
    cross=lambda f,g:f[...,0]*g[...,1]-f[...,1]*g[...,0]
    den=cross(u,v)
    valid=den>1.e-11
    other=np.asarray(point)-a[:,:2]
    s=cross(other,v)/np.where(valid,den,1)
    t=cross(u,other)/np.where(valid,den,1)
    hits=valid&(s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)
    if hits.any():
        return float(max((a[:,2]+s*u[:,2]+t*v[:,2])[hits]))

def sample(path,points):
    results={name:{} for name in points}
    for name,tri in surfaces(path):
        for key,point in points.items():
            top=intersection(tri,point)
            if top is not None:
                results[key][name]=max(results[key].get(name,-1000),round(top,5))
    return results

def main():
    points={name:locate(*pin) for name,pin in PINS.items()}
    # Keep the 1.1.1 KitCheck miss as a fixed regression sample even
    # when a new navigation bake chooses a different set of points.
    points['garden_lane']=(-9.14,16.92)
    report=json.loads((ROOT/'checks/unity/report.json').read_text())
    probes=report['floor_cover']['spots_gltf_with_tri_y']
    for i,(x,y,z,_) in enumerate(probes):points['floor_probe_'+str(i)]=(x,-z)
    collision=sample('collision.glb',points)
    appearances=[sample('LOD%d.glb'%i,points) for i in range(3)]
    markers={}
    for name,p in points.items():
        x,y=map(float,p)
        assert collision[name],('no outdoor contact',name)
        surface=max(collision[name],key=collision[name].get)
        heights=[max(row[name].values()) for row in appearances]
        z=collision[name][surface]
        if name in PINS:
            assert surface.startswith('garden_' if name=='robot_garden' else 'mars_')
            markers[name]=dict(lat_lon=PINS[name],plan_xy_m=[round(x,5),round(y,5)],
                gltf_xyz_m=[round(x,5),z,round(-y,5)],unity_xyz_m=[round(-x,5),z,round(-y,5)],
                unreal_xyz_cm=[round(x*100,3), round(-y*100,3), round(z*100,3)])
        elif name=='garden_lane':
            assert surface=='garden_test_lane' and z==.002 and heights==[z]*3
            assert collision[name]['garden_apron']==-.014
        else:
            assert 'garden_test_lane' in collision[name] and 'garden_apron' in collision[name]
        print(name, surface, 'physical',z, 'visual',heights)
    dump(ROOT/'georeference.json',dict(crs='WGS84',reference_lat_lon=REFERENCE,
        reference_local_xy_m=OFFSET,local_xy_per_degree_lat_lon=XY_PER_DEGREE,
        rms_fit_m=2.008,landmarks=7,markers=markers,
        note='Approximate local fit. Z from simulated collision, not geodetic altitude.'))
    dump(ROOT/'checks/research.json',dict(collision_tops_m=collision,
        visual_tops_m_by_lod=appearances,source_floor_probes_gltf=probes))
if __name__=='__main__':main()
