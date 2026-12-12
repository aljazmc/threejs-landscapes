import importlib
import math
import os
import sys

import bpy
import numpy

# Weapon icons of the HUD, 112x56 pixels each: the laser gun, the grenade
# launcher and the rail gun (built by their own projects) seen from the side.
WIDTH = 112
HEIGHT = 56
PIXELS_PER_METER = 120

scripts_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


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


# --- icons -----------------------------------------------------------------

def build(project):
    name = project.rsplit("-", 1)[-1]
    sys.path.insert(0, os.path.join(scripts_dir, project))
    getattr(importlib.import_module(name), name)()


def icon(project, center):
    def pose():
        build(project)
        scene = setup_scene(samples=48, sun=False)
        add_world("#5a6a8a", 1.2)
        add_sun(4.0, (40, 0, 60))
        # the barrel (-Y) points to the right of the picture
        front_camera(WIDTH, HEIGHT, PIXELS_PER_METER, location=(-10, center, 0.06),
                     rotation=(90, 0, -90))
        scene.render.resolution_x = WIDTH
        scene.render.resolution_y = HEIGHT
    return pose


def icons():
    return Sheet(WIDTH, HEIGHT, [[icon("shooter-laser", -0.15),
                                  icon("shooter-launcher", -0.05),
                                  icon("shooter-railgun", -0.15)]],
                 post=lambda canvas: glow(canvas, WIDTH, HEIGHT, radius=2, strength=0.8))


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, a Sheet, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; the exporters and saveblend.py call it."""
    result = icons()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/blender/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))


# blender -P scripts/shooter-icons/icons.py builds it to look at in Blender
if __name__ == "__main__":
    icons()
