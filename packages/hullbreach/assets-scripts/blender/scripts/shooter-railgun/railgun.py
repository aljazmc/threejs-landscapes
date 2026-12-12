import math
import os

import bmesh
import bpy
from mathutils import Vector

EXPORT = "glb"

# The breacher's rail gun in first person: two long magenta-lit rails along
# -Y over a bulky capacitor bank, held apart by gunmetal yokes, the slug
# between them. A slow, heavy weapon next to the laser gun, its beam goes
# through every alien in line. The empty "Muzzle" marks where the beam
# leaves it; the origin is at the grip.


# --- helpers ---------------------------------------------------------------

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


def joint(name, parent=None, location=(0, 0, 0)):
    """Empty that a limb hangs from; the game poses it by rotating it."""
    return new_object(name, None, parent, location)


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


def cylinder(name, radius, depth, mat, parent=None, location=(0, 0, 0),
             rotation=(0, 0, 0), top=None, sides=12, smooth=True, scale=(1, 1, 1)):
    """Cylinder (or cone, with a top radius) standing on its base at the
    origin and reaching depth up along +Z."""
    def build(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=sides,
                              radius1=radius,
                              radius2=radius if top is None else top,
                              depth=depth)
        bmesh.ops.translate(bm, vec=(0, 0, depth / 2), verts=bm.verts)
    return new_object(name, mesh_from(name, build, smooth), parent, location,
                      rotation, scale, mat)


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


def ship_materials():
    """Gunmetal hull plates, dark rubber and the neon of the ship's props."""
    return {
        "hull": material("Hull", "#4a5263", 0.45, 0.7),
        "light": material("Light Hull", "#8a93a6", 0.4, 0.7),
        "dark": material("Dark Hull", "#1c2029", 0.6, 0.5),
        "black": material("Rubber", "#0d0f14", 0.9),
        "brass": material("Brass", "#b58a3c", 0.35, 0.9),
        "rust": material("Rust", "#6e3b22", 0.8, 0.3),
        "fabric": material("Fabric", "#2b2f4a", 0.95),
        "cyan": material("Neon Cyan", "#22f2ff", emission=5.0),
        "magenta": material("Neon Magenta", "#ff2bd6", emission=5.0),
        "amber": material("Neon Amber", "#ffb020", emission=5.0),
        "green": material("Neon Green", "#4dff6a", emission=5.0),
        "red": material("Neon Red", "#ff3040", emission=5.0),
        "violet": material("Neon Violet", "#9a4dff", emission=5.0),
        "screen": material("Screen", "#0b5a8a", emission=2.0),
        "screen2": material("Screen Teal", "#0a7a6a", emission=2.0),
        "screen3": material("Screen Purple", "#4a1a7a", emission=2.0),
        "white": material("Neon White", "#e8f6ff", emission=4.0),
    }


# --- railgun ---------------------------------------------------------------

def railgun():
    clear_scene()
    m = ship_materials()
    body = material("Rail Body", "#262a36", 0.4, 0.8)
    plate = material("Rail Plate", "#b9c0cf", 0.3, 0.9)
    box("Receiver", (0.1, 0.34, 0.11), body, location=(0, 0.0, 0.07), bevel=0.014)
    box("Capacitors", (0.12, 0.18, 0.08), plate, location=(0, 0.04, 0.0), bevel=0.012)
    for index in range(3):
        box(f"Capacitor Glow {index}", (0.124, 0.012, 0.03), m["magenta"],
            location=(0, -0.02 + 0.05 * index, 0.0))
    box("Grip", (0.055, 0.075, 0.15), body, location=(0, 0.1, -0.05), rotation=(-15, 0, 0),
        bevel=0.012)
    box("Stock", (0.07, 0.16, 0.09), body, location=(0, 0.21, 0.06), bevel=0.014)
    box("Stock Pad", (0.074, 0.03, 0.1), m["black"], location=(0, 0.3, 0.06))
    for side in (-1, 1):
        box(f"Rail {side}", (0.018, 0.44, 0.04), plate, location=(side * 0.035, -0.37, 0.09),
            bevel=0.004)
        box(f"Rail Glow {side}", (0.01, 0.4, 0.006), m["magenta"],
            location=(side * 0.035, -0.37, 0.112))
    for index in range(3):
        box(f"Yoke {index}", (0.1, 0.03, 0.022), body, location=(0, -0.22 - 0.13 * index, 0.125),
            bevel=0.006)
    slug = joint("Slug", location=(0, -0.2, 0.09))
    slug.rotation_euler = (math.radians(90), 0, 0)  # +Z of the slug is -Y
    cylinder("Slug Body", 0.012, 0.08, m["white"], slug, sides=8)
    torus("Charge Ring", 0.05, 0.01, m["cyan"], location=(0, -0.58, 0.09),
          rotation=(90, 0, 0), segments=16, sides=4)
    box("Sight", (0.03, 0.06, 0.035), body, location=(0, -0.06, 0.145))
    sphere("Sight Glow", 0.01, m["cyan"], location=(0, -0.093, 0.15), subdivisions=1)
    joint("Muzzle", location=(0, -0.6, 0.09))


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, None for a model, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; the exporters and saveblend.py call it."""
    result = railgun()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/blender/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))


# blender -P scripts/shooter-railgun/railgun.py builds it to look at in Blender
if __name__ == "__main__":
    railgun()
