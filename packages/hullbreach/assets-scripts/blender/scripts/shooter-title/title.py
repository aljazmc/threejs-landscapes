import math
import os

import bpy
import numpy

# Sheet of 640x150 logos of the main menu, a row per language (the subtitle
# translated): the title in magenta neon tubes over dark
# chrome letters, the subtitle in cyan, with a soft neon halo.
WIDTH = 640
HEIGHT = 150
PIXELS_PER_METER = 100
MAX_WIDTH = (WIDTH - 40) / PIXELS_PER_METER  # meters
SUBTITLES = [
    "A SPACE COMMANDO AGAINST THE ALIEN BOARDERS",
    "EIN WELTRAUMKOMMANDO GEGEN DIE ALIEN-ENTERER",
    "KOMANDOS KOSMICZNY PRZECIW OBCYM ABORDAŻYSTOM",
    "VESOLJSKI KOMANDOS PROTI NEZEMSKIM ZAVOJEVALCEM",
]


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


def text(body, size, mat, location=(0, 0, 0), extrude=0.02, bevel=0.0,
         rotation=(90, 0, 0), spacing=1.05, fill=True):
    """Centered 3D text, standing in the XZ plane facing -Y by default.
    Without fill only its outlines are drawn, as round tubes (bevel)."""
    curve = bpy.data.curves.new(body, 'FONT')
    if not fill:
        curve.fill_mode = 'NONE'
    curve.body = body
    curve.size = size
    curve.align_x = 'CENTER'
    curve.align_y = 'CENTER'
    curve.extrude = extrude
    curve.bevel_depth = bevel
    curve.bevel_resolution = 2
    curve.space_character = spacing
    obj = new_object(body, curve, location=location, rotation=rotation)
    curve.materials.append(mat)
    return obj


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


# --- title -----------------------------------------------------------------

def subtitles(make):
    """The subtitle in English, Deutsch, Polski and Slovenščina, each made by
    make(body) and narrowed to fit the logo, as sheet rows showing one each."""
    objects = [make(body) for body in SUBTITLES]
    bpy.context.view_layer.update()
    for obj in objects:
        if obj.dimensions.x > MAX_WIDTH:
            obj.scale *= MAX_WIDTH / obj.dimensions.x

    def show(shown):
        def pose():
            for obj in objects:
                obj.hide_render = obj is not shown
        return pose
    return [[show(obj)] for obj in objects]


def title():
    clear_scene()
    setup_scene(samples=64)
    front_camera(WIDTH, HEIGHT, PIXELS_PER_METER, location=(0, -20, 0))
    bpy.data.objects["Sun"].rotation_euler = (math.radians(70), 0, math.radians(-30))

    chrome = material("Chrome", "#3a4258", 0.2, 1.0)
    neon = emission_material("Neon Magenta", "#ff3ae0", 2.2)
    core = emission_material("Neon Core", "#ffc8f6", 2.5)
    cyan = emission_material("Neon Cyan", "#3af6ff", 1.6)

    text("HULL BREACH", 0.86, chrome, (0.04, 0.3, 0.21), 0.06, 0.01)
    text("HULL BREACH", 0.86, neon, (0, 0, 0.25), 0.0, 0.026, fill=False)
    text("HULL BREACH", 0.86, core, (0, -0.04, 0.25), 0.0, 0.008, fill=False)
    rows = subtitles(lambda body: text(body, 0.2, cyan, (0, 0, -0.5),
                                       0.0, 0.006, spacing=1.15))
    return Sheet(WIDTH, HEIGHT, rows,
                 post=lambda canvas: glow(canvas, WIDTH, HEIGHT, radius=5, strength=1.0))


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, a Sheet, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; the exporters and saveblend.py call it."""
    result = title()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/blender/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))


# blender -P scripts/shooter-title/title.py builds it to look at in Blender
if __name__ == "__main__":
    title()
