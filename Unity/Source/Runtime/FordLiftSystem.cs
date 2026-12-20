using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace FordRobotics
{
    // Runs before the walking controller so a passenger starts each frame on the moving floor.
    [DefaultExecutionOrder(-100)]
    public sealed class FordLiftSystem : MonoBehaviour
    {
        public enum Phase { Open, Closing, Moving, Opening }

        [Serializable]
        public sealed class Bank
        {
            public string label;
            public Transform car, cabLeft, cabRight;
            public Transform[] landings, left, right;
            public int initialFloor;
            public float depth;

            public int Floor { get; private set; }
            public int Destination { get; private set; }
            public Phase State { get; private set; }
            public bool Ready => State == Phase.Open;
            public float Opening { get; private set; }
            public float Progress { get; private set; }
            readonly Collider[] nearby = new Collider[24];
            const float Stroke = .62f;
            const float DoorSeconds = .92f;

            public Vector3 Lobby(int floor) => landings[floor-1].TransformPoint(0, .035f, 1.52f);

            public bool Inside(Vector3 feet)
            {
                var local = car.InverseTransformPoint(feet);
                return Mathf.Abs(local.x) <= .9f && Mathf.Abs(local.y) < .35f
                    && local.z < -.16f && local.z > -depth;
            }

            public int AtLanding(Vector3 feet)
            {
                for (int i = 0; i < landings.Length; ++i)
                {
                    var p = landings[i].InverseTransformPoint(feet);
                    if (Mathf.Abs(p.x) < 1.65f && Mathf.Abs(p.y) < .46f && p.z >= -.16f && p.z < 2.75f)
                        return i + 1;
                }
                return 0;
            }

            internal void Initialize()
            {
                Floor = Destination = initialFloor;
                State = Phase.Open;
                Opening = 1;
            }

            // External controllers can call either bank with a one-based floor number.
            public bool Request(int floor)
            {
                if (floor < 1 || floor > landings.Length || !Ready) return false;
                if (floor == Floor) return true;
                Destination = floor;
                State = Phase.Closing;
                return true;
            }

            int Occupants(float centerZ, float halfDepth)
            {
                return Physics.OverlapBoxNonAlloc(car.TransformPoint(0, 1.05f, centerZ),
                    new Vector3(.95f, .91f, halfDepth), nearby, car.rotation, ~0, QueryTriggerInteraction.Ignore);
            }

            bool Obstructed()
            {
                int n = Occupants(-.08f, .17f);
                for (int i = 0; i < n; ++i)
                    if (nearby[i] is CharacterController ||
                        (nearby[i].attachedRigidbody && !nearby[i].attachedRigidbody.isKinematic)) return true;
                return false;
            }

            static void Slide(Transform anchor, Transform a, Transform b, float open)
            {
                var offset = anchor.right * (Stroke * Mathf.SmoothStep(0, 1, open));
                // glTF X is reversed on import. Each leaf's local mesh already includes its closed offset.
                a.position = anchor.position + offset;
                b.position = anchor.position - offset;
            }

            void SetDoors(float value)
            {
                Opening = value;
                int i = Floor - 1;
                Slide(landings[i], left[i], right[i], value);
                Slide(car, cabLeft, cabRight, value);
            }

            void MoveCar(Vector3 target)
            {
                Vector3 delta = target - car.position;
                int n = Occupants(-depth * .5f, depth * .5f);
                for (int i = 0; i < n; ++i)
                {
                    if (nearby[i] is CharacterController rider && Inside(rider.bounds.center - Vector3.up * rider.bounds.extents.y))
                        rider.transform.position += delta;
                }
                car.position = target;
                Slide(car, cabLeft, cabRight, 0);
            }

            internal void Tick(float dt)
            {
                switch (State)
                {
                    case Phase.Closing:
                        if (Obstructed())
                        {
                            Destination = Floor;
                            State = Phase.Opening;
                            break;
                        }
                        SetDoors(Mathf.MoveTowards(Opening, 0, dt / DoorSeconds));
                        if (Opening == 0)
                        {
                            State = Phase.Moving;
                            Progress = 0;
                        }
                        break;
                    case Phase.Moving:
                        var from = landings[Floor-1].position;
                        var to = landings[Destination-1].position;
                        float duration = 1.5f + Vector3.Distance(from, to) / 2.65f;
                        Progress = Mathf.MoveTowards(Progress, 1, dt / duration);
                        MoveCar(Vector3.Lerp(from, to, Mathf.SmoothStep(0, 1, Progress)));
                        if (Progress == 1)
                        {
                            Floor = Destination;
                            State = Phase.Opening;
                        }
                        break;
                    case Phase.Opening:
                        SetDoors(Mathf.MoveTowards(Opening, 1, dt / DoorSeconds));
                        if (Opening == 1) State = Phase.Open;
                        break;
                }
            }
        }

        public Bank[] banks;
        [Tooltip("Generate walking surfaces on Play. Disable if your project manages its own NavMesh.")]
        public bool buildNavigation = true;
        NavMeshData navigation;
        NavMeshDataInstance instance;
        readonly List<NavMeshBuildSource> sources = new();
        readonly List<NavMeshBuildMarkup> markup = new();
        Bounds bounds;
        int navigationState = -1;

        void Awake()
        {
            foreach (var bank in banks) bank.Initialize();
        }

        void Start()
        {
            if (!buildNavigation) return;
            bounds = new Bounds(transform.position, Vector3.zero);
            foreach (var collider in GetComponentsInChildren<MeshCollider>()) bounds.Encapsulate(collider.bounds);
            bounds.Expand(new Vector3(8, 4, 8));
            UpdateNavigation();
        }

        void Update()
        {
            bool moved = false;
            foreach (var bank in banks)
            {
                if (bank.Ready) continue;
                bank.Tick(Time.deltaTime);
                moved = true;
            }
            if (moved)
            {
                Physics.SyncTransforms();
                if (buildNavigation) UpdateNavigation();
            }
        }

        internal void RefreshNavigation()
        {
            if (!buildNavigation || !navigation) return;
            navigationState = -1;
            UpdateNavigation();
        }

        void UpdateNavigation()
        {
            int state = 0;
            foreach (var bank in banks) state = state * 5 + (bank.Ready ? bank.Floor : 0);
            if (navigationState == state) return;
            navigationState = state;

            // The car floor only enters the walking mesh while docked with doors fully open.
            // Do not bake a walkable platform suspended between storeys.
            markup.Clear();
            foreach (var bank in banks)
                if (!bank.Ready)
                    markup.Add(new NavMeshBuildMarkup { root = bank.car, overrideIgnore = true, ignoreFromBuild = true });
            NavMeshBuilder.CollectSources(transform, ~0, NavMeshCollectGeometry.PhysicsColliders, 0, markup, sources);
            if (TryGetComponent<FordSwingDoors>(out var doors)) doors.BlockThresholds(sources);
            if (TryGetComponent<FordSlidingPartition>(out var partition)) partition.BlockThreshold(sources);
            // The ground slab continues across each pit. Block that slab and the other
            // shaft openings until the corresponding doors are completely open.
            foreach (var bank in banks)
                for (int i = 0; i < bank.landings.Length; ++i)
                {
                    if (bank.Ready && bank.Floor == i + 1) continue;
                    var floor = bank.landings[i];
                    sources.Add(new NavMeshBuildSource {
                        shape = NavMeshBuildSourceShape.ModifierBox, area = 1,
                        transform = Matrix4x4.TRS(floor.TransformPoint(0, 0, -bank.depth / 2), floor.rotation, Vector3.one),
                        size = new Vector3(2.15f, 1, bank.depth)
                    });
                }
            var settings = NavMesh.GetSettingsByID(0);
            settings.agentRadius = .25f;
            settings.agentHeight = 1.7f;
            settings.agentClimb = .35f;
            settings.agentSlope = 45;
            settings.minRegionArea = .5f;
            settings.overrideVoxelSize = true;
            settings.voxelSize = .06f;
            if (!navigation) navigation = new NavMeshData(settings.agentTypeID);
            NavMeshBuilder.UpdateNavMeshData(navigation, settings, sources, bounds);
            if (!instance.valid) instance = NavMesh.AddNavMeshData(navigation);
        }

        void OnDestroy()
        {
            if (instance.valid) instance.Remove();
            if (navigation) Destroy(navigation);
        }
    }
}
