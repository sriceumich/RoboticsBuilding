// Editor-only integration check. Run from a clean import without -quit. No test code ships in the package.
using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.AI;
using FordRobotics;
using Bank = FordRobotics.FordLiftSystem.Bank;
using Phase = FordRobotics.FordLiftSystem.Phase;

public static class RideFord
{
    const string Key = "FordRobotics.TestRide";
    static readonly string[] Scenes = { "Showcase", "RoofHeight" };
    static int SceneIndex => SessionState.GetInt(Key, -1);
    static IEnumerator<int> steps;
    static int tick;
    static FordWalk player;
    [Serializable] class Report
    {
        public string scene;
        public int partitionChecks, partitionCrossings, partitionReversals, partitionPauses;
        public int doorPairs, walkThroughs, thresholdChecks, doorReversals, blockedSwings;
        public int roomsChecked, layoutChanges, relocations;
        public List<string> arrangements = new();
        public int occupiedTrips, emptyCalls, reopened, walkingExits, openPaths, closedChecks, movingSamples;
        public float maxHeightError;
        public bool passed;
    }
    static Report report;

    [InitializeOnLoadMethod]
    static void Initialize() => EditorApplication.playModeStateChanged += Changed;

    static void Check(bool valid, string detail)
    {
        if (!valid) throw new InvalidDataException(detail);
    }

    static void Capture(string name, bool faceDoors = false)
    {
        var eye = Camera.main;
        var before = eye.transform.localRotation;
        if (faceDoors) eye.transform.localRotation = Quaternion.Euler(7, 162, 0);
        try { CheckFord.Render(eye,Path.Combine(Environment.GetEnvironmentVariable("FORD_STAGE"), name + ".png")); }
        finally { eye.transform.localRotation = before; }
    }

    public static void Run() => EditorApplication.delayCall += () => Begin(0);

    static void Begin(int index)
    {
        SessionState.SetInt(Key, index);
        EditorSceneManager.OpenScene("Assets/FordRobotics/" + Scenes[index] + ".unity");
        EditorApplication.EnterPlaymode();
    }

    static void Changed(PlayModeStateChange change)
    {
        int index = SceneIndex;
        if (index < 0) return;
        if (change == PlayModeStateChange.EnteredPlayMode)
        {
            Debug.Log("FRB playing " + Scenes[index]);
            Time.captureDeltaTime = .15f;
            tick = -1;
            steps = Exercise().GetEnumerator();
            EditorApplication.update += Step;
        }
        if (change == PlayModeStateChange.EnteredEditMode)
        {
            if (index == 0) EditorApplication.delayCall += () => Begin(1);
            else
            {
                SessionState.EraseInt(Key);
                Debug.Log("FRB rides passed");
                EditorApplication.Exit(0);
            }
        }
    }

    static void Step()
    {
        if (tick == Time.frameCount) return;
        tick = Time.frameCount;
        try
        {
            if (steps.MoveNext()) return;
            EditorApplication.update -= Step;
            Time.captureDeltaTime = 0;
            EditorApplication.ExitPlaymode();
        }
        catch (Exception e)
        {
            Debug.LogException(e);
            SessionState.EraseInt(Key);
            EditorApplication.update -= Step;
            EditorApplication.Exit(1);
        }
    }

