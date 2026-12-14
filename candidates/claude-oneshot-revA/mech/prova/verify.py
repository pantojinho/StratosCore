# SPDX-License-Identifier: MIT
# Copyright (c) 2026 StratosCore contributors
"""Check printable meshes, fit mock-ups and optional bare KiCad STEP (mm, origin 0x0)."""
import argparse
from itertools import combinations
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

from case import HERE, KEYS, SD_Y, block, key, parts, print_position, sections


def require(ok, message):
    if not ok:
        raise ValueError(message)


def disjoint(a, b, label):
    v = sum(s.Volume() for s in a.intersect(b).solids().vals())
    require(abs(v) < 1e-5, f"{label} interference {v:.6f} mm^3")


def meshes(items):
    for name, part in items.items():
        printable = print_position(name, part)
        mesh = trimesh.load_mesh(HERE / (name + ".stl"))
        require(mesh.is_volume and mesh.body_count == 1, name + " invalid mesh")
        bounds = printable.val().BoundingBox()
        dims = [bounds.xlen, bounds.ylen, bounds.zlen]
        require(np.allclose(mesh.bounds, [[0]*3, dims], atol=.02), name + " size/origin")
        require(abs(mesh.volume / printable.val().Volume() - 1) < .001, name + " volume")
        # Horizontal test planes at half layers. Check contours, not printer settings.
        heights = np.arange(.1, mesh.extents[2], .2)
        for z in heights:
            path = mesh.section(plane_normal=[0, 0, 1], plane_origin=[0, 0, z])
            require(path is not None and path.is_closed, f"{name} section z={z:g}")
        print(name, mesh.extents.round(3), len(heights), "closed sections")
    imported = cq.importers.importStep(str(HERE / "prova.step"))
    require(len(imported.solids().vals()) == 7, "wrong STEP assembly count")
    for solid in imported.solids().vals():
        require(solid.isValid(), "invalid STEP solid")


def check_board(items, filename):
    # KiCad STEP export includes the outer copper allowance at each face.
    board = cq.importers.importStep(str(filename)).translate((0, 0, -1.595))
    solids = board.solids().vals()
    bb = board.val().BoundingBox()
    require(len(solids) == 341 and np.allclose(
        [bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax],
        [0, 60.85, -84.7, 0, -25.38, 9.23], atol=.01),
        "unexpected STEP revision, missing models or different origin")
    for i, solid in enumerate(solids):
        b = solid.BoundingBox()
        # The region strictly inside the front pocket below the lowest fence
        # contains no plastic. Check all remaining pairs with exact solids.
        skip_front = (b.xmin > -.3 and b.xmax < 60.3 and b.ymin > -84.9
                      and b.ymax < .3 and b.zmax < 5.8)
        other = cq.Workplane().add(solid)
        if not skip_front:
            disjoint(items["frente"], other, f"front vs solid {i}")
        if b.zmin < -.4:
            disjoint(items["fundo"], other, f"rear vs solid {i}")
        if b.xmax > 61.15:
            for y in KEYS:
                disjoint(key(y), other, f"key {y} vs solid {i}")
    print(len(solids), "candidate STEP solids checked against shells and resting keys")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", type=Path, help="Full 2026-12 candidate STEP")
    args = parser.parse_args()
    items = parts()
    meshes({**items, **sections(items)})
    items["botao2"] = key(KEYS[1])
    for (name, a), (other, b) in combinations(items.items(), 2):
        disjoint(a, b, f"{name} vs {other}")
    for name in ("frente", "fundo"):
        shell = items[name]
        # Inward offset gives 0.30 nominal gap + 0.20 travel on SW1/SW2.
        for y in KEYS:
            for dx in (-.5, 0, .25):
                disjoint(shell, key(y).translate((dx, 0, 0)), f"{name} key at {dx}")
        disjoint(shell, block(-7, SD_Y-5.5, .1, 1, SD_Y+5.5, 1.9), "card path")
        disjoint(shell, block(1, 84.28, -2.4, 15, 94, 5.2), "USB gauge")
    print("7 parts, no positive interference. Nominal gauge and key checks passed.")
    if args.board:
        check_board(items, args.board)


if __name__ == "__main__":
    main()
