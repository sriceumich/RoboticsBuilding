using System.Linq;
using UnityEditor;
using UnityEngine;
using FordRobotics;

// Scene overrides remain editable, with Undo covering both the preset and
// nested furniture transforms. Edit the prefab in Prefab Mode to share them.
[CustomEditor(typeof(FordRoomLayouts))]
public sealed class FordRoomLayoutsEditor : Editor
{
    string query = "";

    public override void OnInspectorGUI()
    {
        var building = (FordRoomLayouts)target;
        bool runtime = Application.isPlaying;
        bool asset = EditorUtility.IsPersistent(building);
        EditorGUILayout.HelpBox(runtime ? "Walk into a room and press L to change the layout." :
            asset ? "Open this prefab or select a building in the scene to choose starting layouts." :
            "Choose a layout for each room. Use Undo to restore the previous arrangement.", MessageType.Info);
        query = EditorGUILayout.TextField("Room search", query);
        using (new EditorGUI.DisabledScope(runtime || asset))
        {
            foreach (var room in building.rooms)
            {
                string label = room.number + "   " + room.title;
                if (label.IndexOf(query,System.StringComparison.OrdinalIgnoreCase) < 0) continue;
                EditorGUILayout.LabelField(label, EditorStyles.boldLabel);
                int index = EditorGUILayout.Popup(room.selected, room.layouts.Select(l => l.name).ToArray());
                if (index == room.selected) continue;
                var entries = room.pieces.Cast<Object>().Append(building).ToArray();
                Undo.RecordObjects(entries, "Arrange room " + room.number);
                if (!building.Select(room,index))
                {
                    Debug.LogWarning("Check the furniture references for room " + room.number, building);
                    continue;
                }
                foreach (var entry in entries)
                    if (PrefabUtility.IsPartOfPrefabInstance(entry)) PrefabUtility.RecordPrefabInstancePropertyModifications(entry);
                SceneView.RepaintAll();
            }
        }
    }
}
