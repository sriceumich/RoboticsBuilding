"""Local Z-up kit geometry. GLB output uses the right-handed glTF Y-up frame."""
from pathlib import Path
from collections import defaultdict
from math import cos,sin,radians,pi,dist
import json,struct
import numpy as np
import shapely as sh

ROOT=Path(__file__).resolve().parent
# sRGB tint, perceptual roughness, metallic, opacity, optional scanned base
COLORS={
    'robot_cobalt':('135fb9',.25,.15),'anodized':('008bc5',.26,.58),
    'garden_metal':('827e7b',.49,.58,1,'Metal024'),
    'mirror':('ededec',.087,.96),'cranberry':('9d302b',.49,0),'mars_soil':('ffddd8',1.,0,1,'red_dirt_mud_01'),
    'mars_stone':('ffe9e6',.98,0,1,'rock_face_03'),'yard_gravel':('f4eee7',.92,0,1,'gravel_floor_02'),
    'yard_sand':('faf6e9',.96,0,1,'sandy_gravel_02'),'yard_grass':('adcf84',1.,0,1,'grass_ground'),
    'yard_concrete':('fdfbf6',.94,0,1,'gravel_concrete'),'polished':('f9fbfc',.32,.018,1,'concrete_floor_01'),
    'wall':('fffefa',.94,0,1,'white_plaster_02'),'trim':('dadbd7',.3,.21),'oak':('fff9ed',.71,0,1,'oak_veneer_01'),
    'dark':('273038',.46,.42),'aluminium':('c6ccc9',.32,.52),'black':('171e25',.43,.15),
    'glass':('7ca5b7',.11,.42,.39),'glass_clear':('b6d7da',.1,.14,.17),
    'concrete':('d0caba',.66,.03,1,'Plaster007'),'maize':('ffcb05',.29,.18),
    'blue':('00274c',.37,.2),'white':('f5f4ef',.29,.08),'steel':('9aabb3',.37,.65),
    'fabric_teal':('318e9a',.98,0,1,'poly_wool_herringbone'),'fabric_maize':('ffd13b',1.,0,1,'poly_wool_herringbone'),
    'fabric_blue':('204e84',1.,0,1,'poly_wool_herringbone'),
    'fabric':('829ec1',1.,0,1,'poly_wool_herringbone'),'teal':('227381',.48,.02),'screen':('192e41',.16,.45),
    'graphite':('4a535a',.54,.35),'orange':('ca6125',.51,.1),'green':('426d47',.74,0),
    'spandrel':('475f6c',.17,.58),'vision':('548197',.112,.53,.56),
    'frit':('708d9d',.22,.46,.74),'seal':('151e29',.54,.13),'limestone':('e5daca',.69,0,1,'Plaster007'),
    'fin':('e2e3df',.33,.43),'panel':('666f7c',.78,.49,1,'Metal024'),
    'floor':('f6f6f6',.39,.019,1,'terrazzo_tiles'),'roof':('686d72',.72,.095),
    'satin':('eceae4',.69,.75,1,'Metal024'),'stone':('ffffff',.69,0,1,'granite_tile'),
    'light':('fff5da',.27,.12),'paver':('c9c6be',.7,0,1,'Plaster007'),
    'net':('445259',.77,.1,.30),'display':('ffc12d',.31,.25),'wall_proxy':('979797',.8,0),'charcoal':('444a4c',.71,.08)
}
# Nominal repeat in metres and tangent-space normal strength.
SCANS={'red_dirt_mud_01':(2.5,.76),'rock_face_03':(1.2,.84),'gravel_floor_02':(2.6,.97),
       'sandy_gravel_02':(2.1,.8),'grass_ground':(2.2,.76),'gravel_concrete':(2.3,.27),
       'concrete_floor_01':(1.44,.105),'terrazzo_tiles':(2.,.23),'oak_veneer_01':(1.,.49),'white_plaster_02':(2.,.14),
       'poly_wool_herringbone':(.27,.68),'granite_tile':(2.,.28),'Metal024':(2.,.34)}

