using System;
using UnityEngine;
using UnityEngine.AI;

namespace FordRobotics
{
    // The building prefab contains all presets. Each pose uses the building's
    // local metre frame so a placed or rotated building remains self-contained.
    [DisallowMultipleComponent]
    public sealed class FordRoomLayouts : MonoBehaviour
    {
        [Serializable]
        public sealed class Layout
        {
            public string name;
            public Vector4[] poses; // local X, Y, Z and yaw in degrees
        }

        [Serializable]
        public sealed class Room
        {
            public string number, title;
            public Vector2[] polygon;
            public Vector3 safe;
            public Transform[] pieces;
            public Layout[] layouts;
            public int selected;
            public string Current => layouts[selected].name;

            public bool Contains(Vector3 feet)
            {
                if (Mathf.Abs(feet.y - safe.y) > .45f) return false;
                bool inside = false;
                Vector2 a = polygon[polygon.Length - 1];
                foreach (Vector2 b in polygon)
                {
                    if ((b.y > feet.z) != (a.y > feet.z) &&
                        feet.x < (a.x-b.x)*(feet.z-b.y)/(a.y-b.y)+b.x) inside = !inside;
                    a = b;
                }
                return inside;
            }
        }

        public Room[] rooms;
        public Room At(Vector3 worldFeet)
        {
            var local = transform.InverseTransformPoint(worldFeet);
            foreach (var room in rooms)
                if (room.Contains(local)) return room;
            return null;
        }

        public bool Cycle(CharacterController player)
        {
            var room = At(player.transform.position);
            return room != null && Select(room, (room.selected + 1) % room.layouts.Length, player);
        }

        // User-controlled layout changes must happen from within the room.
        // The editor uses the same pose table to set the starting arrangement.
        public bool Select(Room room, int index, CharacterController player = null)
        {
            if (room == null || Array.IndexOf(rooms, room) < 0 || index < 0 || index >= room.layouts.Length)
                return false;
            if (player && At(player.transform.position) != room) return false;
            if (room.selected == index) return true;
            foreach (var piece in room.pieces)
                if (!piece || !piece.IsChildOf(transform)) return false;

            if (!Application.isPlaying)
            {
                Arrange(room, index);
                return true;
            }

            // Furniture may move underneath the user. Test the new collision and
            // exit path before re-enabling the controller at the current position.
            bool enabledBefore = player && player.enabled;
            int previous = room.selected;
            if (player) player.enabled = false;
            try
            {
                var lifts = GetComponent<FordLiftSystem>();
                Arrange(room, index);
                Synchronize(lifts);
                if (!player) return true;

                Vector3 here = player.transform.position;
                Vector3 refuge = transform.TransformPoint(room.safe) + Vector3.up * .035f;
                if (Clear(player, here) && (!lifts || !lifts.buildNavigation || Connected(here, refuge)))
                    return true;
                if (!Clear(player, refuge) || (lifts && lifts.buildNavigation &&
                    !NavMesh.SamplePosition(refuge, out _, .25f, NavMesh.AllAreas)))
                {
                    Arrange(room, previous);
                    Synchronize(lifts);
                    return false;
                }
                player.transform.position = refuge;
                return true;
            }
            finally
            {
                if (player) player.enabled = enabledBefore;
            }
        }

        void Arrange(Room room, int index)
        {
            var poses = room.layouts[index].poses;
            for (int i = 0; i < room.pieces.Length; ++i)
            {
                var pose = poses[i];
                room.pieces[i].SetPositionAndRotation(transform.TransformPoint((Vector3)pose),
                    transform.rotation * Quaternion.AngleAxis(pose.w, Vector3.up));
            }
            room.selected = index;
        }

        static void Synchronize(FordLiftSystem lifts)
        {
            Physics.SyncTransforms();
            if (lifts) lifts.RefreshNavigation();
        }

        static bool Clear(CharacterController body, Vector3 feet)
        {
            float radius = body.radius + body.skinWidth;
            var basePoint = feet + Vector3.up * (radius + .045f);
            var topPoint = feet + Vector3.up * (body.height - radius);
            return !Physics.CheckCapsule(basePoint, topPoint, radius, ~0, QueryTriggerInteraction.Ignore);
        }

        static bool Connected(Vector3 feet, Vector3 refuge)
        {
            if (!NavMesh.SamplePosition(feet, out var start, .15f, NavMesh.AllAreas) ||
                !NavMesh.SamplePosition(refuge, out var target, .25f, NavMesh.AllAreas)) return false;
            var path = new NavMeshPath();
            return NavMesh.CalculatePath(start.position,target.position,NavMesh.AllAreas,path)
                && path.status == NavMeshPathStatus.PathComplete;
        }
    }
}
