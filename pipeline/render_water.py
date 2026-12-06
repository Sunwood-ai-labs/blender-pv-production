"""Animate the verified Vanguard print-in-place assemblies in a water-stage PV."""
import json
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

import os

import scene_helpers as previous

SCALE = .022
DRAFT_MM = 11.04
FPS = 30
COUNT = 600
SHOTS = [
    (0, 90, 28, 58, 7.4, .23, .05, .30, 50),
    (90, 165, 151, 124, 4.45, .58, -1.09, .56, 64),
    (165, 300, 64, 99, 6.2, .68, .20, .58, 54),
    (300, 390, 77, 99, 8.15, .17, .0, .39, 52),
    (390, 465, 168, 153, 8.0, .43, -1.53, .18, 49),
    (465, 600, 55, 40, 10.1, .26, -.18, .43, 67),
]
PILOT = (54, 105, 118, 209, 340, 438, 552)


def empty(name, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def islands(mesh):
    parents = list(range(len(mesh.vertices)))

    def find(x):
        while parents[x] != x:
            parents[x] = parents[parents[x]]
            x = parents[x]
        return x

    for edge in mesh.edges:
        a, b = edge.vertices
        parents[find(a)] = find(b)
    parts = {}
    for v in mesh.vertices:
        parts.setdefault(find(v.index), []).append(v.index)
    return sorted(parts.values(), key=len, reverse=True)


def banded_plastic(datum):
    mat, shader = previous.surface("VANGUARD r00 · AMS pattern B", (.008, .071, .050), .30, .38)
    shader.inputs["Coat Roughness"].default_value = .22
    tree = mat.node_tree
    nodes, link = tree.nodes, tree.links.new
    coord = nodes.new("ShaderNodeTexCoord")
    coord.object = datum
    split = nodes.new("ShaderNodeSeparateXYZ")
    norm = nodes.new("ShaderNodeMath")
    norm.operation = "MULTIPLY"
    norm.inputs[1].default_value = 1 / (60 * SCALE)
    link(coord.outputs["Object"], split.inputs[0])
    link(split.outputs["Z"], norm.inputs[0])
    mapping = nodes.new("ShaderNodeValToRGB")
    mapping.color_ramp.interpolation = "CONSTANT"
    ramp = mapping.color_ramp
    ramp.elements.remove(ramp.elements[1])
    green, red, white = (.012, .092, .065, 1), (.36, .01, .028, 1), (.70, .67, .61, 1)
    ramp.elements[0].color = green
    for z, colour in ((21.5, red), (27, white), (40.5, red), (52.5, green), (55, white)):
        ramp.elements.new(z / 60).color = colour
    link(norm.outputs[0], mapping.inputs[0])
    link(mapping.outputs[0], shader.inputs["Base Color"])
    grain = nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 150
    grain.inputs["Detail"].default_value = 1
    link(coord.outputs["Object"], grain.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .09
    bump.inputs["Distance"].default_value = .003
    link(grain.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs[0], shader.inputs["Normal"])
    return mat


def make_vanguard():
    model = Path(os.environ["VANGUARD_CAD"])
    bpy.ops.wm.stl_import(filepath=str(model))
    selected = bpy.context.selected_objects
    if len(selected) != 1 or selected[0].type != "MESH":
        raise RuntimeError("Expected one imported Vanguard STL mesh")
    original = selected[0]
    mesh = original.data
    if len(mesh.polygons) != 109566:
        raise ValueError("Expected the 109,566-triangle Vanguard r00 STL")
    parts = islands(mesh)
    if len(parts) != 3:
        raise RuntimeError(f"Expected the three connected CAD bodies, got {[len(x) for x in parts]}")
    vertices = [tuple(v.co) for v in mesh.vertices]
    cx = (min(v[0] for v in vertices) + max(v[0] for v in vertices)) / 2
    hull = parts[0]
    aft, front = sorted(parts[1:], key=lambda o: sum(vertices[i][0] for i in o) / len(o))
    # Shaft coordinates in CAD, independent of an unweighted average of the STL vertices.
    pivots = ((cx, 0, 0), (-50, 0, 0), (14, 0, 0))
    part_names = ("Hull", "Six-blade hydraulic turbine", "Six-spoke radar turret")
    ship = empty("Vanguard · floating chassis")
    datum = empty("Original CAD material datum", ship)
    material = banded_plastic(datum)
    result, stats = [], []
    for name, part, pivot in zip(part_names, (hull, aft, front), pivots):
        px, py, pz = pivot
        local = [(SCALE * (vertices[i][0] - px), SCALE * (vertices[i][1] - py),
                  SCALE * (vertices[i][2] - pz)) for i in part]
        indices = {original_index: new_index for new_index, original_index in enumerate(part)}
        polygons = [tuple(indices[v] for v in f.vertices) for f in mesh.polygons if f.vertices[0] in indices]
        geometry = bpy.data.meshes.new(name)
        geometry.from_pydata(local, [], polygons)
        geometry.update()
        actor = bpy.data.objects.new(name, geometry)
        bpy.context.collection.objects.link(actor)
        actor.parent = ship
        actor.location = ((px - cx) * SCALE, py * SCALE, pz * SCALE)
        for poly in geometry.polygons:
            poly.use_smooth = True
        modifier = actor.modifiers.new("Preserve sharp CAD detail", "EDGE_SPLIT")
        modifier.split_angle = math.radians(34)
        geometry.materials.append(material)
        result.append(actor)
        stats.append({"part": name, "pivot_mm": pivot, "vertices": len(part), "triangles": len(polygons)})
    bpy.data.objects.remove(original)
    print("CAD_BODIES " + json.dumps(stats), flush=True)
    return ship, result[1], result[2], stats


def water_material():
    mat, shader = previous.surface("Harbour water · blue green", (.008, .052, .060), .18, .02)
    shader.inputs["IOR"].default_value = 1.333
    shader.inputs["Transmission Weight"].default_value = .15
    tree = mat.node_tree
    nodes, link = tree.nodes, tree.links.new
    coordinates = nodes.new("ShaderNodeTexCoord")
    foam = nodes.new("ShaderNodeAttribute")
    foam.attribute_name = "wake_foam"
    normal = nodes.new("ShaderNodeBump")
    normal.inputs["Strength"].default_value = .33
    normal.inputs["Distance"].default_value = .037
    ripples = nodes.new("ShaderNodeTexNoise")
    ripples.noise_dimensions = "4D"
    ripples.inputs["Scale"].default_value = 9.1
    ripples.inputs["Detail"].default_value = 2.2
    ripples.inputs["Roughness"].default_value = .5
    link(coordinates.outputs["Object"], ripples.inputs["Vector"])
    link(ripples.outputs["Fac"], normal.inputs["Height"])
    link(normal.outputs[0], shader.inputs["Normal"])
    base = nodes.new("ShaderNodeMixRGB")
    base.inputs[1].default_value = (.003, .025, .038, 1)
    base.inputs[2].default_value = (.013, .089, .100, 1)
    link(ripples.outputs["Fac"], base.inputs[0])
    crest = nodes.new("ShaderNodeMixRGB")
    crest.inputs[2].default_value = (.36, .72, .70, 1)
    link(foam.outputs["Fac"], crest.inputs[0])
    link(base.outputs[0], crest.inputs[1])
    link(crest.outputs[0], shader.inputs["Base Color"])
    mix_roughness = nodes.new("ShaderNodeMapRange")
    mix_roughness.inputs["To Min"].default_value = .185
    mix_roughness.inputs["To Max"].default_value = .38
    link(foam.outputs["Fac"], mix_roughness.inputs["Value"])
    link(mix_roughness.outputs[0], shader.inputs["Roughness"])
    return mat, ripples.inputs["W"]


def water_surface():
    xs = np.r_[[-325, -150, -72, -40], np.linspace(-24, -8, 30), np.linspace(-7.85, 3.8, 143),
               np.linspace(4, 20, 27), [33, 60, 120, 325]].astype(np.float32)
    ys = np.r_[[-325, -150, -72, -40], np.linspace(-11, -3, 20), np.linspace(-2.9, 2.9, 100),
               np.linspace(3, 11, 20), [40, 72, 150, 325]].astype(np.float32)
    nx, ny = len(xs), len(ys)
    x, y = np.meshgrid(xs, ys)
    points = np.column_stack((x.ravel(), y.ravel(), np.zeros(x.size, np.float32)))
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i)
             for j in range(ny - 1) for i in range(nx - 1)]
    mesh = bpy.data.meshes.new("Displaced water with per-vertex foam")
    mesh.from_pydata(points.tolist(), [], faces)
    mesh.update()
    for face in mesh.polygons:
        face.use_smooth = True
    foam = mesh.attributes.new(name="wake_foam", type="FLOAT", domain="POINT")
    obj = bpy.data.objects.new("Water surface and moving wake", mesh)
    bpy.context.collection.objects.link(obj)
    mat, phase = water_material()
    mesh.materials.append(mat)
    return obj, points, phase