def surface(v,n,batches,material):
    # Average by corner angle within each solid. Never blend unrelated touching parts.
    unit=lambda a:a/np.maximum(1e-15,np.linalg.norm(a,axis=-1,keepdims=True))
    pts=v.reshape(-1,3)
    face=np.repeat(n,3,axis=0)
    normal=face.copy()
    sizes=np.array([len(b) for b in batches])
    select=np.repeat(sizes>12,3*sizes)
    if select.any():
        solids=np.repeat(np.arange(len(sizes)),3*sizes)[select]
        _,ids=np.unique(np.column_stack((solids,pts[select].round(6))),axis=0,return_inverse=True)
        ids=ids.ravel()
        order=np.argsort(ids,kind='stable')
        bucket=ids[order]
        raw=face[select][order]
        edge=unit(np.roll(v,-1,axis=1)-v)
        weights=np.arccos(np.clip(-(edge*np.roll(edge,1,axis=1)).sum(2),-1,1)).ravel()[select][order]
        weighted=raw*weights[:,None]
        summed=weighted.copy()
        for j in range(1,min(48,int(np.bincount(ids).max()))):
            idx=np.flatnonzero(bucket[j:]==bucket[:-j])
            idx=idx[(raw[idx]*raw[idx+j]).sum(1)>.615661475]
            summed[idx]+=weighted[idx+j]
            summed[idx+j]+=weighted[idx]
        normal[np.flatnonzero(select)[order]]=unit(summed)
    key=COLORS[material][4] if len(COLORS[material])>4 else None
    scale=SCANS.get(key,(2.25,0))[0]
    axis=np.argmax(abs(face),axis=1)
    u=np.eye(3)[np.where(axis==0,2,0)]
    d=np.where((axis==1)[:,None],[0.,0.,1.],[0.,-1.,0.])
    uv=np.column_stack(((pts*u).sum(1),(pts*d).sum(1)))/scale
    tangent=unit(u-(u*normal).sum(1)[:,None]*normal)
    sign=np.where((np.cross(normal,tangent)*d).sum(1)>0,1.,-1.)
    # Keep split normals and texture seams while indexing the shared corners.
    rows,inv=np.unique(np.column_stack((pts,normal,uv,tangent,sign)).astype('<f4'),axis=0,return_inverse=True)
    return rows,inv.ravel()

def dump(path, data):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(data,indent=1,ensure_ascii=False,allow_nan=False)+'\n')

def rot(yaw):
    a=radians(yaw)
    return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1.]])

def frame(points):
    x,y,z=points
    return [float(x),float(z),float(-y)]

def rectangle(a,b,c,d):return [[a,b,c],[a,c,d]]
def prism(points,lo,hi):
    a=[(x,y,lo) for x,y in points]
    b=[(x,y,hi) for x,y in points]
    return [[a[0],a[i+1],a[i]] for i in range(1,len(a)-1)]+[[b[0],b[i],b[i+1]] for i in range(1,len(b)-1)]+[
        t for i in range(len(a)) for t in rectangle(a[i-1],a[i],b[i],b[i-1])]
BOX=np.asarray(prism([(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)],-.5,.5))

