"""Sculta scene export in independent strict batches, in the original grid frame."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,json,hashlib,math
import numpy as np
from fabric import assemble
from geometry import ROOT, dump, COLORS
from rebuild import visual,placements

OUT=ROOT/'sculta'
def fmt(v):return f'{v:.8f}'.rstrip('0').rstrip('.') or '0'
def vec(v):return '('+','.join(map(fmt,v))+')'
def components(tris):
    vertices,ids=np.unique(tris.reshape(-1,3),axis=0,return_inverse=True)
    indices=ids.reshape((-1,3))
    parent=list(range(len(vertices)))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for i,j,k in indices:
        parent[root(j)]=root(i)
        parent[root(k)]=root(i)
    groups=defaultdict(list)
    for tri in indices:
        groups[root(tri[0])].append(tri)
    for faces in groups.values():
        uniq,inv=np.unique(faces,return_inverse=True)
        coords=vertices[uniq]
        yield coords,inv.reshape(-1,3)
def prototype(t):
    if len(t)==12:
        a=t[0,0]
        u,v,w=t[0,2]-a,t[1,1]-a,t[2,0]-a
        if abs(u[2])+abs(v[2])+abs(w[0])+abs(w[1])<1e-9:
            dims=[np.linalg.norm(u),np.linalg.norm(v),w[2]]
            z=math.degrees(math.atan2(u[1],u[0]))
            if min(dims)>0:
                angle=' | rot(0,0,'+fmt(z)+')' if abs(z)>1e-9 else ''
                yield 'box'+vec(dims)+angle+' | move'+vec(a+(u+v+w)/2)
                return
    for v,f in components(t):
        obj=''.join('v '+' '.join(map(fmt,pt))+'\n' for pt in v)
        obj+=''.join('f %d %d %d\n'%tuple(tri+1) for tri in f)
        name='shapes/'+hashlib.sha256(obj.encode()).hexdigest()[:20]+'.obj'
        (OUT/name).write_text(obj)
        yield 'load("'+name+'")'
def solids(m):
    # Part.plate exports the finish and white soffit separately. Join these
    # surfaces before splitting solids, including the removable Fly Lab deck.
    if m.name.startswith('slab_') or m.name in ('roof_deck','service_roof','fly_office_4020_deck'):
        key, = set(m.faces) - {'white'}
        for a in prototype(np.concatenate(m.faces['white']+m.faces[key])):yield a,key
        return
    for mat,arrays in m.faces.items():
        for batch in arrays:
            for a in prototype(batch):yield a,mat

def generate():
    (OUT/'shapes').mkdir(parents=True,exist_ok=True)
    scene=assemble()
    source={n:list(solids(m)) for n,m in scene.parts.items()}
    files=defaultdict(list)
    for index,r in enumerate(scene.placements):
        suffix=''
        if r['rz']:suffix+=' | rot(0,0,'+fmt(r['rz'])+')'
        if any(r['xyz']):suffix+=' | move'+vec(r['xyz'])
        label=r['group'].split('/')[0]
        for j,(shape,material) in enumerate(source[r['module']]):
            col,rough,metal,*extra=COLORS[material]
            rgb=vec([((q/255+.055)/1.055)**2.4 for q in bytes.fromhex(col)])
            pbr=f'mat("{material}",color={rgb},roughness={rough},metallic={metal},alpha={extra[0] if extra else 1})'
            group=r['group']+'/'+r['module']
            files[label].append(f'frb_{index}_{j} = {shape}{suffix} | {pbr} | group("{group}")')
    paths=[]
    for label,rows in files.items():
        size=900
        for n,i in enumerate(range(0,len(rows),size)):
            path=OUT/f'{label}_{n+1:02d}.sculta'
            path.write_text('units("m")\nsmooth(0)\n'+'\n'.join(rows[i:i+size])+'\n')
            paths.append(path)
    return paths
def run(path):
    with TemporaryDirectory() as tmp:
        res=subprocess.run(['sculta','eval','--scene','--strict','--allow-import-dir',str(OUT),'--out',
                      str(Path(tmp)/'pass.glb'),'--json',path.name],cwd=OUT,text=True,capture_output=True)
        if res.returncode:raise ValueError((path.name,res.stderr[:280],res.stdout[:320]))
        doc=json.loads(res.stdout)
        parts=list(doc['parts'].values())
        if not parts or not all(p['watertight'] and p['consistent_winding'] and
            not any(p[f] for f in ('non_manifold_edges','non_manifold_verts','boundary_edges','nan_verts','degenerate_faces')) for p in parts):
            raise ValueError(path.name)
        return dict(source=path.name,parts=len(parts),triangles=sum(p['tris'] for p in parts))
def levels():
    out=ROOT/'levels'
    out.mkdir(exist_ok=True)
    recipe,rows=placements(ROOT/'modules.json',())
    info={}
    for name in ('L1','L2','L3','L4','roof'):
        data,record=visual(recipe,[r for r in rows if r['group'].split('/')[0]==name],ROOT)
        path=out/(name+'.glb')
        path.write_bytes(data)
        # Sculta imposes a 200k-face GLB budget. Inspect contiguous sections
        # of large levels without simplifying geometry or changing placements.
        sections=[[]]
        total=0
        for row in (r for r in rows if r['group'].split('/')[0]==name):
            faces=recipe['library'][row['module']]['triangles']
            if total+faces>185000:
                sections.append([])
                total=0
            total+=faces
            sections[-1].append(row)
        inspected=0
        with TemporaryDirectory() as tmp:
            chunk=Path(tmp)/'section.glb'
            for sub in sections:
                content,counts=visual(recipe,sub,ROOT)
                chunk.write_bytes(content)
                report=json.loads(subprocess.check_output(['sculta','inspect','--json',str(chunk)]))
                assert report['ok'] and report['invariants']['faces']==counts['triangles']
                inspected+=counts['triangles']
        assert inspected==record['triangles']
        info[name]=dict(**record,inspected_sections=len(sections))
    return info
if __name__=='__main__':
    scenes=generate()
    print(len(scenes),'batches',flush=True)
    with ThreadPoolExecutor(max_workers=7) as pool:results=list(pool.map(run,scenes))
    report=dict(version=subprocess.check_output(['sculta','version'],text=True).strip(),strict=True,
                components=sum(x['parts'] for x in results),batches=results,levels=levels())
    dump(ROOT/'checks/sculta.json',report)
    print(report['components'],'parts passed strict Sculta evaluation')