def mechanism_water(ship):
    """Show the designed funnel-to-turbine flow in the macro demonstration."""
    material, bsdf = previous.surface("Moving water in the drive", (.18, .58, .66), .095)
    bsdf.inputs["IOR"].default_value = 1.333
    bsdf.inputs["Transmission Weight"].default_value = .72
    bsdf.inputs["Emission Color"].default_value = (.05, .20, .24, 1)
    bsdf.inputs["Emission Strength"].default_value = .12

    def stream(name, coordinates, radius):
        curve = bpy.data.curves.new(name, "CURVE")
        curve.dimensions = "3D"
        curve.resolution_u = 8
        curve.bevel_resolution = 2
        line = curve.splines.new("BEZIER")
        line.bezier_points.add(len(coordinates) - 1)
        for point, (x, y, z) in zip(line.bezier_points, coordinates):
            point.co = ((x - 5.25) * SCALE, y * SCALE, z * SCALE)
            point.handle_left_type = point.handle_right_type = "AUTO"
        actor = bpy.data.objects.new(name, curve)
        bpy.context.collection.objects.link(actor)
        actor.parent = ship
        curve.materials.append(material)
        return curve, radius

    pour = stream("Water poured into the existing funnel",
                  ((-18, 0, 92), (-17.4, .5, 78), (-18.2, -.2, 65), (-18, 0, 54)), .037)
    jet = stream("Water exiting the CAD nozzle toward the six blades",
                 ((-35.5, 0, 21.5), (-39.5, 0, 21.2), (-44, 1.1, 20.4), (-49, 3, 19)), .031)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
    template = bpy.context.object
    drop_mesh = template.data
    drop_mesh.materials.append(material)
    for polygon in drop_mesh.polygons:
        polygon.use_smooth = True
    template.parent = ship
    drops = [template]
    for _ in range(8):
        drop = bpy.data.objects.new("Turbine spray droplet", drop_mesh)
        bpy.context.collection.objects.link(drop)
        drop.parent = ship
        drops.append(drop)
    return (pour, jet), drops


