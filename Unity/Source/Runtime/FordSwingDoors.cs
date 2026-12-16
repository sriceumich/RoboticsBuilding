using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace FordRobotics
{
    // Each pivot in the imported prefab is at the hinge. The original open
    // poses stay available in the editor. Unoccupied pairs close on Play.
    [DefaultExecutionOrder(-110)]
    public sealed class FordSwingDoors : MonoBehaviour
    {
        [Serializable]
        public sealed class Leaf
        {
            public Transform hinge;
            public float closedYaw;
            public Quaternion OpenRotation { get; private set; }
            public Quaternion ClosedRotation => Quaternion.AngleAxis(closedYaw, Vector3.up);

            Bounds shape;
            float reach;

            internal void Initialize()
            {
                OpenRotation = hinge.localRotation;
                if (hinge.TryGetComponent<MeshCollider>(out var mesh)) shape = mesh.sharedMesh.bounds;
                else
                {
                    var box = hinge.GetComponent<BoxCollider>();
                    shape = new Bounds(box.center, box.size);
                }
                reach = new Vector2(Mathf.Abs(shape.center.x) + shape.extents.x,
                    Mathf.Abs(shape.center.z) + shape.extents.z).magnitude;
            }

            internal bool Blocked(FordSwingDoors owner, float t)
            {
                // A box at the midpoint, expanded by the maximum chord from
                // that pose, covers the entire arc even on a long frame.
                var goal = Quaternion.Slerp(ClosedRotation, OpenRotation, t);
                float halfAngle = Quaternion.Angle(hinge.localRotation,goal) * Mathf.Deg2Rad * .5f;
                float margin = 2 * reach * Mathf.Sin(halfAngle * .5f);
                var rotation = hinge.parent.rotation * Quaternion.Slerp(hinge.localRotation,goal,.5f);
                return owner.Occupied(hinge.position + rotation * shape.center,
                    shape.extents + new Vector3(margin,0,margin), rotation);
            }
        }

        [Serializable]
        public sealed class Pair
        {
            public string label;
            public Vector3 center;
            public float width;
            public Leaf[] leaves;
            [Tooltip("Keep this pair open even without an approaching body.")]
            public bool holdOpen;
            public float Opening { get; private set; }
            public bool Blocked { get; private set; }
            public bool IsOpen => Opening == 1;
            public bool IsClosed => Opening == 0;
            public Vector3 Center => owner.transform.TransformPoint(center);
            public Vector3 Normal => Vector3.Cross(
                leaves[1].hinge.position - leaves[0].hinge.position, Vector3.up).normalized;

            FordSwingDoors owner;
            float remain;

            internal void Initialize(FordSwingDoors source)
            {
                owner = source;
                foreach (var leaf in leaves) leaf.Initialize();
                Opening = 1;
                remain = source.holdSeconds;
            }

            internal bool Step(float seconds)
            {
                float radius = IsClosed ? owner.openRadius : owner.holdRadius;
                if (holdOpen || owner.Occupied(Center + Vector3.up * 1.05f,
                    new Vector3(radius, 1.04f, radius), Quaternion.identity, radius))
                    remain = owner.holdSeconds;
                else remain = Mathf.Max(0, remain - seconds);
                float target = remain > 0 ? 1 : 0;
                Blocked = false;
                if (Opening == target || seconds <= 0) return false;
                float next = Mathf.MoveTowards(Opening, target, seconds / owner.travelSeconds);
                float t = Mathf.SmoothStep(0, 1, next);
                foreach (var leaf in leaves)
                    if (leaf.Blocked(owner,t))
                    {
                        Blocked = true;
                        return false;
                    }
                Opening = next;
                foreach (var leaf in leaves)
                    leaf.hinge.localRotation = Quaternion.Slerp(leaf.ClosedRotation, leaf.OpenRotation, t);
                return true;
            }
        }

        public Pair[] pairs;
        public float openRadius, holdRadius, travelSeconds, holdSeconds;
        FordLiftSystem lifts;
        readonly HashSet<Transform> hinges = new();
        Collider[] hits = new Collider[32];

        void Awake()
        {
            lifts = GetComponent<FordLiftSystem>();
            foreach (var pair in pairs)
            {
                foreach (var leaf in pair.leaves) hinges.Add(leaf.hinge);
                pair.Initialize(this);
            }
            Physics.SyncTransforms();
        }

        bool Occupied(Vector3 center, Vector3 halfSize, Quaternion rotation, float radius = 0)
        {
            int count;
            while (true)
            {
                count = Physics.OverlapBoxNonAlloc(center, halfSize, hits, rotation,
                    ~0, QueryTriggerInteraction.Ignore);
                if (count < hits.Length) break;
                Array.Resize(ref hits, hits.Length * 2);
            }
            for (int i = 0; i < count; ++i)
            {
                var hit = hits[i];
                var body = hit.attachedRigidbody;
                if (hit is not CharacterController && (!body || hinges.Contains(body.transform))) continue;
                // Detect a body in the floor plane, independently of its height.
                var offset = hit.bounds.center - center;
                if (radius <= 0 || offset.x*offset.x + offset.z*offset.z <= radius*radius) return true;
            }
            return false;
        }

        void Update()
        {
            bool moved = false, refresh = false;
            foreach (var pair in pairs)
            {
                bool wasOpen = pair.IsOpen;
                if (!pair.Step(Time.deltaTime)) continue;
                moved = true;
                refresh |= wasOpen || pair.IsOpen || pair.IsClosed;
            }
            if (!moved) return;
            Physics.SyncTransforms();
            if (refresh && lifts) lifts.RefreshNavigation();
        }

        // While moving, keep the whole threshold off the navigation surface.
        // The physical leaf colliders rotate continuously.
        internal void BlockThresholds(List<NavMeshBuildSource> sources)
        {
            foreach (var pair in pairs)
                if (!pair.IsOpen)
                    sources.Add(new NavMeshBuildSource {
                        shape = NavMeshBuildSourceShape.ModifierBox, area = 1,
                        transform = Matrix4x4.TRS(pair.Center, Quaternion.LookRotation(pair.Normal), Vector3.one),
                        size = new Vector3(pair.width, 1, .28f)
                    });
        }
    }
}
