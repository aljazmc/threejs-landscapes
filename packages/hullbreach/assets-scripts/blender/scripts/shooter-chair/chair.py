import math
import os

import bmesh
import bpy

EXPORT = "glb"

# Swivel chair of the pilots, facing -Y.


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


# --- chair -----------------------------------------------------------------

def chair():
    clear_scene()
    m = ship_materials()
    for index in range(5):
        angle = 2 * math.pi * index / 5
        foot = joint(f"Foot {index}", location=(0, 0, 0.06))
        foot.rotation_euler = (0, 0, angle)
        box("Leg", (0.05, 0.32, 0.04), m["dark"], foot, (0, 0.16, 0))
    cylinder("Post", 0.04, 0.42, m["light"], location=(0, 0, 0.06))
    box("Seat", (0.56, 0.54, 0.1), m["fabric"], location=(0, 0, 0.5), bevel=0.04)
    back = joint("Back", location=(0, 0.25, 0.52))
    back.rotation_euler = (math.radians(-12), 0, 0)
    box("Back Rest", (0.52, 0.1, 0.7), m["fabric"], back, (0, 0.04, 0.38), bevel=0.04)
    box("Head Rest", (0.32, 0.1, 0.18), m["fabric"], back, (0, 0.04, 0.84), bevel=0.04)
    box("Back Neon", (0.03, 0.02, 0.6), m["cyan"], back, (0, 0.1, 0.38))
    for x in (-0.3, 0.3):
        box("Arm Rest", (0.07, 0.42, 0.05), m["dark"], None, (x, -0.02, 0.72), bevel=0.02)
        box("Arm Post", (0.04, 0.04, 0.18), m["hull"], None, (x, 0.08, 0.62))


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, None for a model, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; the exporters and saveblend.py call it."""
    result = chair()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/blender/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))


# blender -P scripts/shooter-chair/chair.py builds it to look at in Blender
if __name__ == "__main__":
    chair()
