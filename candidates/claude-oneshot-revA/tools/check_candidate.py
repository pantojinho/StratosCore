# SPDX-License-Identifier: MIT
# Copyright (c) 2026 StratosCore contributors
"""Read-only KiCad 10 preflight. Write evidence into a fresh directory, never CAM.
Exit 2 for unresolved review findings, 1 for a broken input or tool failure.
"""
import argparse
import csv
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "kicad/StratosCore_Claude.kicad_pcb"
SCHEMATIC = BOARD.with_suffix(".kicad_sch")


def expand(refs):
    for group in refs.split(","):
        if "-" not in group:
            yield group
            continue
        p, start, q, end = re.fullmatch(r"([A-Z]+)(\d+)-([A-Z]+)(\d+)", group).groups()
        if p != q or int(start) > int(end):
            raise ValueError(group)
        for n in range(int(start), int(end)+1):
            yield f"{p}{n}"


def bom_check(xml, footprints, dest):
    parts = {c.get("ref"): c for c in xml.findall("components/comp")}
    if set(footprints) != set(parts) | {"DS1"} or not footprints["DS1"].IsExcludedFromBOM():
        raise ValueError("Review mechanical-only footprint set")
    expected = {}
    for ref, c in parts.items():
        f = footprints[ref]
        dnp = c.find("property[@name='dnp']") is not None
        excluded = c.find("property[@name='exclude_from_bom']") is not None
        meta = c.findtext("value"), c.findtext("footprint"), dnp, excluded
        if meta != (f.GetValue(), f.GetFPIDAsString(), f.IsDNP(), f.IsExcludedFromBOM()):
            raise ValueError(f"{ref} schematic/PCB metadata")
        if not excluded:
            expected[ref] = (*meta[:3], c.findtext("fields/field[@name='MPN']") or "")
    # Compare even the DNP rows and every designator in a compressed range.
    with (ROOT / "outputs/bom_candidate.csv").open(encoding="utf-8-sig") as file:
        remaining = expected.copy()
        rows = list(csv.DictReader(file))
        for row in rows:
            refs = list(expand(row["Refs"]))
            if len(refs) != int(row["Qty"]):
                raise ValueError(row["Refs"] + " quantity")
            for ref in refs:
                if remaining.pop(ref) != (row["Value"], row["Footprint"], row["DNP"] == "DNP", row["MPN"]):
                    raise ValueError(ref + " BOM mismatch")
        if remaining:
            raise ValueError(f"Missing BOM references {sorted(remaining)}")
    fitted = {r: v for r, v in expected.items() if not v[2]}
    codes = Counter(v[3] for v in fitted.values() if v[3] and "TBD" not in v[3])
    # DS1 is a mechanical envelope. D24 also needs a separate display price.
    with (dest / "pricing-only.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Budget inquiry only", "Candidate code", "Net qty for 5", "Stock/date",
                         "MOQ", "Unit price USD", "Lead time", "Full ordering suffix / notes"])
        for code, qty in sorted(codes.items()):
            writer.writerow(["Indicative only", code, qty * 5, "", "", "", "", ""])
        writer.writerow(["Separate display + touch", "AFY240320A1-2.8INTH-C1", 5, "", "", "", "", ""])
    return {"rows": len(rows), "references": len(expected), "dnp": sorted(expected.keys()-fitted.keys()),
            "fitted_per_board": len(fitted), "code_groups": len(codes), "with_code": sum(codes.values()),
            "missing_or_tbd_code": len(fitted) - sum(codes.values()),
            "value_contains_tbd": sorted(r for r, v in fitted.items() if "TBD" in v[0])}


def check_positions(footprints):
    with (ROOT / "outputs/positions_REVIEW_ONLY.csv").open() as file:
        rows = list(csv.DictReader(file))
    seen = set()
    for row in rows:
        f = footprints[row["Ref"]]
        x, y = pcbnew.ToMM(f.GetPosition())
        if (abs(x-float(row["PosX"])) > 1e-5 or abs(y+float(row["PosY"])) > 1e-5
                or f.IsFlipped() != (row["Side"] == "bottom")
                or abs((float(row["Rot"])-f.GetOrientationDegrees()+180) % 360-180) > .001):
            raise ValueError(row["Ref"] + " review position")
        seen.add(row["Ref"])
    if len(seen) != len(rows) or seen != {r for r, f in footprints.items()
                                         if not f.IsExcludedFromBOM() or r.startswith("FID")}:
        raise ValueError("Review position set")
    return len(rows)


def inventory(board, fps, dest):
    vias = [t for t in board.GetTracks() if isinstance(t, pcbnew.PCB_VIA)]
    with (dest / "test-access.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Review only", "Signal", "X mm", "Y down mm", "Side", "Reference layer"])
        for ref in sorted((r for r in fps if r.startswith("TP")), key=lambda r: int(r[2:])):
            f = fps[ref]
            pad, = f.Pads()
            writer.writerow([ref, pad.GetNetname(), *pcbnew.ToMM(pad.GetPosition()),
                             f.GetLayerName(), f.Reference().GetLayerName()])
    # Only via centres in the unrotated rectangular package/EP projections.
    projections = {}
    for ref, w, h in (("U7", 1.68, 1.68), ("U30", 3, 2.5), ("U32", 2, 2)):
        x, y = pcbnew.ToMM(fps[ref].GetPosition())
        projections[ref] = [[v.GetNetname(), px, py] for v in vias
                            for px, py in [pcbnew.ToMM(v.GetPosition())]
                            if abs(px-x) <= w/2 and abs(py-y) <= h/2]
    return projections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    dest = parser.parse_args().directory.resolve()
    dest.mkdir(parents=True, exist_ok=False)

    def run(*cmd):
        subprocess.run(["kicad-cli", *cmd], check=True)

    for name, sch in (("erc", SCHEMATIC), ("architecture", ROOT.parents[1] / "hardware/kicad/StratosCore.kicad_sch")):
        run("sch", "erc", "--format", "json", "-o", dest / (name+".json"), sch)
    run("pcb", "drc", "--format", "json", "--all-track-errors", "--schematic-parity",
        "--refill-zones", "-o", dest / "drc.json", BOARD)
    xml = dest / "netlist.xml"
    run("sch", "export", "netlist", "--format", "kicadxml", "-o", xml, SCHEMATIC)
    board = pcbnew.LoadBoard(str(BOARD))
    fps = {f.GetReference(): f for f in board.GetFootprints()}
    if len(fps) != len(board.GetFootprints()):
        raise ValueError("Duplicate board references")
    drc = json.loads((dest / "drc.json").read_text())

    def erc(name):
        sheets = json.loads((dest / name).read_text())["sheets"]
        return Counter(v["severity"] for sheet in sheets for v in sheet["violations"])

    report = {"board_sha256": hashlib.sha256(BOARD.read_bytes()).hexdigest(),
              "kicad": drc["kicad_version"], "architecture_erc": erc("architecture.json"),
              "candidate_erc": erc("erc.json"), "drc": Counter(v["type"] for v in drc["violations"]),
              "opens": len(drc["unconnected_items"]), "parity": len(drc["schematic_parity"]),
              "bom": bom_check(ET.parse(xml), fps, dest), "review_positions": check_positions(fps),
              "via_centres_in_projection": inventory(board, fps, dest)}
    text = json.dumps(report, indent=2, sort_keys=True)
    (dest / "summary.json").write_text(text+"\n")
    print(text)
    if any(report[key] for key in ("architecture_erc", "candidate_erc", "drc", "opens", "parity")):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
