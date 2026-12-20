# Ford Robotics Building in Unity

Sean Rice · University of Michigan · [Usage and license](../LICENSE) · [How to cite](../README.md#how-to-cite)

For a fresh project, download the [Unity project ZIP](RoboticsBuilding-Unity.zip), extract it and open its **RoboticsBuilding** folder in Unity Hub with Unity 6000.6.10f1. The project opens **Showcase** on first launch. See the [fresh project checks](project-check.json). Press **Play** to start walking. Both scenes are in the build list.

### Existing Unity project

Import [FordRobotics.unitypackage](FordRobotics.unitypackage) into a **Built-In Render Pipeline** project using **Assets → Import Package → Custom Package**. Select the entire package and open one of the scenes in `Assets/FordRobotics/`.

If you use the kit in your work, please credit Sean Rice, University of Michigan. The [license](../LICENSE) includes additional permission for University of Michigan use. After import, you’ll find the suggested credit in `ATTRIBUTION.txt`, the full terms in `LICENSE.txt` and the citation in `CITATION.txt`. The `Textures` folder includes the [source credits](../textures/SOURCES.md) as `SOURCES.txt` alongside the font and material notices.

| Scene | Building prefab | Fly Lab | Editor camera |
|---|---|---|---|
| `Showcase.unity` | `FordRobotics.prefab` | Three storeys with 13.78 m from the ground floor to the slab under office 4020 | South |
| `RoofHeight.unity` | `FordRoboticsRoofHeight.prefab` | Four storeys with 18.20 m from the ground floor to the underside of the roof | Flight Shaft |

Both scenes include the glass-fronted control office (1002) beside the Fly Lab (1010). Expand `L1/control_1002` in the Hierarchy to edit the desks, equipment rack and overhead services. The two scenes share the same library of parts. Use one scene or building prefab at a time so that the two layouts and their colliders don’t overlap.

## Walk and ride

Press **Play** in either scene and focus the Game view. You start in front of the open south elevator on level 1. Walk inside with **W**, stop clear of the doors and press **2**. The cabin carries you to level 2. When the doors open, back out with **S** or turn around and walk out.

| Action | Controls |
|---|---|
| Walk and look around | **WASD** to move. Hold the right mouse button and drag, or use the arrow keys to look. |
| Call a car from a landing | Press **E** at a closed door or click **Call elevator**. |
| Choose a destination from inside | Press **1–4** on the keyboard or number pad, or click a level on the panel. |
| Return to a first-floor lobby | Press **F1** for south or **F2** for north, or click the lobby buttons. |
| Return to the building entrance | Press **Home** or click **Entrance**. |
| Open or close the glass wall between the Walk and Fly Labs | Press **F** or click the glass wall control within 3 m of the opening. |
| Change the current room’s layout | Press **L** or click **Next layout** inside a room with presets. |
| Hide or show the movement shortcuts | Press **Tab**. |

Both elevators serve all four levels. The north car starts on level 2, so you can try calling it from level 1. If a character blocks the sill as the doors close, they reopen. Step fully inside and choose the destination again.

| [South lobby](south_lobby.png) | [Inside the moving car](elevator_ride.png) |
|---|---|
| ![Open south elevator on level 1](south_lobby.png) | ![Closed cabin doors during a ride](elevator_ride.png) |

These Play Mode camera captures omit the on-screen controls.

## Retractable glass wall

Approach the glass wall between Walk Lab 1020 and Fly Lab 1010 from either side. Press **F** to open it. Four panels slide on two parallel tracks and stack at the ends in three seconds. Press **F** again to close the wall or reverse it mid-travel. The control appears within 3 m of the nearest point of the opening. The wall starts closed in both scenes.

| [Closed](partition_closed.png) | [Open](partition_open.png) |
|---|---|
| ![Glazed partition between the labs](partition_closed.png) | ![Passage between the labs with panels stacked](partition_open.png) |

If a person or robot enters while the wall is closing, it reopens. A body in a panel’s path pauses retraction until the track is clear. Each collider moves with its panel. The NavMesh connects the two labs across the threshold only when the wall is fully open.

For scripted access, call `Request(true)` on the building’s `FordSlidingPartition` component. Wait for `IsOpen` before planning a path through the gap. Call `Request(false)` once the crossing is clear. Use a `CharacterController` or a collider with a `Rigidbody` for obstruction detection.

## Walk Lab doors

Walk toward any of the four paired glass doors on level 1 from either side. They open automatically in Play Mode. In the Scene view, expand **L1 → swing** to find the eight leaves. The building prefabs store them open for editing. On Play, each unoccupied doorway closes after a short delay.

| Connection | Pair |
|---|---|
| Atrium to Walk Lab 1020 | `walk_atrium` |
| Robot Garden to Walk Lab 1020 | `walk_garden` |
| Walk Lab 1020 to storage 1100 | `walk_storage` |
| Storage 1100 to passage 11C2 | `walk_passage` |

| [Atrium entrance at rest](walk_entry_closed.png) | [Atrium entrance on approach](walk_entry_open.png) |
|---|---|
| ![Closed glazed pair looking into the Walk Lab](walk_entry_closed.png) | ![Open leaves at the same entrance](walk_entry_open.png) |

The doors start opening within 2.25 m of the center of the threshold. Each swing takes 0.85 seconds. They stay open while someone is within 2.65 m and wait 1.3 seconds after the last person leaves. A returning person reopens the doors. If a body blocks a leaf’s swing, both leaves pause until the space clears. The 89 leaves under the `open_doors` groups stay in their modeled positions.

For a simulated robot, give it a collider and a `Rigidbody`, or use a `CharacterController`. A robot that plans a route through a closed doorway can request the opening first. Find the pair by `label` in the building’s `FordSwingDoors.pairs`, set its `holdOpen` to `true` and wait for `IsOpen`. Plan the route once the walking mesh includes the open doorway. Clear `holdOpen` after passage to restore automatic operation. A robot without a collider needs to keep the request active until it is clear of the swing.

## Rearrange a room

Both scenes offer three layouts in each of 33 rooms, covering 245 movable pieces. Walk into a room with alternate layouts. The panel shows its number, the current layout and how many arrangements are available. Press **L** to cycle through them. The room keeps its selection when you leave. Other rooms keep their own arrangements.

The furniture, its colliders and the walking mesh change together. If a desk or chair would block your position or separate you from the clear aisle, you move to the room’s designated clear spot. If that space is occupied too, the room keeps its previous arrangement.

In room 1060, 64 two-seat desks provide 128 seats. These three Play Mode captures use the **Room 1060** camera.

| [Lecture](room_1060_1.png) | [Team pods](room_1060_2.png) | [Two studios](room_1060_3.png) |
|---|---|---|
| ![Rows facing north](room_1060_1.png) | ![Desk pairs facing each other](room_1060_2.png) | ![Two studios across a wide aisle](room_1060_3.png) |

To choose the starting layouts, stop Play and select **FordRobotics** or **FordRoboticsRoofHeight** in the Hierarchy. In **Ford Room Layouts**, search for a room number or title and choose a preset. Save the scene to keep your selections. **Undo** restores the previous arrangement. To change all instances of a building prefab, open it in Prefab Mode.

These choices use the room data stored on the building prefab. The [shared room recipe](../rooms/layouts.json) is only needed to rebuild the kit. The package includes a small Inspector script under `Editor`. Player builds only use the runtime scripts.

For a simulation, call `layouts.At(body.transform.position)` on the building’s `FordRoomLayouts` component, where `body` is your `CharacterController`. When this returns a room, call `Select(room, index, body)` on the same component. The index starts at zero. Check the return value before continuing. Passing the controller enables the position and aisle checks.

## Explore the cameras

For a fixed view during Play, disable the **Walk and Ride** GameObject before starting. Disable the active camera component and enable a camera from the table. Leave the camera GameObjects enabled.

| Area | Cameras |
|---|---|
| Hayward Street | South, Front, Portal, East Doors |
| Atrium | Atrium, Forum, MABEL, Window Study Counter |
| Eigen Café | Eigen, Eigen Market, Coffee Station |
| Teaching | Room 1060 |
| Walk Lab | Walk Entry, Glass Partition, Storage Doors, Robot Glass, Walk Lab, McNeil, Robots, RC Pair, Treadmill |
| Research and common spaces | Tracks, Blinds, Commons Stair, Marsh, Workshop |
| Fly Lab | Fly Lab, Fly Office, Flight Shaft, Road Course |
| Outdoor testing | West Facade, Robot Garden, Mars Yard |

| [Glass graphics](robot_glass.png) | [Walk Lab to storage](storage_doors.png) | [RC vehicles](rc_pair.png) |
|---|---|---|
| ![Robot graphics on the glass](robot_glass.png) | ![Storage entrance](storage_doors.png) | ![Two vehicles in the lab](rc_pair.png) |
| [Window shades](blinds.png) | [Tracks](tracks.png) | [Collaboration stair](commons_stair.png) |
| ![Roller shades at the windows](blinds.png) | ![Tracked robot in the garage](tracks.png) | ![Stair connecting the second and third floors](commons_stair.png) |

In the Hierarchy, open **L1 → graphics** for the three robot decals and five room signs. The **blinds** groups on levels 1 through 4 contain 538 individual shade assemblies. The shades show sample drop heights and can be hidden or replaced independently. Look under **L1 → garage** for `garage_tracks` and **L1 → walk_lab** for `walk_rc_pair`. The collaboration stair and its upper guard are in **L2 → stairs** and **L3 → rails**.

| [MABEL in the atrium](mabel.png) | [Walk Lab robots](robots.png) |
|---|---|
| ![MABEL mid-stride in a freestanding glass display](mabel.png) | ![Mobile manipulator and two quadrupeds in Walk Lab 1020](robots.png) |

Choose **MABEL** to see the exhibit beside the forum. Its placement is a proposal for this model. Under `L1/exhibits`, the `mabel_biped` and `mabel_vitrine` prefabs share a pivot. Move both together to relocate the exhibit. The vitrine carries the collision shape.

![Staffed Eigen Café counter beside the market](eigen.png)

| [Inside the market](eigen_market.png) | [Self-service counter](coffee_station.png) |
|---|---|
| ![Coolers and checkout](eigen_market.png) | ![Brewers and microwaves on the atrium side](coffee_station.png) |

![Chairs facing the windows along the continuous study counter](window_study_counter.png)

Find `cafe_servery` under `L1/furniture` for the staffed counter, menu boards, registers and pastry case. Expand `L1/eigen` to edit the snack shelves and the coffee station outside the market. Expand `L1/eigen_windows` for the 20 worktop sections, 40 chairs and six removable study sets along the glass. The white worktop sits 0.759 m above the floor.

![Robot Garden and the west side of the building in Unity](west_facade.png)

Choose **West Facade** for the view along the curved wall. Set the Game view to 40:21 to match the image above. Choose **Robot Garden** to inspect the course from ground level.

| [Fly Lab](fly_lab.png) | [Fly Lab office](fly_office.png) |
|---|---|
| ![Inside the flight room](fly_lab.png) | ![Control office](fly_office.png) |
| [Three-storey shaft](flight_shaft.png) | [Roof-height shaft](roof_height.png) |
| ![View up toward the fourth-floor slab](flight_shaft.png) | ![View up to the roof deck from the same camera](roof_height.png) |

The **Road Course** camera looks into Fly Lab 1010. Expand **L1 → fly_lab** and select `fly_driving_course` to move or hide the 4.8 × 2.8 m Quanser course. The course sits on the original slab, which supplies collision for wheels and feet.

Find the closed catwalk doors under **flight_boundary** on levels 2 and 3, and on level 4 in **RoofHeight**. Each gallery has two `fly_gallery_leaf` instances. The doors stay closed during Play.

| [Quanser course](road_course.png) | [McNeil](mcneil.png) |
|---|---|
| ![Driving course in Fly Lab 1010](road_course.png) | ![Biped and overhead gantry in the McNeil Walk Lab](mcneil.png) |
| [Marsh](marsh.png) | [Workshop](workshop.png) |
| ![Research tank in Bay 1](marsh.png) | ![Two electronics benches with extraction hoses](workshop.png) |

The **Marsh** camera shows the research water tank in **Bay 1** on the first floor (Garage 1230). Search the Hierarchy for `research_tank` to select it.

### Find individual equipment

Search for these names in the Hierarchy to select or replace each assembly. Equipment types, counts and positions are representative. The **L** key moves each room’s designated furniture while leaving this equipment in place.

| Equipment | Group | Piece |
|---|---|---|
| Two soldering stations in the **Workshop** view | `L1/storage` | `control_soldering` |
| Electronics assembly bench | `L1/rooms/1141/fixed` | `smt_bench` |
| Laser cutters | `L1/rooms/1180/fixed` | `maker_lasers` |
| Lathe | `L1/rooms/1180A/fixed` | `maker_lathe` |
| Vehicle chargers | `L1/garage` | `ev_charger` |
| Receiving shelf | `L1/receiving` | `receiving_shelf` |
| Copiers | `L2/office_service` and `L3/office_service` | `mail_copier` |

## Reuse the kit

- Place your chosen building prefab at the origin. Place `HaywardSite.prefab` at the same transform for landscaping. One Unity unit represents one metre. The glTF coordinates map to Unity as `(-x, y, z)`.
- Expand the building hierarchy by storey and trade. Each placement links to a reusable prefab in `Pieces/`. Edit one prefab to update all matching placements, or override a single instance. The standalone landscape modules are under `Landscape/`.
- Each building piece has a three-level `LODGroup`. Use `LODGroup.ForceLOD(0)` for a close-up, `ForceLOD(2)` for the coarsest mesh and `ForceLOD(-1)` to restore automatic switching.
- The two outdoor test areas, the café and the lab equipment stay in the building prefab. The laboratory robots and treadmill are static models.
- Each `MeshCollider` combines the source hull faces for one piece, independently of visual LOD. Lift cars, sliding elevator doors, the glass partition and the eight swinging leaves carry kinematic rigidbodies. The building prefab includes `FordLiftSystem`. The scenes also include `FordWalk` on **Walk and Ride**. Keep the `Runtime` folder when importing.
- The package uses Unity meshes, textures and Standard materials without a glTF importer. Standard uses metallic in red and smoothness in alpha. The foliage uses alpha cutouts and triangles facing both ways. URP and HDRP projects require material conversion.

### Using the elevators in a simulation

The building’s `FordLiftSystem.banks` array holds south at index 0 and north at index 1. Call `bank.Request(3)` to send a car to level 3. The method accepts floors 1 through 4 and returns false when the car is busy or the number is invalid. Wait for `bank.Ready && bank.Floor == 3` before boarding. The same method dispatches a car with a passenger inside. Riders using Unity's `CharacterController` move with the cabin.

The lift system builds a NavMesh from the building colliders on Play. As a car departs, its floor leaves the walking mesh and the landing closes to agents. The path into the cabin reopens at the destination once the doors are fully open. For an autonomous agent, handle the call, boarding and destination request in your route logic. A single NavMesh path does not schedule a ride. Turn off **Build Navigation** on `FordLiftSystem` if your project manages navigation itself.

These counts include both outdoor courses and exclude the optional landscape prefab.

| Layout | Placements | LOD0 triangles | LOD1 triangles | LOD2 triangles | Mesh colliders |
|---|---:|---:|---:|---:|---:|
| Showcase | 2,770 | 4,817,392 | 834,522 | 423,328 | 1,820 |
| Roof height | 2,768 | 4,771,084 | 834,930 | 423,452 | 1,816 |

The optional **HaywardSite** adds 1,062 placements and 6,545,808 triangles across all instances, including the reverse faces of the leaves and grasses. Disable `HaywardSite/planting` to keep the paths and paving while reducing rendering cost.

## Rebuild and verify

Use Python 3.10+ and a licensed Unity 6000.6.10f1 editor with a graphics device. From the repository root run the following command with your editor path.

```sh
python3 Unity/Source/build_unity.py --editor "/path/to/Unity"
```

Use `--output /path/to/results` to keep a separate build. The builder reads the five root GLBs, the alternate placements in `variants/roof_height.json`, the room presets in `rooms/layouts.json`, hinge data in `doors/doors.json`, panel tracks in `doors/partition.json` and the navigation targets in `engine_check.json`. It creates an isolated producer project, exports the package, imports it into a second empty project and reopens both scenes before testing. New exports get fresh Unity asset GUIDs. For a scene with existing overrides, keep the original package or migrate in a separate project.

For a smaller download, add `--compact` with 7-Zip installed. The builder recompresses the outer gzip stream and checks that the uncompressed archive is identical before opening it in Unity.

[Verification results](verification.json) cover both scenes. The checks compare prefab links, world transforms, mesh detail levels, material bindings and foliage cutouts. They check the footprint of the Quanser course at all three levels, record triangle counts and confirm that the course adds no second floor collider. The importer compares each runtime script, editor script and notice byte for byte with its source. The MABEL camera has a clear view to the glass case. Its center ray hits the case collider 2.82 m away in both scenes. Physics rays at Unity X = 7.5 m and Z = 8 m measure the distance from the floor to the first overhead collider. Both scenes passed all 35 navigation routes, including the MABEL exhibit, market, window counter and separate destinations for 1002 and 1010. The navigation tests and the runtime use a 0.25 m agent radius, 1.7 m height, 0.35 m climb and 0.06 m voxel size.

The clean-import test enters Play Mode in each scene. It walks through the glass partition both ways, blocks a panel pocket and interrupts a closing cycle. It crosses each Walk Lab doorway in both directions, checks the closed and open colliders against the walking mesh, interrupts each closing cycle and places an obstruction in each swing. It cycles each room through every preset, compares furniture transforms, checks that all other pieces stay in place and exercises recovery when furniture would surround the player. It drives the walking controller through eight occupied trips and exits, calls the empty north car and tests both banks with a rider in the doorway. It checks physical door collisions, rider height and the availability of walking paths as each car departs and arrives.

[South elevation](showcase.png) · [Atrium](atrium.png) · [Entrance](portal.png) · [Eigen Café](eigen.png) · [Walk Lab](walk_lab.png) · [Robot Garden](robot_garden.png)


### Rebuild the Unity Hub archive

After exporting the package, run `python3 -B Unity/Source/pack_project.py` from the repository root. It preserves asset GUIDs, adds both scenes to the build list and includes a first-launch editor helper in the standalone project. The importable package leaves your existing startup scene alone.
