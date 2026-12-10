from pathlib import Path
from time import perf_counter

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
KAYKIT = ROOT / "assets/local/kaykit-adventurers/KayKit_Adventurers_2.0_FREE"
NATURE = ROOT / "assets/local/nature-kit/Models/GLTF format"


def import_model(path, label, offset=(0, 0, 0)):
    seen = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path.as_posix())
    objects = set(bpy.data.objects) - seen
    bone_shapes = {
        bone.custom_shape
        for obj in objects if obj.type == "ARMATURE"
        for bone in obj.pose.bones if bone.custom_shape
    }
    objects.difference_update(bone_shapes)
    group = bpy.data.collections.new(label)
    bpy.context.scene.collection.children.link(group)
    for obj in objects:
        for collection in list(obj.users_collection):
            collection.objects.unlink(obj)
        group.objects.link(obj)
        if obj.parent not in objects:
            obj.location += Vector(offset)
    return group, objects


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def add_light(name, position, power, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = position
    aim(obj, (0, 0, 1))


def compatible_action(name, action, source, hero):
    if set(source.data.bones.keys()) != set(hero.data.bones.keys()):
        raise ValueError("MovementBasic and Barbarian bone names differ")
    if len(action.slots) != 1:
        raise ValueError(f"{name} has {len(action.slots)} action slots")
    animation = hero.animation_data_create()
    animation.action = action
    animation.action_slot = action.slots[0]
    print(f"ACTION {name}: {len(hero.data.bones)} matching bones, frames {tuple(action.frame_range)}", flush=True)


def render(scene, label):
    scene.render.filepath = (ROOT / "renders" / f"task002-{label}.png").as_posix()
    start = perf_counter()
    bpy.ops.render.render(write_still=True)
    print(f"PREVIEW {label} {perf_counter() - start:.3f}s", flush=True)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Stage v1"
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.image_settings.file_format = "PNG"
    scene.frame_end = 24

    world = bpy.data.worlds.new("Light gray")

    background = next(node for node in world.node_tree.nodes if node.type == "BACKGROUND")
    background.inputs["Color"].default_value = (0.62, 0.62, 0.62, 1)
    scene.world = world

    bpy.ops.mesh.primitive_plane_add(size=200)
    ground = bpy.context.object
    ground.name = "Ground"
    material = bpy.data.materials.new("Matte gray ground")
    material.diffuse_color = (0.48, 0.48, 0.48, 1)
    ground.data.materials.append(material)

    hero_group, hero_objects = import_model(KAYKIT / "Characters/gltf/Barbarian.glb", "Barbarian")
    hero = next(obj for obj in hero_objects if obj.type == "ARMATURE")
    variant, variant_objects = import_model(KAYKIT / "Characters/gltf/Knight.glb", "Knight")
    variant.hide_render = True
    try:
        source_group, source_objects = import_model(
            KAYKIT / "Animations/gltf/Rig_Medium/Rig_Medium_MovementBasic.glb", "Animation source"
        )
        source = next(obj for obj in source_objects if obj.type == "ARMATURE")
        walk = bpy.data.actions["Walking_A"]
        compatible_action("Walking_A", walk, source, hero)
        knight = next(obj for obj in variant_objects if obj.type == "ARMATURE")
        compatible_action("Walking_A", walk, source, knight)
    except Exception as error:
        if hero.animation_data:
            hero.animation_data_clear()
        print(f"STATIC FALLBACK {error!r}", flush=True)
    finally:
        if source_group := bpy.data.collections.get("Animation source"):
            for obj in list(source_group.objects):
                bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.collections.remove(source_group)

    tree, _ = import_model(NATURE / "tree_oak.glb", "Oak", (-1.55, 1.2, 0))
    fence, _ = import_model(NATURE / "fence_simple.glb", "Fence", (1.35, 1.35, 0))
    rock, _ = import_model(NATURE / "rock_smallA.glb", "Rock", (1.25, 0.35, 0))
    tree.hide_render = True
    add_light("Key", (-3.2, -4.0, 5.0), 850, 4)
    add_light("Fill", (3.0, -3.2, 3.1), 275, 3)
    add_light("Rim", (1.1, 3.8, 4.4), 700, 3)

    camera_data = bpy.data.cameras.new("Portrait")
    camera = bpy.data.objects.new("Portrait", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = 3.35
    camera.location = (0, -8, 2.15)
    aim(camera, (0, 0, 1.0))
    scene.frame_set(1)

    import gpu

    gpu.init()
    print(f"GPU {gpu.platform.renderer_get()}", flush=True)
    bpy.ops.file.pack_all()
    scene.render.filepath = "//../renders/"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=(ROOT / "stage/stage-v1.blend").as_posix())
    render(scene, "a-front")

    hero_group.hide_render = True
    variant.hide_render = False
    render(scene, "b-variant")

    hero_group.hide_render = False
    variant.hide_render = True
    tree.hide_render = False
    camera_data.ortho_scale = 7.2
    camera.location = (0, -10, 4.5)
    aim(camera, (0, 0.45, 1.1))
    render(scene, "c-scene")


if __name__ == "__main__":
    build()

