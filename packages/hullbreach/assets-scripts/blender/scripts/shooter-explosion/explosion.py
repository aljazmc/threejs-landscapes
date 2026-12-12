import math
import os
import random

import bmesh
import bpy
import numpy
from mathutils import Vector

# The grenade's explosion: 16 frames of 128x128 pixels (4 rows of 4) for a
# billboard 6 m across. A white flash, then a cluster of turbulent fireballs
# (Cycles volumes) swelling orange and rolling up into dark smoke, while
# sparks and debris fly out and a shockwave ring races along the floor.
SIZE = 128
FRAMES = 16
METERS = 6.0


# --- helpers ---------------------------------------------------------------

class Sheet:
    """Sprite sheet of equally sized cells. Each cell is a function posing
    the scene for that frame (or None for an empty cell). post, if given,
    changes the rendered RGBA canvas (rows top down) before it is saved."""

    def __init__(self, width, height, rows, post=None):
        self.width = width
        self.height = height
        self.rows = rows
        self.post = post


def color(hex_color, alpha=1.0):
    """Hex sRGB to the linear RGBA that node sockets expect."""
    def linear(channel):
        channel /= 255
        if channel <= 0.04045:
            return channel / 12.92
        return ((channel + 0.055) / 1.055) ** 2.4
    return tuple(linear(int(hex_color[i:i + 2], 16)) for i in (1, 3, 5)) + (alpha,)


def clear_scene():
    for collection in (bpy.data.objects, bpy.data.meshes, bpy.data.materials,
                       bpy.data.cameras, bpy.data.lights, bpy.data.curves,
                       bpy.data.images):
        for block in list(collection):
            collection.remove(block)


def setup_scene(samples=48, transparent=True, sun=True):
    """Cycles, so the sprites carry soft edges in the alpha channel."""
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = samples > 64
    scene.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
    scene.cycles.filter_width = 1.2
    scene.cycles.max_bounces = 4
    scene.render.film_transparent = transparent
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    add_world()
    if sun:
        add_sun()
    return scene


