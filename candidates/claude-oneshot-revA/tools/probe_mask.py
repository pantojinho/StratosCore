# SPDX-License-Identifier: MIT
# Copyright (c) 2026 StratosCore contributors
"""T4 sensitivity test on a disposable copy only. Never saves changes to the candidate.
Usage with KiCad 10 Python: python tools/probe_mask.py /tmp/s1-report.json
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import pcbnew as pcb

ROOT = Path(__file__).resolve().parents[1] / "kicad"
NAME = "StratosCore_Claude.kicad_pcb"


def probe(report):
    if report.exists():
        raise FileExistsError(report)
    with tempfile.TemporaryDirectory(prefix="stratos-mask-") as temp:
        copy = Path(temp) / "kicad"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("reports", "*-backups"))
        path = copy / NAME
        board = pcb.LoadBoard(str(path))
        for ref, count, margin in (("U30", 14, .05), ("U32", 10, .02)):
            fp = board.FindFootprintByReference(ref)
            mask, = (g for g in fp.GraphicalItems() if g.GetLayer() == pcb.F_Mask)
            if fp.AllowSolderMaskBridges() or mask.GetShape() != pcb.SHAPE_T_RECT:
                raise ValueError(f"{ref} source changed, review before probing")
            fp.Remove(mask)
            fp.SetLocalSolderMaskMargin(pcb.FromMM(margin))
            pads = [pad for pad in fp.Pads() if pad.IsOnLayer(pcb.F_Cu)]
            if len(pads) != count:
                raise ValueError(ref + " pin count")
            for pad in pads:
                layers = pad.GetLayerSet()
                layers.AddLayer(pcb.F_Mask)
                pad.SetLayerSet(layers)
                if pad.GetSolderMaskExpansion(pcb.F_Mask) != pcb.FromMM(margin):
                    raise ValueError(ref + " unexpected mask expansion")
        pcb.SaveBoard(str(path), board)
        subprocess.run(["kicad-cli", "pcb", "drc", "--schematic-parity", "--all-track-errors",
                        "--refill-zones", "--format", "json", "-o", str(report), str(path)], check=True)
    data = json.loads(report.read_text())
    print("Experimental apertures only. Under-body routing and process acceptance still open.")
    print(Counter(v["type"] for v in data["violations"]))
    print("opens", len(data["unconnected_items"]), "parity", len(data["schematic_parity"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    probe(parser.parse_args().report.resolve())
