import math
import os

import bmesh
import bpy
from mathutils import Vector

EXPORT = "glb"

# The fusion reactor in the middle of the engine room: a glowing core in a
# cage of struts, with coolant rings turning around it ("Spin" joints turn
# around their Z axis in the game, the sign of the number after "Spin" giving
# the direction) and pipes running down into the floor. About 6 m tall.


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


def tube(name, points, radius, mat, parent=None, sides=6):
    """Round tube through 3D points, for pipes, cables and claws."""
    def build(bm):
        rings = []
        for index, point in enumerate(points):
            point = Vector(point)
            before = Vector(points[max(index - 1, 0)])
            after = Vector(points[min(index + 1, len(points) - 1)])
            tangent = (after - before).normalized()
            up = Vector((0, 0, 1)) if abs(tangent.z) < 0.9 else Vector((1, 0, 0))
            side = tangent.cross(up).normalized()
            up = side.cross(tangent)
            r = radius(index / (len(points) - 1)) if callable(radius) else radius
            rings.append([bm.verts.new(point + r * (math.cos(a) * side
                                                    + math.sin(a) * up))
                          for a in (2 * math.pi * i / sides
                                    for i in range(sides))])
        for ring, following in zip(rings, rings[1:], strict=False):
            for i in range(sides):
                j = (i + 1) % sides
                bm.faces.new((ring[i], ring[j], following[j], following[i]))
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    return new_object(name, mesh_from(name, build, True), parent, mat=mat)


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


# --- reactor ---------------------------------------------------------------

def reactor():
    clear_scene()
    m = ship_materials()
    core = material("Core", "#7af6ff", emission=8.0)
    cylinder("Plinth", 2.1, 0.4, m["dark"], sides=24)
    cylinder("Plinth Step", 1.8, 0.3, m["hull"], location=(0, 0, 0.4), sides=24)
    torus("Plinth Neon", 1.85, 0.03, m["cyan"], location=(0, 0, 0.4), segments=40, sides=4)
    cylinder("Bottom Cap", 1.2, 0.6, m["light"], location=(0, 0, 0.7), top=0.8, sides=20)
    cylinder("Core", 0.55, 3.0, core, location=(0, 0, 1.2), sides=20)
    cylinder("Top Cap", 0.8, 0.6, m["light"], location=(0, 0, 4.2), top=1.2, sides=20)
    cylinder("Crown", 1.2, 0.3, m["hull"], location=(0, 0, 4.8), sides=20)
    cylinder("Crown Pipe", 0.35, 1.3, m["dark"], location=(0, 0, 5.1), sides=12)
    for index in range(8):
        angle = 2 * math.pi * index / 8
        x, y = math.cos(angle), math.sin(angle)
        box(f"Strut {index}", (0.12, 0.12, 3.1), m["hull"], None,
            (0.9 * x, 0.9 * y, 2.65), rotation=(0, 0, math.degrees(angle)))
        if index % 2 == 0:
            tube(f"Coolant {index}", [(1.0 * x, 1.0 * y, 4.6), (1.6 * x, 1.6 * y, 4.4),
                                      (2.0 * x, 2.0 * y, 2.5), (1.9 * x, 1.9 * y, 0.7)],
                 0.09, m["brass"], sides=8)
    for index, (z, sign, mat) in enumerate(((1.7, 1, "magenta"), (2.7, -1, "cyan"),
                                            (3.7, 1, "magenta"))):
        spin = joint(f"Spin{'+' if sign > 0 else '-'} Ring {index}", location=(0, 0, z))
        torus(f"Ring {index}", 1.15, 0.08, m["light"], spin, segments=32, sides=8)
        torus(f"Ring Glow {index}", 1.15, 0.03, m[mat], spin, (0, 0, 0.08),
              segments=32, sides=4)
        for k in range(4):
            angle = math.pi / 2 * k
            box(f"Ring Clamp {index} {k}", (0.22, 0.22, 0.22), m["dark"], spin,
                (1.15 * math.cos(angle), 1.15 * math.sin(angle), 0))
    for index, z in enumerate((0.25, 0.55)):
        box(f"Warning {index}", (0.6, 0.02, 0.12), m["amber"], None, (0, -2.11 + 0.3 * index, z))


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, None for a model, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; the exporters and saveblend.py call it."""
    result = reactor()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/blender/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))


# blender -P scripts/shooter-reactor/reactor.py builds it to look at in Blender
if __name__ == "__main__":
    reactor()
