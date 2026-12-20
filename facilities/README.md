# Labs and building services

The 2021 U-M drawings AC-01 through AC-04 set the room boundaries. The [building overview](https://robotics.umich.edu/about/facilities/ford-robotics-building/), [tour map](https://audio.robotics.umich.edu/tourmap/) and a private copy of the Robotics Building Wiki helped identify the equipment. Only physical features informed this update. The private document and its operational details stay out of the kit.

| Room | What to look for |
|---|---|
| [Fly Lab 1010](https://audio.robotics.umich.edu/110-fly-lab.html) | A removable 4.8 × 2.8 m road course uses the small [Quanser studio](https://www.quanser.com/products/self-driving-car-lab/) format. The lane design is original. The markings share the floor collider so wheels roll smoothly across the paint. The second- and third-floor gallery doors stay closed. |
| [McNeil Walk Lab 1020](https://audio.robotics.umich.edu/120-walk-lab.html) | Four sliding glass panels separate the two labs. The modeled opening spans 5.6 m. A 10 m gantry with two carriages runs above the treadmill, with a motion capture grid overhead. The adjoining workshop in 1100 has two soldering stations with extraction arms. |
| [Electronics and fabrication](https://teamprojects.engin.umich.edu/makerspace-facilities/) | In 1141 a pick-and-place machine and reflow oven share a workbench. Look for the paired laser cutters in 1180 and the lathe in 1180A. These stations stay in place as carts and tables move. |
| [MARSH tank](https://robotics.umich.edu/news/2025/new-robotics-research-water-tank/) · Bay 1, 1230 | The open tank holds a modeled water volume 10 ft wide, 17 ft long and 6.5 ft deep. A side platform and mounting frame surround the tank. Eight cameras sit underwater and four above. The three viewing panes follow the proposal drawing. |
| High bay and support rooms | Two wall chargers sit in 1250. The receiving rack in 1220 has a blue lost-and-found bin. The mail rooms in 2120 and 3120 each have a copier. |

The equipment is static scenery. Machine dimensions, finishes, exact positions and the partition opening are visual estimates. The kit models selected equipment and does not simulate machine operation, tracking data or water dynamics.

## Classroom layouts

All three [layouts](../rooms/README.md) in each classroom retain their existing seats and furniture. Room 1050 has 70 seats, 1060 has 128, and 2010 and 2020 have 32 each. These counts describe the model. The room guide lists the public sources and explains how to switch layouts.

## Reading the plans against the equipment list

- **Flight volume.** The three stories described by U-M fit the section through AC-01 to AC-04. The modeled underside of Office 4020 is 13.78 m above the floor. The [18.20 m alternative](../variants/roof_height.json) extends through the office floor. Both preserve Control Room 1002. The standard galleries have four closed access leaves in total. The taller variant adds two more on the fourth floor. The sill and glazed guard remain continuous.
- **Shared wall.** The [four panels](../doors/partition.json) move between 1010 and 1020, separate from the hinged doors to the atrium and storage. Move within 3 m of the center and press **F** in Unity or Unreal. Press **L** to switch the room furniture. The mat stays in place when the cart moves. In the static kit, remove just the [course mesh](../pieces/fly_driving_course.glb) for a plain floor.
- **Workshop.** AC-01 labels 1100 as storage. The reconstruction keeps the storage racks and adds a soldering area there. The shop floor shows a representative mix of fabrication equipment. Individual saws, the router, drill press, welding station and waterjet are outside this model’s inventory.
- **Biomechanics.** The [1140 setup](../rooms/README.md) already has the split-belt treadmill, force plates, six-axis platform, motion capture and prosthesis fitting equipment. These stay separate from the large treadmill in 1020.
- **Bay 1.** The reference describes a viewing window. The model divides the viewing area into three panes as shown in the proposal. The frame, rail profiles and camera mounts are approximations.
- **Outside.** The Robot Garden and Mars Yard retain their existing terrain. The references place bicycle lockers near the yard without a measured location. The model omits them. The separate outdoor flight facility lies beyond the building site.

## Verification

Run `python3 -B check_facilities.py` alongside the [room and doorway checks](../doors/README.md#repeating-the-checks). The [recorded results](../checks/facilities.json) cover the course footprint, equipment counts, panel travel and classroom baseline. The minimum distances measure from the mat to the bench, cart or demonstrator in each preset. They are model measurements.
