"""Restore the author's shot and lighting plan on the existing floating Vanguard."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import sys
from types import SimpleNamespace

import bpy
from bpy_extras import anim_utils
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import render_water as water
from water_breakdown import apply_stage, compose_wipe, create_materials, stage_plan

FRAME_COUNT = 600
CUTS = (0, 90, 165, 300, 390, 465, 600)
PILOT = (25, 66, 117, 180, 210, 232, 255, 277, 338, 424, 552)
FRONT_CUE = 60
REAR_CUE = 405


def shot_at(i):
    return next(index for index, end in enumerate(CUTS[1:]) if i < end)


def key(obj, frame, *, rotate=True):
    obj.keyframe_insert(data_path="location", frame=frame + 1)
    if rotate:
        obj.keyframe_insert(data_path="rotation_euler", frame=frame + 1)


def linear_keys(obj):
    animation = obj.animation_data
    if not animation or not animation.action:
        return
    bag = anim_utils.action_get_channelbag_for_slot(animation.action, animation.action_slot)
    if bag:
        for curve in bag.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = "LINEAR"


def light_rig(scene, ship, parts):
    rig = water.empty("External studio lighting rig", ship)
    source = water.previous.area
    receivers = bpy.data.collections.new("Light-linked Vanguard product")
    scene.collection.children.link(receivers)
    for part in parts:
        receivers.objects.link(part)

    def make(name, pos, target, power, size, width, tint, linked=False, parent=rig):
        light = source(name, pos, target, power, size, width, tint)
        light.parent = parent
        if linked:
            light.light_linking.receiver_collection = receivers
        return light

    key_light = make("01 Large overhead soft key", (0, -.7, 5.8), (0, 0, .4), 430, 5.4, 3.3, (.92, .96, 1))
    left = make("02 Port strip light", (-.35, -3.1, 2.2), (0, 0, .65), 255, 4.3, .34, (.69, .83, 1), True)
    right = make("03 Starboard strip light", (.1, 3.0, 2.2), (0, 0, .65), 230, 4.3, .32, (.69, .85, 1), True)
    rim = make("04 Aft edge light", (-3.35, 1.5, 2.3), (-.35, 0, .6), 215, 2.5, .36, (1, .80, .64), True)
    scan = make("05 Moving lateral light sweep", (0, 0, 2.9), (0, 0, .5), 0, .30, 3.0, (.82, .94, 1), True, parent=None)
    # User-approved studio cues located outside the CAD envelope.
    front = make("06 Forward white studio cue", (2.68, -.25, .85), (1.37, 0, .50), 0, .55, .18, (.88, .96, 1))
    rear = make("07 Aft red studio cue", (-2.67, .15, .9), (-1.30, 0, .5), 0, .64, .28, (1, .05, .07))
    return key_light, left, right, rim, scan, front, rear


def setup(args):
    ctx = water.configure(SimpleNamespace(gpu=args.gpu, samples=128, preview=args.preview))
    scene, ship, turbine, radar, surface, old_rig, base_camera, old_focus, fx, stats = ctx
    for old in old_rig.children:
        old.hide_render = True
    hull = bpy.data.objects["Hull"]
    parts = (hull, turbine, radar)
    lights = light_rig(scene, ship, parts)
    camera_plan = []
    for i in range(6):
        view = base_camera.copy()
        view.data = base_camera.data.copy()
        view.name = f"Author shot {i + 1:02}"
        scene.collection.objects.link(view)
        target = water.empty(f"Author shot {i + 1:02} focus")
        view.data.dof.focus_object = target
        camera_plan.append((view, target))

    scene.cycles.use_adaptive_sampling = False
    scene.cycles.samples = 128
    scene.render.use_motion_blur = True
    scene.render.motion_blur_position = "START"
    scene.render.motion_blur_shutter = .32
    scene.render.image_settings.color_depth = "16"
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (.035, .058, .080, 1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .17
    bed_shader = bpy.data.objects["Deep water backing"].data.materials[0].node_tree.nodes.get("Principled BSDF")
    bed_shader.inputs["Base Color"].default_value = (.0035, .004, .005, 1)
    bed_shader.inputs["Roughness"].default_value = .44
    scene.render.fps = 30

    # Bake real subframe transforms for Cycles motion blur. Separate cameras
    # extend their first/last pose outside their own ranges, preventing cut bleed.
    update_water, show_drive = water.update_water, water.show_drive
    water.update_water = lambda *unused: None
    water.show_drive = lambda *unused: None
    try:
        for index in range(FRAME_COUNT):
            water.pose(ctx, index)
            i = shot_at(index)
            t = index / 30
            shift = -.83 * min(4.5, max(0, t - 5.5))
            ship.location.x += shift
            camera, focus = camera_plan[i]
            camera.location = base_camera.location + Vector((shift, 0, 0))
            camera.rotation_euler = base_camera.rotation_euler
            focus.location = old_focus.location + Vector((shift, 0, 0))
            camera.data.lens = 70 if i == 1 else base_camera.data.lens
            camera.data.shift_x = base_camera.data.shift_x
            camera.data.dof.use_dof = base_camera.data.dof.use_dof

            if i == 2:
                anchor_x = .83 * 5.5 - 7
                focus.location = (anchor_x, 0, .44)
                camera.location = (anchor_x + 5.56, -5.05, 3.72)
                camera.data.lens = 52
                camera.data.dof.use_dof = False
                water.previous.aim(camera, focus.location)
            key(ship, index)
            key(turbine, index)
            key(radar, index)
            key(camera, index)
            key(focus, index, rotate=False)
            camera.data.keyframe_insert(data_path="shift_x", frame=index + 1)
    finally:
        water.update_water = update_water
        water.show_drive = show_drive
    for obj in (ship, turbine, radar, *(item for pair in camera_plan for item in pair)):
        linear_keys(obj)
    for camera, _ in camera_plan:
        linear_keys(camera.data)

    materials = create_materials(parts)
    return scene, ship, parts, lights, camera_plan, surface, fx, materials


def illuminate(lights, camera, ship, frame):
    key, left, right, rim, scanner, front, rear = lights
    t = frame / 30
    progress = min(1, t / 3)
    intensity = .022 + .82 * progress**2 if frame < 90 else 1
    for light, base_energy in zip((key, left, right, rim), (430, 255, 230, 215)):
        light.data.energy = base_energy * intensity
    right_side = camera.rotation_euler.to_quaternion() @ Vector((1, 0, 0))
    scanner.location = ship.location + right_side * (4.5 * progress - 2.25) + Vector((0, 0, 3.5))
    water.previous.aim(scanner, scanner.location - Vector((0, 0, 3)))
    scanner.data.energy = 780 * math.sin(math.pi * progress)**2 if 0 < frame < 90 else 0
    front.data.energy = 148 * min(1, (frame - FRONT_CUE + 1) / 4) if FRONT_CUE <= frame < 90 else 0
    rear.data.energy = 105 * min(1, (frame - REAR_CUE + 1) / 4) if REAR_CUE <= frame < 465 else 0


def render_one(scene, path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    if not path.is_file():
        raise RuntimeError(f"Blender did not save {path.name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cad", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--gpu", default="4090")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--end", type=int, default=600)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--frames", type=int, nargs="+")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if not args.cad.is_file():
        parser.error("CAD path is not a file")
    if not 0 <= args.start < args.end <= FRAME_COUNT:
        parser.error("Expected 0 <= start < end <= 600")
    if args.frames and any(not 0 <= frame < FRAME_COUNT for frame in args.frames):
        parser.error("Frame indices must be within 0–599")
    os.environ["VANGUARD_CAD"] = str(args.cad.resolve())
    scene, ship, parts, lights, camera_plan, surface, fx, materials = setup(args)
    folder = args.out.resolve() / ("preview" if args.preview else "frames")
    folder.mkdir(parents=True, exist_ok=True)
    staging = folder / "passes"
    staging.mkdir(exist_ok=True)
    sequence = args.frames or (PILOT if args.preview else range(args.start, args.end))
    for i in sequence:
        frame = folder / f"frame-{i:04}.png"
        if frame.exists() and not args.preview:
            continue
        scene.frame_set(i + 1)
        shot = shot_at(i)
        scene.camera = camera_plan[shot][0]
        scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .105 if shot == 1 else .17
        t = i / 30
        water.show_drive(fx, t)
        water.update_water(surface, t, ship.location, .32 if shot == 2 else .67 + .26 * min(1, t / 4))
        illuminate(lights, scene.camera, ship, i)
        stages, progress = stage_plan(i)
        paths = []
        for stage in stages:
            apply_stage(parts, materials, stage)
            path = staging / f"{i:04}-{stage}.png"
            render_one(scene, path)
            paths.append(path)
        temporary = frame.with_suffix(".partial.png")
        if len(paths) == 2:
            compose_wipe(paths[0], paths[1], progress, temporary)
        else:
            paths[0].replace(temporary)
        temporary.replace(frame)
        print(f"FRAME {i:04} {'+'.join(stages)} {frame}", flush=True)
    verdict = {
        "mode": "preview" if args.preview else "production",
        "fps": 30, "frames": 600, "samples": scene.cycles.samples, "adaptive_sampling": False,
        "denoising": scene.cycles.use_denoising, "motion_blur": scene.render.use_motion_blur,
        "shutter": scene.render.motion_blur_shutter, "camera_cuts": CUTS,
        "front_lighting_cue_frame": FRONT_CUE, "rear_lighting_cue_frame": REAR_CUE,
        "linked_strip_and_rim_count": sum(item.light_linking.receiver_collection is not None for item in lights[1:4]),
    }
    report = args.out.resolve() / ("preview-settings.json" if args.preview else f"render-settings-{args.start:03}-{args.end:03}.json")
    report.write_text(json.dumps(verdict, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