    static void CheckLanding(Bank bank, int floor, bool open)
    {
        var t = bank.landings[floor-1];
        float distance = open ? .62f : 0;
        Check(Mathf.Abs(t.InverseTransformPoint(bank.left[floor-1].position).x - distance) < .001f
            && Mathf.Abs(t.InverseTransformPoint(bank.right[floor-1].position).x + distance) < .001f,
            bank.label + " landing leaves misaligned on " + floor);
        // Cast off the centre seam in both directions across the door pair.
        foreach (int side in new[]{-1, 1})
        {
            bool blocked = Physics.Raycast(t.TransformPoint(side*.32f,1.2f,.52f), -t.forward, out var hit, .85f);
            Check(blocked != open, bank.label + " landing collision on " + floor + " hit " + hit.transform);
        }
        bool reachable = NavMesh.SamplePosition(t.TransformPoint(0,0,-1.2f),out var end,.25f, NavMesh.AllAreas);
        Check(open == reachable, bank.label + " car walking surface disagrees on " + floor + " expected " + open);
        if (open)
        {
            Check(NavMesh.SamplePosition(bank.Lobby(floor),out var start,.36f,NavMesh.AllAreas),"No landing navmesh");
            var route = new NavMeshPath();
            Check(NavMesh.CalculatePath(start.position,end.position,NavMesh.AllAreas,route) &&
                route.status == NavMeshPathStatus.PathComplete, bank.label + " cannot navigate into cabin on " + floor);
            ++report.openPaths;
        }
        else ++report.closedChecks;
    }

    static IEnumerable<int> Trip(Bank bank, int floor, bool aboard)
    {
        Check(player.Operate(aboard ? floor : 0), "Rejected request " + bank.label + " to " + floor);
        int frames = 0;
        bool moving = false;
        while (!bank.Ready)
        {
            Check(++frames < 250, "Car failed to arrive");
            yield return 0;
            if (bank.State == Phase.Moving)
            {
                if (!moving)
                {
                    for (int i=1;i<=4;++i) CheckLanding(bank,i,false);
                    if (SceneIndex == 0 && aboard && report.occupiedTrips == 0) Capture("elevator_ride",true);
                    moving = true;
                }
                foreach (int side in new[]{-1, 1})
                    Check(Physics.Raycast(bank.car.TransformPoint(side*.32f,1.2f,-.65f),bank.car.forward,
                        out var hit,.55f) && hit.transform == (side < 0 ? bank.cabRight : bank.cabLeft),
                        bank.label + " car door collider absent");
                if (aboard)
                {
                    float error = Mathf.Abs(player.transform.position.y - bank.car.position.y);
                    report.maxHeightError = Mathf.Max(report.maxHeightError, error);
                    Check(error < .055f, "Lost rider in " + bank.label + " by " + error + " metres");
                    ++report.movingSamples;
                }
            }
        }
        Check(moving && bank.Floor == floor, "Unexpected stop " + bank.label);
        CheckLanding(bank,floor,true);
        if (aboard) ++report.occupiedTrips;
        else ++report.emptyCalls;
        Debug.Log("FRB landed " + bank.label + " " + floor + " rider " + aboard);
    }

    static void Stand(Vector3 position)
    {
        player.Body.enabled = false;
        player.transform.position = position;
        player.Body.enabled = true;
        Physics.SyncTransforms();
    }

    // Find an initially clear place that will be occupied by moved furniture.
    // This tests actual collider changes, including the player recovery path.
    static bool TryBlock(FordRoomLayouts.Room room, int next, out Vector3 point)
    {
        var building = player.layouts.transform;
        var poses = room.layouts[next].poses;
        for (int i = 0; i < room.pieces.Length; ++i)
        {
            if (!room.pieces[i].TryGetComponent<MeshCollider>(out var collider)) continue;
            var pose = poses[i];
            var rotation = Quaternion.AngleAxis(pose.w, Vector3.up);
            foreach (var vertex in collider.sharedMesh.vertices)
            {
                if (vertex.y < .3f || vertex.y > 1.45f) continue;
                var candidate = (Vector3)pose + rotation * vertex;
                candidate.y = room.safe.y + .035f;
                if (!room.Contains(candidate)) continue;
                var p = building.TransformPoint(candidate);
                if (Physics.CheckCapsule(p + Vector3.up*.31f, p + Vector3.up*1.48f, .27f)) continue;
                if (!NavMesh.SamplePosition(p, out _, .12f, NavMesh.AllAreas)) continue;
                point = p;
                return true;
            }
        }
        point = default;
        return false;
    }

