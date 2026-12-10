"""Build the nine EP001 CP2b review frames from the episode and voice manifests."""
from fractions import Fraction
import json
import math
from pathlib import Path
import sys
from time import perf_counter

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, (ROOT / "stage").as_posix())
from build_stage_v1 import KAYKIT, add_light, aim, import_model
from build_testclip import bounds, camera, character, load_actions

CASTLE = ROOT / "assets/local/castle-kit/Models/GLB format"
RADIUS = 1.37
ANGLE_STEP = math.radians(20)
BODY_SCALE = 0.55
STEP_COUNT = 28
RISE = 0.17
COLUMN_RADIUS = 0.65
INNER = 0.62
OUTER = 2.18


def limestone():
    # Dominant swatch of wall.glb, sampled against area-weighted UV triangles.
    source = (202, 132, 92)
    grey = sum(c * w for c, w in zip(source, (0.2126, 0.7152, 0.0722)))
    srgb = tuple((grey + 0.12 * (c - grey)) / 255 for c in source)
    return tuple(((c + 0.055) / 1.055) ** 2.4 for c in srgb)


def shade(name, color):
    material = bpy.data.materials.new(name)
    shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = 0.86
    return material


def stone_floor():
    material = shade("Deep gray stone slabs", (0.082, 0.079, 0.076))
    tree = material.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    coords = tree.nodes.new("ShaderNodeTexCoord")
    slabs = tree.nodes.new("ShaderNodeTexBrick")
    slabs.inputs["Color1"].default_value = (0.093, 0.089, 0.084, 1)
    slabs.inputs["Color2"].default_value = (0.064, 0.062, 0.059, 1)
    slabs.inputs["Mortar"].default_value = (0.038, 0.037, 0.035, 1)
    slabs.inputs["Scale"].default_value = 0.64
    slabs.inputs["Mortar Size"].default_value = 0.012
    slabs.inputs["Mortar Smooth"].default_value = 0.012
    slabs.inputs["Brick Width"].default_value = 0.58
    slabs.inputs["Row Height"].default_value = 0.42
    tree.links.new(coords.outputs["Object"], slabs.inputs["Vector"])
    tree.links.new(slabs.outputs["Color"], shader.inputs["Base Color"])
    return material


def finish_mesh(obj, material, bevel):
    obj.data.materials.append(material)
    modifier = obj.modifiers.new("Stone edge bevel", "BEVEL")
    modifier.width = bevel
    modifier.segments = 2
    return obj


def tread_mesh(name, phi, top, sweep, outside, thickness, material):
    """Closed beveled sector with an inner end resting in the central column."""
    segments = 4
    angles = [phi + sweep * (i / segments - 0.5) for i in range(segments + 1)]
    outline = [(outside * math.cos(a), outside * math.sin(a)) for a in angles]
    outline += [(INNER * math.cos(a), INNER * math.sin(a)) for a in reversed(angles)]
    count = len(outline)
    vertices = [(x, y, z) for z in (top - thickness, top) for x, y in outline]
    faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
    faces.extend((i, (i + 1) % count, (i + 1) % count + count, i + count) for i in range(count))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return finish_mesh(obj, material, 0.012)


class Stair:
    def __init__(self, sign, uneven):
        self.sign = sign
        self.heights = []
        height = 0
        for index in range(STEP_COUNT):
            rise = {14: 0.41, 15: 0.055, 16: 0.39}.get(index, RISE) if uneven else RISE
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

    def radial(self, index):
        p = self.point(index)
        return Vector((p.x, p.y, 0)).normalized()

    def build(self, stone):
        bpy.ops.mesh.primitive_plane_add(size=12)
        floor = bpy.context.object
        floor.name = "Deep gray slab floor"
        floor.data.materials.append(stone_floor())
        height = self.heights[-1] - 0.028
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=COLUMN_RADIUS, depth=height,
                                           location=(0, 0, height / 2))
        column = bpy.context.object
        column.name = "Limestone central column"
        finish_mesh(column, stone, 0.013)
        steps = []
        for index, top in enumerate(self.heights):
            landing = index == STEP_COUNT - 1
            steps.append(tread_mesh(
                "Thin top landing" if landing else f"Tread {index + 1:02}",
                self.angle(index), top, ANGLE_STEP * (1.45 if landing else 1.04),
                2.02 if landing else OUTER, 0.075 if landing else min(0.105, RISE * 0.75),
                stone,
            ))
        return [column, *steps]


