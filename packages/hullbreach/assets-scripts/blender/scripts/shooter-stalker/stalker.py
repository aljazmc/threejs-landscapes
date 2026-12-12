import math
import os

import bmesh
import bpy
from mathutils import Vector

EXPORT = "glb"

# Tall, thin biped with a long smooth skull and long scythe claws.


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


def limb(name, radius, length, mat, parent, top=None, sides=8):
    """Cylinder hanging down from its joint."""
    return cylinder(name, radius, length, mat, parent, (0, 0, -length),
                    top=top if top is not None else radius, sides=sides)


def sphere(name, radius, mat, parent=None, location=(0, 0, 0),
           scale=(1, 1, 1), rotation=(0, 0, 0), subdivisions=2):
    def build(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=subdivisions,
                                   radius=radius)
    return new_object(name, mesh_from(name, build, True), parent, location,
                      rotation, scale, mat)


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


# --- parts of an alien -----------------------------------------------------
# The parts hang from empties ("joints"), which the game turns by their names
# to animate the alien: ../exportglb.py lists them.

def skins(name, skin, chitin, glow):
    """Clears the scene and returns the species' materials."""
    clear_scene()
    return (material(name + " Skin", skin, 0.3, 0.1),
            material(name + " Chitin", chitin, 0.45, 0.2),
            material(name + " Glow", glow, emission=6.0))


def start(height):
    """The Body joint at height."""
    return joint("Body", location=(0, 0, height))


def blade(name, parent, length, width, mat, curl=0.35, location=(0, 0, 0),
          rotation=(0, 0, 0)):
    """Curved claw pointing down -Z from its joint, bending towards -Y."""
    holder = joint(name, parent, location)
    holder.rotation_euler = [math.radians(a) for a in rotation]
    points = [(0, -curl * length * (t * t), -length * t) for t in
              (i / 6 for i in range(7))]
    tube(name + " Blade", points, lambda t: width * (1 - t) + 0.004, mat, holder,
         sides=5)
    return holder


def claw_arm(body, side, shoulder, upper, fore, claws, claw_length, skin, chitin,
             glow, thickness=0.06, elbow=-50, spread=0.06):
    """Arm on side (1 = +X) hanging from the shoulder point with a hand of
    claws; the joint is named ClawL or ClawR."""
    name = "ClawL" if side > 0 else "ClawR"
    arm = joint(name, body, shoulder)
    arm.rotation_euler = (math.radians(-25), 0, math.radians(-10 * side))
    sphere(name + " Shoulder", thickness * 1.5, chitin, arm)
    limb(name + " Upper", thickness, upper, skin, arm, top=thickness * 0.8)
    elbow_joint = joint(name + " Elbow", arm, (0, 0, -upper))
    elbow_joint.rotation_euler = (math.radians(elbow), 0, 0)
    sphere(name + " Elbow Knob", thickness * 1.1, chitin, elbow_joint)
    limb(name + " Fore", thickness * 0.9, fore, chitin, elbow_joint, top=thickness * 0.7)
    hand = joint(name + " Hand", elbow_joint, (0, 0, -fore))
    sphere(name + " Palm", thickness * 1.1, skin, hand, scale=(1.2, 1, 1))
    for index in range(claws):
        offset = (index - (claws - 1) / 2) * spread
        blade(f"{name} Talon {index}", hand, claw_length, thickness * 0.5,
              glow if index == claws // 2 else chitin, location=(offset, 0, 0),
              rotation=(0, offset * 120, 0))
    return arm


def biped_legs(body, hip_width, thigh, shin, skin, chitin, thickness=0.08,
               digitigrade=False):
    """Two legs reaching from the hips (body's origin) to the ground."""
    for side, group in ((1, "LegA 0"), (-1, "LegB 0")):
        hip = joint(group, body, (side * hip_width, 0, 0))
        sphere(group + " Hip", thickness * 1.3, chitin, hip)
        knee_bend = 40 if digitigrade else -12
        top = joint(group + " Thigh", hip)
        top.rotation_euler = (math.radians(-knee_bend / 2), 0, 0)
        limb(group + " Thigh Limb", thickness, thigh, skin, top, top=thickness * 0.75)
        knee = joint(group + " Knee", top, (0, 0, -thigh))
        knee.rotation_euler = (math.radians(knee_bend), 0, 0)
        limb(group + " Shin", thickness * 0.75, shin, chitin, knee, top=thickness * 0.5)
        foot = joint(group + " Foot", knee, (0, 0, -shin))
        foot.rotation_euler = (math.radians(-knee_bend / 2), 0, 0)
        for toe in (-1, 0, 1):
            blade(f"{group} Toe {toe}", foot, thickness * 2.2, thickness * 0.35, chitin,
                  curl=0.1, rotation=(-80, 0, 25 * toe))