    static IEnumerable<int> CheckRooms()
    {
        var controller = player.layouts;
        Check(controller && controller.rooms.Length > 0, "Missing room controls");
        var pieces = controller.GetComponentsInChildren<LODGroup>();
        var initial = new Dictionary<Transform, Matrix4x4>();
        foreach (var piece in pieces) initial.Add(piece.transform, piece.transform.localToWorldMatrix);
        Check(!player.NextLayout(), "Room controls active outside a room");
        foreach (var room in controller.rooms)
        {
            var members = new HashSet<Transform>(room.pieces);
            var safe = controller.transform.TransformPoint(room.safe) + Vector3.up*.035f;
            Stand(safe);
            yield return 0;
            Check(controller.At(player.transform.position) == room, "Room not detected " + room.number);
            for (int j = 1; j <= room.layouts.Length; ++j)
            {
                int next = j % room.layouts.Length;
                var target = room.layouts[next];
                Vector3 blocked = default;
                bool testRecovery = report.relocations == 0 && TryBlock(room, next, out blocked);
                if (testRecovery) Stand(blocked);
                Check(player.NextLayout() && room.selected == next,
                    "Cannot change " + room.number + " to " + target.name);
                if (testRecovery)
                {
                    Check(Vector3.Distance(player.transform.position,safe) < .08f,
                          "Furniture moved into player in " + room.number);
                    ++report.relocations;
                }
                for (int i = 0; i < room.pieces.Length; ++i)
                {
                    var t = room.pieces[i];
                    var pose = target.poses[i];
                    Check(Vector3.Distance(controller.transform.InverseTransformPoint(t.position),(Vector3)pose) < .001f
                        && Mathf.Abs(Quaternion.Dot(t.rotation,controller.transform.rotation *
                            Quaternion.AngleAxis(pose.w, Vector3.up))) > .99999f, "Incorrect room pose " + t.name);
                }
                foreach (var entry in initial)
                    if (!members.Contains(entry.Key))
                        Check(entry.Key.localToWorldMatrix == entry.Value, "Unrelated piece moved " + entry.Key.name);
                Check(NavMesh.SamplePosition(safe, out _, .25f, NavMesh.AllAreas), "No safe route in " + room.number);
                yield return 0;
                Check(controller.At(player.transform.position) == room && player.Body.enabled,
                      "Lost occupant in " + room.number);
                report.arrangements.Add(room.number + " / " + target.name);
                if (SceneIndex == 0 && room.number == "1060")
                {
                    string file = "room_1060_" + (next+1) + ".png";
                    var camera = GameObject.Find("Room 1060").GetComponent<Camera>();
                    CheckFord.Render(camera,Path.Combine(Environment.GetEnvironmentVariable("FORD_STAGE"), file));
                }
                ++report.layoutChanges;
            }
            ++report.roomsChecked;
        }
        Check(report.relocations > 0, "No occupied furniture position checked");
        player.GoToLobby(0, 1);
        yield return 0;
    }

    static void CheckThreshold(FordSwingDoors.Pair pair, bool open)
    {
        var across = pair.Normal;
        var span = Vector3.Cross(Vector3.up,across);
        for (int i = 0; i < 2; ++i)
        {
            var leaf = pair.leaves[i];
            var pose = open ? leaf.OpenRotation : leaf.ClosedRotation;
            Check(Quaternion.Angle(leaf.hinge.localRotation,pose) < .1f, "Wrong angle " + pair.label);
            var test = pair.Center + span * (i == 0 ? -.32f : .32f) + Vector3.up * 1.1f;
            foreach (int sign in new[] {-1,1})
            {
                bool hitDoor = Physics.Raycast(test + sign * across * .35f, -sign * across, out var hit, .70f);
                Check(open ? !hitDoor : hitDoor && hit.transform == leaf.hinge,
                    "Wrong physical clearance " + pair.label + " open=" + open + " hit=" + hit.transform);
            }
        }
        Check(NavMesh.SamplePosition(pair.Center + across * .65f,out var a,.28f,NavMesh.AllAreas),
            "Missing first walking surface " + pair.label);
        Check(NavMesh.SamplePosition(pair.Center - across * .65f,out var b,.28f,NavMesh.AllAreas),
            "Missing second walking surface " + pair.label);
        Check(NavMesh.Raycast(a.position,b.position,out _,NavMesh.AllAreas) != open,
            "Incorrect navigation opening " + pair.label + " open=" + open);
        ++report.thresholdChecks;
    }

