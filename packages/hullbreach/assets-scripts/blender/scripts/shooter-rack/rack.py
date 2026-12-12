import math
import os

import bmesh
import bpy
from mathutils import Vector

EXPORT = "glb"

# Instrument rack standing against a wall (its back at +Y), 2 m wide and
# 2.4 m tall: dials, oscilloscope screens, switch banks, levers and blinking
# indicator rows.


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


def button_grid(name, columns, rows, pitch, size, mats, parent, location,
                rotation=(0, 0, 0)):
    """Rows of small glowing buttons in the XY plane of a joint, cycling
    through mats so a panel looks busy."""
    holder = joint(name, parent, location)
    holder.rotation_euler = [math.radians(angle) for angle in rotation]
    x0 = -(columns - 1) * pitch / 2
    y0 = -(rows - 1) * pitch / 2
    for row in range(rows):
        for column in range(columns):
            mat = mats[(row * 7 + column * 3 + row * column) % len(mats)]
            box(f"{name} {row} {column}", (size, size, size * 0.6), mat, holder,
                (x0 + column * pitch, y0 + row * pitch, 0))
    return holder


def gauge(name, radius, mat, needle, parent, location, rotation=(0, 0, 0),
          angle=30):
    """Round dial with a rim and a needle, facing +Z of its joint."""
    holder = joint(name, parent, location)
    holder.rotation_euler = [math.radians(a) for a in rotation]
    cylinder(name + " Face", radius, 0.01, mat, holder, sides=16)
    torus(name + " Rim", radius, 0.008, material("Chrome", "#c8d0dc", 0.2, 1.0),
          holder, (0, 0, 0.01), segments=16, sides=4)
    box(name + " Needle", (0.006, radius * 0.8, 0.004), needle, holder,
        (0, radius * 0.35, 0.014), rotation=(0, 0, angle))
    return holder


# --- rack ------------------------------------------------------------------

def rack():
    clear_scene()
    m = ship_materials()
    box("Cabinet", (1.96, 0.5, 2.4), m["hull"], location=(0, 0.2, 1.2), bevel=0.03)
    box("Plinth", (1.9, 0.45, 0.1), m["black"], location=(0, 0.17, 0.05))
    front = joint("Front", location=(0, -0.06, 0))
    front.rotation_euler = (1.5708, 0, 0)  # +Z of the panels now faces -Y
    for index, z in enumerate((2.05, 1.45)):
        for column, x in enumerate((-0.55, 0.0, 0.55)):
            box(f"Bay {index} {column}", (0.5, 0.5, 0.02), m["dark"], front, (x, z, 0))
    for column, x in enumerate((-0.55, 0.0, 0.55)):
        gauge(f"Dial {column}", 0.15, m["black"], m["red"], front, (x, 2.05, 0.015),
              angle=-40 + 35 * column)
        box(f"Scope {column}", (0.42, 0.3, 0.012), (m["screen2"], m["screen"], m["screen3"])[column],
            front, (x, 1.48, 0.015))
        for line in range(3):
            box(f"Trace {column} {line}", (0.34 - 0.08 * line, 0.012, 0.004),
                (m["green"], m["cyan"], m["magenta"])[(column + line) % 3], front,
                (x, 1.4 + 0.07 * line, 0.025), rotation=(0, 0, 8 * (line - 1)))
    button_grid("Switches", 12, 3, 0.13, 0.06,
                [m["amber"], m["dark"], m["green"], m["cyan"], m["red"]], front, (0, 0.95, 0.0))
    for index, x in enumerate((-0.7, -0.45, 0.45, 0.7)):
        lever = joint(f"Lever {index}", front, (x, 0.55, 0.0))
        lever.rotation_euler = (0.4 if index % 2 else -0.3, 0, 0)
        cylinder(f"Lever Rod {index}", 0.015, 0.22, m["light"], lever,
                 rotation=(0, 0, 0))
        box(f"Lever Knob {index}", (0.06, 0.06, 0.05), m["red" if index % 2 else "magenta"],
            lever, (0, 0, 0.23))
    button_grid("Indicators", 20, 2, 0.08, 0.035,
                [m["cyan"], m["magenta"], m["dark"], m["green"]], front, (0, 0.28, 0.0))
    box("Neon Top", (1.9, 0.03, 0.03), m["magenta"], location=(0, -0.06, 2.37))


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, None for a model, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; the exporters and saveblend.py call it."""
    result = rack()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/blender/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))


# blender -P scripts/shooter-rack/rack.py builds it to look at in Blender
if __name__ == "__main__":
    rack()
