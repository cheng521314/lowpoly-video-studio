"""Build and render the seven EP001 review frames from the shot and voice manifests."""
from fractions import Fraction
import json
import math
from pathlib import Path
import sys
from time import perf_counter

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, (ROOT / "stage").as_posix())
from build_stage_v1 import KAYKIT, add_light, aim, import_model
from build_testclip import bounds, camera, character, load_actions

CASTLE = ROOT / "assets/local/castle-kit/Models/GLB format"
RADIUS = 1.43
ANGLE_STEP = math.radians(26)
BODY_SCALE = 0.55
STEP_COUNT = 14


def shade(name, color):
    material = bpy.data.materials.new(name)
    shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = 0.88
    return material


def finish_mesh(obj, name, material, bevel):
    obj.name = name
    obj.data.materials.append(material)
    modifier = obj.modifiers.new("Stone edge bevel", "BEVEL")
    modifier.width = bevel
    modifier.segments = 2
    return obj


def box(name, location, size, angle, material, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=(0, 0, angle))
    obj = bpy.context.object
    for vertex in obj.data.vertices:
        vertex.co = Vector([value * axis for value, axis in zip(vertex.co, size)])
    return finish_mesh(obj, name, material, bevel)


class Stair:
    def __init__(self, sign, uneven):
        self.sign = sign
        self.heights = []
        height = 0
        for index in range(STEP_COUNT):
            rise = {5: 0.35, 6: 0.08, 7: 0.31}.get(index, 0.19) if uneven else 0.19
            height += rise
            self.heights.append(height)

    def angle(self, index):
        return self.sign * (math.radians(155) + index * ANGLE_STEP)

    def floor(self, index):
        return self.heights[min(STEP_COUNT - 1, max(0, math.floor(index + 0.5)))]

    def point(self, index, radius=RADIUS):
        phi = self.angle(index)
        return Vector((radius * math.cos(phi), radius * math.sin(phi), self.floor(index)))

    def travel(self, index):
        phi = self.angle(index)
        return Vector((-self.sign * math.sin(phi), self.sign * math.cos(phi), 0))

    def build(self):
        stone = shade("Cool limestone", (0.26, 0.30, 0.34))
        tread = [
            shade("Pale step", (0.36, 0.40, 0.43)),
            shade("Gray step", (0.31, 0.35, 0.38)),
            shade("Warm step", (0.38, 0.37, 0.34)),
        ]
        box("Tower floor", (0, 0, -0.106), (100, 100, 0.22), 0, stone)
        height = self.heights[-1] + 0.25
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.67, depth=height,
                                           location=(0, 0, height / 2))
        column = finish_mesh(bpy.context.object, "Stair central column", stone, 0.025)
        steps = []
        for index, top in enumerate(self.heights):
            point = self.point(index, radius=1.41)
            bottom = 0.004 if index == 0 else max(0.012, self.heights[index - 1] - 0.33)
            point.z = (top + bottom) / 2
            steps.append(box(f"Tread {index + 1:02}", point, (1.66, 1.06, top - bottom),
                             self.angle(index), tread[index % len(tread)]))
        return [column, *steps]


def castle_walls(viewpoint):
    _, source = import_model(CASTLE / "wall.glb", "Castle Kit wall source")
    mesh, = [obj for obj in source if obj.type == "MESH"]
    data = mesh.data
    data.transform(mesh.matrix_world)
    bpy.data.objects.remove(mesh, do_unlink=True)
    side = math.atan2(viewpoint.y, viewpoint.x)
    for row in range(2):
        for index in range(9):
            angle = side + math.pi + (index - 4) * 0.265
            obj = bpy.data.objects.new(f"Castle wall {row + 1}-{index + 1}", data)
            bpy.context.scene.collection.objects.link(obj)
            obj.location = (3.15 * math.cos(angle), 3.15 * math.sin(angle), row * 1.32)
            obj.rotation_euler.z = angle
            obj.scale = (1, 0.85, 1.01)
    _, arch = import_model(CASTLE / "tower-square-arch.glb", "Castle Kit arch")
    angle = side + math.pi - 1.23
    for obj in arch:
        if obj.parent not in arch:
            obj.location = (3.05 * math.cos(angle), 3.05 * math.sin(angle), 0)
            obj.rotation_euler.z = angle


