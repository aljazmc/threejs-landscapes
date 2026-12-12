"""Renders the sprite sheet, texture or menu graphic of a project, whose
function returns a Sheet, with Cycles to src/res/<theme>-<name>.png."""

import os
import runpy
import sys
import tempfile

import bpy
import numpy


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


def read_pixels(path):
    image = bpy.data.images.load(path)
    width, height = image.size
    pixels = numpy.empty(width * height * 4, dtype=numpy.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    # Blender stores the rows bottom up
    return pixels.reshape(height, width, 4)[::-1]


def save_pixels(canvas, filepath):
    height, width = canvas.shape[:2]
    image = bpy.data.images.new("Sheet", width, height, alpha=True)
    image.pixels.foreach_set(canvas[::-1].ravel())
    image.filepath_raw = filepath
    image.file_format = 'PNG'
    image.save()
    bpy.data.images.remove(image)


def render_sheet(sheet, filepath):
    """Render every cell of the sheet and save them side by side as PNG."""
    scene = bpy.context.scene
    columns = max(len(row) for row in sheet.rows)
    canvas = numpy.zeros((sheet.height * len(sheet.rows),
                          sheet.width * columns, 4), dtype=numpy.float32)
    with tempfile.TemporaryDirectory() as tmp:
        frame = os.path.join(tmp, "frame.png")
        for row, cells in enumerate(sheet.rows):
            for column, pose in enumerate(cells):
                if pose is None:
                    continue
                pose()
                scene.render.resolution_x = sheet.width
                scene.render.resolution_y = sheet.height
                scene.render.filepath = frame
                bpy.ops.render.render(write_still=True)
                y = row * sheet.height
                x = column * sheet.width
                canvas[y:y + sheet.height, x:x + sheet.width] = read_pixels(frame)
    if sheet.post is not None:
        canvas = sheet.post(canvas)
    save_pixels(canvas, filepath)


sheet, output = runpy.run_path(project_script())["load_project"]("src/res")

render_sheet(sheet, output + ".png")