def castle_walls(view, stone, top):
    _, source = import_model(CASTLE / "wall.glb", "Castle Kit wall source")
    mesh, = [obj for obj in source if obj.type == "MESH"]
    data = mesh.data
    data.transform(mesh.matrix_world)
    data.materials.clear()
    data.materials.append(stone)
    bpy.data.objects.remove(mesh, do_unlink=True)
    side = math.atan2(view.y, view.x)
    for row in range(math.ceil((top + 0.25) / 1.28)):
        for index in range(11):
            angle = side + math.pi + (index - 5) * 0.265
            obj = bpy.data.objects.new(f"Castle wall {row + 1}-{index + 1}", data)
            bpy.context.scene.collection.objects.link(obj)
            obj.location = (3.63 * math.cos(angle), 3.63 * math.sin(angle), row * 1.28)
            obj.rotation_euler.z = angle
            obj.scale = (1, 1.05, 1.02)
    _, arch = import_model(CASTLE / "tower-square-arch.glb", "Castle Kit arch")
    angle = side + math.pi - 1.53
    for obj in arch:
        if obj.type == "MESH":
            obj.data.materials.clear()
            obj.data.materials.append(stone)
        if obj.parent not in arch:
            obj.rotation_mode = "XYZ"
            obj.location = (3.58 * math.cos(angle), 3.58 * math.sin(angle), 0)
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


def yaw(direction):
    return math.atan2(direction.x, -direction.y)


def set_contact(root, objects, floor):
    bpy.context.view_layer.update()
    root.location.z += floor - min(point.z for point in bounds(objects))
    bpy.context.view_layer.update()


def place_actor(root, stair, index, down=False, radius=RADIUS, on_floor=False):
    point = stair.point(index, radius)
    root.rotation_euler.z = yaw(stair.travel(index) * (-1 if down else 1))
    if on_floor:
        point.z = 0
    root.location = point
    return point.z


def step_path(scene, stair, root, objects, frames, speed):
    length_per_step = RADIUS * ANGLE_STEP
    last_step = STEP_COUNT - 1.55
    first_step = last_step - speed * (frames - 1) / (scene.render.fps * length_per_step)

    def stair_index(frame):
        return first_step + speed * (frame - 1) / (scene.render.fps * length_per_step)

    for frame in range(1, frames + 1):
        scene.frame_set(frame)
        floor = place_actor(root, stair, stair_index(frame))
        set_contact(root, objects, floor)
        root.keyframe_insert(data_path="location", frame=frame)
        root.keyframe_insert(data_path="rotation_euler", frame=frame)
    print(f"WALK steps={first_step + 1:.2f}..{last_step + 1:.2f}", flush=True)
    return stair_index


def sword(spec, rig):
    side = "l" if "prop_lhand" in spec else "r"
    prop = spec.get("prop_lhand", spec.get("prop_rhand"))
    if prop is None:
        return None
    _, imported = import_model(KAYKIT / f"Assets/gltf/{prop}.gltf", f"{side.upper()} hand {prop}")
    blade, = [obj for obj in imported if obj.type == "MESH"]
    blade.parent = rig
    blade.parent_type = "BONE"
    blade.parent_bone = f"handslot.{side}"
    blade.scale = (0.83,) * 3
    blade.location = (0, 0, 0)
    blade.rotation_mode = "XYZ"
    blade.rotation_euler = (-math.pi / 2, 0, 0)
    return blade


def track_sword(blade, point, label):
    target = bpy.data.objects.new(label, None)
    bpy.context.scene.collection.objects.link(target)
    target.location = point
    track = blade.constraints.new("DAMPED_TRACK")
    track.target = target
    track.track_axis = "TRACK_Z"
    bpy.context.view_layer.update()
    return target