def pose_asset(spec):
    _, objects, rig, root = character(Path(spec["asset"]).stem, 0)
    root.scale = (BODY_SCALE,) * 3
    return objects, rig, root


def add_action(rig, names, clip, first, end, loop):
    assert set(rig.data.bones.keys()) == names[clip], f"Bone mismatch: {clip}"
    action = bpy.data.actions[clip]
    animation = rig.animation_data_create()
    track = animation.nla_tracks.new()
    track.name = clip
    strip = track.strips.new(clip, first, action)
    strip.action_slot = action.slots[0]
    length = float(action.frame_range[1] - action.frame_range[0])
    if loop and length > 0:
        strip.repeat = max(1, (end - first) / length)
    elif end > first:
        strip.frame_end = end
    strip.extrapolation = "HOLD"
    return strip


def calibrate_walk(scene, rig, strip, fps):
    """Measure backwards travel of each planted foot across one native loop."""
    cycle = strip.action_frame_end - strip.action_frame_start
    assert cycle > 0
    feet = ("foot.l", "foot.r")
    samples = {foot: [] for foot in feet}
    for frame in range(1, 1 + math.ceil(cycle)):
        scene.frame_set(frame)
        for foot in feet:
            pos = rig.matrix_world @ rig.pose.bones[foot].head
            samples[foot].append((pos.y, pos.z))
    stride = 0
    for points in samples.values():
        floor = min(z for _, z in points)
        contacts = [y for y, z in points if z <= floor + 0.045]
        stride += max(contacts) - min(contacts)
    speed = stride / (cycle / fps)
    if speed <= 0:
        raise ValueError("Walking_A has no measurable planted-foot travel")
    print(f"WALK stride={stride:.4f} cycle={cycle:.4f}f speed={speed:.4f}/s", flush=True)
    scene.frame_set(1)
    return speed


def step_path(scene, stair, root, objects, frames, speed):
    def stair_index(frame):
        return min(STEP_COUNT - 1.55,
                   6.0 + speed * (frame - 1) / (scene.render.fps * RADIUS * ANGLE_STEP))

    for frame in range(1, frames + 1):
        step = stair_index(frame)
        scene.frame_set(frame)
        point = stair.point(step)
        direction = stair.travel(step)
        root.rotation_euler.z = math.atan2(direction.x, -direction.y)
        root.location = point
        bpy.context.view_layer.update()
        root.location.z += point.z - min(point.z for point in bounds(objects))
        root.keyframe_insert(data_path="location", frame=frame)
        root.keyframe_insert(data_path="rotation_euler", frame=frame)
    return stair_index


def place_actor(root, stair, index, down=False, on_floor=False):
    point = stair.point(index, RADIUS if not on_floor else 2.02)
    direction = stair.travel(index) * (-1 if down else 1)
    root.rotation_euler.z = math.atan2(direction.x, -direction.y)
    if on_floor:
        point.z = 0
        point.y -= 0.48
    root.location = point
    return point.z


def set_contact(root, objects, floor):
    bpy.context.view_layer.update()
    root.location.z += floor - min(point.z for point in bounds(objects))
    bpy.context.view_layer.update()


