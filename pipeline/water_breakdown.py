"""Independent Cycles material passes and the horizontal breakdown transition."""
from pathlib import Path
import subprocess

import bpy


def create_materials(parts):
    wire = bpy.data.materials.new("Actual CAD triangles • wireframe")
    wire.use_nodes = True
    nodes, links = wire.node_tree.nodes, wire.node_tree.links
    output = nodes.get("Material Output")
    solid = nodes.get("Principled BSDF")
    solid.inputs["Base Color"].default_value = (.011, .022, .031, 1)
    solid.inputs["Roughness"].default_value = .8
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (.19, .58, .67, 1)
    emission.inputs["Strength"].default_value = .82
    edges = nodes.new("ShaderNodeWireframe")
    edges.use_pixel_size = True
    edges.inputs["Size"].default_value = .58
    mix = nodes.new("ShaderNodeMixShader")
    links.new(edges.outputs[0], mix.inputs[0])
    links.new(solid.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], output.inputs["Surface"])
    clay = bpy.data.materials.new("Neutral inspection clay")
    clay.use_nodes = True
    bsdf = clay.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (.43, .41, .38, 1)
    bsdf.inputs["Roughness"].default_value = .7
    return {
        "wire": tuple(wire for part in parts),
        "clay": tuple(clay for part in parts),
        "beauty": tuple(part.data.materials[0] for part in parts),
    }


def apply_stage(parts, materials, stage):
    for part, material in zip(parts, materials[stage], strict=True):
        if part.data.materials[0] != material:
            part.data.materials[0] = material


def stage_plan(frame):
    if frame < 165 or frame >= 300:
        return ("beauty",), None
    checkpoints = ((210, "wire", "clay"), (255, "clay", "beauty"))
    for cue, before, after in checkpoints:
        left, right = cue - 8, cue + 8
        if frame < left:
            return (before,), None
        if frame < right:
            return (before, after), (frame - left + .5) / (right - left)
    return ("beauty",), None


def compose_wipe(first, second, progress, out):
    if not 0 <= progress <= 1:
        raise ValueError("Wipe progress must be within 0–1")
    center = f"(W*{progress:.6f})"
    source = f"if(lt(X,{center}),B,A)"
    line = f"17300*max(0,1-abs(X-{center})/max(5,W*0.008))"
    # Blend in 16 bit RGB. The two inputs share the same pose and camera.
    graph = (
        "[0:v]format=gbrp16le[a];[1:v]format=gbrp16le[b];"
        f"[a][b]blend=all_expr='min(65535,{source}+{line})',format=rgb48be"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-filter_complex_threads", "1",
        "-i", str(Path(first)), "-i", str(Path(second)), "-filter_complex", graph,
        "-frames:v", "1", str(Path(out)),
    ], check=True, timeout=20)
