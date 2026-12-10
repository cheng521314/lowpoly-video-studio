from math import radians
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, Path(__file__).resolve().parent.as_posix())
from build_stage_v1 import KAYKIT, NATURE, ROOT, add_light, aim, import_model


def bounds(objects):
    graph = bpy.context.evaluated_depsgraph_get()
    points = []
    for obj in objects:
        if obj.type != "MESH":
            continue
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        points.extend(evaluated.matrix_world @ v.co for v in mesh.vertices)
        evaluated.to_mesh_clear()
    return points


def floor_offset(objects):
    return -min(vertex.z for vertex in bounds(objects))


def move(linear_object, first, last):
    for frame, position in (first, last):
        linear_object.location = position
        linear_object.keyframe_insert(data_path="location", frame=frame)
    for layer in linear_object.animation_data.action.layers:
        for strip in layer.strips:
            for curve in strip.channelbag(linear_object.animation_data.action_slot).fcurves:
                for key in curve.keyframe_points:
                    key.interpolation = "LINEAR"


def character(name, angle):
    group, objects = import_model(KAYKIT / f"Characters/gltf/{name}.glb", name)
    rig = next(obj for obj in objects if obj.type == "ARMATURE")
    root = bpy.data.objects.new(f"{name} placement", None)
    group.objects.link(root)
    for obj in objects:
        if obj.parent not in objects:
            obj.parent = root
    root.rotation_euler.z = radians(angle)
    return group, objects, rig, root


def load_actions(pack):
    group, objects = import_model(
        KAYKIT / f"Animations/gltf/Rig_Medium/Rig_Medium_{pack}.glb", f"Source {pack}"
    )
    rig = next(obj for obj in objects if obj.type == "ARMATURE")
    names = set(rig.data.bones.keys())
    for obj in objects:
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(group)
    return names


def play(rig, names, name, start, end, repeat):
    assert set(rig.data.bones.keys()) == names, f"{name}: incompatible skeleton"
    action = bpy.data.actions[name]
    assert len(action.slots) == 1
    animation = rig.animation_data_create()
    track = animation.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, start, action)
    strip.action_slot = action.slots[0]
    strip.repeat = repeat
    strip.frame_end = end


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Nature clearing"
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("Pale blue sky")
    background = next(node for node in world.node_tree.nodes if node.type == "BACKGROUND")
    background.inputs["Color"].default_value = (0.38, 0.70, 0.94, 1)
    scene.world = world

    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, -4.0, 0))
    floor = bpy.context.object
    floor.name = "Grass clearing"
    material = bpy.data.materials.new("Meadow green")
    shader = next(node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (0.085, 0.29, 0.035, 1)
    shader.inputs["Roughness"].default_value = 0.88
    floor.data.materials.append(material)

    placements = (
        ("tree_oak", -1.22, 2.5), ("tree_oak_dark", 1.32, 3.1),
        ("fence_simple", -1.7, 1.8), ("fence_simple", -0.7, 1.8),
        ("fence_simple", 0.3, 1.8), ("fence_simple", 1.3, 1.8),
        ("rock_smallA", 1.35, 0.85), ("grass_large", -1.85, -0.6),
        ("grass_leafs", 2.05, 0.45), ("flower_yellowA", -1.45, -0.8),
        ("flower_redA", 1.25, -0.8), ("flower_purpleA", 0.8, 1.2),
        ("grass_leafs", -0.85, 0.9), ("flower_yellowB", -2.25, 1.05),
    )
    for asset, x, y in placements:
        _, objects = import_model(NATURE / f"{asset}.glb", asset, (x, y, 0))
        bpy.context.view_layer.update()
        z = floor_offset(objects)
        for obj in objects:
            if obj.parent not in objects:
                obj.location.z += z

    add_light("Key", (-2, -2.5, 6), 620, 4)
    add_light("Fill", (3, -3, 4), 165, 4)
    add_light("Rim", (1, 3, 5), 250, 3.5)
    return scene


def camera(scene, name, scale, position, target):
    data = bpy.data.cameras.new(name)
    data.type = "ORTHO"
    data.ortho_scale = scale
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = position
    aim(obj, target)
    return obj


def ground_walk(scene, objects, root):
    # Bake the vertical correction so the lowest sole meets the floor.
    for frame in range(1, 121):
        scene.frame_set(frame)
        root.location.z += floor_offset(objects)
        root.keyframe_insert(data_path="location", index=2, frame=frame)


def shot_one(scene, names):
    group, objects, rig, root = character("Knight", 76)
    play(rig, names, "Walking_A", 1, 121, 5)
    move(root, (1, (-1.7, 0, 0)), (120, (1.7, 0, 0)))
    scene.camera = camera(scene, "S1", 4.85, (0, -9, 2.65), (0, 0, 1.06))
    move(scene.camera, (1, (-1.15, -9, 2.65)), (120, (1.15, -9, 2.65)))
    scene.frame_end = 120
    ground_walk(scene, objects, root)
    return objects


def measure(scene, objects):
    points = bounds(objects)
    projected = [world_to_camera_view(scene, scene.camera, point) for point in points]
    height = max(point.y for point in projected) - min(point.y for point in projected)
    x = (min(point.x for point in projected), max(point.x for point in projected))
    print(f"FRAME {scene.frame_current}: height={height:.4f} x={x} sole={min(p.z for p in points):.4f}", flush=True)


def main():
    scene = setup()
    medium = load_actions("MovementBasic")
    knight = shot_one(scene, medium)
    for frame, suffix in ((1, "a"), (60, "b"), (119, "c")):
        scene.frame_set(frame)
        measure(scene, knight)
        scene.render.filepath = (ROOT / f"renders/task003-s1-{suffix}.png").as_posix()
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()