def sword(spec, rig, column=False):
    side = "l" if "prop_lhand" in spec else "r"
    prop = spec.get("prop_lhand", spec.get("prop_rhand"))
    if prop is None:
        return
    _, imported = import_model(KAYKIT / f"Assets/gltf/{prop}.gltf", f"{side.upper()} hand {prop}")
    blade, = [obj for obj in imported if obj.type == "MESH"]
    blade.parent = rig
    blade.parent_type = "BONE"
    blade.parent_bone = f"handslot.{side}"
    blade.scale = (0.83,) * 3
    blade.location = (0, 0, 0)
    blade.rotation_mode = "XYZ"
    blade.rotation_euler = (-math.pi / 2, 0, 0)
    if column:
        bpy.context.view_layer.update()
        handle = blade.matrix_world.translation.copy()
        toward = Vector((-handle.x, -handle.y, 0.52))
        target = bpy.data.objects.new("Column-side sword target", None)
        bpy.context.scene.collection.objects.link(target)
        radius = Vector((handle.x, handle.y, 0)).normalized() * 0.58
        target.location = radius + Vector((0, 0, handle.z + toward.z))
        constraint = blade.constraints.new("DAMPED_TRACK")
        constraint.target = target
        constraint.track_axis = "TRACK_Z"
    return blade


