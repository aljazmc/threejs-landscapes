import math
import os

import bmesh
import bpy
import numpy
from mathutils import Vector

# Three 128x128 targeting reticles drawn in the middle of the screen, in the
# cyberpunk HUD style: the laser gun's (cyan broken rings, tick marks and a
# center dot), the grenade launcher's (magenta brackets with an amber range
# ladder below the aim point) and the rail gun's (a long magenta line of
# sight through the aim point, broken around it, with chevrons closing in).
SIZE = 128
PIXELS_PER_METER = 100  # the reticle is modeled 1.28 m across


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


# --- crosshair -------------------------------------------------------------

def arc(name, radius, start, end, thickness, mat, parent, steps=10):
    """Ring segment in the XZ plane from angle start to end (degrees)."""
    for index in range(steps):
        a0 = math.radians(start + (end - start) * index / steps)
        a1 = math.radians(start + (end - start) * (index + 1) / steps)
        mid = (a0 + a1) / 2
        length = radius * abs(a1 - a0) * 1.08
        box(f"{name} {index}", (length, 0.01, thickness), mat, parent,
            (radius * math.cos(mid), 0, radius * math.sin(mid)),
            rotation=(0, -math.degrees(mid) + 90, 0))


def laser_reticle(cyan, white):
    group = new_object("Laser")
    for quarter in range(4):
        arc(f"Ring {quarter}", 0.34, quarter * 90 + 12, quarter * 90 + 78, 0.022, cyan, group)
        angle = math.radians(quarter * 90)
        box(f"Tick {quarter}", (0.14, 0.01, 0.022), white, group,
            (0.5 * math.cos(angle), 0, 0.5 * math.sin(angle)),
            rotation=(0, -quarter * 90, 0))
    for quarter in range(4):
        arc(f"Inner {quarter}", 0.18, quarter * 90 + 50, quarter * 90 + 130, 0.014, cyan, group,
            steps=6)
    sphere("Dot", 0.03, white, group)
    return group


def grenade_reticle(magenta, amber):
    group = new_object("Grenade")
    for x in (-1, 1):
        for z in (-1, 1):
            box("Bracket H", (0.16, 0.01, 0.024), magenta, group, (x * 0.36, 0, z * 0.42))
            box("Bracket V", (0.024, 0.01, 0.16), magenta, group, (x * 0.44, 0, z * 0.34))
    torus("Ring", 0.1, 0.012, magenta, group, rotation=(90, 0, 0), segments=24, sides=4)
    for index in range(4):
        width = 0.22 - 0.04 * index
        box(f"Ladder {index}", (width, 0.01, 0.016), amber, group, (0, 0, -0.18 - 0.08 * index))
    box("Stem", (0.016, 0.01, 0.12), amber, group, (0, 0, 0.18))
    sphere("Dot", 0.025, amber, group)
    return group


def rail_reticle(magenta, white):
    group = new_object("Rail")
    for side in (-1, 1):
        box("Line", (0.34, 0.01, 0.018), magenta, group, (side * 0.31, 0, 0))
        box("Cap", (0.018, 0.01, 0.1), magenta, group, (side * 0.49, 0, 0))
        for index in range(2):
            x = side * (0.16 + 0.07 * index)
            box("Chevron Up", (0.06, 0.01, 0.016), white, group, (x, 0, 0.03),
                rotation=(0, -side * 45, 0))
            box("Chevron Down", (0.06, 0.01, 0.016), white, group, (x, 0, -0.03),
                rotation=(0, side * 45, 0))
    arc("Ring", 0.09, 20, 160, 0.014, magenta, group, steps=8)
    arc("Ring Below", 0.09, 200, 340, 0.014, magenta, group, steps=8)
    sphere("Dot", 0.022, white, group)
    return group


def crosshair():
    clear_scene()
    setup_scene(sun=False)
    front_camera(SIZE, SIZE, PIXELS_PER_METER, location=(0, -10, 0))
    laser = laser_reticle(emission_material("Cyan", "#2af0ff", 3.0),
                          emission_material("White", "#e8fbff", 3.0))
    grenade = grenade_reticle(emission_material("Magenta", "#ff3ae0", 3.0),
                              emission_material("Amber", "#ffb020", 3.0))
    rail = rail_reticle(emission_material("Rail Magenta", "#ff3ae0", 3.0),
                        emission_material("Rail White", "#ffe0fa", 3.0))

    def show(shown):
        def pose():
            for group in (laser, grenade, rail):
                for obj in [group] + list(group.children_recursive):
                    obj.hide_render = group is not shown
        return pose

    return Sheet(SIZE, SIZE, [[show(laser), show(grenade), show(rail)]],
                 post=lambda canvas: glow(canvas, SIZE, SIZE, radius=3, strength=1.0))


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, a Sheet, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; the exporters and saveblend.py call it."""
    result = crosshair()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/blender/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))


# blender -P scripts/shooter-crosshair/crosshair.py builds it to look at in Blender
if __name__ == "__main__":
    crosshair()
