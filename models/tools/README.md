# Rebuild and check the downloads

The [models](../README.md) come from the GLBs in the repository. No engine installation or scene edits are needed. Run these commands from the repository root in a working copy. The packaging steps write into `models/`.

## Full-scale models

The conversion was tested with Blender 5.2.4, Python 3.12 and NumPy 2.5.5. Choose an empty staging directory with about 4 GB of free space. The example uses a POSIX shell.

```sh
work=$(mktemp -d)
python3 -m venv "$work/env"
py="$work/env/bin/python"
"$py" -m pip install numpy==2.5.5
"$py" models/tools/export_meshes.py "$work/meshes"
blender -b --factory-startup --python-exit-code 1 -P models/tools/check_meshes.py -- "$work/meshes"
blender -b --factory-startup --python-exit-code 1 -P models/tools/export_fbx.py -- "$work/fbx"
blender -b --factory-startup --python-exit-code 1 -P models/tools/check_fbx.py -- "$work/fbx"
"$py" models/tools/package.py "$work/meshes" "$work/fbx"
"$py" models/tools/check_archives.py "$work/meshes" "$work/fbx"
```

The checks cover three whole-building detail levels, four floors, a roof, 323 local modules and three vehicles extracted from shared displays. Each format has 334 distinct exports. The robot collection also groups 13 of the modules for convenience.

- Blender reopens each OBJ and checks UVs, materials, mesh counts, triangle counts and bounds. The matching binary STL is checked for record count, dimensions and normal direction.
- The FBX check compares source transforms, corner positions, UVs, materials and embedded image hashes after import. Blender may warn about shared material slots during export. The face assignments are checked on reimport.
- The archive check compares files to the staged geometry and tests the ZIP structure, material and texture references, membership and notices. Binary FBX files can include an export timestamp.

## Print editions

Two separate Python environments keep the geometry library versions used for the two print models. The lettering uses DejaVu Sans Bold. Pass a different path to that font if needed. These commands replace the print meshes, cards, gift ZIP and kit index. The two PNG previews are separate Cycles renders.

```sh
"$py" -m pip install trimesh==5.2.5 scipy shapely fonttools manifold3d==3.3.2 reportlab segno
"$py" models/tools/make_miniature.py models/print /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
python3 -m venv "$work/robot"
robot="$work/robot/bin/python"
"$robot" -m pip install numpy==2.5.5 trimesh==5.2.5 scipy manifold3d==4.0.0 networkx pillow
"$robot" models/tools/make_quadruped.py models/print/Walk_Lab_Quadruped.stl
"$py" models/tools/visitor_cards.py
"$py" models/tools/extras.py
```

Both generators reopen their STL files and check that each is a single volume. The building check tests for interference between the keyed pieces. See the [print guide](../print/README.md) for the slicer settings.

The project [checksum list](../../SHA256SUMS) covers the published downloads. Run `sha256sum -c SHA256SUMS` at the root of an unmodified checkout.
