using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace FordRobotics
{
    // Four independently colliding panels slide on two tracks. Every panel
    // travels the same fraction of its own stroke, including after reversal.
    [DefaultExecutionOrder(-105)]
    public sealed class FordSlidingPartition : MonoBehaviour
    {
        [Serializable]
        public sealed class Panel
        {
            public Transform pivot;
            public Vector3 closed, open;
            internal float startX, endX, halfWidth;
        }

        public Panel[] panels;
        public Vector3 center;
        public float yaw, width, height, radius, travelSeconds;
        public Vector3 Center => transform.TransformPoint(center);
        Quaternion Frame => transform.rotation * Quaternion.AngleAxis(yaw, Vector3.up);
        public Vector3 Axis => Frame * Vector3.right;
        public Vector3 Normal => Frame * Vector3.forward;
        public bool TargetOpen { get; private set; }
        public float Opening { get; private set; }
        public bool IsOpen => Opening == 1;
        public bool IsClosed => Opening == 0;
        public bool Blocked { get; private set; }

        // Include both parallel tracks and clearance around the panel edges.
        float halfDepth;
        FordLiftSystem lifts;
        Collider[] hits = new Collider[16];
        readonly HashSet<Transform> leaves = new();

        void Awake()
        {
            lifts = GetComponent<FordLiftSystem>();
            foreach (var p in panels)
            {
                leaves.Add(p.pivot);
                p.startX = Vector3.Dot(transform.TransformPoint(p.closed) - Center, Axis);
                p.endX = Vector3.Dot(transform.TransformPoint(p.open) - Center, Axis);
                var hull = p.pivot.GetComponent<MeshCollider>().sharedMesh.bounds;
                p.halfWidth = hull.extents.x;
                float depth = Vector3.Dot(p.pivot.TransformPoint(hull.center) - Center, Normal);
                halfDepth = Mathf.Max(halfDepth, Mathf.Abs(depth) + hull.extents.z + .03f);
            }
        }

        public bool InRange(Vector3 feet)
        {
            var p = Quaternion.Inverse(Frame) * (feet - Center);
            float beyond = Mathf.Max(Mathf.Abs(p.x) - width * .5f, 0);
            return Mathf.Abs(p.y) <= .55f && beyond*beyond + p.z*p.z <= radius*radius;
        }

        public bool Toggle(Vector3 feet)
        {
            if (!InRange(feet)) return false;
            Request(!TargetOpen);
            return true;
        }

        public void Request(bool open) => TargetOpen = open;

        bool StackBlocked()
        {
            // Reserve each panel's remaining path out to its pocket. The
            // opening remains free for someone who triggered a reversal.
            foreach (var p in panels)
            {
                float x = Mathf.Lerp(p.startX,p.endX,Opening);
                if (Occupied((x + p.endX) * .5f,p.halfWidth + Mathf.Abs(p.endX - x) * .5f))
                    return true;
            }
            return false;
        }

        bool Occupied(float offset, float halfWidth)
        {
            int count;
            while (true)
            {
                count = Physics.OverlapBoxNonAlloc(Center + Axis * offset + Vector3.up * (height * .5f),
                    new Vector3(halfWidth,height * .5f,halfDepth),hits,Frame,~0,QueryTriggerInteraction.Ignore);
                if (count < hits.Length) break;
                Array.Resize(ref hits,hits.Length * 2);
            }
            for (int i = 0; i < count; ++i)
            {
                var hit = hits[i];
                if (hit is CharacterController) return true;
                if (hit.attachedRigidbody && !leaves.Contains(hit.attachedRigidbody.transform)) return true;
            }
            return false;
        }

        void Update()
        {
            if (TargetOpen ? IsOpen : IsClosed)
            {
                if (Blocked) Blocked = Occupied(0,width * .5f);
                return;
            }
            if (!TargetOpen && Occupied(0,width * .5f))
            {
                TargetOpen = true;
                Blocked = true;
                return;
            }
            Blocked = TargetOpen && StackBlocked();
            if (Blocked) return;
            bool wasOpen = IsOpen;
            Opening = Mathf.MoveTowards(Opening, TargetOpen ? 1 : 0, Time.deltaTime / travelSeconds);
            foreach (var p in panels)
                p.pivot.position = transform.TransformPoint(Vector3.Lerp(p.closed,p.open,Opening));
            Physics.SyncTransforms();
            if (lifts && (wasOpen || IsOpen || IsClosed)) lifts.RefreshNavigation();
        }

        internal void BlockThreshold(List<NavMeshBuildSource> sources)
        {
            if (!IsOpen)
                sources.Add(new NavMeshBuildSource {
                    shape = NavMeshBuildSourceShape.ModifierBox, area = 1,
                    transform = Matrix4x4.TRS(Center, Frame, Vector3.one),
                    size = new Vector3(width,1,.32f)
                });
        }
    }
}
