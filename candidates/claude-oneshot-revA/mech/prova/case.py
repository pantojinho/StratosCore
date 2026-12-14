# SPDX-License-Identifier: CERN-OHL-P-2.0
# Copyright (c) 2026 StratosCore contributors
"""Unpowered fit study only. Run with CadQuery 2.7.0. Dimensions in mm.
The review coordinates below follow the KiCad XY frame (Y points down).
Z=0 is top copper. Convert Y once, before making each right-handed solid.
"""
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
SEAM = -1.6
FACE = 12.0
BACK = -28.4
SCREWS = [(x, y) for x in (-3.7, 63.7) for y in (26, 74)]
HOLES = [(3.2, 37.6), (3.2, 72), (12, 28)]
KEYS = (53.5, 59.5)
SD_Y = 57.8 + (-5.925 + 5.075) / 2  # J8 rotated -90 deg, card centre
SCREEN_Y = 48.55
WINDOW_Y = SCREEN_Y - 1.6  # provisional active area in DS1 STEP


def block(x1, y1, z1, x2, y2, z2, radius=0):
    part = cq.Workplane("XY").box(x2-x1, y2-y1, z2-z1, centered=False)
    if radius:
        part = part.edges("|Z").fillet(radius)
    return part.translate((x1, -y2, z1))


def post(x, y, z1, z2, diameter):
    return cq.Workplane("XY", origin=(x, -y, z1)).circle(diameter/2).extrude(z2-z1)


def shell(front):
    lo, hi = (SEAM, FACE) if front else (BACK, SEAM)
    outer = block(-3.6, -3.2, lo, 63.6, 87.8, hi, 4)
    # Side lugs keep fasteners outside both the PCB and rear gauge.
    for x, y in SCREWS:
        outer = outer.union(post(x, y, lo, hi, 6.6))
    outer = outer.union(block(59, 49.8, lo, 65.2, 63.2, hi, 1.6))
    pocket = block(-.8, -.8, lo-1 if front else lo+2,
                   60.8, 85.4, hi-2 if front else hi+1, 1.1)
    part = outer.cut(pocket)
    for x, y in SCREWS:
        part = part.cut(post(x, y, lo-1 if front else hi-10, hi+1, 3.6 if front else 2.6))
    # Full-depth overmould relief, shared across the seam.
    return part.cut(block(.1, 85.2, -3.2, 15.9, 89, 5.4))


def front_shell():
    part = shell(True)
    part = part.cut(block(7.6, WINDOW_Y-29.6, 9, 52.4, WINDOW_Y+29.6, 13, 1.3))
    # Side and top fences for the inert panel. Leave the FPC edge clear.
    for x in (3.05, 55.75):
        for y in (21, 66):
            part = part.union(block(x, y, 5.8, x+1.2, y+10, 10.2))
    part = part.union(block(17, 11.9, 5.8, 43, 13.1, 10.2))
    part = part.cut(block(-5, SD_Y-8, -2, 0, SD_Y+8, 3.8))
    # Keys slide in from the open seam. The rear half traps their flanges.
    for y in KEYS:
        part = part.cut(block(60, y-1.75, -2, 66, y+1.75, 2.8))
        part = part.cut(block(61.65, y-2.65, -2, 63.9, y+2.65, 2.8))
    # Open cable passages for fit tests. No assumed SMA thread or bend radius.
    for x in (29.4, 57.2):
        part = part.cut(block(x-2.4, -4, -2, x+2.4, .2, 4.8))
    part = part.cut(block(54.8, 85.2, -2, 59.6, 89, 4.8))
    for x, diameter in ((48.6, 1.8), (43.3, 1.6), (45.4, 1.6)):
        vent = cq.Workplane("XZ", origin=(x, 4, 1.1)).circle(diameter/2).extrude(4)
        part = part.cut(vent)
    # Recessed lettering on the flat, bed-facing side.
    mark = cq.Workplane("XY", origin=(30, -6.2, FACE-.4)).text(
        "STRATOSCORE", 4, 1, font="DejaVu Sans", kind="bold", combine=False)
    return part.cut(mark)


def rear_shell():
    part = shell(False)
    for x, y in HOLES:
        part = part.union(post(x, y, BACK+1, SEAM, 4.8))
        part = part.union(post(x, y, SEAM-.1, SEAM+1.2, 1.9))
    # Service openings for the vertical expansion header and microphone.
    part = part.cut(block(.2, 48.9, BACK-1, 9, 69.0, BACK+3, .8))
    part = part.cut(post(3.4, 47.2, BACK-1, BACK+3, 1.8))
    return part


def key(y):
    return block(61.15, y-1.4, -1.3, 66, y+1.4, 2.5, .45).union(
        block(62.4, y-2.3, -1.3, 63.6, y+2.3, 2.5, .25))


def gauges():
    pcb = block(0, 0, SEAM, 60, 84, 0)
    for x, y in HOLES:
        pcb = pcb.cut(post(x, y, -2, 1, 2.7))
    # Feet stand on the bare gauge only. No inferred backlight or connector CAD.
    screen = block(4.775, 13.6, 5, 55.225, 83.5, 9.22)
    for y in (18, 74):
        screen = screen.union(block(7, y, 0, 53, y+3, 5.2))
    # Single perimeter gauge in lieu of any functional battery holder.
    volume = block(14.8, .9, -25.3, 59.9, 83.1, SEAM).cut(
        block(16.8, 2.9, -26, 57.9, 81.1, 0))
    return {"placa": pcb, "tela": screen, "volume": volume}


def parts():
    return {"frente": front_shell(), "fundo": rear_shell(),
            "botao": key(KEYS[0]), **gauges()}


def sections(items):
    """Retain both button guides, stops and one full pilot with 2.8 mm below it."""
    region = block(57, 48, -14.4, 68, 79, 13)
    return {"teste-rapido/guia": items["frente"].intersect(region),
            "teste-rapido/apoio": items["fundo"].intersect(region)}


def print_position(name, part):
    if name in ("frente", "tela", "teste-rapido/guia"):
        part = part.rotate((0, 0, 0), (1, 0, 0), 180)
    b = part.val().BoundingBox()
    return part.translate((-b.xmin, -b.ymin, -b.zmin))


def export():
    items = parts()
    assembly = cq.Assembly(name="StratosCore_FIT")
    (HERE / "teste-rapido").mkdir(exist_ok=True)
    for name, item in {**items, **sections(items)}.items():
        assert item.val().isValid() and item.solids().size() == 1, name
        if name in items:
            assembly.add(item, name=name)
        printable = print_position(name, item)
        printable.val().exportStl(str(HERE / (name+".stl")), tolerance=.015,
                                  angularTolerance=.12, relative=False)
    assembly.add(key(KEYS[1]), name="botao_2")
    assembly.export(str(HERE / "prova.step"))


if __name__ == "__main__":
    export()