def impulse_age(t, start):
    elapsed = max(0, t - start)
    return elapsed - .42 * (1 - math.exp(-elapsed / .42))


def show_drive(effect, time):
    streams, drops = effect
    for (curve, radius), begin, end in zip(streams, (3.12, 3.29), (5.25, 5.42)):
        strength = max(0, min(1, (time - begin) * 9, (end - time) * 9))
        curve.bevel_depth = radius * strength * (.85 + .15 * math.sin(time * 41))
        curve.bevel_factor_end = max(.001, min(1, (time - begin) * 6))
        for i, point in enumerate(curve.splines[0].bezier_points):
            point.radius = .86 + .23 * math.sin(time * 32 - 2.21 * i)
    for i, drop in enumerate(drops):
        phase = (time * 3.2 + i / len(drops)) % 1
        theta = i * 2.39996
        width = .035 + .125 * phase
        drop.location = ((-50 - 5.25) * SCALE + width * math.cos(theta),
                         width * math.sin(theta), (27.8 + 7.0 * math.sin(math.pi * phase)) * SCALE)
        active = 3.36 < time < 5.42
        size = (.011 + (i % 3) * .004) * math.sin(math.pi * phase) if active else .0001
        drop.scale = (size, size, size * 1.35)


def update_water(water, t, location, drive):
    obj, points, phase = water
    x, y = points[:, 0], points[:, 1]
    gx, gy = x + location.x, y + location.y
    wind = (.028 * np.sin(3.4 * gx + 2.2 * gy - 2.3 * t)
            + .018 * np.sin(-4.1 * gx + 4.4 * gy - 3.0 * t)
            + .012 * np.sin(7.7 * gx + 1.5 * gy + 3.7 * t))
    wind *= 1 / (1 + ((x ** 2 + y ** 2) / 730) ** 2)
    astern = np.maximum(0, -x - .95)
    gate = np.clip((-x - .78) * 3.5, 0, 1)
    trail = gate * np.exp(-astern * .19)
    lateral = .57 + .275 * astern
    arm = np.exp(-((np.abs(y) - lateral) / (.17 + .022 * astern)) ** 2)
    waves = np.sin(9.9 * astern - 4.3 * t + np.abs(y) * 1.25)
    inner = np.exp(-(y / (.18 + .090 * astern)) ** 2)
    streak = .55 + .45 * np.sin(5.1 * astern - 4.95 * t + np.sin(6 * y) * 2)
    bow = np.exp(-((x - (1.66 - .48 * np.abs(y))) / .13) ** 2 - ((np.abs(y) - .69) / .54) ** 2)
    wake = drive * (.07 * arm * trail * waves + .044 * bow + .024 * inner * trail * waves)
    foam_values = drive * (.72 * arm * trail * np.maximum(0, waves) ** 3
                           + .52 * inner * trail * streak ** 2 + .53 * bow)
    points[:, 2] = wind + wake
    obj.location.x, obj.location.y = location.x, location.y
    obj.data.vertices.foreach_set("co", np.ascontiguousarray(points, np.float32).ravel())
    obj.data.update()
    # Blender may invalidate an attribute handle when geometry is updated.
    obj.data.attributes["wake_foam"].data.foreach_set("value", np.ascontiguousarray(np.clip(foam_values, 0, .83), np.float32))
    phase.default_value = t * .48