def shot_scene(shot, frames, fps, size):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = shot["id"]
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.frame_end = frames

    world = bpy.data.worlds.new("Pale blue tower spill")
    bg = next(node for node in world.node_tree.nodes if node.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.30, 0.51, 0.72, 1)
    bg.inputs["Strength"].default_value = 0.45
    scene.world = world
    stair = Stair(1 if "counterclockwise" in shot["scene"] else -1, "uneven" in shot["scene"])
    stone = stair.build()
    actions = {}
    for pack in ("General", "MovementBasic"):
        seen = set(bpy.data.actions)
        names = load_actions(pack)
        actions.update({action.name: names for action in set(bpy.data.actions) - seen})

    mid = (frames + 1) // 2
    primary = None
    path_at = None
    index = {
        "stair_top": STEP_COUNT - 1.0, "stair_upper_steps_facing_down": STEP_COUNT - 2.1,
        "stair_lower_steps_sword_near_column": 3.0, "stair_mid_tumbling_down": 6.7,
        "stair_bottom_floor": 0, "stair_ascending": 0.2,
    }
    for spec in shot["characters"]:
        position = spec["position"]
        objects, rig, root = pose_asset(spec)
        if primary is None:
            primary = objects
        clip = spec["animation"]
        falling = position == "stair_mid_tumbling_down"
        downed = position == "stair_bottom_floor"
        walking = position == "stair_ascending"
        column = position == "stair_lower_steps_sword_near_column"
        first = int(frames * 0.36) if falling else 1
        stop = int(frames * 0.67) if falling else frames
        strip = add_action(rig, actions, clip, first, stop, loop=not falling and not downed)
        scene.frame_set(1)
        floor = place_actor(root, stair, index[position],
                            down=(position == "stair_top" or spec["asset"] == "Knight.glb" or falling or downed),
                            on_floor=downed)
        if column:
            root.rotation_euler.z += 0.55
            root.rotation_euler.x = 0.10
        blade = sword(spec, rig, column)
        if blade is not None and shot["id"] == "S3":
            radial = Vector((root.location.x, root.location.y, 0)).normalized()
            target = bpy.data.objects.new("Outer stair sword target", None)
            scene.collection.objects.link(target)
            target.location = root.location + radial * 2.1 + Vector((0, 0, 0.78))
            track = blade.constraints.new("DAMPED_TRACK")
            track.target = target
            track.track_axis = "TRACK_Z"
        if blade is not None and shot["id"] == "S7":
            blade.rotation_euler.x += math.radians(22)
        if walking:
            root.location = (0, 0, 0)
            root.rotation_euler = (0, 0, 0)
            speed = calibrate_walk(scene, rig, strip, fps)
            path_at = step_path(scene, stair, root, objects, frames, speed)
        elif falling:
            for frame, step, lean in ((1, 7.0, 0), (first, 6.9, -0.15),
                                      (mid, 5.8, 0.34), (stop, 3.4, 0.04), (frames, 3.4, 0.04)):
                scene.frame_set(frame)
                level = place_actor(root, stair, step, down=True)
                root.rotation_euler.x = lean
                set_contact(root, objects, level)
                root.keyframe_insert(data_path="location", frame=frame)
                root.keyframe_insert(data_path="rotation_euler", frame=frame)
        else:
            scene.frame_set(mid)
            set_contact(root, objects, floor)

    motion = shot["camera"]["move"]
    wide = shot["camera"]["shot_size"] == "wide"
    if wide:
        height = 2.05 if shot["camera"].get("angle") == "low_looking_up" else 4.3
        view = stair.point(STEP_COUNT - 1, radius=8.0)
        view.z = height
        target = Vector((0, 0, 1.72 if motion == "slow_push_in" else 1.58))
    else:
        primary_position = shot["characters"][0]["position"]
        step = path_at(mid) if path_at else (5.8 if motion == "static_then_follow_down" else index[primary_position])
        center = stair.point(step)
        outward = Vector((center.x, center.y, 0)).normalized()
        travel = stair.travel(step)
        facing = -1 if shot["id"] in {"S3", "S5", "S7"} else 1
        target = center + Vector((0, 0, 0.67))
        view = target + outward * 5 + travel * (2.8 * facing) + Vector((0, 0, 0.65))
        if shot["id"] == "S7":
            view.z += 0.38

    castle_walls(view)
    add_light("Warm window key", view * 0.48 + Vector((0, 0, 5)), 340, 4.2)
    add_light("Soft interior fill", (-view.y * 0.30, view.x * 0.30, 4.2), 185, 3.8)
    add_light("High rim", (-view.x * 0.42, -view.y * 0.42, 5.8), 380, 3.0)
    scene.frame_set(mid)
    scene.camera = camera(scene, f"{shot['id']} Camera", 1, view, target)
    bpy.context.view_layer.update()
    points = bounds(primary)
    camera_up = scene.camera.matrix_world.to_quaternion() @ Vector((0, 1, 0))
    subject_height = max(p.dot(camera_up) for p in points) - min(p.dot(camera_up) for p in points)
    initial = shot["camera"]["from_pct"] / 100
    final = shot["camera"]["to_pct"] / 100
    if motion == "slow_push_in":
        final = min(0.90, final)

    camera_data = scene.camera.data
    camera_data.ortho_scale = subject_height / initial
    if wide:
        camera_data.type = "PERSP"
        camera_data.sensor_fit = "VERTICAL"
        camera_data.sensor_height = 32
        for frame, lens in ((1, 25.0), (frames, 27.0 if motion == "slow_push_in" else 23.0)):
            camera_data.lens = lens
            camera_data.keyframe_insert(data_path="lens", frame=frame)
    elif motion == "static_then_follow_down":
        start_step = stair.point(7.0)
        start_target = start_step + Vector((0, 0, 0.23))
        start_view = start_target + Vector((start_step.x, start_step.y, 0)).normalized() * 4.2 + Vector((0, 0, 0.8))
        end_target = stair.point(3.4) + Vector((0, 0, 0.42))
        center = sum(points, Vector()) / len(points)
        middle_target = center.lerp(target, 0.28)
        middle_scale = max(subject_height / final, 2.2)
        for frame, eye, focus, scale in (
            (1, start_view, start_target, subject_height / initial),
            (int(frames * 0.32), start_view, start_target, subject_height / initial),
            (mid, view, middle_target, middle_scale),
            (frames, view + end_target - target, end_target, middle_scale),
        ):
            scene.camera.location = eye
            aim(scene.camera, focus)
            scene.camera.keyframe_insert(data_path="location", frame=frame)
            scene.camera.keyframe_insert(data_path="rotation_euler", frame=frame)
            camera_data.ortho_scale = scale
            camera_data.keyframe_insert(data_path="ortho_scale", frame=frame)
        scene.frame_set(mid)
        orientation = scene.camera.matrix_world.to_quaternion()
        right = orientation @ Vector((1, 0, 0))
        up = orientation @ Vector((0, 1, 0))
        horizontally = [(point - scene.camera.location).dot(right) for point in points]
        vertically = [(point - scene.camera.location).dot(up) for point in points]
        center_x = (min(horizontally) + max(horizontally)) / 2
        center_y = (min(vertically) + max(vertically)) / 2
        scene.camera.location += right * center_x + up * center_y
        scene.camera.keyframe_insert(data_path="location", frame=mid)
        required = (max(horizontally) - min(horizontally)) / (0.84 * size[0] / size[1])
        camera_data.ortho_scale = max(middle_scale, required)
        camera_data.keyframe_insert(data_path="ortho_scale", frame=mid)
    elif motion == "follow_up":
        for frame in range(1, frames + 1):
            step = path_at(frame)
            center = stair.point(step)
            radial = Vector((center.x, center.y, 0)).normalized()
            focus = center + Vector((0, 0, 0.67))
            scene.camera.location = focus + radial * 5 + stair.travel(step) * 2.8 + Vector((0, 0, 0.65))
            aim(scene.camera, focus)
            scene.camera.keyframe_insert(data_path="location", frame=frame)
            scene.camera.keyframe_insert(data_path="rotation_euler", frame=frame)
    elif initial != final:
        for frame, fraction in ((1, initial), (frames, final)):
            camera_data.ortho_scale = subject_height / fraction
            camera_data.keyframe_insert(data_path="ortho_scale", frame=frame)
    scene.frame_set(mid)
    projected = [world_to_camera_view(scene, scene.camera, v) for v in points]
    height = max(v.y for v in projected) - min(v.y for v in projected)
    print(f"{shot['id']} midpoint={mid}/{frames} height={height:.3f} "
          f"x={min(v.x for v in projected):.3f}..{max(v.x for v in projected):.3f}", flush=True)
    if shot["id"] == "S5":
        print(f"S5 consecutive irregular rises={stair.heights[5]-stair.heights[4]:.2f}, "
              f"{stair.heights[6]-stair.heights[5]:.2f}, {stair.heights[7]-stair.heights[6]:.2f}", flush=True)
    return scene, stone