class Part:
    def __init__(self,name,lod):
        self.name=name
        self.lod=lod
        self.faces=defaultdict(list)
        self.hulls=[]
    def add(self,material,t,solid=False):
        if material not in COLORS:raise KeyError((self.name,material))
        t=np.array(t,dtype=float).reshape((-1,3,3))
        self.faces[material].append(t)
        if solid:self.hulls.append(t)
    def box(self,material,center,size,yaw=0,solid=True):
        if min(size)<=0: raise ValueError((self.name,size))
        t=BOX*size
        if yaw: t=t@rot(yaw).T
        self.add(material,t+center,solid)
    def beam(self,material,a,b,w,d,solid=False):
        delta=np.subtract(b,a)
        ln=np.linalg.norm(delta)
        v=delta/ln
        u=np.cross([0,0,1],v)
        if np.linalg.norm(u)<1e-6:u=np.array([1.,0,0])
        u=u/np.linalg.norm(u)
        self.add(material, BOX@np.stack([ln*v,w*u,d*np.cross(v,u)])+np.add(a,b)/2,solid)
    def rod(self,material,a,b,radius,n=12,solid=False):
        v=np.subtract(b,a)
        v=v/np.linalg.norm(v)
        x=np.cross([1,0,0] if abs(v[2])>.98 else [0,0,1],v)
        x/=np.linalg.norm(x)
        y=np.cross(v,x)
        ring=[radius*(x*cos(i*2*pi/n)+y*sin(i*2*pi/n)) for i in range(n)]
        fs=[]
        for i,u in enumerate(ring):
            w=ring[i-1]
            fs+=rectangle(a+w,a+u,b+u,b+w)+[[a,a+u,a+w],[b,b+w,b+u]]
        self.add(material,fs,solid)
    def plate(self,material,poly,bottom,top,solid=True):
        # Tessellate in XY. UCX receives a convex prism for each triangle.
        for p in sh.get_parts(poly):
            if p.area<.0001: continue
            p=sh.orient_polygons(p)
            ts=[]
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(p)):
                xy=list(sh.orient_polygons(tri).exterior.coords)[:3]
                if tri.area<1e-7:continue
                ps=prism(xy,bottom,top)
                ts.extend(ps[:2])
                if solid:self.hulls.append(np.asarray(ps))
            for boundary in [p.exterior,*p.interiors]:
                pts=list(boundary.coords)
                for a,b in zip(pts,pts[1:]):
                    if dist(a,b)>.00001:ts.extend(rectangle((*a,bottom),(*b,bottom),(*b,top),(*a,top)))
            if material in ('floor','polished','roof'):
                # White interior soffits and a separate walkable floor finish.
                side=np.array(ts)
                n=np.cross(side[:,1]-side[:,0],side[:,2]-side[:,0])
                top_mask=n[:,2]>1e-9
                self.add('white',side[~top_mask])
                self.add(material,side[top_mask])
            else:self.add(material,ts)
    @property
    def count(self):
        return sum(len(t) for arrays in self.faces.values() for t in arrays)
    def bounds(self):
        v=np.concatenate([t for ts in self.faces.values() for t in ts]).reshape(-1,3)
        return np.stack([v.min(axis=0),v.max(axis=0)])
class Kit:
    def __init__(self,lod=0):
        self.lod=lod
        self.parts={}
        self.placements=[]
    def part(self,name):
        if name not in self.parts:self.parts[name]=Part(name,self.lod)
        return self.parts[name]
    def place(self,name,xyz,yaw=0,group='structure'):
        if name not in self.parts:raise KeyError(name)
        self.placements.append(dict(module=name,xyz=[round(float(c),7) for c in xyz],rz=round(float(yaw),7),group=group))
    def bounds(self):
        bb={n:m.bounds() for n,m in self.parts.items() if m.count}
        bounds=[]
        for p in self.placements:
            a,b=bb[p['module']]
            bounds.append((BOX.reshape(-1,3)*(b-a)+(a+b)*.5)@rot(p['rz']).T+p['xyz'])
        v=np.concatenate(bounds)
        a,b=v.min(axis=0),v.max(axis=0)
        return dict(zip(['min','max','size'],[u.round(5).tolist() for u in (a,b,b-a)]))

