import math

from shooter import (
    box,
    clear_scene,
    cylinder,
    joint,
    material,
    ship_materials,
    sphere,
    torus,
)

EXPORT = "glb"

# The breacher's rail gun in first person: two long magenta-lit rails along
# -Y over a bulky capacitor bank, held apart by gunmetal yokes, the slug
# between them. A slow, heavy weapon next to the laser gun, its beam goes
# through every alien in line. The empty "Muzzle" marks where the beam
# leaves it; the origin is at the grip.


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