def add_world(hex_color="#283050", strength=0.6):
    world = bpy.data.worlds.new("Sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = color(hex_color)
    background.inputs["Strength"].default_value = strength
    return world


def add_sun(energy=3.0, rotation=(50, 0, -30)):
    light = bpy.data.lights.new("Sun", 'SUN')
    light.energy = energy
    light.angle = math.radians(8)
    light.color = color("#e8f0ff")[:3]
    sun = bpy.data.objects.new("Sun", light)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = [math.radians(angle) for angle in rotation]
    return sun


def front_camera(width, height, pixels_per_meter, location=(0, -20, 0),
                 rotation=(90, 0, 0)):
    """Orthographic camera looking along +Y (by default) at the XZ plane,
    rendering width x height pixels with pixels_per_meter."""
    scene = bpy.context.scene
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    camera = new_object("Camera", bpy.data.cameras.new("Camera"),
                        location=location, rotation=rotation)
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = max(width, height) / pixels_per_meter
    camera.data.clip_start = 0.1
    camera.data.clip_end = 200
    scene.camera = camera
    return camera


def material(name, hex_color, roughness=0.7, metallic=0.0, emission=0.0):
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat["hex"] = hex_color
    mat["glow"] = emission > 0
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = color(hex_color)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    if emission:
        shader.inputs["Emission Color"].default_value = color(hex_color)
        shader.inputs["Emission Strength"].default_value = emission
    return mat


def node(tree, kind, inputs=(), **properties):
    """Inputs are (socket, value) pairs; a value that is a socket gets
    linked, anything else becomes the socket's default value."""
    new = tree.nodes.new(kind)
    for name, value in properties.items():
        setattr(new, name, value)
    for socket, value in inputs:
        socket = new.inputs[socket]
        if isinstance(value, bpy.types.NodeSocket):
            tree.links.new(value, socket)
        else:
            socket.default_value = value
    return new


def emission_material(name, hex_color, strength=1.0):
    """Pure light, for the glowing parts of images."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.remove(tree.nodes["Principled BSDF"])
    emit = node(tree, "ShaderNodeEmission", [("Color", color(hex_color)),
                                             ("Strength", strength)])
    tree.links.new(emit.outputs[0], tree.nodes["Material Output"].inputs[0])
    return mat


def new_object(name, data=None, parent=None, location=(0, 0, 0),
               rotation=(0, 0, 0), scale=(1, 1, 1), mat=None):
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    obj.rotation_euler = [math.radians(angle) for angle in rotation]
    obj.scale = scale
    if mat is not None:
        data.materials.append(mat)
    return obj


def mesh_from(name, build, smooth=False):
    bm = bmesh.new()
    build(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        mesh.shade_smooth()
    return mesh


def box(name, size, mat, parent=None, location=(0, 0, 0), rotation=(0, 0, 0),
        bevel=0.0):
    def build(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        if bevel:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2,
                            affect='EDGES')
    return new_object(name, mesh_from(name, build), parent, location,
                      rotation, mat=mat)


def sphere(name, radius, mat, parent=None, location=(0, 0, 0),
           scale=(1, 1, 1), rotation=(0, 0, 0), subdivisions=2):
    def build(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=subdivisions,
                                   radius=radius)
    return new_object(name, mesh_from(name, build, True), parent, location,
                      rotation, scale, mat)


def torus(name, radius, thickness, mat, parent=None, location=(0, 0, 0),
          rotation=(0, 0, 0), segments=24, sides=8):
    """Ring lying in the XY plane."""
    def build(bm):
        rings = []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            center = Vector((math.cos(a) * radius, math.sin(a) * radius, 0))
            out = Vector((math.cos(a), math.sin(a), 0))
            rings.append([bm.verts.new(center + thickness * (math.cos(b) * out
                                                             + Vector((0, 0, math.sin(b)))))
                          for b in (2 * math.pi * j / sides for j in range(sides))])
        for i in range(segments):
            ring, following = rings[i], rings[(i + 1) % segments]
            for j in range(sides):
                k = (j + 1) % sides
                bm.faces.new((ring[j], ring[k], following[k], following[j]))
    return new_object(name, mesh_from(name, build, True), parent, location,
                      rotation, mat=mat)


def blur(image, radius):
    """Gaussian-like blur of a float image (three box blurs per axis)."""
    out = image.astype(numpy.float32)
    size = max(1, int(radius))
    for axis in (0, 1):
        for _ in range(3):
            pad = [(0, 0)] * out.ndim
            pad[axis] = (size, size)
            padded = numpy.pad(out, pad, mode='constant')
            total = numpy.cumsum(padded, axis=axis, dtype=numpy.float64)
            total = numpy.insert(total, 0, 0, axis=axis)
            high = numpy.take(total, range(2 * size + 1, total.shape[axis]), axis=axis)
            low = numpy.take(total, range(0, total.shape[axis] - 2 * size - 1), axis=axis)
            out = ((high - low) / (2 * size + 1)).astype(numpy.float32)
    return out


def glow(canvas, cell_w, cell_h, radius=6, strength=1.2):
    """Neon halo: the bright pixels of each cell, blurred, put under it."""
    out = canvas.copy()
    for y in range(0, canvas.shape[0], cell_h):
        for x in range(0, canvas.shape[1], cell_w):
            cell = canvas[y:y + cell_h, x:x + cell_w]
            light = cell[..., :3] * cell[..., 3:4]
            bright = numpy.clip(light - 0.35, 0, None) * 1.6
            halo = blur(bright, radius) * strength
            halo_alpha = numpy.clip(halo.max(axis=2, keepdims=True), 0, 1)
            alpha = cell[..., 3:4]
            color = cell[..., :3] * alpha + halo * (1 - alpha)
            new_alpha = alpha + halo_alpha * (1 - alpha)
            out[y:y + cell_h, x:x + cell_w, :3] = numpy.clip(
                color / numpy.maximum(new_alpha, 1e-4), 0, 1)
            out[y:y + cell_h, x:x + cell_w, 3:4] = new_alpha
    return out


# --- explosion -------------------------------------------------------------

def fireball_material():
    mat = bpy.data.materials.new("Fireball")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.remove(tree.nodes["Principled BSDF"])
    output = tree.nodes["Material Output"]
    coordinates = node(tree, "ShaderNodeTexCoord").outputs["Object"]
    turbulence = node(tree, "ShaderNodeTexNoise",
                      [("Vector", coordinates), ("Scale", 1.7), ("Detail", 10.0),
                       ("Roughness", 0.65), ("Distortion", 0.4)], noise_dimensions='4D')
    radius = node(tree, "ShaderNodeVectorMath", [(0, coordinates)],
                  operation='LENGTH').outputs["Value"]
    falloff = node(tree, "ShaderNodeMapRange", [("Value", radius), ("From Min", 0.35),
                                                ("From Max", 1.0), ("To Min", 1.0),
                                                ("To Max", 0.0)]).outputs["Result"]
    shape = node(tree, "ShaderNodeMath", [(0, turbulence.outputs["Fac"]), (1, falloff)],
                 operation='MULTIPLY').outputs[0]
    density = node(tree, "ShaderNodeMapRange", [("Value", shape), ("From Min", 0.12),
                                                ("From Max", 0.4), ("To Min", 0.0),
                                                ("To Max", 1.0)])
    density_scale = node(tree, "ShaderNodeMath", [(0, density.outputs["Result"]), (1, 30.0)],
                         operation='MULTIPLY')
    heat = node(tree, "ShaderNodeMath", [(0, shape), (1, 1.0)], operation='MULTIPLY')
    ramp = node(tree, "ShaderNodeValToRGB", [("Fac", heat.outputs[0])])
    elements = ramp.color_ramp.elements
    elements[0].position = 0.2
    elements[0].color = color("#200806")
    elements[1].position = 0.75
    elements[1].color = color("#fff4c0")
    for position, hex_color in ((0.35, "#c02a08"), (0.5, "#ff7a14"), (0.62, "#ffc23a")):
        element = elements.new(position)
        element.color = color(hex_color)
    volume = node(tree, "ShaderNodeVolumePrincipled",
                  [("Density", density_scale.outputs[0]), ("Color", color("#2a2420")),
                   ("Emission Color", ramp.outputs["Color"])])
    tree.links.new(volume.outputs[0], output.inputs["Volume"])
    mat["turbulence"] = turbulence.name
    mat["heat"] = heat.name
    mat["volume"] = volume.name
    return mat


def explosion():
    clear_scene()
    scene = setup_scene(samples=24)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.3
    scene.cycles.volume_step_rate = 1.0
    front_camera(SIZE, SIZE, SIZE / METERS, location=(0, -20, 0))

    mat = fireball_material()
    rng = random.Random(5)
    balls = []
    for index in range(7):
        ball = sphere(f"Fireball {index}", 1.0, None, subdivisions=3)
        ball.data.materials.append(mat)
        offset = (0, 0, 0) if index == 0 else (rng.uniform(-0.55, 0.55),
                                               rng.uniform(-0.3, 0.3),
                                               rng.uniform(-0.3, 0.6))
        balls.append((ball, offset, 1.0 if index == 0 else rng.uniform(0.5, 0.75),
                      rng.uniform(0.8, 1.3)))
    flash = sphere("Flash", 1.0, emission_material("Flash", "#fffbe8", 30.0), subdivisions=2)
    tree = mat.node_tree
    turbulence = tree.nodes[mat["turbulence"]]
    heat = tree.nodes[mat["heat"]]
    volume = tree.nodes[mat["volume"]]

    spark_mat = emission_material("Spark", "#ffd890", 12.0)
    sparks = []
    for index in range(26):
        direction = (rng.uniform(-1, 1), rng.uniform(-0.6, 0.2), rng.uniform(-0.7, 1))
        length = math.sqrt(sum(c * c for c in direction))
        direction = tuple(c / length for c in direction)
        spark = sphere(f"Spark {index}", 0.05, spark_mat, scale=(1, 1, 3.5))
        spark.rotation_euler = (0, math.atan2(direction[0], direction[2]), 0)
        sparks.append((spark, direction, rng.uniform(1.6, 2.8)))
    debris_mat = material("Debris", "#1a1614", 0.8, 0.3)
    debris = []
    for index in range(10):
        direction = (rng.uniform(-1, 1), rng.uniform(-0.5, 0.5), rng.uniform(0.1, 1))
        chunk = box(f"Debris {index}", (0.12, 0.08, 0.1), debris_mat,
                    rotation=(rng.uniform(0, 90), rng.uniform(0, 90), 0))
        debris.append((chunk, direction, rng.uniform(2.0, 3.0)))
    ring_mat = emission_material("Shockwave", "#bff0ff", 6.0)
    ring = torus("Shockwave", 1.0, 0.05, ring_mat, rotation=(10, 0, 0), segments=48, sides=6)

    def frame(index):
        t = index / (FRAMES - 1)

        def pose():
            grow = 0.4 + 1.5 * (1 - (1 - t) ** 2.5)
            for ball, offset, size, speed in balls:
                # each ball swells with its own speed; the hot cloud rises
                scale = grow * size * min(1.0, 0.4 + t * 3 * speed)
                ball.scale = (scale, scale, scale * (1 + 0.2 * t))
                ball.location = tuple(c * grow * 0.9 for c in offset)
                ball.location.z += 0.4 * t
            flash.scale = [0.6 * (1 + 3 * t)] * 3
            flash.hide_render = index > 1
            for chunk, direction, speed in debris:
                distance = speed * t ** 0.7
                chunk.location = (direction[0] * distance, direction[1] * distance,
                                  direction[2] * distance - 2.5 * t * t)
                chunk.rotation_euler.x = 6 * t
                chunk.hide_render = t > 0.8
            turbulence.inputs["W"].default_value = t * 1.5
            # heat: white hot at first, then cooling to embers and smoke
            heat.inputs[1].default_value = 2.6 * (1 - t) ** 0.9 + 0.3
            volume.inputs["Emission Strength"].default_value = 24 * (1 - t) ** 1.5 + 0.2
            volume.inputs["Density"].default_value = 0
            for spark, direction, speed in sparks:
                distance = 0.3 + speed * t ** 0.6
                spark.location = tuple(c * distance for c in direction)
                spark.hide_render = t > 0.65
            radius = 0.5 + 4.0 * t ** 0.7
            ring.scale = (radius, radius, radius)
            ring.location = (0, 0, -0.6)
            ring.hide_render = t > 0.55
            ring_mat.node_tree.nodes["Emission"].inputs["Strength"].default_value = \
                6.0 * (1 - t / 0.55)
        return pose

    rows = [[frame(row * 4 + column) for column in range(4)] for row in range(4)]
    return Sheet(SIZE, SIZE, rows,
                 post=lambda canvas: glow(canvas, SIZE, SIZE, radius=4, strength=0.9))


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, a Sheet, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; the exporters and saveblend.py call it."""
    result = explosion()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/blender/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))


# blender -P scripts/shooter-explosion/explosion.py builds it to look at in Blender
if __name__ == "__main__":
    explosion()
