# Ford Robotics Building models

[**Print a visitor gift**](print/README.md) · [Full building](#full-building) · [Floors](#individual-floors) · [Kit parts](#kit-parts) · [Robots](#robots) · [Rebuild the exports](tools/README.md)

[![Building miniature on its labeled base](print/building.png)](print/README.md)

For a desk model, [download the visitor gift pack](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/print/Visitor_Gifts.zip). It includes the building as a single print or two interlocking pieces, the Walk Lab quadruped, a print guide and visitor cards. The two-piece building fits on a 220 mm square bed at the supplied scale.

## Full building

These exports follow [version 1.3.0](https://github.com/sriceumich/RoboticsBuilding/tree/25d64cf0d5efbe9d19cfee05ed39534b5f91bab6) with the standard three-story Fly Lab, furnished interiors and outdoor test courses. They keep the published default arrangements. Terrain and landscaping from the optional [site](../site.glb) remain separate.

| Detail | Triangles | Download |
|---|---:|---|
| Full, LOD0 | 4,705,688 | [STL](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/building/Ford_Robotics-STL.zip) · [OBJ with materials](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/building/Ford_Robotics-OBJ.zip) · [FBX](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/building/Ford_Robotics.fbx) |
| Medium, LOD1 | 797,776 | [STL, OBJ and FBX](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/building/Ford_Robotics_LOD1.zip) |
| Light, LOD2 | 405,044 | [STL, OBJ and FBX](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/building/Ford_Robotics_LOD2.zip) |

**Choose FBX to edit a scene.** The main FBX preserves 2,746 objects that share 323 meshes. The models are static. The [Unity and Unreal projects](../README.md#open-the-building) include the interactive controls.

## Individual floors

Each ZIP contains all three formats at full detail. The floors keep their building elevations. Import them at a common origin to stack them. A slicer may move a floor down to the bed automatically.

[Ground floor](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/levels/L1.zip) · [Second floor](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/levels/L2.zip) · [Third floor](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/levels/L3.zip) · [Fourth floor](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/levels/L4.zip) · [Roof](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/levels/roof.zip)

## Kit parts

[323 STLs](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/kit/Kit-STL.zip) · [323 OBJs with materials](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/kit/Kit-OBJ.zip) · [323 FBXs](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/kit/Kit-FBX.zip) · [Part index](kit/parts.csv)

Each file uses its module name and local origin from [modules.json](../modules.json). To rebuild a placement, convert to meters, rotate around the original Z axis by the placement’s `rz` in degrees and translate by its `xyz`. Use the original pivot even if the visible part sits away from it. The index shows each module’s use count, dimensions and triangle count.

## Robots

[**Download the robot collection in all three formats**](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/robots/Robots.zip) · [Lab renders](../README.md#biomechanics-prosthetics-and-robot-labs)

These 16 selections include complete kit modules and three extractions. The cars and quadrotor keep their original positions within the source modules. The links in the table open full-scale STL files. For the single solid quadruped, use the [130 mm print](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/print/Walk_Lab_Quadruped.stl).

| Collection | STL files |
|---|---|
| Bipedal robots | [MABEL](robots/mabel_biped.stl) · [Walk Lab biped](robots/walk_biped.stl) |
| Walk Lab | [Yellow quadruped](robots/walk_yellow.stl) · [Teal quadruped](robots/walk_teal.stl) · [Mobile manipulator](robots/walk_mobile_arm.stl) |
| Research cars | [Scanner car](robots/rc_scanner.stl) · [Target car](robots/rc_target.stl) · [Pair](robots/walk_rc_pair.stl) |
| Flight | [Quadrotor](robots/quadrotor.stl) · [Quadrotor on bench](robots/fly_demonstrator.stl) |
| Field robotics | [Tracked platform](robots/garage_tracks.stl) · [Rover](robots/research_rover.stl) · [Submersible](robots/field_submersible.stl) |
| Lab setups | [Manipulation cell](robots/manipulation_cell.stl) · [Soft robotics bench](robots/maker_softbot.stl) · [Teaching robots and desk](robots/lab_pair.stl) |

## Import settings

| Format | Units and axes | What to expect |
|---|---|---|
| Binary STL | Millimeters, Z up | Geometry only. The full-scale models retain thin parts, multiple shells and intersections. Use [the solid print editions](print/README.md) for gifts. |
| Wavefront OBJ | Meters, Z up | Extract the entire ZIP. Keep `Ford.mtl` and `textures/` beside the OBJ files. In Blender set Forward to **Y** and Up to **Z**. If your importer assumes millimeters, scale by 1,000 for real-world size. |
| FBX | Meters, Y up, −Z forward | Use the file’s unit conversion. Color and normal images are embedded. Importers may interpret glass and reflections differently. |

OBJ and FBX use scalar roughness and metalness values. The [original GLBs](../README.md#open-the-building) retain the packed metallic and roughness maps. [Verification notes](tools/README.md) cover all three formats.

Please credit **Sean Rice, University of Michigan** and note any changes. See [how to cite](../README.md#how-to-cite), the [license and U-M permission](../LICENSE) and [material credits](../textures/SOURCES.md).
