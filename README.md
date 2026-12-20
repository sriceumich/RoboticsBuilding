# Ford Motor Company Robotics Building

RoboticsBuilding is a 3D model of the Ford Motor Company Robotics Building on the University of Michigan’s North Campus in Ann Arbor. You can use the whole building for a simulation or take individual rooms, stairs and test courses into your own scene.

Sean Rice · University of Michigan · Version 1.4.0 · [How to cite](#how-to-cite) · [Usage and attribution](#license)

You’re welcome to use this model for University of Michigan business, including sponsored work. Other universities and research departments are welcome to use it for noncommercial research, teaching and publications. Please [credit Sean Rice, University of Michigan](#how-to-cite). [Full terms](LICENSE)

![View down the atrium toward Eigen Café, the maize stair and the glass lab walls](views/atrium_wide.png)

[Exterior](views/south.png) · [Robot Garden elevation](views/garden_elevation.png) · [Entry](views/entrance.png) · [East portal](views/portal.png) · [Aerial](views/aerial.png) · [MABEL](#mabel-in-the-atrium) · [Fly Lab course](#fly-lab-1010-and-control-room-1002) · [Walk Lab doors](#walk-lab-1020) · [Robots](views/robots.png) · [Eigen Café](#eigen-café) · [Stair](views/stair.png) · [Ride the elevators](#ride-the-elevators) · [Office](views/office.png) · [Lounge](views/lounge.png)

## Open the building

[**STL, OBJ and FBX downloads**](models/README.md) · [338 kit parts](models/README.md#kit-parts) · [Robots](models/README.md#robots) · [Individual floors](models/README.md#individual-floors)

Looking for a visitor gift? [Download the print pack](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/models/print/Visitor_Gifts.zip) for a 1:600 building, a Walk Lab quadruped and printable visitor cards. The [print guide](models/print/README.md) shows how the two-piece building fits together.

[Download Unity 6](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/Unity/RoboticsBuilding-Unity.zip) · [Download Unreal 5.5 and 5.8](https://github.com/sriceumich/RoboticsBuilding/raw/refs/heads/main/Unreal/RoboticsBuilding-Unreal.zip) · [Elevator controls](#ride-the-elevators)

| Environment | Start here |
|---|---|
| [Unity 6](Unity/README.md) | Extract the [Unity project](Unity/RoboticsBuilding-Unity.zip), open the RoboticsBuilding folder in Unity Hub and press **Play**. To add the scenes to an existing Built-In project, import the [Unity package](Unity/FordRobotics.unitypackage). |
| [Unreal Engine](Unreal/README.md) | Extract the [Unreal project](Unreal/RoboticsBuilding-Unreal.zip) and open [RoboticsBuilding.uproject](Unreal/RoboticsBuilding.uproject) in 5.5. In 5.8, open a copy with that editor. Press **Play** on the default [Building](Unreal/Content/FRB/Building.umap) map. |
| Blender | Open [Ford_Robotics.blend](Ford_Robotics.blend). The Text Editor includes `LICENSE` and `CITATION.cff`. Expand **Ford Robotics Building** in the Outliner. Hide the roof, upper floors and ceiling collections to expose the interior. |
| AssetGen and Sculta | Use [the assembly manifest](engine_check.json), [the recipe](modules.json) or [editable solid batches](sculta/). |

The four floors and two outdoor courses share **338 modules across 2,770 placements**. A single edit to a shared mesh updates all its instances. Make the mesh single-user to change only one copy. The context collection, lights and cameras belong to the presentation. The separate [site model](site.glb) contains the illustrative base, landscaping and paths.

| Model | Building triangles | Intended use |
|---|---:|---|
| [LOD0](LOD0.glb) | 4,817,392 | Close views of the robots, stair, café and elevator interiors |
| [LOD1](LOD1.glb) | 834,522 | General walkthroughs |
| [LOD2](LOD2.glb) | 423,328 | Distant views and lighter simulations |

![Curved south elevation of the building kit](views/south.png)

## Change a classroom or lab

**Walk into a room and press L** in either Unity or Unreal. Each of the [33 rooms](rooms/README.md) has three layouts. Only that room changes. Both the standard plan and roof-height building include the controls, collision and navigation.

Try **1060** to see all 128 seats change from lecture rows to team tables and two studios. **1050** offers the same choices for 70 seats. The two second-floor instructional labs, **2010** and **2020**, have 32 seats apiece with robotics stations.

| [Lecture](views/classroom.png) | [Team pods](rooms/pods.png) | [Two studios](rooms/studios.png) |
|---|---|---|
| ![Lecture seating facing the screen](views/classroom.png) | ![Students face each other at team tables](rooms/pods.png) | ![Tables rotated into two separate teaching areas](rooms/studios.png) |

Save a starting arrangement in the [Unity Inspector](Unity/README.md) or with the [Unreal room controllers](Unreal/README.md). In Blender, run the packed **arrange.py** text once and open the **Rooms** sidebar. The [room guide](rooms/README.md) explains how to make custom arrangements and export matching visual and collision models.

## Biomechanics, prosthetics and robot labs

**1140** houses the [Neurobionics Lab](https://neurobionics.robotics.umich.edu/contact/). The modeled room has a split-belt treadmill, force plates, a Stewart platform, an instrumented walking circuit, motion capture, a dynamometer station and a [prosthesis fitting cart](rooms/prosthesis.png). Changing layouts moves the monitoring and fitting carts between stations. The instruments are static models.

| [Rehabilitation robotics · 1140](views/rehab.png) | [ROAHM · 3300](views/roahm.png) |
|---|---|
| ![Treadmill, force plates, accessible ramp and walking circuit](views/rehab.png) | ![Mobile arm, quadruped and instrumented vehicle at the east curtain wall](views/roahm.png) |

[ROAHM](https://www.roahmlab.com/labresearch) lists both **1020** and **3300**. The kit includes the Walk Lab and an east research bay that switches between mobile manipulation, vehicle studies and an open course. The [room register](rooms/README.md) distinguishes published room addresses from suggested research setups. The floor plans date to 2021. Public records and photos reviewed in 2026 inform the lab equipment and room uses. The model is an interpretation of the building.

| [Electronics · 1141](views/electronics.png) | [Digital fabrication · 1180](views/fabrication.png) | [Teaching lab · 2020](views/instruction.png) | [Zoetic · 3170](views/insect.png) |
|---|---|---|---|
| ![Electronics stations](views/electronics.png) | ![Printer stations](views/fabrication.png) | ![Camera bench and two-wheel robots](views/instruction.png) | ![Insect robot concept](views/insect.png) |

## Ride the elevators

Both layouts in Unity and Unreal start you in the south lobby. Press **Play**, walk into the open car with **W**, step clear of the doors and press **2**. The car takes you to level 2. When the doors open, turn around or use **S** to step out.

| Action | Controls |
|---|---|
| Walk | **W A S D** |
| Call the car from the lobby | **E** |
| Pick a floor inside the car | **1**, **2**, **3** or **4** |

The two banks run independently. The south car starts on L1 and the north car on L2. Each landing stays closed until the car is there. The scene handles movement, door timing and collision. In Unity, navigation into the car follows the doors. In Unreal, automated paths reach the lobby and a player can walk aboard. Automatic route planning between floors is outside the scope of these controls. The [Unity guide](Unity/README.md) and [Unreal guide](Unreal/README.md) describe the controls for each engine.

## Fly Lab 1010 and Control Room 1002

The [driving course](pieces/fly_driving_course.glb) in **1010** uses the smaller [Quanser floor map](https://www.quanser.com/products/self-driving-car-lab/) size of 4.8 × 2.8 m. The junctions, turns and lane markings are an original layout. The course shares the slab collider, so wheels can cross the markings without a bump. Hide the single `fly_driving_course` mesh to expose the plain floor.

![Fly Lab floor course viewed from above](views/road_course.png)

**To open the wall between 1010 and 1020**, stand within 3 m of its center and press **F** in Unity or Unreal. Press **F** again to close it. The four panels slide in pairs along two tracks. The [partition schedule](doors/partition.json) gives their positions in both building plans.

| [Closed](views/partition_closed.png) | [Open](views/partition_open.png) |
|---|---|
| ![Framed glass separating the labs](views/partition_closed.png) | ![The panels retract to give a 5.6 m opening](views/partition_open.png) |

From the [ground floor](views/fly_plan.png), enter the flight bay and pass through the door in the glass partition to reach the control office. The office has five workstations facing the lab and the outer wall, a rolling cabinet and an equipment rack. The quadrotor sits on the [workbench](views/airframe.png) in the bay.

| [Inside the flight bay](views/fly_lab.png) | [Inside the control office](views/fly_office.png) |
|---|---|
| ![Work table and glazing between 1010 and 1002](views/fly_lab.png) | ![Monitors and desks overlooking the test area](views/fly_office.png) |

The default follows the 2021 drawings. AC-01 places the two rooms beside Stair 1. AC-02 and AC-03 show walkways 2002 and 3002 along the opening. You can [look into the bay from the gallery](views/fly_gallery.png). AC-04 places Open Office 4020 over the lab. This matches the three stories described in [U-M’s Fly Lab tour](https://audio.robotics.umich.edu/110-fly-lab.html).

The **roof-height option** is a simulation variant. It removes the office deck and six desks above the bay, extends the glazed walls and tracking rails through level four and raises the lights. Both views below use the same camera. Heights are measured in the model at the center of the bay.

| Three stories · 13.78 m to the office slab | Roof height · 18.20 m to the roof deck |
|---|---|
| ![Looking up at the underside of Office 4020](views/fly_shaft.png) | ![An extra level of glazing and the raised ceiling](variants/roof_height.png) |

| Open in | Plan | Roof height |
|---|---|---|
| [Blender](Ford_Robotics.blend) scene selector | `Plan` | `Roof height` |
| [Unity](Unity/README.md) | `Showcase.unity` | `RoofHeight.unity` |
| [Unreal](Unreal/README.md) | [Building](Unreal/Content/FRB/Building.umap) | [RoofHeight](Unreal/Content/FRB/RoofHeight.umap) |
| glTF | [Model](LOD0.glb) · [Collision](collision.glb) · [Recipe](modules.json) | [Model](variants/roof_height.glb) · [Collision](variants/roof_height_collision.glb) · [Recipe](variants/roof_height.json) |

To rebuild the taller version with the shared parts and check it against the supplied files, run this from the repository root.

```sh
python3 -B rebuild.py --modules variants/roof_height.json --out high.glb --collision-out high_hulls.glb --verify
```

## Research spaces and entrances

| [Mars Yard](views/mars_course.png) | [Robot Garden](views/garden.png) |
|---|---|
| ![Red soil mound and outcrops outside the east wing](views/mars.png) | ![Curved steps beside the sand and gravel lanes](views/garden_axis.png) |
| [Hayward approach](views/approach.png) | [East vestibule and side doors](views/east_doors.png) |
| ![Two banks of entry doors beyond the bike racks](views/approach.png) | ![Glazed openings beneath the overhang](views/east_doors.png) |
| [Walk Lab 1020](views/walk_lab.png) | [Treadmill](views/treadmill.png) |
| ![Robots, testing mats, whiteboard and workstations](views/walk_lab.png) | ![Biped and treadmill deck](views/treadmill.png) |

### Outdoor courses

![The curved Robot Garden elevation with three window bands, the obstacle course and the planted bank](views/garden_elevation.png)

The **Robot Garden elevation** looks south along the west wall. Three bands of windows end before the corners. Below them, a single door, a double-door vestibule and the paired Walk Lab doors face the course. The model follows AC-01 for these openings and uses a reference photograph for the metal seams, limestone panels, vents and high windows.

The northern end of the course has a two-bar obstacle over uneven sand. Past the curved steps, a scored ramp rises beside the gravel. The metal cap on the obstacle extends 7 mm above its collision surface in the detailed model. The terrain, obstacle dimensions and planting are visual estimates. The roadside and trees are in the optional site model and have no collision.

The [Robot Garden](https://audio.robotics.umich.edu/140-robot-garden.html) has seven curved steps, a planted bank and adjoining gravel and sand lanes. The [Mars Yard](https://audio.robotics.umich.edu/170-mars-yard.html) has a red soil bed, a raised mound and scattered rocks. Both are part of `L1/outdoors`. The 27 placements use 20 reusable modules with 989 convex hulls. The [site model](site.glb) adds 1,062 visual placements. Remove the courses from a rebuild with `--hide L1/outdoors`.

[Site coordinates](georeference.json) give both reference pins in WGS84, plan, glTF, Unity and Unreal coordinates before any lot transform. A local affine fit to seven landmarks in the plans and [Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) has a 2.01 m RMS residual. The western pin lands on the top step and the eastern pin on the mound. Elevations come from the model's [collision surfaces](checks/research.json). The fit is approximate and local to this site.

### Campus planting

![The grass bank and small group of spruces beside the Robot Garden](views/verge.png)

The Hayward lawn, both entrances and the Mars Yard approach stay open. Seven young spruces stand on the Robot Garden bank. The taller maples and birches sit beyond the rear access road. Both engine projects include the [seven plant models](planting/README.md) from the Anchor flora library.

The [planting notes](planting/PLACEMENT.md) compare U-M’s aerial and ground photographs with satellite imagery and archived tree records. Some older points fall inside the building or test areas. Tree positions, species and heights are estimates. The garden spruces are 1.85–2.45 m tall and the trees across the road are 5.4–6.4 m tall.

The [site generator](campus.py) places 1,034 plants using the bundled meshes and textures. The [planting records](planting/sources.json) identify each source asset. To change the layout, edit the placement loops in `campus.py` and run `python3 -B campus.py` to regenerate `site.glb`. All required meshes are in this repository.

### Walk Lab 1020

In Unity and Unreal, press **Play** and walk up to the glazed doors beside **1020**. They open from either side. You can continue through robot storage **1100** to the passage or take the other pair to the Robot Garden. All four pairs operate in both building layouts.

| [Atrium entrance](views/walk_doors.png) | [Robot storage](views/storage_doors.png) |
|---|---|
| ![Closed glazed doors with a 1020 sign](views/walk_doors.png) | ![Open path through the control and storage room](views/storage_doors.png) |
| [Rosie on the lab glass](views/robot_glass.png) | [Office blinds](views/blinds.png) |
| ![Rosie rover silhouette and caption](views/robot_glass.png) | ![Roller shades above an office desk](views/blinds.png) |

The McNeil Walking Lab has two carriages on a 10 m overhead gantry. Follow the glass wall to the soldering benches in 1100. The [lab and equipment guide](facilities/README.md) covers the fabrication rooms, electronics workbench, high bays and building services.

| [Treadmill and overhead gantry](views/mcneil.png) | [Workshop in 1100](views/workshop.png) |
|---|---|
| ![Treadmill and lifting equipment in 1020](views/mcneil.png) | ![Soldering benches and fume extraction arms](views/workshop.png) |

The [drawing review](doors/README.md) covers the four floor plans, conference rooms, glazing and the [stair between 2247 and 3245](views/commons_stair.png). It distinguishes the four working pairs from open interior leaves and explains which details were estimated. The [door schedule](doors/doors.json) includes hinge positions and both sets of placement indices.

### Ground floor

The Hayward entrance has two angled banks of four glazed leaves. The smaller east vestibule turns under the cantilever, with separate openings along the limestone wall. The [atrium](views/forum.png) has white bands set into [polished aggregate concrete](views/concrete.png), overhead panels and a maize stair with mirrored fins.

The [Walk Lab](https://audio.robotics.umich.edu/120-walk-lab.html) holds two quadrupeds, a mobile manipulator and a tethered biped. The [robot models](lab_robots.py) include articulated joint housings, recessed lenses, a wheeled base with a folded arm, and the biped’s leg linkages. The [Perception tour](https://audio.robotics.umich.edu/240-perception.html) and lab photographs guided the sensor and gripper shapes. The [Fly Lab demonstrator](views/airframe.png) has individual rotors and guards.

![Walk Lab quadrupeds, mobile arm and treadmill biped](views/robots.png)

| [Mobile manipulator](views/manipulator.png) | [Treadmill biped](views/biped.png) |
|---|---|
| ![Folded gripper and sensor head](views/manipulator.png) | ![Suspended biped with exposed leg linkages](views/biped.png) |

[See the quadruped up close](views/quadruped.png) or select the `quadruped`, `biped` and `manipulator` cameras in Blender.

The treadmill deck stands 4 mm above the floor. The robot poses are static. The detailed models share the simpler collision shapes used for walking. See the [lab from the atrium](views/walk_view.png) or [open the floor plan](views/level_1.png).

The paired [research cars](views/rc_pair.png) in 1020 have different sensor decks. A [tracked research vehicle](views/tracks.png) sits in garage 1250. These [models](field_robots.py) and the updated manipulator, biped and quadruped use the supplied close-ups as visual references.

| [Research cars](views/rc_pair.png) | [Garage 1250](views/tracks.png) |
|---|---|
| ![Two compact research platforms with different sensor decks](views/rc_pair.png) | ![Yellow tracked platform in the garage](views/tracks.png) |

### MABEL in the atrium

Look for the glass case just east of the maize stair, beside the curved seating. The glass case and its location are a proposed exhibit for the virtual building.

![MABEL in stride, with the arcade of windows and the maize stair behind the display](views/mabel.png)

[Jessy Grizzle’s description](https://web.eecs.umich.edu/~grizzle/papers/MABEL_description.html) and the [lab photograph](https://web.eecs.umich.edu/~grizzle/papers/PhotosMABEL/MABEL.jpg) guided the blue side plates, cable drives, pulleys and point feet. Each thigh and shin measures 0.50 m, following [Figure 1 of the research paper](https://grizzle.robotics.umich.edu/files/CSM_MABEL_2011.pdf#page=43). A compact stand supports the replica at its boom pivot. The pose and casing details are estimates.

The [biped](pieces/mabel_biped.glb) and [case](pieces/mabel_vitrine.glb) share a pivot in `L1/exhibits`. The case owns the collision box. Use `--hide L1/exhibits` to rebuild without the display. The `mabel` walking target stops 1.27 m in front of it. The [generator](mabel.py) builds a static exhibit for both floor layouts. [Open the Unity view](Unity/mabel.png) to see the case in the engine.

### Eigen Café

[Eigen Café](https://dining.umich.edu/menus-locations/cafes/eigen-cafe/) has a staffed counter beside the 24/7 kiosk. The [U-M Robotics photo](https://robotics.umich.edu/news/2024/enhancing-humanoid-robot-actuator-design-in-new-1-2m-project/) shows the pastry case, charcoal front, registers, menu screens and pickup sign. The model leaves a staff passage beside the pickup ledge. The menu graphics and stock are illustrative.

Inside the kiosk, six snack shelves face the two coolers across the aisle. The coffee machines and microwaves are outside the market, facing the atrium tables.

![Eigen Café service counter and pastry display next to the 24/7 market](views/eigen.png)

| [Inside the market](views/eigen_market.png) | [Coffee and microwaves](views/coolers.png) |
|---|---|
| ![Stocked cases facing into the checkout aisle](views/eigen_market.png) | ![Two microwaves and two coffee machines under the café sign](views/coolers.png) |
| [Window counter](views/window_counter.png) | [View from the tables](views/cafe.png) |
| ![Built-in work surface along the curved glazing with chairs facing outside](views/window_counter.png) | ![Study chairs and tables beside the window seating](views/cafe.png) |

The built-in counter follows the curve of the windows. Each of the 20 sections has two chairs facing the glass, a power outlet and a grille beneath the worktop. The [Michigan Alum atrium photo](https://alumni.umich.edu/michigan-alum/spaces-the-robotics-institute/) guided the window seating, white cabinets and red backsplash. The equipment and furniture counts and spacing are estimates. Appliances are static.

The [service counter](pieces/cafe_servery.glb) is in `L1/furniture`. The [shop](eigen.py) and [appliances](eigen_appliances.py) are in `L1/eigen`. The [window counter, chairs and study props](eigen_window.py) are in `L1/eigen_windows`. The walk targets `eigen_market` and `window_counter` let you check the two aisles from the entrance.

### Bay 1 water tank

The [10,000-gallon research water tank](https://robotics.umich.edu/news/2025/new-robotics-research-water-tank/) is in **Bay 1**, the westernmost garage on the north side of the first floor. The 2021 floor plan labels it **Garage 1230**.

[Find Bay 1 on the floor plan](views/bay_1.svg) or search for `research_tank` under `L1/furniture` in the model. The [tank](pieces/research_tank.glb) is a static model for visualization. The kit doesn’t simulate currents or buoyancy.

A raised service platform runs along the side of the tank. The [MARSH assembly](marsh.py) includes three viewing panes, eight underwater cameras and four overhead cameras.

![Research tank, viewing panes and service platform in Bay 1](views/marsh.png)

### Interior details

| [South elevator](views/elevator.png) | [Forum stair](views/stair.png) |
|---|---|
| ![Open cab at level one](views/elevator.png) | ![Handrail returns around the glass landing](views/stair.png) |
| [Café furniture](views/cafe.png) | [Office furniture](views/office.png) |
| ![Oak-legged chairs along the glass](views/cafe.png) | ![Task chair and workstation](views/office.png) |

The car and landing doors are separate sliding panels under `L1/lifts` through `L4/lifts`. Unity and Unreal include the [elevator controls](#ride-the-elevators). Blender and glTF use the starting positions for modeling.

The furniture and room groups include 579 placements of 47 reusable modules. High detail includes curved shells, upholstered lumbar supports, twin casters, table pedestals, padded lounge seating, mobile files and desk accessories. [Surface sources](textures/SOURCES.md) document the scanned materials and their intended use.

## Load the kit

For the engine, load [engine_check.json](engine_check.json) with plan ID `ford_robotics` and finish `realistic`. Keep paths relative to this directory. The building and research yards occupy a bounding box of approximately 123.42 × 69.49 m, with the roof deck at 18.44 m and the top of the roof enclosure at 22.10 m. It is offset from the structural grid origin. Apply the lot transform from [plot_source.py](plot_source.py) once to the whole assembly.

| Use | File |
|---|---|
| Complete geometry | [Full detail](LOD0.glb) · [Medium](LOD1.glb) · [Distance](LOD2.glb) |
| Independent convex collision | [collision.glb](collision.glb) |
| Assembly recipe and local assets | [modules.json](modules.json) · [pieces](pieces/) |
| Slab outlines, holes, bounds and test regions | [placement.json](placement.json) |
| AssetGen entry and realistic catalogue | [library_entries.json](library_entries.json) · [realistic_catalogue.json](realistic_catalogue.json) |
| Geometry for Sculta | [Scene sources](sculta/) · [Batch index](checks/sculta.json) |

### Individual levels

Load the pieces below at their saved transforms to stack them. Each floor includes the flights that rise from it. All five files together reproduce the full building. Use only one copy of the Entrance marker when combining them.

| Level | Elevation | Main features | Cutaway |
|---|---:|---|---|
| [L1](levels/L1.glb) | 0 m | Entrances, atrium, MABEL, Eigen Café, Walk and Fly Labs, [Bay 1 water tank](#bay-1-water-tank), garages and both outdoor courses | [View](views/level_1.png) |
| [L2](levels/L2.glb) | 5.18 m | Gallery, instructional labs, research suites and offices | [View](views/level_2.png) |
| [L3](levels/L3.glb) | 9.60 m | Gallery, teaching and collaboration areas, research suites and offices | [View](views/level_3.png) |
| [L4](levels/L4.glb) | 14.02 m | Ford office and lab layout based on the fourth sheet | [View](views/level_4.png) |
| [Roof](levels/roof.glb) | 18.44 m | Deck, parapet, service enclosure, cowls and the lower service roof | [View](views/aerial.png) |

## Rebuild and edit

Run these commands inside the extracted directory. The assembly and verification scripts use the Python 3 standard library. The first command checks both rebuilt files against their originals, including the binary mesh buffers and embedded textures.

```sh
python3 -B rebuild.py --out rebuilt.glb --collision-out rebuilt_collision.glb --verify
python3 -B verify.py
python3 -B load_layout.py ford_robotics > layout.json
python3 -B rebuild.py --out ground_open.glb --collision-out ground_hulls.glb --hide roof L2/ L3/ L4/ L1/ceiling
```

The minimum visual rebuild needs `rebuild.py`, `modules.json` and `pieces/`. For physics, retain `collision.glb` as the reusable source of convex hull meshes. The two original full models serve as references for `--verify`.

To make a variant, copy `modules.json` to `variant.json` in the same directory. Edit the placement list to move, rotate, remove or repeat a supplied module. Use `--root .` for a recipe kept in a different directory. The recipe stores the hash and triangle count of each piece. Use the geometry sources to change a mesh definition.

```sh
python3 -B rebuild.py --modules variant.json --out variant.glb --collision-out variant_hulls.glb
```

- Placement `xyz` uses metres, X east, Y north, Z up. The yaw `rz` is counterclockwise in degrees about Z. Each glTF maps position to `[x, z, -y]` with the same rotation about +Y. Apply the module pivot once.
- Groups use a floor prefix and a role such as `L1/partitions`, `L3/facade`, `L4/furniture` or `roof`. The rebuild filter accepts prefixes. The portable layout reader takes exact group names.
- The GLB entrance anchor and route targets use glTF coordinates. The original walk probes, slab polygons, lower LODs and catalogue bounds remain tied to the recorded layout. Recompute those when an edit changes them. Rebuild the engine navigation surface after physical edits.
- `rooms` in the engine test manifest describes 35 walk test regions. The architectural partitions are in the kit. The test regions are a sample of the interior and research yards.

### Building tools

The placement and lot readers implement the existing toolkit interfaces. The catalogue is local to this kit. The following command requests a 130 × 80 m lot in the Unity XZ frame.

```sh
echo '{"use":"plan/ford_robotics","width_m":130,"depth_m":80,"front":[0,1],"storeys":4}' | python3 -B plot_source.py > lot.json
```

To use the shared catalogue reader, pass this folder as its `root` and request `finish="realistic"`. For the AssetGen smoke test set `ASSETGEN_SRC` to the installed AssetGen source and `BUILDING_TOOLKIT` to the existing building toolkit, then run `python3 -B verify.py --engine`. The test reads the local entry without modifying the production asset library. The Unity test used the existing KitCheck project in isolation.

### Sculta and authoring

Sculta 0.4.6 has a 200,000-face inspection limit. The exporter inspects the five levels in 28 sections. Use the 133 strict source batches under `sculta/` for editing individual solids. The batches share an origin and reference local shape files. They retain the geometry and material tints. Use the engine GLBs for the scanned surface maps.

```sh
sculta inspect --json pieces/lift_south_car.glb
cd sculta
sculta eval --scene --strict --allow-import-dir "$PWD" --out ../first_batch.glb L1_01.sculta
```

For procedural changes, use Python with NumPy and Shapely 2.1 or newer. The tested versions were NumPy 2.5.5 and Shapely 2.2.0. Use a fresh directory for a new engine build. Keep the supplied release and its checks together.

```sh
python3 -B build.py --out ../frb_variant
```

[Lab checks](check_facilities.py) cover the [driving course](driving_course.py), [sliding glass](lab_partition.py), and [equipment](support_equipment.py). The [McNeil gantry](mcneil.py) shares the treadmill’s orientation.

[Room layout sources](room_layouts.py) place the [teaching equipment](learning.py), [rehabilitation lab](rehab.py) and [makerspace stations](maker.py). [Garden wall](garden_wall.py) defines the west cladding and window bands. [Yards](yards.py), [entries](entries.py), [atrium](atrium.py), [café](eigen.py) and [labs](labs.py) define the research spaces and arrival areas. [Fly Lab](flight_room.py) defines the control office, flight equipment and alternate layout. [Stair 1](flight_stair.py) connects the four floors beside the lab. [Fabric](fabric.py) defines major outlines, stair flights, storeys, glazing and the roof. [Partitions](partitions.py) defines internal wall runs and portals. [Elevators](lifts.py) defines the two cores and the car interiors. [Furniture](furniture.py) and [seating](seating.py) define the removable interior modules. [Geometry](geometry.py) handles material and GLB output. [Campus](campus.py) builds the optional display site. [Sculta export](sculta_parts.py) regenerates level files and batch sources from the local kit. [Preview](preview.py) imports the exported model in Blender. The sky is packed in the supplied blend. The original HDR is also in `textures/`. To change the lighting, set `FRB_SKY` to another HDR file.

## Verification

| Check | Result |
|---|---|
| [Room layouts](checks/rooms.json) | All 99 arrangements passed the room boundary, collision and clear-point checks. Both Blender scenes passed 1,470 furniture transform checks in total. |
| [Unreal layout tests](Unreal/Checks/Layouts.json) | The four runs tested 396 layout switches across the two engine versions and two maps. |
| [Independent rebuild](checks/rebuild.json) | Both layouts and their 8,477 collision hulls per layout rebuilt byte for byte. Edited and repeated placement tests passed. |
| [Unity project](Unity/project-check.json) | A clean launch opened Showcase with both scenes in the build list. Each scene passed eight occupied rides and walk-offs, one empty-car call and two door obstruction tests. |
| [Campus vegetation](checks/planting.json) | All seven source models have embedded two-sided leaf masks. Projected crowns clear the garden path and the rear drive by at least 1.38 m. |
| [Native Unity import](Unity/verification.json) | Unity 6000.6.10f1 imported the package in a fresh project and reopened both scenes. All 35 test paths completed in each scene. The room controls move the colliders with the furniture. |
| [Unreal 5.5.4](Unreal/Checks/UE5.5.4.json) and [5.8.0](Unreal/Checks/UE5.8.0.json) | The editors reopened independent copies and verified transforms, three mesh levels, collision, materials and cameras. The [keyboard ride tests](Unreal/Checks/Rides.json) completed four trips per map in both versions and checked all eight lobbies. The tests ran headlessly. GPU lighting and packaged gameplay remain untested. |
| [Unity KitCheck](checks/unity/report.json) | All 338 modules imported cleanly. All 35 routes completed with zero body hits and zero unsupported route samples. All 2,804 sampled floor positions had physical support. |
| [Glass partition in Unreal](Unreal/Checks/Partition.json) and [Unity](Unity/project-check.json) | Both plans passed crossings, blocked closures and recovery after an obstruction cleared. |
| [Lab equipment](checks/facilities.json) | All three Fly Lab presets leave at least 1.93 m between the course and the bench or movable equipment. Four panels cleared the frame at 101 positions per detail level. All 12 classroom layouts and 169 placements match version 1.3.0. |
| [Flight clearance](checks/flight.json) | Four vertical probes per model reached the office slab or the roof deck. Collision agreed with the visual surfaces in both layouts. |
| [Unity door tests](Unity/project-check.json) and [Unreal door tests](Unreal/Checks/Doors.json) | Both layouts passed crossings in both directions at all four pairs. Unity also tested interrupted swings. Unreal tested the navigation path with each pair open and closed. |
| [Walk Lab doors](checks/doors.json) | Each pair passed 91 swing positions at each detail level. The test includes furniture from every preset and verifies the route between the open leaves. |
| [Walk checks](checks/walk.json) | All 238 interior portal centers connected within their respective storeys at 0.32 m clearance radius. The 82 main stair treads and three turning landings matched collision geometry. |
| [Detail checks](checks/details.json) | The original switchback stairs passed all 96 inclined rail endpoint checks at every detail level. The new commons stair passed separate cap and handrail checks. Both cars fit the slab openings and all 20 sliding panels cleared their passages when open and blocked them when closed. The tank and its collision hulls fit inside Bay 1. |
| [Eigen Café](checks/eigen.json) | Checks covered register, pastry case and pickup heights, inward-facing snack displays, window seating and both walking destinations. |
| [MABEL and lab robots](checks/exhibits.json) | Both layouts include the five lab models and MABEL. Checks cover the case, support height and approach. The supporting foot rests on the deck at all three detail levels. |
| [Sculta](checks/sculta.json) | 118,301 solids passed strict evaluation. |
| [glTF](checks/gltf.json) | The Khronos validator reported zero errors and warnings across 357 files. |
| [Blender](checks/blender.json) | Both scenes reopened with packed resources, shared meshes and 68 cameras. All placement transforms matched the two recipes. |

**Use collision geometry for ground contact.** An earlier navigation bake interpolated a point 0.63 m above the ground datum at the Robot Garden steps. A [direct mesh check](checks/research.json) found the actual lane below it. All three visual levels and the collision model agree on the lane surface at 0.002 m, above the apron at −0.014 m.

KitCheck also interpolates straight steering segments across stair turns. One such point fell 1.37 m below a stair surface. Enabling [height mesh](checks/height_mesh.json) reduced offsets on 21 routes. The [checked tread centres](checks/walk.json) are in glTF XYZ metres.

The authoring checks below use NumPy, Shapely and the Khronos glTF validator. Sculta is required to regenerate the solid batches. Run from an unmodified checkout.

```sh
python3 -B check_rooms.py
python3 -B check_rehab.py
blender -b --factory-startup Ford_Robotics.blend --python-exit-code 1 -P check_room_blend.py
python3 -B check_walk.py
python3 -B check_details.py
python3 -B check_doors.py
python3 -B check_eigen.py
python3 -B check_exhibits.py
python3 -B check_planting.py
python3 -B check_research.py
python3 -B check_flight.py
blender -b --factory-startup Ford_Robotics.blend --python-exit-code 1 -P check_blend.py
npm install --no-save --no-package-lock gltf-validator@2.0.0-dev.3.10
node validate.cjs
sha256sum -c SHA256SUMS
```

## Scope and references

[Michigan Engineering’s account of the 2021 opening](https://news.engin.umich.edu/2021/03/u-michigan-ford-open-world-class-robotics-complex/) describes the U-M labs and classrooms on the first three floors, Ford’s research space on the fourth and the outdoor terrain where teams test rovers.

The model follows the four 2021 U-M floor plans AC-01 through AC-04 and their 30 ft structural grid. The standard layout has 12,376.88 m² of floor slabs after subtracting openings for stairs, elevators, the atrium and the Fly Lab. U-M lists [134,000 ft² for the building](https://robotics.umich.edu/about/facilities/ford-robotics-building/). The two figures use different measurement conventions.

The SHA-256 checksum for the source drawings is `6d1aa7dec95fad9f339a9cdf022953fa8197e9fb38cadafa346a804437a968fb`.

The [audio tour](https://audio.robotics.umich.edu/), [tour map](https://audio.robotics.umich.edu/tourmap/), [atrium photograph](https://audio.robotics.umich.edu/100-atrium.html), supplied photographs and footage and [Sketchfab preview](https://sketchfab.com/3d-models/u-m-ford-motor-company-robotics-building-8b228b54b3bc4ccfa75c5d8cb872b4da) informed the exterior, lab locations and stair design. The package excludes the original drawings, photographs, footage and BINZ files.

Heights, wall thicknesses, façade divisions, roof equipment, finish choices and room contents are approximations. Some openings are widened for traversal. The kit is intended for visualization and simulation. Do not rely on it for construction or physical navigation.

## How to cite

If you use RoboticsBuilding in your research, teaching, or a publication, please cite it.

You can copy the citation below or choose **Cite this repository** in the [GitHub sidebar](https://github.com/sriceumich/RoboticsBuilding). GitHub uses [`CITATION.cff`](CITATION.cff) to provide both APA and BibTeX.

> Sean Rice - University of Michigan. (2026). *Ford Motor Company Robotics Building Kit* (Version 1.4.0) [Computer software].
> https://github.com/sriceumich/RoboticsBuilding

```bibtex
@software{rice2026_roboticsbuilding,
  author  = {{Sean Rice - University of Michigan}},
  title   = {{Ford Motor Company Robotics Building Kit}},
  year    = {2026},
  version = {1.4.0},
  url     = {https://github.com/sriceumich/RoboticsBuilding},
  license = {CC-BY-NC-4.0}
}
```

## License

**Attribution is required.** When you share the model, a rendering or a publication that uses it, please credit **Sean Rice, University of Michigan**. Include the [project](https://github.com/sriceumich/RoboticsBuilding) and [license](LICENSE) links and note any changes. You can put the credit in a figure caption, acknowledgments or references. The [citation above](#how-to-cite) is ready to copy.

- **University of Michigan** may use and adapt the kit for any official university business, including sponsored research and other university work that may be commercial.
- **Current U-M employees and students** may use the model in their research, papers, theses, presentations and other publications, including articles in commercial journals. No separate request is needed.
- **Other universities, research departments and the public** may use, adapt and share the kit for noncommercial purposes, including research, teaching and publication.

**Commercial use outside University of Michigan business is prohibited.** Sponsorship or collaboration gives an outside organization no independent commercial rights. A publisher may reproduce the credited material as part of a covered publication.

The [full terms](LICENSE) include the additional University of Michigan permission and the [CC BY-NC 4.0 public license](https://creativecommons.org/licenses/by-nc/4.0/). [Textures, lighting and fonts](textures/SOURCES.md) retain their own terms.