    static IEnumerable<int> ExerciseDoors(FordSwingDoors doors)
    {
        var pairs = doors.pairs;
        Check(pairs.Length > 0, "Missing door pairs");
        foreach (var pair in pairs)
        {
            for (int i = 0; !pair.IsClosed && i < 25; ++i) yield return 0;
            Check(pair.IsClosed, "Door failed to close when unoccupied " + pair.label);
            CheckThreshold(pair,false);
            var camera = GameObject.Find("Walk Entry").GetComponent<Camera>();
            bool photograph = pair.label == "walk_atrium" && SceneIndex == 0;
            var stage = Environment.GetEnvironmentVariable("FORD_STAGE");
            if (photograph) CheckFord.Render(camera,Path.Combine(stage,"walk_entry_closed.png"));
            foreach (int sign in new[] {1,-1})
            {
                var direction = -sign * pair.Normal;
                var center = pair.Center + Vector3.up * .035f;
                bool fullSpeed = pair.label == "walk_atrium";
                var start = center - direction * (fullSpeed ? doors.openRadius + .05f : .8f);
                player.transform.rotation = Quaternion.LookRotation(direction);
                Time.captureDeltaTime = .04f;
                Stand(start);
                yield return 0;
                int frames = 0;
                while (!pair.IsOpen)
                {
                    Check(++frames <= 40, "Door failed to open " + pair.label);
                    if (fullSpeed) player.Walk(Vector2.up,.04f);
                    yield return 0;
                }
                CheckThreshold(pair,true);
                if (photograph && sign == 1) CheckFord.Render(camera,Path.Combine(stage,"walk_entry_open.png"));
                for (int i = 0; i < 20 && Vector3.Dot(player.transform.position-center,direction) < .65f; ++i)
                {
                    player.Walk(Vector2.up,.04f);
                    yield return 0;
                }
                Check(Vector3.Dot(player.transform.position-center,direction) >= .64f,
                    "Blocked passage " + pair.label + " side " + sign + " at " + player.transform.position);
                ++report.walkThroughs;
                Time.captureDeltaTime = .15f;
                for (int i = 0; i < 12; ++i) yield return 0;
                Check(pair.IsOpen, "Door moved with a person near the threshold " + pair.label);

                player.GoToLobby(0,1);
                for (int i = 0; pair.IsOpen && i < 25; ++i) yield return 0;
                Check(!pair.IsOpen && !pair.IsClosed, "Door failed to begin closing " + pair.label);
                Stand(center - direction * .65f);
                for (int i = 0; !pair.IsOpen && i < 10; ++i) yield return 0;
                Check(pair.IsOpen, "Door failed to reverse " + pair.label);
                ++report.doorReversals;
                player.GoToLobby(0,1);
                for (int i = 0; !pair.IsClosed && i < 25; ++i) yield return 0;
                Check(pair.IsClosed, "Door failed to reclose " + pair.label);
                CheckThreshold(pair,false);
            }
            // Stand in one leaf's sweep. The linked pair must wait, then resume together.
            var first = pair.leaves[0];
            float angle = Mathf.DeltaAngle(first.closedYaw,first.OpenRotation.eulerAngles.y);
            var offset = Quaternion.AngleAxis(angle * .5f,Vector3.up) * (pair.Center-first.hinge.position).normalized;
            Stand(first.hinge.position + offset * .68f + Vector3.up * .035f);
            for (int i = 0; !pair.Blocked && i < 10; ++i) yield return 0;
            Check(pair.Blocked && !pair.IsOpen, "Missed occupied swing " + pair.label);
            var paused = pair.Opening;
            yield return 0;
            Check(pair.Opening == paused, "Blocked leaf kept moving " + pair.label);
            player.GoToLobby(0,1);
            for (int i = 0; !pair.IsOpen && i < 10; ++i) yield return 0;
            Check(pair.IsOpen, "Blocked swing failed to resume " + pair.label);
            ++report.blockedSwings;
            Debug.Log("FRB traversed " + pair.label + " both directions");
            ++report.doorPairs;
        }
    }