def configure(args):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.use_persistent_data = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.refresh_devices()
    devices = [device for device in prefs.devices if device.type == "CUDA" and args.gpu in device.name]
    if not devices:
        raise RuntimeError(f"CUDA GPU {args.gpu} not available")
    for device in prefs.devices:
        device.use = device in devices
    scene.cycles.device = "GPU"
    scene.cycles.samples = args.samples
    scene.cycles.adaptive_threshold = .10
    scene.cycles.adaptive_min_samples = 6
    scene.cycles.max_bounces = 5
    scene.cycles.transmission_bounces = 2
    scene.cycles.use_light_tree = True
    scene.cycles.use_denoising = True
    scene.cycles.denoising_use_gpu = True
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 50 if args.preview else 100
    scene.render.fps = FPS
    previous.set_delivery_range()
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "16"
    scene.render.image_settings.compression = 15
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (.125, .27, .40, 1)
    background.inputs["Strength"].default_value = .39
    ship, turbine, radar, stats = make_vanguard()
    water = water_surface()
    drive_effect = mechanism_water(ship)
    bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, -.49))
    sea_bottom = bpy.context.object
    sea_bottom.name = "Deep water backing"
    sea_bottom.data.materials.append(previous.surface("Depth", (.004, .024, .031), .52)[0])
    sky = empty("Reflecting sky cards")
    boxes = [
        ("Overcast key", (1, -3.8, 7.6), (0, 0, 0), 895, 8.5, 6.2, (.82, .92, 1)),
        ("Amber horizon", (-2.5, 5.4, 3.1), (-.65, 0, .1), 490, 8, 1.65, (1, .67, .43)),
        ("Teal water card", (5.5, 5.2, 3.8), (0, 0, 0), 330, 6, 2, (.26, .65, 1)),
        ("Close forward fill", (4.5, -2.6, 4.0), (0, 0, .27), 215, 4.0, 2.1, (.78, .95, 1)),
    ]
    for vals in boxes:
        light = previous.area(*vals)
        light.parent = sky
    bpy.ops.object.camera_add()
    camera = bpy.context.object
    camera.name = "Waterline tracking camera"
    focus = empty("Moving product focus")
    camera.data.dof.focus_object = focus
    camera.data.clip_end = 350
    scene.camera = camera
    return scene, ship, turbine, radar, water, sky, camera, focus, drive_effect, stats


def pose(context, frame):
    _, ship, turbine, radar, water, sky, camera, focus, drive_effect, _ = context
    start, end, angle0, angle1, dist, elev, aim_x, aim_z, lens = next(
        shot for shot in SHOTS if shot[0] <= frame < shot[1])
    t = frame / FPS
    blend = (frame - start) / (end - start - 1)
    eased = blend * blend * (3 - 2 * blend)
    drive = .67 + .26 * min(1, t / 4)
    ship.location = Vector((.83 * t - 7, .08 * math.sin(t * .77),
                            -DRAFT_MM * SCALE + .033 * math.sin(t * 3.4)))
    ship.rotation_euler = (.018 * math.sin(t * 3.9), .018 * math.sin(t * 2.9 + 1), .038 * math.cos(t * .77))
    # The CAD provides both vertical revolute joints; these angles are an animation cue.
    turbine.rotation_euler.z = .67 * t + 2.3 * (impulse_age(t, 3.29) - impulse_age(t, 5.42))
    radar.rotation_euler.z = -.56 * t
    show_drive(drive_effect, t)
    update_water(water, t, ship.location, drive)
    sky.location.x = .66 * ship.location.x
    angle = math.radians(angle0 + (angle1 - angle0) * eased)
    if start == 465:
        dist += 1.25 * eased
    target = Vector((ship.location.x + aim_x, ship.location.y, aim_z))
    camera.location = target + Vector((math.cos(angle) * dist, -math.sin(angle) * dist, elev * dist))
    camera.data.lens = lens
    camera.data.shift_x = -.14 * eased if start == 465 else 0
    camera.data.dof.use_dof = start in (90, 165, 465)
    camera.data.dof.aperture_fstop = 5.6 if start == 90 else 8.5
    focus.location = target
    previous.aim(camera, target)
    return {"frame": frame, "time": t, "ship_x": ship.location.x, "draft_mm": DRAFT_MM,
            "turbine_radians": turbine.rotation_euler.z, "radar_radians": radar.rotation_euler.z,
            "visual_water_into_funnel": 3.12 < t < 5.25, "visible_nozzle_flow": 3.29 < t < 5.42,
            "drive": drive}