class GLB:
    def __init__(self):
        self.bin=bytearray()
        self.doc=dict(asset=dict(version='2.0',generator='FRB modular architecture'),scene=0,
                      scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[])
        self.materials={}
        self.images={}
    def view(self,b,target=None):
        row=dict(buffer=0,byteOffset=len(self.bin),byteLength=len(b))
        if target:row['target']=target
        self.bin.extend(b)
        self.bin.extend(b'\0'*(-len(self.bin)%4))
        a=self.doc['bufferViews']
        a.append(row)
        return len(a)-1
    def accessor(self,x,indices=False,position=False):
        x=np.asarray(x,dtype='<u4' if indices else '<f4')
        item=dict(bufferView=self.view(x.tobytes(),34963 if indices else 34962),componentType=5125 if indices else 5126,
                  count=len(x),type='SCALAR' if indices else 'VEC'+str(x.shape[1]))
        if position:item.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        a=self.doc['accessors']
        a.append(item)
        return len(a)-1
    def mat(self,name):
        if name not in self.materials:
            c,r,m,*rest=COLORS[name]
            rgb=[((i/255+.055)/1.055)**2.4 for i in bytes.fromhex(c)]
            alpha=rest[0] if rest else 1.
            pbr=dict(baseColorFactor=rgb+[alpha],roughnessFactor=r,metallicFactor=m)
            item=dict(name=name,pbrMetallicRoughness=pbr)
            if len(rest)>1:
                key=rest[1]
                def texture(label):
                    if label not in self.images:
                        i=self.images[label]=len(self.images)
                        data=(ROOT/'textures'/(label+'.jpg')).read_bytes()
                        self.doc.setdefault('images',[]).append(dict(name=label,mimeType='image/jpeg',bufferView=self.view(data)))
                        self.doc.setdefault('textures',[]).append(dict(source=i))
                    return dict(index=self.images[label])
                pbr['baseColorTexture']=texture(key)
                if key in SCANS:
                    item['normalTexture']=dict(**texture(key+'_n'),scale=SCANS[key][1])
                    pbr['metallicRoughnessTexture']=texture(key+'_mr')
            if alpha<1:item['alphaMode']='BLEND'
            if name=='display':item['emissiveFactor']=[.83,.485,.046]
            if name=='light':item['emissiveFactor']=[1.,.88,.72]
            self.materials[name]=len(self.doc['materials'])
            self.doc['materials'].append(item)
        return self.materials[name]
    def mesh(self,name,faces,collider=False):
        prim=[]
        for material,batches in faces.items():
            v=np.concatenate(batches)[:,:,[0,2,1]]
            v[:,:,2]*=-1
            n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
            areas=np.linalg.norm(n,axis=1)
            if not np.isfinite(v).all() or np.any(areas<1e-10):raise ValueError((name,material,'invalid triangle',areas.min()))
            if collider:
                vertices,inv=np.unique(v.reshape(-1,3),axis=0,return_inverse=True)
                attrs=dict(POSITION=self.accessor(vertices,position=True))
                indices=inv.flatten()
            else:
                n/=areas[:,None]
                rows,indices=surface(v,n,batches,material)
                attrs=dict(POSITION=self.accessor(rows[:,:3],position=True),
                           NORMAL=self.accessor(rows[:,3:6]),TEXCOORD_0=self.accessor(rows[:,6:8]),
                           TANGENT=self.accessor(rows[:,8:12]))
            prim.append(dict(attributes=attrs,indices=self.accessor(indices,True),material=self.mat(material)))
        if not prim:raise ValueError('empty '+name)
        self.doc['meshes'].append(dict(name=name,primitives=prim))
        return len(self.doc['meshes'])-1
    def node(self,name,mesh,xyz=(0,0,0),yaw=0,**extras):
        a=radians(yaw)/2
        d=dict(name=name,translation=frame(xyz),rotation=[0,sin(a),0,cos(a)])
        if mesh is not None:d['mesh']=mesh
        if extras:d['extras']=extras
        self.doc['scenes'][0]['nodes'].append(len(self.doc['nodes']))
        self.doc['nodes'].append(d)
    def save(self,path):
        self.doc['buffers']=[dict(byteLength=len(self.bin))]
        b=json.dumps(self.doc,separators=(',',':'),allow_nan=False).encode()
        b+=b' '*(-len(b)%4)
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('wb') as f:
            f.write(struct.pack('<4sIIII',b'glTF',2,28+len(b)+len(self.bin),len(b),0x4e4f534a))
            f.write(b)
            f.write(struct.pack('<I4s',len(self.bin),b'BIN\0'))
            f.write(self.bin)
