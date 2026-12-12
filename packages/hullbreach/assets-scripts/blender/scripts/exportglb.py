"""Exports the model of a project declaring EXPORT = "glb" to
src/res/<theme>-<name>.glb.

World axes are the game's: Z up, a meter is a meter. Models stand on the
origin facing -Y and are symmetric in X wherever it matters, because the
game reads the models mirrored in X (into its left handed axes); it keeps
its left handed coordinates and converts them for drawing, so the models
look as modeled.

Models carry no image of their own: every face gets the flat color of its
material from a small palette texture that bake_palette() makes and
export_glb() embeds into the GLB file. Faces of glowing materials
(emission > 0) end up in the "Glow" material, which the game draws without
lighting, the others in "Palette".

The parts of a model hang from empties ("joints"). The game turns some of
them to animate it, so their names matter; the meshes hanging from each are
merged into one, and the other empties go away. An alien's are:

    Body          everything else hangs from it; bobs while walking
    LegA <n>      hips swinging around X, half a step ahead of
    LegB <n>      these (alternating gait)
    Leg<A|B> <n> Knee
                  bends further to lift the foot as the leg swings forward
    Leg<A|B> <n> Down
                  (insect legs, below the knee) straightens to lift the foot
    ClawL, ClawR  shoulders of the clawed arms; raised and slashed down
                  (around X) in the attack, one after the other
    Claw<L|R> Elbow
                  cocks in the wind-up and straightens in the blow
    Head          nods into the attack
    Tail <n>      sways around Z, each segment a bit more
    Hover         (instead of legs) the body floats and bobs
"""

import math
import os
import re
import runpy
import sys
import tempfile

import bmesh
import bpy
import numpy

PALETTE_CELL = 8  # pixels per color
PALETTE_COLUMNS = 8
# joints the game moves (those above and the props'); the other empties
# only placed parts while modeling
ANIMATED = re.compile(r"^(Body|Leg[AB] \d+|Leg[AB] \d+ (Knee|Down)|Claw[LR]|Claw[LR] Elbow|Head|Tail \d+|Hover|Spin[+-]? .*|"
                      r"Pump \d+|Muzzle|Drum)$")


def project_script():
    """The script of the project passed after "--", which builds it:
    scripts/<theme>-<name>/<name>.py."""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not args:
        sys.exit("usage: blender -b -P <script> -- <project>")
    project = args[0]
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), project,
                          project.rsplit("-", 1)[-1] + ".py")
    if not os.path.isfile(script):
        sys.exit(f"project not found: {os.path.dirname(script)}")
    return script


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


def save_pixels(canvas, filepath):
    height, width = canvas.shape[:2]
    image = bpy.data.images.new("Sheet", width, height, alpha=True)
    image.pixels.foreach_set(canvas[::-1].ravel())
    image.filepath_raw = filepath
    image.file_format = 'PNG'
    image.save()
    bpy.data.images.remove(image)


def bake_palette(filepath):
    """Writes the colors of all materials of the meshes into a palette image
    at filepath, maps every face onto its color and leaves two materials,
    "Palette" and "Glow", that use the image."""
    colors = []
    meshes = {obj.data for obj in bpy.data.objects if obj.type == 'MESH'}
    for mesh in meshes:
        for mat in mesh.materials:
            if mat is not None and mat.get("hex") not in colors:
                colors.append(mat.get("hex", "#ff00ff"))
    rows = max(1, math.ceil(len(colors) / PALETTE_COLUMNS))
    size = PALETTE_CELL * PALETTE_COLUMNS
    canvas = numpy.zeros((rows * PALETTE_CELL, size, 4), dtype=numpy.float32)
    cells = {}
    for index, hex_color in enumerate(colors):
        row, column = divmod(index, PALETTE_COLUMNS)
        rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        canvas[row * PALETTE_CELL:(row + 1) * PALETTE_CELL,
               column * PALETTE_CELL:(column + 1) * PALETTE_CELL] = rgb + [1.0]
        cells[hex_color] = ((column + 0.5) / PALETTE_COLUMNS,
                            1 - (row + 0.5) / rows)
    save_pixels(canvas, filepath)

    image = bpy.data.images.load(filepath)
    shared = {}
    for glow in (False, True):
        mat = bpy.data.materials.new("Glow" if glow else "Palette")
        tree = mat.node_tree
        texture = node(tree, "ShaderNodeTexImage", image=image,
                       interpolation='Closest')
        tree.links.new(texture.outputs["Color"],
                       tree.nodes["Principled BSDF"].inputs["Base Color"])
        shared[glow] = mat

    for mesh in meshes:
        if not mesh.uv_layers:
            mesh.uv_layers.new(name="UVMap")
        uv = mesh.uv_layers.active.data
        used = [False, False]
        for polygon in mesh.polygons:
            mat = mesh.materials[polygon.material_index] if mesh.materials else None
            hex_color = mat.get("hex", "#ff00ff") if mat else "#ff00ff"
            glow = bool(mat.get("glow", False)) if mat else False
            used[glow] = True
            for loop in polygon.loop_indices:
                uv[loop].uv = cells.get(hex_color, (0, 0))
            polygon.material_index = int(glow)
        mesh.materials.clear()
        mesh.materials.append(shared[False])
        mesh.materials.append(shared[True])
        if not used[True]:
            mesh.materials.pop(index=1)
        elif not used[False]:
            for polygon in mesh.polygons:
                polygon.material_index = 0
            mesh.materials.pop(index=0)