    static void CheckPartition(FordSlidingPartition wall, bool open)
    {
        Check(open ? wall.IsOpen : wall.IsClosed, "Wrong glass wall state");
        var n = wall.Normal;
        foreach (var panel in wall.panels)
        {
            var at = wall.transform.TransformPoint(open ? panel.open : panel.closed);
            Check(Vector3.Distance(at,panel.pivot.position) < .001f, "Panel missed its stop");
            var collider = panel.pivot.GetComponent<MeshCollider>();
            var sample = wall.transform.TransformPoint(panel.closed) + Vector3.up;
            foreach (int sign in new[] {-1,1})
            {
                var ray = new Ray(at + Vector3.up + n * (.4f * sign),-sign * n);
                Check(collider.Raycast(ray,out _,.8f), "Collision did not follow sliding panel");
                if (open) Check(!Physics.Raycast(sample + n*(.4f*sign),-sign*n,.8f), "Wall gap blocked");
            }
        }
        Check(NavMesh.SamplePosition(wall.Center+n*.65f,out var a,.28f,NavMesh.AllAreas), "Missing Fly Lab floor");
        Check(NavMesh.SamplePosition(wall.Center-n*.65f,out var b,.28f,NavMesh.AllAreas), "Missing Walk Lab floor");
        Check(NavMesh.Raycast(a.position,b.position,out _,NavMesh.AllAreas) != open, "Partition route state");
        ++report.partitionChecks;
    }

    static IEnumerable<int> ExercisePartition()
    {
        var wall = player.partition;
        Check(wall && !player.TogglePartition(), "Partition operates from elevator lobby");
        var c = wall.Center + Vector3.up * .035f;
        var n = wall.Normal;
        var end = c + wall.Axis * (wall.width * .5f);
        Check(wall.InRange(end + n*(wall.radius-.01f)) && !wall.InRange(end+n*(wall.radius+.01f)) &&
              !wall.InRange(c+Vector3.up), "Wrong partition control range");
        CheckPartition(wall,false);
        var camera = GameObject.Find("Glass Partition").GetComponent<Camera>();
        var stage = Environment.GetEnvironmentVariable("FORD_STAGE");
        if (SceneIndex == 0) CheckFord.Render(camera, Path.Combine(stage,"partition_closed.png"));

        // Put a small movable body at one pocket. An opening request waits for it.
        Stand(c-n*.95f);
        var obstruction = new GameObject("Test cart");
        obstruction.transform.position = wall.transform.TransformPoint(wall.panels[0].open)+Vector3.up;
        obstruction.AddComponent<SphereCollider>().radius = .10f;
        obstruction.AddComponent<Rigidbody>().isKinematic = true;
        Physics.SyncTransforms();
        Check(player.TogglePartition(), "Wall ignored F on Walk Lab side");
        yield return 0;
        yield return 0;
        Check(wall.IsClosed && wall.Blocked, "Panel entered occupied pocket");
        obstruction.SetActive(false);
        UnityEngine.Object.Destroy(obstruction);
        ++report.partitionPauses;
        for (int i=0; !wall.IsOpen && i<60; ++i) yield return 0;
        CheckPartition(wall,true);
        if (SceneIndex == 0) CheckFord.Render(camera, Path.Combine(stage,"partition_open.png"));

        foreach (int sign in new[] {1,-1})
        {
            var direction = n * sign;
            Stand(c - direction * .95f);
            player.transform.rotation = Quaternion.LookRotation(direction);
            for (int i = 0; i < 19; ++i) player.Walk(Vector2.up,.04f);
            yield return 0;
            Check(Vector3.Dot(player.transform.position-c,direction) > .8f, "Cannot walk through partition");
            ++report.partitionCrossings;
            if (sign < 0) break;

            Check(player.TogglePartition(), "Wall ignored F on Fly Lab side");
            for (int i=0; i<20 && wall.Opening>.65f; ++i) yield return 0;
            Check(wall.Opening > .3f && wall.Opening <= .65f, "Glass panels failed to slide");
            Stand(c);
            for (int i=0; i<30 && !wall.IsOpen; ++i) yield return 0;
            CheckPartition(wall,true);
            ++report.partitionReversals;
        }
        Check(player.TogglePartition(), "Glass wall cannot reclose");
        for (int i=0; !wall.IsClosed && i<60; ++i) yield return 0;
        CheckPartition(wall,false);
        player.GoToLobby(0,1);
        Debug.Log("FRB sliding partition passed both directions, obstruction and pocket checks");
    }

