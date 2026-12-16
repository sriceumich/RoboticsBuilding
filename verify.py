"""Verify portable layouts and rebuilds. --engine also checks the installed toolkit."""
from hashlib import sha256
from pathlib import Path
import os,sys,json,argparse
import load_layout,plot_source,rebuild

ROOT=Path(__file__).resolve().parent
ID='ford_robotics'
def read(file):return json.loads((ROOT/file).read_bytes())
def digest(file):return sha256((ROOT/file).read_bytes()).hexdigest()
def check():
    recipe,rows=rebuild.placements(ROOT/'modules.json',())
    layout=load_layout.load_layout(ID)
    assert len(rows)==len(layout['pieces'])
    assert set(recipe['library'])=={r['module'] for r in rows}
    mesh,stats=rebuild.visual(recipe,rows,ROOT)
    coll,n=rebuild.collision(recipe,rows,ROOT)
    assert mesh==(ROOT/'LOD0.glb').read_bytes()
    assert coll==(ROOT/'collision.glb').read_bytes()
    high,high_rows=rebuild.placements(ROOT/'variants/roof_height.json',())
    assert high['library']==recipe['library']
    high_mesh,high_stats=rebuild.visual(high,high_rows,ROOT)
    high_coll,high_count=rebuild.collision(high,high_rows,ROOT)
    assert high_mesh==(ROOT/'variants/roof_height.glb').read_bytes()
    assert high_coll==(ROOT/'variants/roof_height_collision.glb').read_bytes()
    ref=read('engine_check.json')['plans'][0]
    assert set(ref['modules'])=={m['file'] for m in recipe['library'].values()}
    assert (ROOT/'engine_check.json').is_file()
    totals=read('placement.json')['triangles']
    assert totals[0]==stats['triangles'] and totals[0]>totals[1]>totals[2]>0
    for i in range(3):
        doc,_=rebuild.read_glb((ROOT/f'LOD{i}.glb').read_bytes())
        assert len(doc['nodes'])==len(rows)+1
        assert doc['nodes'][-1]['translation']==recipe['entrance']
        assert all('uri' not in im for im in doc.get('images',[]))
        count=0
        for node,p in zip(doc['nodes'],rows):
            assert node['extras']==dict(module=p['module'],group=p['group'])
            transform=rebuild.instance(node['name'],node['mesh'],p,**node['extras'])
            assert node==transform
            count+=sum(doc['accessors'][r['indices']]['count']//3 for r in doc['meshes'][node['mesh']]['primitives'])
        assert count==totals[i]
    # Verify editing is effective, and collision proxies follow the edit.
    idx=next(i for i,p in enumerate(rows) if p['group']=='L1/furniture' and recipe['library'][p['module']]['hulls'])
    edit=dict(rows[idx],xyz=[8.2,1.1,1.7],rz=17.)
    variant=[edit,edit]+rows[:idx]
    m0,_=rebuild.visual(recipe,variant,ROOT)
    c0,_=rebuild.collision(recipe,variant,ROOT)
    first=rebuild.read_glb(m0)[0]['nodes'][0]
    assert first['translation']==[8.2,1.7,-1.1]
    moved=[p for p in rebuild.read_glb(c0)[0]['nodes'] if p['extras']['piece']<2]
    assert len(moved)==recipe['library'][edit['module']]['hulls']*2
    assert all(p['rotation']==first['rotation'] and p['translation']==first['translation'] for p in moved)
    selected=[r for r in rows if r['group'].startswith('L1/') and not r['group'].endswith('/ceiling')]
    _,cut=rebuild.visual(recipe,selected,ROOT)
    _,nh=rebuild.collision(recipe,selected,ROOT)
    files=['engine_check.json','modules.json','placement.json','LOD0.glb','LOD1.glb','LOD2.glb','collision.glb']
    files.extend(['variants/roof_height.json','variants/roof_height.glb','variants/roof_height_collision.glb'])
    return dict(roof_height=dict(**high_stats,hulls=high_count,matched_visual=True,matched_collision=True),
                **stats,unique_modules=len(recipe['library']),hulls=n,matched_visual=True,
                matched_collision=True,lods=totals,edited_placement_matched=True,
                ground_cutaway=dict(**cut,hulls=nh),sha256={p:digest(p) for p in files})
def engine():
    toolkit=Path(os.environ.get('BUILDING_TOOLKIT',ROOT.parent/'storybook_kit'))
    src=Path(os.environ.get('ASSETGEN_SRC',ROOT.parent/'assetgen/src'))
    os.environ['DR2_OUTPUT']=str(ROOT)
    sys.path[:0]=[str(toolkit),str(src/'pipeline'),str(src)]
    import catalogue,settlement_gen as sg
    entries=sg.Inc(ROOT/'library_entries.json')
    asset,=entries.assets.values()
    assert asset in entries.find(styles=['modern_campus'],roles=['teaching'],cats=['buildings/'])
    assert asset.sockets('Entrance')
    expected=load_layout.load_layout(ID)
    assert catalogue.load_layout(ID,root=ROOT,finish='realistic')==expected
    assert (toolkit/'plot_source.py').read_bytes()==(ROOT/'plot_source.py').read_bytes()
    directions=[(0,1),(1,0),(-3,-4)]
    for direction in directions:
        test=plot_source.build_for_plot('plan/'+ID,asset.width,asset.depth,direction,4)
        assert test['layout']==expected
        t=test['transform']
        rot=sg.yaw_facing(*direction)
        assert abs(rot-t['yaw_degrees'])<1e-7
        layout=sg.Layout('test','settlement',13)
        obj=sg.try_place(layout,asset,t['offset_xyz'],rot,'check')
        assert obj and not sg.try_place(layout,asset,t['offset_xyz'],rot,'overlap')
        x0,x1,z0,z1=layout.world_aabb(obj)
        assert abs(x0+x1)<.02 and abs(z0+z1)<.02
    for w,d in [(asset.width-.001,asset.depth),(asset.width,asset.depth-.001)]:
        try:plot_source.build_for_plot(ID,w,d,(0,1))
        except plot_source.PlotError:pass
        else:raise AssertionError('Accepted an undersized plot')
    return dict(orientations=directions,overlap_rejected=True,undersize_rejected=True,
                entrance_socket=True,realistic_layout_matched=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--engine',action='store_true')
    result=check()
    if ap.parse_args().engine:result['assetgen']=engine()
    print(json.dumps(result,indent=2))
