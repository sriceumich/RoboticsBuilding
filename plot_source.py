"""Read-only, deterministic selection and assembly for an oriented AssetGen lot."""
from pathlib import Path
from hashlib import sha256
import json
import math

ROOT=Path(__file__).resolve().parent

class PlotError(ValueError):
    """A plot requirement could not be met without distorting the building."""

def read(path):
    return json.loads((ROOT/path).read_bytes())

def build_for_plot(use, width_m, depth_m, front, storeys=None, region=None, style=None, seed=0, *, standalone=False):
    """Widths run along the street. front is a Unity XZ direction pointing to the street.

    Returned layout/placement and engine row are local. Apply transform once to the
    whole assembly, then translate it to the centre of the lot. No scaling or warping.
    """
    if not all(isinstance(v,(int,float)) and math.isfinite(v) and v>0 for v in (width_m,depth_m)):
        raise PlotError('Width and depth must be positive finite metres')
    if not isinstance(front,(list,tuple)) or len(front)!=2 or not all(
        isinstance(v,(int,float)) and math.isfinite(v) for v in front) or math.hypot(*front)==0:
        raise PlotError('front must be a nonzero [x,z] street direction')
    if storeys is not None and (type(storeys)!=int or storeys<1):
        raise PlotError('storeys must be a positive integer')
    if type(seed)!=int:raise PlotError('seed must be an integer')
    if not isinstance(use,str) or not use:raise PlotError('Specify a building role, type or plan id')
    prefix='delivery/' if standalone else ''
    rows=read(prefix+'library_entries.json')['assets']
    pool=[r for r in rows if use in [*r['roles'],r['building_type'],r['plan_id'],'plan/'+r['plan_id']]
          and (style is None or style==r['style']) and (region is None or region==r['region'])
          and (storeys is None or storeys==r['storeys'])]
    if not pool:
        raise PlotError(f'No matching {use} for region={region}, style={style}, storeys={storeys}')
    fits=[r for r in pool if r['bounds']['size'][0]<=width_m and r['bounds']['size'][1]<=depth_m]
    if not fits:
        sizes=', '.join(f"{r['plan_id']} {r['bounds']['size'][0]} × {r['bounds']['size'][1]} m" for r in pool)
        raise PlotError(f'Plot {width_m} × {depth_m} m too small for {use}. Required envelopes include {sizes}')
    chosen=max(fits,key=lambda r:sha256(f"{seed}/{r['asset_id']}".encode()).digest())
    row=next(r for r in read(prefix+'engine_check.json')['plans'] if r['id']==chosen['plan_id'])
    manifest=read(row['modules_file'])
    directory=(ROOT/row['modules_file']).parent
    pieces=[[str((directory/manifest['library'][r['module']]['file']).resolve(strict=True)),
             *r['xyz'],r['rz']] for r in manifest['placements']]
    # AssetGen converts Blender XY into Unity (-x,-y). Centre the entire
    # envelope, including asymmetric bridges, yards and below-grade works.
    a,b=chosen['bounds']['min'],chosen['bounds']['max']
    x,z=(a[0]+b[0])*.5,(a[1]+b[1])*.5
    angle=math.atan2(*front)
    c,s=math.cos(angle),math.sin(angle)
    transform=dict(yaw_degrees=math.degrees(angle)%360,
                   offset_xyz=[x*c+z*s,0.,-x*s+z*c],front_normal=[s,c])
    return dict(asset_id=chosen['asset_id'],id=row['id'],transform=transform,
                layout=dict(pieces=pieces,boxes=[]),placement=read(row['placement']),
                glbs=[str((ROOT/row[k]).resolve(strict=True)) for k in ('glb','lod1','lod2','collision')],
                engine_check=row)

if __name__=='__main__':
    import sys
    print(json.dumps(build_for_plot(**json.load(sys.stdin)),indent=2,ensure_ascii=False))