def merge_model():
    """Joins the meshes hanging from the same animated joint (or from the
    model's root) into one mesh, so the game draws a model in a few calls
    instead of one per button; the other empties go away. Run after
    bake_palette, when all meshes share the Palette and Glow materials."""
    bpy.context.view_layer.update()
    objects = list(bpy.data.objects)
    kept = [obj for obj in objects if obj.type == 'EMPTY' and ANIMATED.match(obj.name)]

    def holder(obj):
        parent = obj.parent
        while parent is not None and parent not in kept:
            parent = parent.parent
        return parent

    worlds = {obj: obj.matrix_world.copy() for obj in objects}
    groups = {}
    for obj in objects:
        if obj.type == 'MESH':
            groups.setdefault(holder(obj), []).append(obj)
    shared = [bpy.data.materials["Palette"], bpy.data.materials["Glow"]]

    for joint_obj in kept:
        parent = holder(joint_obj)
        joint_obj.parent = parent
        joint_obj.matrix_world = worlds[joint_obj]

    for target, meshes in groups.items():
        base = worlds[target].inverted() if target is not None else None
        bm = bmesh.new()
        for obj in meshes:
            data = obj.data.copy()
            data.transform(worlds[obj] if base is None else base @ worlds[obj])
            slots = [shared.index(mat) for mat in data.materials]
            for polygon in data.polygons:
                polygon.material_index = slots[polygon.material_index]
            bm.from_mesh(data)
            bpy.data.meshes.remove(data)
        name = (target.name if target is not None else "Model") + " Mesh"
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        used = {polygon.material_index for polygon in mesh.polygons}
        for mat in shared:
            mesh.materials.append(mat)
        if used == {1}:
            for polygon in mesh.polygons:
                polygon.material_index = 0
            mesh.materials.pop(index=0)
        elif used == {0}:
            mesh.materials.pop(index=1)
        new_object(name, mesh, target)

    for obj in objects:
        if obj not in kept and (obj.type == 'MESH' or obj.type == 'EMPTY'):
            bpy.data.objects.remove(obj)


def export_glb(output):
    """Writes the model to output + ".glb": binary glTF with Blender's axes (Z
    up, no conversion to glTF's Y up), its meshes merged per animated joint
    and its palette image embedded, so the file is the whole model."""
    with tempfile.TemporaryDirectory() as tmp:
        bake_palette(os.path.join(tmp, "palette.png"))
        merge_model()
        for image in bpy.data.images:
            image.pack()
        bpy.ops.export_scene.gltf(
            filepath=output + ".glb",
            export_format='GLB',
            export_yup=False,
            export_apply=True,
            export_texcoords=True,
            export_normals=True,
            export_materials='EXPORT',
            export_image_format='AUTO',
            export_animations=False,
            export_skins=False,
            export_morph=False,
            export_cameras=False,
            export_lights=False,
            export_extras=False,
            use_selection=False,
        )


_, output = runpy.run_path(project_script())["load_project"]("src/res")

export_glb(output)