def tail(body, start_point, segments, length, radius, skin, chitin, glow,
         rise=0.0, sting=None):
    """Chain of Tail joints going back (+Y) from start_point."""
    parent = joint("Tail 0", body, start_point)
    step = length / segments
    for index in range(segments):
        if index:
            parent = joint(f"Tail {index}", parent, (0, step, rise))
        r = radius * (1 - index / (segments + 1))
        sphere(f"Tail {index} Segment", r, chitin if index % 2 else skin, parent,
               (0, step / 2, rise / 2), scale=(1, 1.4, 1))
    if sting:
        sphere("Tail Bulb", radius * 0.9, glow, parent, (0, step, rise))
        blade("Sting", parent, sting, radius * 0.4, chitin, curl=-0.5,
              location=(0, step * 1.3, rise + radius * 0.5), rotation=(-150, 0, 0))
    return parent


def eyes(parent, count, radius, mat, location, spread):
    for index in range(count):
        x = (index - (count - 1) / 2) * spread
        sphere(f"Eye {index}", radius, mat, parent,
               (location[0] + x, location[1], location[2] - abs(x) * 0.3),
               subdivisions=1)


def spikes(parent, count, start_point, step, length, mat, tilt=30):
    for index in range(count):
        x, y, z = start_point
        cylinder(f"Spike {index}", length * 0.25, length, mat, parent,
                 (x, y + step[1] * index, z + step[2] * index), top=0.0, sides=5,
                 rotation=(tilt, 0, 0))


# --- stalker ---------------------------------------------------------------

def stalker():
    """Tall, thin biped with a long smooth skull and long scythe claws."""
    skin, chitin, glow = skins("Stalker", "#2a2236", "#120f1a", "#36f0ff")
    body = start(1.05)
    torso = joint("Torso", body)
    torso.rotation_euler = (math.radians(18), 0, 0)
    cylinder("Pelvis", 0.15, 0.18, chitin, torso, (0, 0, -0.05), top=0.12)
    cylinder("Ribs", 0.13, 0.55, skin, torso, (0, 0, 0.1), top=0.2, scale=(1, 0.7, 1))
    for index in range(4):
        box(f"Rib {index}", (0.36, 0.05, 0.03), chitin, torso, (0, -0.1, 0.25 + 0.09 * index))
    spikes(torso, 4, (0, 0.14, 0.4), (0, 0.02, 0.1), 0.18, chitin, tilt=-40)
    head = joint("Head", torso, (0, -0.05, 0.75))
    sphere("Skull", 0.15, chitin, head, (0, 0.18, 0.08), scale=(0.8, 2.0, 0.85))
    sphere("Jaw", 0.1, skin, head, (0, -0.1, -0.02), scale=(0.8, 1.2, 0.6))
    eyes(head, 2, 0.03, glow, (0, -0.15, 0.06), 0.1)
    for side in (1, -1):
        claw_arm(torso, side, (side * 0.22, -0.02, 0.58), 0.38, 0.36, 3, 0.32,
                 skin, chitin, glow, thickness=0.045)
    biped_legs(body, 0.11, 0.5, 0.52, skin, chitin, thickness=0.06, digitigrade=True)
    tail(body, (0, 0.12, -0.05), 6, 1.0, 0.07, skin, chitin, glow, rise=-0.03)


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, None for a model, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; the exporters and saveblend.py call it."""
    result = stalker()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/blender/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))


# blender -P scripts/shooter-stalker/stalker.py builds it to look at in Blender
if __name__ == "__main__":
    stalker()