    static IEnumerable<int> Exercise()
    {
        yield return 0;
        yield return 0;
        player = UnityEngine.Object.FindAnyObjectByType<FordWalk>();
        Check(player && player.Body && Camera.main && Camera.main.transform.parent == player.transform,"No active walk camera");
        report = new Report { scene = Scenes[SceneIndex] };
        if (SceneIndex == 0) Capture("south_lobby");
        var doors = player.lifts.GetComponent<FordSwingDoors>();
        Check(doors, "Missing automatic doors");
        foreach (int step in ExercisePartition()) yield return step;
        foreach (int step in ExerciseDoors(doors)) yield return step;
        // Hold doors still while checking that room presets only move their own furniture.
        foreach (var pair in doors.pairs) pair.holdOpen = true;
        for (int i = 0; i < 10; ++i) yield return 0;
        foreach (var pair in doors.pairs) Check(pair.IsOpen, "Hold-open failed " + pair.label);
        foreach (int step in CheckRooms()) yield return step;
        foreach (var pair in doors.pairs) pair.holdOpen = false;
        foreach (var bank in player.lifts.banks)
        {
            if (bank != player.lifts.banks[0]) player.GoToLobby(1, 1);
            yield return 0;
            Check(bank.AtLanding(player.transform.position) == 1, "Spawn missed lobby");
            if (bank.Floor != 1)
            {
                CheckLanding(bank,1,false);
                foreach (int step in Trip(bank,1,false)) yield return step;
            }
            else CheckLanding(bank,1,true);
            // Stand across the sill while another floor calls. The leaves must re-open.
            for (int i=0;i<15;++i) player.Walk(Vector2.up,.04f);
            yield return 0;
            Check(Mathf.Abs(bank.car.InverseTransformPoint(player.transform.position).z) < .14f,
                  "Blocked approach " + bank.label + " at " + player.transform.position);
            Check(bank.Request(3), "Obstruction test request rejected");
            for (int i=0;i<6 && !bank.Ready;++i) yield return 0;
            Check(bank.Ready && bank.Floor == 1, "Door did not reopen");
            ++report.reopened;
            int[] stops = bank == player.lifts.banks[0] ? new[] {2,3,4,1} : new[] {4,3,2,1};
            foreach (int floor in stops)
            {
                for (int i=0; i<35 && bank.car.InverseTransformPoint(player.transform.position).z > -1.25f; ++i)
                    player.Walk(Vector2.up,.04f);
                yield return 0;
                Check(bank.Inside(player.transform.position), "Cannot board " + bank.label);
                foreach (int step in Trip(bank, floor, true)) yield return step;
                for (int i=0;i<27;++i) player.Walk(Vector2.down,.04f);
                yield return 0;
                Check(bank.AtLanding(player.transform.position)==floor && !bank.Inside(player.transform.position),
                      "Cannot walk out on " + bank.label + " " + floor + " " + player.transform.position);
                ++report.walkingExits;
            }
        }
        report.passed = true;
        File.WriteAllText(Path.Combine(Environment.GetEnvironmentVariable("FORD_STAGE"),report.scene+".rides.json"),
            JsonUtility.ToJson(report,true));
    }
}
