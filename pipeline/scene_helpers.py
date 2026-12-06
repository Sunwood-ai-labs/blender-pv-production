"""Blender lighting and material utilities used by the Vanguard scene."""
import bpy
from mathutils import Vector


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def surface(name, color, roughness, coat=0):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Coat Weight"].default_value = coat
    return material, bsdf


def area(name, location, target, power, size, width, tint):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.name = name
    light.data.shape = "RECTANGLE"
    light.data.energy = power
    light.data.size, light.data.size_y = size, width
    light.data.color = tint
    aim(light, target)
    return light


def set_delivery_range():
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 600