def main():
    manifest = json.loads((HERE / "episode.json").read_text(encoding="utf-8"))
    timing = json.loads((HERE / "voice/timing.json").read_text(encoding="utf-8"))
    fps = manifest["fps"]
    seconds = {
        line["line_no"]: Fraction(line["samples"], line["sample_rate"])
        for line in timing["lines"]
    }
    preview = HERE / "preview"
    preview.mkdir(exist_ok=True)
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for shot in manifest["shots"]:
        if args and shot["id"] not in args:
            continue
        frames = math.ceil((seconds[shot["line_no"]] + Fraction(str(timing["gap_sec"]))) * fps)
        scene, stone = shot_scene(shot, frames, fps, manifest["resolution_preview"])
        if shot["id"] in {"S1", "S5", "S7"}:
            import bmesh

            # Each closed block must keep a valid solid mesh in its evaluated render form.
            graph = bpy.context.evaluated_depsgraph_get()
            for obj in stone:
                evaluated = obj.evaluated_get(graph)
                mesh = evaluated.to_mesh()
                topology = bmesh.new()
                topology.from_mesh(mesh)
                assert all(edge.is_manifold for edge in topology.edges), obj.name
                assert all(face.calc_area() > 0 for face in topology.faces), obj.name
                topology.free()
                evaluated.to_mesh_clear()
            print(f"Mesh QA: {len(stone)} closed stair components", flush=True)
        scene.render.filepath = (preview / f"{shot['id'].lower()}.png").as_posix()
        start = perf_counter()
        bpy.ops.render.render(write_still=True)
        print(f"{shot['id']} rendered in {perf_counter()-start:.3f}s", flush=True)


if __name__ == "__main__":
    main()
