"""Add dynamic Recast coverage and keep both lift shafts outside floor paths."""
import unreal as ue

editor = ue.get_editor_subsystem(ue.EditorActorSubsystem)
levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def volume(kind, label, center, extent):
    vol = editor.spawn_actor_from_class(kind, ue.Vector(*center), ue.Rotator())
    vol.set_actor_location_and_rotation(ue.Vector(*center), ue.Rotator(), False, True)
    vol.set_actor_label(label)
    vol.set_folder_path('FRB/Navigation')
    _, box = vol.get_actor_bounds(False)
    assert min(box.x,box.y,box.z) > 0, label
    vol.set_actor_scale3d(ue.Vector(extent[0]/box.x,extent[1]/box.y,extent[2]/box.z))
    return vol


for name in ('Building','RoofHeight'):
    world = ue.EditorLoadingAndSavingUtils.load_map('/Game/FRB/'+name)
    actors = {a.get_actor_label():a for a in ue.GameplayStatics.get_all_actors_of_class(world,ue.Actor)}
    assert 'Building navigation' not in actors, 'Run once after building the maps'
    volume(ue.NavMeshBoundsVolume,'Building navigation',(4000,0,880),(7600,4500,1140))
    for bank in ('South','North'):
        origin = actors[bank+' lift'].get_actor_location()
        depth = 326. if bank=='South' else 402.
        zone = volume(ue.NavModifierVolume,bank+' shaft exclusion',
                      (origin.x,origin.y+8.-depth/2,880.),(125.,depth/2,1140.))
        assert 'NavArea_Null' in zone.get_editor_property('area_class').get_name()
    editor.clear_actor_selection_set()
    assert levels.save_current_level()

# Loading the saved bounds initializes the navigation system on a fresh map.
# Build the initial tiles before the doors, lifts and furniture move in Play.
for name in ('Building','RoofHeight'):
    world = ue.EditorLoadingAndSavingUtils.load_map('/Game/FRB/'+name)
    ue.SystemLibrary.execute_console_command(world, 'RebuildNavigation')
    assert levels.save_current_level()
ue.log('FRBNAV DONE')