def raised_frame(scene, rig, strip, middle):
    """Choose a raised right hand in one Use_Item cycle near the midpoint."""
    cycle = math.ceil(strip.action_frame_end - strip.action_frame_start)
    candidates = range(middle - cycle // 2, middle + (cycle + 1) // 2)
    offsets = []
    for frame in candidates:
        scene.frame_set(frame)
        hand = rig.pose.bones["hand.r"].head
        shoulder = rig.pose.bones["upperarm.r"].head
        z = (rig.matrix_world.to_3x3() @ (hand - shoulder)).z
        offsets.append((z, frame))
    elevation, frame = max(offsets)
    print(f"S3 Use_Item cycle={cycle} raised_sample={frame} hand_above_shoulder={elevation:.3f}", flush=True)
    return frame


def key_camera(cam, frame, eye, focus, scale=None):
    cam.location = eye
    aim(cam, focus)
    cam.keyframe_insert(data_path="location", frame=frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=frame)
    if scale is not None:
        cam.data.ortho_scale = scale
        cam.data.keyframe_insert(data_path="ortho_scale", frame=frame)


def report(scene, name, actors):
    for label, objects, _, _ in actors:
        points = [world_to_camera_view(scene, scene.camera, v) for v in bounds(objects)]
        low, high = min(v.y for v in points), max(v.y for v in points)
        print(f"{name} {label} f={scene.frame_current} height={high-low:.3f} "
              f"x={min(v.x for v in points):.3f}..{max(v.x for v in points):.3f} "
              f"y={low:.3f}..{high:.3f}", flush=True)


def shot_scene(shot, frames, fps, size):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    sid = shot["id"]
    scene.name = sid
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.frame_end = frames
    world = bpy.data.worlds.new("Neutral tower spill")
    bg = next(node for node in world.node_tree.nodes if node.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.30, 0.29, 0.27, 1)
    bg.inputs["Strength"].default_value = 0.44
    scene.world = world
    stone = shade("Castle limestone", limestone())
    stair = Stair(1 if "counterclockwise" in shot["scene"] else -1, "uneven" in shot["scene"])
    geometry = stair.build(stone)
    actions = {}
    for pack in ("General", "MovementBasic"):
        seen = set(bpy.data.actions)
        names = load_actions(pack)
        actions.update({act.name: names for act in set(bpy.data.actions) - seen})

    mid = (frames + 1) // 2
    render_frame = mid
    first_fall = mid - 8
    end_fall = mid + 34
    top = STEP_COUNT - 1
    indices = {
        "stair_top": top, "stair_upper_steps_facing_down": 24,
        "stair_lower_steps_sword_near_column": 21, "stair_mid_tumbling_down": 17,
        "stair_bottom_floor": -0.5, "stair_ascending": 20,
        "stair_lower_steps": 21,
    }
    specs = list(shot["characters"])
    if sid == "S3":
        specs.append({"asset": "Barbarian.glb", "position": "stair_lower_steps",
                      "animation": "Idle_A", "prop_rhand": "sword_1handed"})
    elif sid == "S4":
        specs.append({"asset": "Knight.glb", "position": "stair_upper_steps_facing_down",
                      "animation": "Idle_A", "prop_rhand": "sword_1handed"})
    actors = []
    path_at = None
    for spec in specs:
        position = spec["position"]
        objects, rig, root = pose_asset(spec)
        actors.append((Path(spec["asset"]).stem, objects, rig, root))
        clip = spec["animation"]
        falling = position == "stair_mid_tumbling_down"
        downed = position == "stair_bottom_floor"
        walking = position == "stair_ascending"
        column = position == "stair_lower_steps_sword_near_column"
        strip = add_action(rig, actions, clip, first_fall if falling else 1,
                           end_fall if falling else frames, loop=not (falling or downed))
        scene.frame_set(1)
        radius = {
            "stair_bottom_floor": 2.44, "stair_lower_steps_sword_near_column": 1.28,
            "stair_top": 1.46, "stair_lower_steps": 1.55,
        }.get(position, RADIUS)
        level = place_actor(root, stair, indices[position], radius=radius,
                            down=("Knight" in spec["asset"] or position == "stair_top" or falling or downed),
                            on_floor=downed)
        if column:
            root.rotation_euler.z += 0.32
            root.rotation_euler.x = 0.33
            root.rotation_euler.y = -0.24
        blade = sword(spec, rig)
        if walking:
            root.location = (0, 0, 0)
            root.rotation_euler = (0, 0, 0)
            path_at = step_path(scene, stair, root, objects, frames,
                               calibrate_walk(scene, rig, strip, fps))
        elif falling:
            for frame, step, lean in (
                (1, 17.4, 0), (first_fall, 17.4, 0),
                (mid, 16.55, 0.13), (end_fall, 12.1, 0.04), (frames, 12.1, 0.04),
            ):
                scene.frame_set(frame)
                level = place_actor(root, stair, step, down=True)
                root.rotation_euler.x = lean
                set_contact(root, objects, level)
                root.keyframe_insert(data_path="location", frame=frame)
                root.keyframe_insert(data_path="rotation_euler", frame=frame)
            for obj in [*objects, blade]:
                if obj is None or obj.type != "MESH":
                    continue
                for frame, hide in ((1, True), (fps, True), (fps + 1, False)):
                    obj.hide_render = hide
                    obj.keyframe_insert(data_path="hide_render", frame=frame)
            print(f"S5 Death_A source={strip.action_frame_start:.2f}..{strip.action_frame_end:.2f} "
                  f"scene={strip.frame_start:.2f}..{strip.frame_end:.2f}", flush=True)
        else:
            if clip == "Use_Item":
                render_frame = raised_frame(scene, rig, strip, mid)
            scene.frame_set(render_frame)
            set_contact(root, objects, level)
        if column and blade:
            bpy.context.view_layer.update()
            handle = blade.matrix_world.translation.copy()
            radial = Vector((handle.x, handle.y, 0)).normalized()
            target = radial * COLUMN_RADIUS
            target.z = handle.z + 0.45
            track_sword(blade, target, "Column contact")
            evaluated = blade.evaluated_get(bpy.context.evaluated_depsgraph_get())
            tip = max(evaluated.data.vertices, key=lambda v: v.co.z).co
            blade.scale.z *= (target - handle).length / (evaluated.matrix_world @ tip - handle).length
            bpy.context.view_layer.update()
            evaluated = blade.evaluated_get(bpy.context.evaluated_depsgraph_get())
            print(f"S4 blade-to-column={(evaluated.matrix_world @ tip - target).length:.3f}", flush=True)
        elif blade and clip == "Use_Item":
            track_sword(blade, root.location + stair.radial(indices[position]) * 1.15
                        - stair.travel(indices[position]) * 1.65 + Vector((0, 0, 1.47)),
                        "Open outer arc")
        elif blade and sid == "S4":
            track_sword(blade, root.location + stair.radial(indices[position]) * 1.8
                        + Vector((0, 0, 0.22)), "Resting outer blade")
        elif blade and sid == "S7":
            blade.rotation_euler.x += math.radians(22)

    scene.frame_set(render_frame)
    if sid == "S1":
        focus = stair.point(top, 1.29)
        focus.z -= 0.30
        eye = stair.point(top - 4.3, 2.32)
        eye.z = stair.floor(top) + 0.08
        cam = camera(scene, sid, 4.2, eye, focus)
        cam.data.type = "PERSP"
        cam.data.sensor_fit = "VERTICAL"
        cam.data.sensor_height = 32
        for frame, lens in ((1, 16.2), (frames, 17.8)):
            cam.data.lens = lens
            cam.data.keyframe_insert(data_path="lens", frame=frame)
    elif sid in {"S6", "S7"}:
        focus = Vector((0, 0, 2.42 if sid == "S6" else 3.23))
        radial = stair.radial(top - (6 if sid == "S6" else 3))
        eye = focus + radial * 9.0 + Vector((0, 0, 4.2 if sid == "S6" else 3.6))
        scale = 8.7 if sid == "S6" else 6.9
        cam = camera(scene, sid, scale, eye, focus)
        if sid == "S6":
            offset = cam.rotation_euler.to_quaternion() @ Vector((0.30, 0, 0))
            key_camera(cam, 1, eye + offset, focus + offset, 9.15)
            key_camera(cam, frames, eye + offset, focus + offset, 9.55)
    elif sid in {"S3", "S4"}:
        a, b = [actor[3].location.copy() for actor in actors]
        focus = (a + b) / 2 + Vector((0, 0, 0.62))
        radial_distance, tangent_distance, elevation, scale = (
            (4.0, 6.1, 1.15, 3.24) if sid == "S3" else (4.7, 4.7, 1.45, 3.12)
        )
        eye = focus + stair.radial(22.5) * radial_distance + stair.travel(22.5) * tangent_distance
        eye.z += elevation
        cam = camera(scene, sid, scale, eye, focus)
    elif sid == "S2":
        index = path_at(mid)
        focus = stair.point(index) + Vector((0, 0, 0.73))
        eye = focus + stair.radial(index) * 6 + stair.travel(index) * 2.5 + Vector((0, 0, 2.05))
        cam = camera(scene, sid, 3.65, eye, focus)
        for frame in range(1, frames + 1):
            index = path_at(frame)
            focus = stair.point(index) + Vector((0, 0, 0.60))
            late = max(0.0, min(1.0, (frame / frames - 0.54) / 0.32))
            focus = focus.lerp(stair.point(top) + Vector((0, 0, 0.56)), 0.50 * late)
            direction = stair.radial(index + 0.85 * late)
            eye = focus + direction * 6 + stair.travel(index) * 2.5 + Vector((0, 0, 2.05 - late))
            key_camera(cam, frame, eye, focus, 3.85 + 0.27 * late)
    else:
        center = stair.point(16)
        focus = center + Vector((0, 0, 0.39))
        eye = focus + stair.radial(16) * 5 - stair.travel(16) * 1.7 + Vector((0, 0, 1.65))
        cam = camera(scene, sid, 3.35, eye, focus)
        for frame, idx in ((fps + 1, 17.4), (mid, 16.55), (end_fall, 12.1), (frames, 12.1)):
            scene.frame_set(frame)
            points = bounds(actors[0][1])
            focus = Vector(tuple((min(v[i] for v in points) + max(v[i] for v in points)) / 2
                                 for i in range(3)))
            eye = focus + stair.radial(idx) * 5 - stair.travel(idx) * 1.7 + Vector((0, 0, 1.65))
            key_camera(cam, frame, eye, focus, 3.35)
        detail = stair.point(15, 1.57)
        eye = detail + stair.radial(15) * 3.0 - stair.travel(15) * 1.45 + Vector((0, 0, 0.8))
        detail_cam = camera(scene, "S5 Treads", 1.78, eye, detail)
        scene.timeline_markers.new("Tread detail", frame=1).camera = detail_cam
        scene.timeline_markers.new("Fall", frame=fps + 1).camera = cam

    scene.camera = cam
    scene.frame_set(render_frame)
    viewpoint = scene.camera.location.copy()
    castle_walls(viewpoint, stone, stair.heights[-1])
    light_center = Vector((0, 0, 3.6 if sid in {"S1", "S2", "S3", "S4", "S7"} else 2.5))
    xy = Vector((viewpoint.x, viewpoint.y, 0)).normalized()
    for label, offset, power, size, color in (
        ("Window key", xy * 3.7 + Vector((0, 0, 3.3)), 345, 3.4, (1, 0.96, 0.91)),
        ("Interior fill", Vector((-xy.y, xy.x, 1.0)) * 3.0, 180, 3.8, (0.93, 0.96, 1)),
        ("High rim", -xy * 3.0 + Vector((0, 0, 3.9)), 350, 3.0, (1, 0.95, 0.88)),
    ):
        add_light(label, light_center + offset, power, size)
        light = bpy.data.objects[label]
        light.data.color = color
        aim(light, light_center)
    if sid == "S1":
        scene.frame_set(frames)
        report(scene, "S1 endpoint", actors)
    if sid == "S5":
        heights = stair.heights
        print(f"S5 rises={heights[14]-heights[13]:.3f},"
              f"{heights[15]-heights[14]:.3f},{heights[16]-heights[15]:.3f} regular={RISE:.3f}", flush=True)
    scene.frame_set(render_frame)
    return scene, geometry, actors, render_frame


def mesh_check(geometry):
    graph = bpy.context.evaluated_depsgraph_get()
    for obj in geometry:
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        topology = bmesh.new()
        topology.from_mesh(mesh)
        assert all(edge.is_manifold for edge in topology.edges), obj.name
        assert all(face.calc_area() > 0 for face in topology.faces), obj.name
        assert topology.calc_volume(signed=True) > 0, obj.name
        topology.free()
        evaluated.to_mesh_clear()
    print(f"Mesh QA: {len(geometry)} closed, outward-facing components", flush=True)


def main():
    manifest = json.loads((HERE / "episode.json").read_text(encoding="utf-8"))
    timing = json.loads((HERE / "voice/timing.json").read_text(encoding="utf-8"))
    fps = manifest["fps"]
    seconds = {
        row["line_no"]: Fraction(row["samples"], row["sample_rate"]) for row in timing["lines"]
    }
    preview = HERE / "preview"
    preview.mkdir(exist_ok=True)
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for shot in manifest["shots"]:
        sid = shot["id"]
        if args and sid not in args:
            continue
        frames = math.ceil((seconds[shot["line_no"]] + Fraction(str(timing["gap_sec"]))) * fps)
        scene, geometry, actors, frame = shot_scene(shot, frames, fps, manifest["resolution_preview"])
        if sid in {"S1", "S5", "S7"}:
            mesh_check(geometry)
        renders = [(sid.lower(), frame)]
        if sid == "S2":
            renders.append(("s2b", round(frames * 0.82)))
        elif sid == "S5":
            renders.append(("s5a", fps // 2))
        for name, frame in renders:
            scene.frame_set(frame)
            if name != "s5a":
                report(scene, name, actors)
            scene.render.filepath = (preview / f"{name}.png").as_posix()
            start = perf_counter()
            bpy.ops.render.render(write_still=True)
            print(f"{name} f={frame}/{frames} rendered in {perf_counter()-start:.3f}s", flush=True)


if __name__ == "__main__":
    main()
