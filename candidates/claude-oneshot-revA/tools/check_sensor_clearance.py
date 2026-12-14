# SPDX-License-Identifier: MIT
# Copyright (c) 2026 StratosCore contributors
"""Check a subset of SNS-02 on the nominal 2026-12-14 candidate, in mm.
Exit 2 for a spacing violation, 1 for an input or geometry error.
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import cadquery as cq

REVIEW = Path(__file__).resolve().parents[1] / "review/2026-12-14/after"
STEP = "StratosCore-review.step"
# Select the actual STEP solids by their envelope, not by import order.
# KiCad XY with Y down, Z relative to board top. Values in mm.
ENVELOPES = {
    "U31": (2.1, 41.4, 0, 5.1, 44.4, 1),
    "U33": (43.25, 1.15, 0, 44.75, 2.65, .55),
    "BT1-left": (15.5, 6.9, -25.38, 37.2, 77.1, -3.68),
    "BT1-right": (37.5, 6.9, -25.38, 59.2, 77.1, -3.68),
    "L1": (35.45, 75.1, 0, 37.95, 77.1, 1.2),
    "L2": (24.8, 49.8, 0, 28.8, 53.8, 2.1),
}
CHECKS = [("U31", 15, ("BT1-left", "BT1-right", "L1", "L2")),
          ("U33", 10, ("BT1-left", "BT1-right"))]


def selected_parts(path):
    solids = cq.importers.importStep(str(path)).translate((0, 0, -1.595)).solids().vals()
    if len(solids) != 341:
        raise ValueError("Expected all 341 solids in the review STEP")
    parts = {}
    for solid in solids:
        b = solid.BoundingBox()
        actual = (b.xmin, -b.ymax, b.zmin, b.xmax, -b.ymin, b.zmax)
        for name, expected in ENVELOPES.items():
            if all(abs(x-y) < .01 for x, y in zip(actual, expected)):
                if name in parts or not solid.isValid():
                    raise ValueError(f"Duplicate or invalid {name}")
                parts[name] = solid
    if missing := ENVELOPES.keys() - parts.keys():
        raise ValueError(f"Missing or changed solids {sorted(missing)}")
    return parts


def check(parts):
    failed = False
    print("sensor,obstacle,minimum_mm,nominal_3d_mm,margin_mm,result")
    for ref, minimum, obstacles in CHECKS:
        for obstacle in obstacles:
            distance = parts[ref].distance(parts[obstacle])
            margin = distance - minimum
            result = "PASS" if margin >= 0 else "FAIL"
            print(f"{ref},{obstacle},{minimum},{distance:.3f},{margin:.3f},{result}")
            failed |= result == "FAIL"
    return 2 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", type=Path, help="Unpacked STEP in place of the review archive")
    args = parser.parse_args()
    if args.board:
        return check(selected_parts(args.board))
    with TemporaryDirectory() as temp, ZipFile(REVIEW / "StratosCore-review-STEP.zip") as archive:
        path = Path(temp) / STEP
        path.write_bytes(archive.read(STEP))
        return check(selected_parts(path))


if __name__ == "__main__":
    raise SystemExit(main())
